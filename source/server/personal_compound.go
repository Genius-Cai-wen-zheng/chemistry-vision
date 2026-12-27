package main

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"maps"
	"math"
	"net/http"
	"regexp"
	"slices"
	"strconv"
	"strings"
	"time"
)

// The extension endpoint accepts an identity, never invented coordinates. Public
// retrieval is limited to two PubChem resources identified by the decimal CID.
type PublicMolecule struct {
	CID      int    `json:"cid" jsonschema:"已核对的 PubChem CID，正整数"`
	Formula  string `json:"formula" jsonschema:"与 PubChem 登记值完全一致的分子式，如 C2H5Br"`
	InChIKey string `json:"inchiKey" jsonschema:"须与该具体物质的 27 字符 InChIKey 一致"`
	Name     string `json:"name" jsonschema:"优先用本库同一 InChIKey 的中文名，否则须用 PubChem 登记 Title。需先核对具体异构体"`
}
type Nucleus struct {
	Element string     `json:"symbol"`
	XYZ     [3]float64 `json:"xyz"`
}
type CompoundRecord struct {
	CID       int          `json:"cid"`
	Formula   string       `json:"formula"`
	InChIKey  string       `json:"inchiKey"`
	Name      string       `json:"title"`
	SMILES    string       `json:"smiles"`
	SDFURL    string       `json:"sdfUrl"`
	Retrieved string       `json:"retrieved"`
	SDFHash   string       `json:"sdfSha256"`
	Atoms     []Nucleus    `json:"atoms"`
	Bonds     [][3]int     `json:"bonds"`
	Distances []float64    `json:"distancesPm"`
	Angles    [][4]float64 `json:"angles"`
	Note      string       `json:"note"`
}

var inchiPattern = regexp.MustCompile(`^[A-Z]{14}-[A-Z]{10}-[A-Z]$`)
var hashPattern = regexp.MustCompile(`^[0-9a-f]{64}$`)

func validateCompoundID(m PublicMolecule) error {
	if m.CID < 1 || m.CID > 999999999 || !inchiPattern.MatchString(m.InChIKey) {
		return errors.New("请先核对具体物质的 PubChem CID 和完整 InChIKey")
	}
	if e := checkText("分子名称", m.Name, 1, 54); e != nil {
		return e
	}
	if strings.ContainsAny(m.Name, "<>&\r\n\t") {
		return errors.New("分子名请填写普通文本")
	}
	if _, _, e := formulaCounts(m.Formula); e != nil {
		return e
	}
	return nil
}
func pubchemURL(m PublicMolecule, resource string) string {
	return "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/" + strconv.Itoa(m.CID) + "/" + resource
}

const propertyAPI = "property/Title,SMILES,InChIKey,MolecularFormula/JSON"
const conformerAPI = "SDF?record_type=3d"

func lookupCompound(ctx context.Context, m PublicMolecule) (*CompoundRecord, error) {
	if e := validateCompoundID(m); e != nil {
		return nil, e
	}
	client := &http.Client{Timeout: 20 * time.Second, CheckRedirect: func(*http.Request, []*http.Request) error { return http.ErrUseLastResponse }}
	get := func(resource string) ([]byte, error) {
		req, err := http.NewRequestWithContext(ctx, http.MethodGet, pubchemURL(m, resource), nil)
		if err != nil {
			return nil, err
		}
		req.Header.Set("User-Agent", "ChemistryVision/1.0 classroom reference")
		res, err := client.Do(req)
		if err != nil {
			return nil, errors.New("连接 PubChem 失败。请检查网络。未采用未经核查的替代坐标")
		}
		defer res.Body.Close()
		if res.StatusCode != 200 {
			return nil, fmt.Errorf("PubChem 未能提供指定身份或三维构象（HTTP %d），请查证有无该构象", res.StatusCode)
		}
		b, e := io.ReadAll(io.LimitReader(res.Body, 1<<20))
		if e != nil || len(b) >= 1<<20 {
			return nil, errors.New("PubChem 返回数据不完整或超限")
		}
		return b, nil
	}
	prop, err := get(propertyAPI)
	if err != nil {
		return nil, err
	}
	sdf, err := get(conformerAPI)
	if err != nil {
		return nil, err
	}
	return decodeCompound(m, prop, sdf)
}
func decodeCompound(m PublicMolecule, prop, sdf []byte) (*CompoundRecord, error) {
	var details struct {
		PropertyTable struct {
			Properties []struct {
				CID                                       int
				Title, SMILES, InChIKey, MolecularFormula string
			}
		}
	}
	if json.Unmarshal(prop, &details) != nil || len(details.PropertyTable.Properties) != 1 {
		return nil, errors.New("无法确认 PubChem 身份数据")
	}
	a := details.PropertyTable.Properties[0]
	if a.CID != m.CID || a.MolecularFormula != m.Formula || a.InChIKey != m.InChIKey || a.Title == "" || a.SMILES == "" {
		return nil, errors.New("CID、分子式或 InChIKey 与 PubChem 的身份记录不一致，停止建模")
	}
	v := &CompoundRecord{CID: a.CID, Formula: a.MolecularFormula, InChIKey: a.InChIKey, Name: a.Title, SMILES: a.SMILES, SDFURL: pubchemURL(m, conformerAPI), Retrieved: time.Now().UTC().Format(time.RFC3339), SDFHash: valueDigest(sdf),
		Note: "PubChem 三维计算构象，非实测定值。已由元素、坐标与键表复算标准 InChIKey 核对身份。原子顺序沿用 SDF，笛卡尔坐标用 Å。连接表给出 1 起的行号、键级，离域体系的整数单双键仅为一种表示。距离按连接表顺序给出，单位 pm。键角表中间为顶点，末列为角度。取舍受源坐标精度限制。"}
	lines := strings.Split(strings.ReplaceAll(string(sdf), "\r", ""), "\n")
	errData := errors.New("需要 PubChem 的单组分三维 V2000 构象和完整键表")
	if len(lines) < 8 || strings.TrimSpace(lines[0]) != strconv.Itoa(m.CID) || !strings.Contains(lines[1], "3D") || !strings.Contains(lines[3], "V2000") || len(lines[3]) < 6 {
		return nil, errData
	}
	n, e := strconv.Atoi(strings.TrimSpace(lines[3][:3]))
	if e != nil {
		return nil, errData
	}
	b, e := strconv.Atoi(strings.TrimSpace(lines[3][3:6]))
	if e != nil || n < 2 || n > 120 || b < 1 || b > 160 || len(lines) < 5+n+b {
		return nil, errData
	}
	props := map[string]string{}
	hasEnd := false
	for j := 4 + n + b; j < len(lines); j++ {
		line := lines[j]
		if strings.HasPrefix(line, "M  ") && line != "M  END" {
			return nil, errors.New("存在额外电荷、自由基、同位素或特殊键标记，需要专题核验")
		}
		if line == "M  END" {
			hasEnd = true
		}
		if strings.HasPrefix(line, "> <PUBCHEM_") && strings.HasSuffix(line, ">") && j+1 < len(lines) {
			props[line[len("> <PUBCHEM_"):len(line)-1]] = strings.TrimSpace(lines[j+1])
		}
	}
	if !hasEnd || props["COMPOUND_CID"] != strconv.Itoa(m.CID) || props["COMPONENT_COUNT"] != "1" || props["COORDINATE_TYPE"] != "2" || props["ISOTOPIC_ATOM_COUNT"] != "0" {
		return nil, errData
	}
	for _, k := range []string{"ATOM_UDEF_STEREO_COUNT", "BOND_UDEF_STEREO_COUNT"} {
		if props[k] != "0" {
			return nil, errors.New("PubChem 记录有未确定的立体构型，请查找已明确构型的立体异构体")
		}
	}
	for _, line := range lines[4 : 4+n] {
		if len(line) < 39 {
			return nil, errData
		}
		atom := Nucleus{Element: strings.TrimSpace(line[31:34])}
		for j := range 3 {
			v, e := strconv.ParseFloat(strings.TrimSpace(line[j*10:(j+1)*10]), 64)
			if e != nil {
				return nil, errData
			}
			atom.XYZ[j] = v
		}
		if strings.TrimSpace(line[34:36]) != "0" || strings.TrimSpace(line[36:39]) != "0" {
			return nil, errData
		}
		v.Atoms = append(v.Atoms, atom)
	}
	for _, line := range lines[4+n : 4+n+b] {
		if len(line) < 9 {
			return nil, errData
		}
		var edge [3]int
		for j := range 3 {
			value, e := strconv.Atoi(strings.TrimSpace(line[3*j : 3*j+3]))
			if e != nil {
				return nil, errData
			}
			edge[j] = value
		}
		v.Bonds = append(v.Bonds, edge)
	}
	d, ang, e := compoundMetrics(m, v)
	if e != nil {
		return nil, e
	}
	v.Distances = d
	v.Angles = ang
	return v, nil
}
func checkCompound(m PublicMolecule, v *CompoundRecord) error {
	if e := validateCompoundID(m); e != nil {
		return e
	}
	d, a, e := compoundMetrics(m, v)
	if e != nil {
		return e
	}
	if !slices.Equal(d, v.Distances) || !slices.Equal(a, v.Angles) {
		return errors.New("三维构象的距离或键角与核查记录不一致")
	}
	return nil
}

var usualValences = map[string][]int{"H": {1}, "B": {3}, "C": {4}, "N": {3}, "O": {2}, "F": {1}, "Si": {4}, "P": {3, 5}, "S": {2, 4, 6}, "Cl": {1}, "Br": {1}, "I": {1}}
var covalentRadii = map[string]float64{"H": .31, "B": .84, "C": .76, "N": .71, "O": .66, "F": .57, "Si": 1.11, "P": 1.07, "S": 1.05, "Cl": 1.02, "Br": 1.20, "I": 1.39}

func compoundMetrics(m PublicMolecule, v *CompoundRecord) ([]float64, [][4]float64, error) {
	var d []float64
	var angles [][4]float64
	fail := func(msg string) ([]float64, [][4]float64, error) { return nil, nil, errors.New(msg) }
	if v == nil || v.CID != m.CID || v.InChIKey != m.InChIKey || v.Formula != m.Formula || v.SDFURL != pubchemURL(m, conformerAPI) || !hashPattern.MatchString(v.SDFHash) || len(v.Atoms) < 2 || len(v.Atoms) > 120 || len(v.Bonds) > 160 {
		return fail("需查验完整的公开构象和身份记录")
	}
	actual := map[string]int{}
	n := len(v.Atoms)
	for _, a := range v.Atoms {
		if _, ok := usualValences[a.Element]; !ok {
			return fail("该元素的配位环境需专门核验，未自动生成模型")
		}
		for _, p := range a.XYZ {
			if math.Abs(p) > 80 || math.IsNaN(p) {
				return fail("坐标数值异常")
			}
		}
		actual[a.Element]++
	}
	counts, _, e := formulaCounts(m.Formula)
	if e != nil || !maps.Equal(actual, counts) {
		return fail("分子式与坐标中的元素计数不一致")
	}
	dist := func(i, j int) float64 {
		var sum float64
		for k := range 3 {
			diff := v.Atoms[i].XYZ[k] - v.Atoms[j].XYZ[k]
			sum += diff * diff
		}
		return math.Sqrt(sum)
	}
	neighbors := make([][]int, n)
	val := make([]int, n)
	for _, b := range v.Bonds {
		i, j, k := b[0]-1, b[1]-1, b[2]
		if i < 0 || j < 0 || i >= n || j >= n || k < 1 || k > 3 || i == j || slices.Contains(neighbors[i], j) {
			return fail("连接表存在越界、重复或不支持的键")
		}
		val[i] += k
		val[j] += k
		neighbors[i] = append(neighbors[i], j)
		neighbors[j] = append(neighbors[j], i)
		sum := covalentRadii[v.Atoms[i].Element] + covalentRadii[v.Atoms[j].Element]
		r := dist(i, j)
		if r < .65*sum || r > 1.4*sum {
			return fail("连接表中的核间距超出自动检查的参考范围，应回查原数据")
		}
		d = append(d, math.Round(r*1e5)/1e3)
	}
	reached := map[int]bool{}
	var visit func(int)
	visit = func(i int) {
		if reached[i] {
			return
		}
		reached[i] = true
		for _, j := range neighbors[i] {
			visit(j)
		}
	}
	visit(0)
	if len(reached) != n {
		return fail("仅支持一份连通的单分子构象")
	}
	for i, list := range neighbors {
		if !slices.Contains(usualValences[v.Atoms[i].Element], val[i]) {
			return fail("存在特殊价态或配位环境，请独立复核")
		}
		for j := range i {
			if !slices.Contains(neighbors[i], j) && dist(i, j) < .78*(covalentRadii[v.Atoms[i].Element]+covalentRadii[v.Atoms[j].Element]) {
				return fail("非键原子距离过小")
			}
		}
		for k, j := range list {
			for _, h := range list[k+1:] {
				x, y, z := dist(i, j), dist(i, h), dist(j, h)
				ratio := (x*x + y*y - z*z) / (2 * x * y)
				angle := math.Acos(min(1, max(-1, ratio))) * 180 / math.Pi
				if angle < 40 || math.IsNaN(angle) {
					return fail("需要对特殊键角单独核实")
				}
				angles = append(angles, [4]float64{float64(j + 1), float64(i + 1), float64(h + 1), math.Round(angle*1e3) / 1e3})
			}
		}
	}
	if err := verifyCoordinateIdentity(v); err != nil {
		return nil, nil, err
	}
	return d, angles, nil
}
