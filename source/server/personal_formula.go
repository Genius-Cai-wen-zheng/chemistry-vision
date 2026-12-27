package main

// The classroom board solves for unknown coefficients. Material revisions take
// a different input contract: retain the author's exact stoichiometry and fail
// a check whenever those coefficients violate elemental or charge conservation.
import (
	"errors"
	"fmt"
	"regexp"
	"strconv"
	"strings"
	"unicode/utf8"
)

const knownSymbols = " H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr Rf Db Sg Bh Hs Mt Ds Rg Cn Nh Fl Mc Lv Ts Og "
const subDigits = "₀₁₂₃₄₅₆₇₈₉"
const superDigits = "⁰¹²³⁴⁵⁶⁷⁸⁹"

var (
	chargeEnd          = regexp.MustCompile(`\^([1-9][0-9]?)?([+\-])$`)
	phaseEnd           = regexp.MustCompile(`(\((?:s|l|g|aq)\)|↓|↑)$`)
	unicodeCharge      = regexp.MustCompile(`[⁰¹²³⁴⁵⁶⁷⁸⁹]*[⁺⁻]$`)
	speciesSplit       = regexp.MustCompile(`[ \t]+\+[ \t]+`)
	leadingCoefficient = regexp.MustCompile(`^[0-9]+`)
	reactionArrow      = regexp.MustCompile(`<=>|<->|->|→|⇌|⇄|=`)
)

func numberStyle(s, from, to string) string {
	return strings.Map(func(r rune) rune {
		if ix := strings.IndexRune(from, r); ix >= 0 {
			return []rune(to)[utf8.RuneCountInString(from[:ix])]
		}
		return r
	}, s)
}

type formulaReader struct{ s string }

func (r *formulaReader) number() (int, error) {
	value := leadingCoefficient.FindString(r.s)
	if value == "" {
		return 1, nil
	}
	if len(value) > 4 || value[0] == '0' {
		return 0, errors.New("下标或系数请使用不带前导零的正整数")
	}
	r.s = r.s[len(value):]
	return strconv.Atoi(value)
}
func (r *formulaReader) group(end byte, depth int) (map[string]int, error) {
	if depth > 6 {
		return nil, errors.New("化学式括号嵌套过多")
	}
	counts := map[string]int{}
	for len(r.s) > 0 && r.s[0] != end {
		c := r.s[0]
		r.s = r.s[1:]
		var one map[string]int
		if c == '(' || c == '[' {
			stop := byte(')')
			if c == '[' {
				stop = ']'
			}
			sub, err := r.group(stop, depth+1)
			if err != nil {
				return nil, err
			}
			one = sub
		} else {
			if c < 'A' || c > 'Z' {
				return nil, errors.New("请用规范化学式，如 Al2(SO4)3、Cu^2+。各物质之间用空格、加号、空格分开")
			}
			symbol := string(c)
			if len(r.s) > 0 && r.s[0] >= 'a' && r.s[0] <= 'z' {
				symbol += r.s[:1]
				r.s = r.s[1:]
			}
			if !strings.Contains(knownSymbols, " "+symbol+" ") {
				return nil, fmt.Errorf("不能识别元素符号 %s，请检查大小写", symbol)
			}
			one = map[string]int{symbol: 1}
		}
		mul, err := r.number()
		if err != nil {
			return nil, err
		}
		for k, n := range one {
			amt := counts[k] + n*mul
			if amt > 100000 {
				return nil, errors.New("原子数超出支持范围")
			}
			counts[k] = amt
		}
	}
	if end != 0 {
		if len(r.s) == 0 || r.s[0] != end {
			return nil, errors.New("化学式的括号未配对")
		}
		r.s = r.s[1:]
	}
	if len(counts) == 0 {
		return nil, errors.New("请补充完整化学式")
	}
	return counts, nil
}
func formulaCounts(formula string) (map[string]int, string, error) {
	if formula == "" || len(formula) > 220 {
		return nil, "", errors.New("请补充或缩短化学式")
	}
	counts := map[string]int{}
	var pretty []string
	for i, block := range strings.Split(formula, "·") {
		r := formulaReader{block}
		ratio := 1
		prefix := ""
		if i > 0 {
			m, e := r.number()
			if e != nil {
				return nil, "", e
			}
			ratio = m
			if ratio > 1 {
				prefix = strconv.Itoa(ratio)
			}
		}
		raw := r.s
		one, e := r.group(0, 0)
		if e != nil {
			return nil, "", e
		}
		for k, n := range one {
			counts[k] += ratio * n
			if counts[k] > 100000 {
				return nil, "", errors.New("原子数超出支持范围")
			}
		}
		pretty = append(pretty, prefix+numberStyle(raw, "0123456789", subDigits))
	}
	return counts, strings.Join(pretty, "·"), nil
}

type ChemicalStatement struct {
	Equation  string `json:"equation" jsonschema:"已配平的式子，带条件时另填 condition。物质之间写空格加号空格。如 Zn + Cu^2+ -> Zn^2+ + Cu"`
	Condition string `json:"condition" jsonschema:"反应条件、适用范围或半反应说明，须有依据"`
}
type StatementCheck struct {
	Display string           `json:"display"`
	Totals  map[string]int64 `json:"eachSide"`
}

func readTerm(s string, reactant bool, balance map[string]int64) (string, error) {
	s = strings.TrimSpace(s)
	phase := phaseEnd.FindString(s)
	if strings.ContainsAny(phase, "↑↓") && reactant {
		return "", errors.New("气体或沉淀符号只能写在产物一侧")
	}
	s = strings.TrimSuffix(s, phase)
	s = strings.ReplaceAll(s, "−", "-")
	if charge := unicodeCharge.FindString(s); charge != "" {
		s = strings.TrimSuffix(s, charge) + "^" + numberStyle(charge, superDigits+"⁺⁻", "0123456789+-")
	}
	if strings.ContainsAny(s, "\t \r\n") {
		return "", errors.New("系数、化学式和状态之间不要加空格")
	}
	coeff := 1
	if m := leadingCoefficient.FindString(s); m != "" {
		if len(m) > 5 || m[0] == '0' {
			return "", errors.New("化学计量数请用 1 至 99999 的整数")
		}
		coeff, _ = strconv.Atoi(m)
		s = s[len(m):]
	}
	s = numberStyle(s, subDigits, "0123456789")
	z := 0
	suffix := ""
	if parts := chargeEnd.FindStringSubmatch(s); parts != nil {
		z = 1
		if parts[1] != "" {
			z, _ = strconv.Atoi(parts[1])
		}
		if z > 1 {
			suffix = numberStyle(strconv.Itoa(z), "0123456789", superDigits)
		}
		if parts[2] == "-" {
			z = -z
			suffix += "⁻"
		} else {
			suffix += "⁺"
		}
		s = strings.TrimSuffix(s, parts[0])
	}
	pretty := "e"
	if s != "e" || z != -1 || phase != "" {
		atoms, rep, e := formulaCounts(s)
		if e != nil {
			return "", e
		}
		pretty = rep
		for el, n := range atoms {
			balance[el] += int64(n) * int64(coeff)
		}
	}
	balance["电荷"] += int64(z) * int64(coeff)
	if coeff > 1 {
		pretty = strconv.Itoa(coeff) + pretty
	}
	return pretty + suffix + phase, nil
}
func validateStatement(c ChemicalStatement) (StatementCheck, error) {
	var out StatementCheck
	raw := strings.TrimSpace(c.Equation)
	if raw == "" || utf8.RuneCountInString(raw) > 240 || strings.ContainsAny(raw, "\r\n") {
		return out, errors.New("请提供一行完整的方程式")
	}
	if len(reactionArrow.FindAllString(raw, -1)) != 1 {
		return out, errors.New("请用 ->、= 或 ⇌ 分隔两侧")
	}
	arrow := reactionArrow.FindString(raw)
	sides := strings.Split(raw, arrow)
	if arrow == "⇌" || arrow == "⇄" || strings.HasPrefix(arrow, "<") {
		arrow = " ⇌ "
	} else {
		arrow = " → "
	}
	var display []string
	totals := [2]map[string]int64{}
	for i, side := range sides {
		vals := map[string]int64{}
		terms := speciesSplit.Split(strings.TrimSpace(side), -1)
		if len(terms) > 16 {
			return out, errors.New("请逐个反应核对，每侧最多 16 项")
		}
		for j, term := range terms {
			value, err := readTerm(term, i == 0, vals)
			if err != nil {
				return out, err
			}
			terms[j] = value
		}
		totals[i] = vals
		display = append(display, strings.Join(terms, " + "))
	}
	if display[0] == display[1] || len(totals[0]) <= 1 {
		return out, errors.New("请核实方程式的反应物与生成物")
	}
	for _, t := range totals {
		for k := range t {
			if totals[0][k] != totals[1][k] {
				return out, fmt.Errorf("%s 不守恒，左侧 %d，右侧 %d", k, totals[0][k], totals[1][k])
			}
		}
	}
	out.Display = strings.Join(display, arrow)
	out.Totals = totals[0]
	return out, nil
}
