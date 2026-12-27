package main

import (
	"encoding/json"
	"fmt"
	"regexp"
	"strconv"
	"strings"
	"unicode"

	"golang.org/x/text/unicode/norm"
)

// Skip mathematical comparisons and structural abbreviations (Q=K, CH2=CH2),
// but catch equations written using ordinary, fullwidth or Unicode characters.
// This is a routing check, not a parser for all chemical statements in prose.
var speciesArrow = regexp.MustCompile(`[A-Z][A-Za-z0-9+()^ ·.\[\]\-]{0,108}(?:⇌|⇋|⇄|↔|→|⇒|⟶|⟷|⟹|⥂|<=>|<->|->|=>|={2,})[ ]*[0-9]*[ ]*(?:[A-Z(\[]|e-)`)
var speciesSum = regexp.MustCompile(`(?:[A-Z][A-Za-z0-9()^ ·.\[\]\-]{0,80}\+ *[0-9]* *[A-Z(][A-Za-z0-9+()^ ·.\[\]\-]{0,80}= *[0-9]* *[A-Z(\[]|[A-Z][A-Za-z0-9+()^ ·.\[\]\-]{0,80}= *[0-9]* *[A-Z(\[][A-Za-z0-9+()^ ·.\[\]\-]{0,80}\+ *[0-9]* *(?:[A-Z(\[]|e-))`)
var singleEquals = regexp.MustCompile(`([0-9]*[A-Z][A-Za-z0-9]{0,30}) *= *([0-9]*[A-Z][A-Za-z0-9]{0,30})`)
var alkenylEnd = regexp.MustCompile(`(?:C|CH|CH2|H2C|HC)$`)
var alkenylStart = regexp.MustCompile(`^(?:C(?:H[0-9]?)?|O|N)`)
var coefficientExpr = regexp.MustCompile(`^[0-9]+[A-Z]`)

// Chinese conditions often occupy a parenthesis or a line above an arrow.
var conditionDecoration = regexp.MustCompile(`(?:[\[(【][\p{Han}A-Za-z0-9℃°Δ ./·+−-]{0,30}\p{Han}[\p{Han}A-Za-z0-9℃°Δ ./·+−-]{0,30}[\])】]|[─━—⎯]+|加热|高温|点燃|通电|光照|催化剂?|高压|常温|△|Δ)`)

func containsEquation(text string) bool {
	text = strings.Join(strings.Fields(notationChars(text)), " ")
	if speciesArrow.MatchString(text) || speciesSum.MatchString(text) || speciesArrow.MatchString(conditionDecoration.ReplaceAllString(text, " ")) {
		return true
	}
	for _, m := range singleEquals.FindAllStringSubmatch(text, -1) {
		left, right := m[1], m[2]
		if coefficientExpr.MatchString(left) || coefficientExpr.MatchString(right) {
			return true
		}
		if alkenylEnd.MatchString(left) && alkenylStart.MatchString(right) {
			continue
		}
		if left == right {
			continue
		}
		// Explicitly leave common notation for double bonds alone.
		if (left == "C" || left == "CH" || left == "CH2" || left == "O" || left == "N") && (right == "C" || right == "O" || right == "CH" || right == "CH2" || right == "N") {
			continue
		}
		if _, _, e := formulaCounts(left); e == nil {
			if _, _, e := formulaCounts(right); e == nil && len(left)+len(right) > 3 {
				return true
			}
		}
	}
	return false
}
func (l *Library) figureQuote(id, quote string) bool {
	// Figure labels may be editorial annotations. Never accept an OCR fragment
	// from elsewhere on the same page as a match for the depicted object.
	data := l.Tables[id]
	if data == nil || quote == "" {
		return false
	}
	for _, row := range append([][]string{data.Columns}, data.Rows...) {
		for _, entry := range row {
			if quoteNorm(entry) == quote {
				return true
			}
		}
	}
	return false
}

// Check explicit paired claims against this unusually easy-to-misquote table.
// Other thermodynamic reference conventions go in an independent evidence row.
var tableNumber = regexp.MustCompile(`2\s*[-–－—]\s*2\s*[-–－—]\s*4`)
var tableConstant = regexp.MustCompile(`(?:表中|表格|表值|表列|教材|原表|课本|平衡常数|(?:^|[^A-Za-z])K\s*(?:=|为|是|取|约))`)

// Whitespace after L can start an inverse-molar unit. Protect such units
// before stripping numeric volumes in an explicitly described compression.
var tableCorrectUnit = regexp.MustCompile(`(?:L\s*[/∕]\s*mol\b|L\s*[·⋅×*]?\s*mol\s*\^?\s*\{?\s*-\s*1\s*\}?|mol\s*\^?\s*\{?\s*-\s*1\s*\}?\s*[·⋅×*]?\s*L\b|升\s*[/∕]\s*摩尔)`)
var tableVolume = regexp.MustCompile(`(?:体积|容积|压缩|膨胀|容器|量取|V\s*=)\s*(?:由|从|为|是|到|至|变为|减至|增加到|缩至|扩大到|等于|约|,|:|\s)*[0-9]+(?:\.[0-9]+)?\s*(?:[mμ]?L|毫?升)(?:(?:变|降|升|压缩|膨胀|减小|增加|扩大|缩小|改变|减|缩|增|\s)*(?:为|到|至|→|->)\s*[0-9]+(?:\.[0-9]+)?\s*(?:[mμ]?L|毫?升))?`)
var temperatureClaim = regexp.MustCompile(`([0-9]+(?:\.[0-9]+)?)\s*(?:[Kk]\b|°\s*[CcFf]|摄氏|华氏|度)`)
var literalClaim = regexp.MustCompile(`(?:^|[^A-Za-z0-9.])([+-]?[0-9]+(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?)(?:\s*([A-Za-z]+|°|摄氏|华氏|度|¤|升|摩尔|帕|千帕))?`)

func (l *Library) checkTableFinding(ref, text string) error {
	if ref != "B3-P66#2" {
		return nil
	}
	data := l.Tables[ref]
	if data == nil {
		return fmt.Errorf("教材表格 %s 未载入", ref)
	}
	vals := map[float64]bool{}
	pairs := map[float64]float64{}
	for _, row := range data.Rows {
		if len(row) != 2 {
			continue
		}
		t, e1 := strconv.ParseFloat(row[0], 64)
		val, e2 := strconv.ParseFloat(row[1], 64)
		if e1 == nil && e2 == nil {
			vals[val] = true
			pairs[t] = val
		}
	}
	// Match temperature/value tuples in reading order, both "T1=a, T2=b"
	// and "T1, T2 分别为 a, b". Never compare only the unordered value set.
	text = tableNumber.ReplaceAllString(notationChars(text), " ")
	text = strings.NewReplacer("2NO2", " ", "NO2", " ", "N2O4", " ").Replace(text)
	for _, s := range strings.FieldsFunc(text, func(c rune) bool { return strings.ContainsRune("。;；\n", c) }) {
		err := fmt.Errorf("%s 的表列温度和 K 值不匹配。请按教材逐行核对温度、数值与单位，独立计算结果另写一段", ref)
		s = tableCorrectUnit.ReplaceAllString(s, "¤")
		s = tableVolume.ReplaceAllString(s, " ")
		var temps, values []float64
		for _, m := range literalClaim.FindAllStringSubmatch(s, -1) {
			v, _ := strconv.ParseFloat(m[1], 64)
			if _, temp := pairs[v]; temp {
				if m[2] != "" && m[2] != "K" {
					return err
				}
				temps = append(temps, v)
				continue
			}
			if (m[2] != "" && m[2] != "¤") || !vals[v] {
				return err
			}
			values = append(values, v)
		}
		// Allow a heading or a qualitative statement without a value pair.
		if len(temps) == 0 || len(values) == 0 {
			continue
		}
		if len(temps) != len(values) && len(temps) != 1 {
			return err
		}
		for i, v := range values {
			t := temps[0]
			if len(temps) > 1 {
				t = temps[i]
			}
			if pairs[t] != v {
				return err
			}
		}
	}
	return nil
}

func citesNO2Table(x EvidenceRef) bool {
	return x.Ref == "B3-P66#2" || x.Ref == "B3-P66" && (tableNumber.MatchString(x.Locator+x.Finding) || tableConstant.MatchString(x.Finding))
}

// Review explicit textbook claims throughout the proposed classroom material.
// Do not apply the textbook's equilibrium-constant convention to a separately
// sourced calculation, an example volume, or a different book's table 2-2-4.
func (l *Library) checkClassroomTable(in SaveRevision) error {
	c := in.Content
	if c == nil {
		return nil
	}
	relevant := false
	for _, r := range in.Evidence {
		if r.Ref == "B3-P66#2" || r.Ref == "B3-P66" {
			relevant = true
			break
		}
	}
	if !relevant {
		return nil
	}
	texts := []string{c.Title, c.Summary, c.Scope, c.Body}
	texts = append(texts, c.Tags...)
	for _, x := range c.Panels {
		texts = append(texts, x.Heading, x.Text)
	}
	for _, x := range c.Reactions {
		texts = append(texts, x.Condition)
	}
	for _, v := range texts {
		for _, s := range strings.FieldsFunc(v, func(r rune) bool { return strings.ContainsRune("。;；\n", r) }) {
			if !tableNumber.MatchString(s) && (!(temperatureClaim.MatchString(s) && tableConstant.MatchString(s)) || strings.Contains(s, "NIST") || strings.Contains(s, "独立计算")) {
				continue
			}
			if e := l.checkTableFinding("B3-P66#2", s); e != nil {
				return e
			}
		}
	}
	return nil
}

func moleculeName(s string) string {
	return strings.ToLower(strings.Map(func(r rune) rune {
		if unicode.IsSpace(r) {
			return -1
		}
		return r
	}, norm.NFKC.String(s)))
}

// Do not turn an arbitrary proposed Chinese label into a database identity.
// Use an existing verified alias for this exact InChIKey, or the registered
// PubChem title. Other proposed Chinese wording belongs in the reviewable card.
func (l *Library) checkCompoundName(m PublicMolecule, g *CompoundRecord) error {
	if g == nil {
		return fmt.Errorf("请核对分子身份")
	}
	name := moleculeName(m.Name)
	if name == moleculeName(g.Name) {
		return nil
	}
	known := ""
	for _, raw := range l.models {
		var x struct {
			Name     string
			InChIKey string
		}
		if json.Unmarshal(raw, &x) == nil && x.InChIKey == m.InChIKey && x.Name != "" {
			if name == moleculeName(x.Name) {
				return nil
			}
			known = x.Name
		}
	}
	if known != "" {
		return fmt.Errorf("该 InChIKey 对应「%s」，请核对中文名称或采用 PubChem 登记名「%s」", known, g.Name)
	}
	return fmt.Errorf("本机没有与此 InChIKey 对应的已核对中文名，模型名请使用 PubChem 登记名「%s」。经查证的中文名可写在讲解卡标题和正文中", g.Name)
}

// Guard a common counterexample to "balanced therefore possible". Match
// explicit claims about water alone. Other conditions still need human review.
var waterReactant = regexp.MustCompile(`^[0-9]*H2O(?:\((?:l|g|s)\))?$`)
var hProduct = regexp.MustCompile(`^[0-9]*H2(?:\(g\))?↑?$`)
var oProduct = regexp.MustCompile(`^[0-9]*O2(?:\(g\))?↑?$`)
var noDrivingEnergy = regexp.MustCompile(`(?:无|没有|不需要|不需|无需|不提供|不输入|不消耗|不靠)(?:输入|消耗|提供|任何|额外|其他|其它|外加|外界|外部|的){0,5}(?:能量|供能|外力)|无能量输入|自发分解|自行分解`)
var waterEnergy = regexp.MustCompile(`电解|通电|直流|电流|电压|供电|电能|光照|光解|光催化|光电|辐照|极高温|高温|热解|热分解|外加能量|吸收能量|放电|等离子|[Ee]lectrolysis`)
var waterDisclaimed = regexp.MustCompile(`(?:不可能|不会|不能|无法|并不|并非|不是|非|不)(?:在常温下|常温下|发生|进行|自己|是|靠|通过|在|下|的){0,3}(?:自发|自行)(?:发生)?分解|(?:不通电|未通电|不供电|未供电|无电源|断电|(?:无|没有|不|未|无需|不需|不需要|未施加|不施加|不接入|未接通|不接通)(?:外加|外部|外接|接受|需要|使用|输入|施加|提供|任何|进行|的){0,4}(?:电解|电能|直流(?:电源)?|电流|电压|供电|通电|光照|光解|光电|光催化|辐照|高温|热解|热分解))`)
var ambientWater = regexp.MustCompile(`常温|室温|静置|暗处|避光|自然条件|纯水`)

func checkKnownCondition(display, condition string) error {
	sides := strings.Split(conditionsKey(display), "→")
	if len(sides) != 2 || !waterReactant.MatchString(sides[0]) {
		return nil
	}
	products := strings.Split(sides[1], "+")
	if len(products) != 2 {
		return nil
	}
	if !(hProduct.MatchString(products[0]) && oProduct.MatchString(products[1]) || oProduct.MatchString(products[0]) && hProduct.MatchString(products[1])) {
		return nil
	}
	raw := strings.ReplaceAll(conditionsKey(condition), "电解质", " ")
	s := waterDisclaimed.ReplaceAllString(raw, " ")
	if noDrivingEnergy.MatchString(s) || (ambientWater.MatchString(s) || waterDisclaimed.MatchString(raw)) && !waterEnergy.MatchString(s) {
		return fmt.Errorf("水在常温下不会自行分解成氢气和氧气。请核查能量来源并说明实际条件，如通电电解")
	}
	return nil
}
