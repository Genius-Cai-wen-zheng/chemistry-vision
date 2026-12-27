package main

import (
	"fmt"
	"path/filepath"
	"slices"
	"strings"
	"sync"
	"testing"
)

var lessonTest = sync.OnceValues(func() (*Library, error) {
	root, _ := filepath.Abs("../dist")
	return load(root)
})

func library(t *testing.T) *Library {
	t.Helper()
	l, err := lessonTest()
	if err != nil {
		t.Fatal(err)
	}
	return l
}

var queries = []struct{ q, lesson, id string }{
	{"氯气与水的反应", "112", "x1-"},
	{"配制一定物质的量浓度的溶液", "113", "x1-"},
	{"氧化还原反应", "123", "x1-"},
	{"铁离子 亚铁离子 相互转化", "131", "x1-"},
	{"二氧化硫 漂白", "132", "x1-"},
	{"酸碱滴定", "334", "demos/ph"},
	{"双液原电池 盐桥", "312", "demos/cell"},
	{"铜锌原电池", "312", "demos/cell"},
	{"电解熔融氯化钠", "313", "demos/cell/electrolysis"},
	{"动一动压强，观察合成氨的平衡移动", "324", "demos/balance"},
	{"氯原子与氢分子碰撞", "323", "demos/motion"},
	{"勒夏特列原理", "322", "demos/balance"},
	{"银离子和氯离子生成沉淀", "122", "demos/ions"},
	{"五种不同的原子轨道与形状", "411", "lab/cloud/"},
	{"sp3杂化", "422", "lab/mol/CH4"},
	{"价层电子对互斥理论", "422", "lab/mol/H2O/NH3"},
	{"VSEPR", "422", "lab/mol/H2O/NH3"},
	{"氨分子和水分子的键角", "422", "lab/mol/H2O/NH3"},
	{"水与二氧化碳的极性", "422", "lab/mol/H2O/CO2"},
	{"氯化钠晶胞", "432", "lab/solid/NaCl"},
	{"乙酸乙酯", "524", "lab/mol/CH3COOCH2CH3"},
	{"乙醇", "522", "lab/mol/CH3CH2OH"},
	{"乙烯加成反应", "521", "demos/organic/"},
	{"醇与酚", "522", "lab/mol/CH3CH2OH/C6H5OH"},
	{"同分异构体", "512", "lab/mol/CH3CH2OH/CH3OCH3"},
	{"先从甲烷正四面体讲起", "422", "lab/mol/CH4"},
	{"图2-2-17", "422", ""},
	{"H₂O NH₃ 键角", "422", "lab/mol/H2O/NH3"},
	{"CH4", "231", "lab/mol/CH4"},
	{"NH3", "133", "lab/mol/NH3"},
	{"HCl", "112", "lab/mol/HCl"},
	// B3-P68 discusses carbon monoxide and hemoglobin. Lesson 132 is sulfur chemistry.
	{"CO", "322", "lab/mol/CO"},
	{"Co", "", ""},
	{"NaCl", "432", "lab/solid/NaCl"},
	{"Na⁺ Cl⁻ 离子键", "423", "lab/solid/NaCl"},
	{"CH₃CH₂OH", "522", "lab/mol/CH3CH2OH"},
	{"Ksp", "333", "x3-"},
	{"pH与水的离子积", "331", "x3-"},
	{"烃的衍生物从卤代烃到乙醇", "521", "demos/organic/"},
	{"元素周期表", "212", "table"},
}

func TestSearchQuality(t *testing.T) {
	l := library(t)
	pg, media := 0, 0
	for _, x := range queries {
		hits := l.search(x.q, 0, "", false, 5)
		id := ""
		if len(hits) > 0 {
			id = hits[0].Lesson
		}
		candidates := l.media(x.q, id, 5)
		h, v := []string{}, []string{}
		okh, okv := x.lesson == "", x.id == ""
		for _, e := range hits {
			h = append(h, e.Lesson+"/"+e.ID)
			if e.Lesson == x.lesson {
				okh = true
			}
		}
		for _, m := range candidates {
			v = append(v, m.ID)
			if strings.Contains(m.ID, x.id) {
				okv = true
			}
		}
		if okh {
			pg++
		}
		if okv {
			media++
		}
		t.Logf("%-18s %v%v %s | %s", x.q, okh, okv, strings.Join(h, " "), strings.Join(v, " "))
	}
	t.Log("matches", pg, media, len(queries))
	if pg != len(queries) || media != len(queries) {
		t.Errorf("a required reference or example fell outside the first five candidates. See the individual results above")
	}
}
func TestLibrary(t *testing.T) {
	l := library(t)
	if len(l.Lessons) != 65 || len(l.Pages) != 778 || len(l.Books) != 5 || len(l.Assets) != len(l.asset) {
		t.Fatal("wrong counts")
	}
	if err := l.verify(); err != nil {
		t.Fatal(err)
	}
	ids := map[string]bool{}
	for _, a := range l.Assets {
		if ids[a.ID] || a.Tip == "" {
			t.Fatal(a.ID)
		}
		ids[a.ID] = true
		for _, id := range append(slices.Clone(a.Additional), a.Source) {
			if p := l.page[id]; p == nil || p.ID != id {
				t.Fatal("invalid secondary ref", a.ID, id)
			}
		}
		for _, id := range a.Lessons {
			if l.lesson[id] == nil {
				t.Fatal(a.ID, id)
			}
		}
	}
	for _, k := range l.Lessons {
		if len(k.Steps) != 3 || len(k.Topics) == 0 || len(k.Relation) == 0 {
			t.Error(k.ID)
		}
		for _, e := range k.Topics {
			p := l.page[e.Source]
			if p == nil || p.Lesson != k.ID || !slices.Contains(p.Topics, e.Text) {
				t.Error(k.ID, e.Text)
			}
		}
		for _, r := range k.Relation {
			if l.lesson[r["from"]] == nil || l.lesson[r["to"]] == nil {
				t.Error(k.ID, r)
			}
		}
		for _, a := range l.media("", k.ID, 1000) {
			if !slices.Contains(a.Lessons, k.ID) {
				t.Fatal(k.ID, a.ID)
			}
		}
	}
	for i, b := range l.Books {
		for j := 1; j <= b.Pages; j++ {
			p := l.page[fmt.Sprintf("B%d-D%d", i+1, j)]
			if p == nil || p.PDF != j || p.Book != i+1 || p.Paper != 0 && p.Paper+b.Offset != j {
				t.Fatal(p)
			}
		}
	}
}
