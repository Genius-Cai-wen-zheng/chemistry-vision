package main

import (
	"slices"
	"strings"
	"testing"
)

func TestDirectedRetrieval(t *testing.T) {
	l := library(t)
	for _, tc := range []struct{ q, route, source, condition string }{
		{"从卤代烃到乙醇", "55", "B5-P117", "水溶液"},
		{"溴乙烷制乙醇", "55", "B5-P117", "水溶液"},
		{"溴乙烷 水解 乙醇", "55", "B5-P117", "水溶液"},
		{"C₂H₅Br、水解、CH₃CH₂OH", "55", "B5-P117", "水溶液"},
		{"溴乙烷 消去反应 乙烯", "56", "B5-P117", "氢氧化钾的乙醇溶液"},
		{"乙醇 催化氧化 乙醛", "2", "B2-P110", "加热"},
		{"溴乙烷制取乙烯", "56", "B5-P117", "氢氧化钾的乙醇溶液"},
		{"乙醇→溴乙烷", "62", "B5-P51", "氢溴酸"},
		{"氯乙烷转化为乙醇", "57", "B5-P70", "水溶液"},
		{"乙醇制备乙烯", "1", "B5-P52", "硫酸"},
		{"由乙烯制得乙醇", "0", "B5-P49", "酸催化"},
		{"乙醛还原得到乙醇", "3", "B5-P53", "催化剂"},
	} {
		res := l.media(tc.q, "", 3)
		if len(res) == 0 {
			t.Errorf("%s returned no result", tc.q)
			continue
		}
		best := res[0]
		if best.ID != "demos/organic/"+tc.route || best.Source != tc.source || best.Reaction == nil || !strings.Contains(best.Reaction.Conditions, tc.condition) {
			t.Errorf("%s retrieved %s %s %+v", tc.q, best.ID, best.Source, best.Reaction)
		}
		pages := l.search(tc.q, 0, "", false, 5)
		if len(pages) == 0 || !slices.ContainsFunc(pages, func(p PageHit) bool { return p.ID == tc.source }) {
			t.Errorf("%s missing page %s", tc.q, tc.source)
		}
	}
	for _, q := range []string{"溴乙烷制乙醇溶液", "卤代烃到乙醇钠", "乙醇制溴乙烷", "溴乙烷制乙烯", "溴乙烷消去生成乙醇", "溴乙烷 消去 乙醇", "溴乙烷 水解 乙醇溶液", "溴乙烷 水解 乙烯", "溴乙烷 乙醇 NaOH", "二溴乙烷 水解 乙醇", "溴乙烷 水解 乙醇胺", "溴乙烷 水解 乙醇酸"} {
		if l.asset["demos/organic/55"].Reaction.direction(transferQuery(q)) > 0 {
			t.Errorf("false positive %s", q)
		}
	}
	if got := l.media("Co", "", 3); slices.ContainsFunc(got, func(a *Asset) bool { return a.ID == "lab/mol/CO" }) {
		t.Error("cobalt was confused with carbon monoxide")
	}
}
func TestConversionIndex(t *testing.T) {
	l := library(t)
	count := 0
	for _, v := range l.Assets {
		if !strings.HasPrefix(v.ID, "demos/organic/") {
			continue
		}
		count++
		r := v.Reaction
		if r == nil || r.Equation == "" || r.Conditions == "" || len(r.Reactants) == 0 || len(r.Products) == 0 || !slices.Contains(r.Sources, v.Source) {
			t.Errorf("incomplete %s", v.ID)
			continue
		}
		for _, ref := range r.Sources {
			if l.page[ref] == nil {
				t.Errorf("%s unknown %s", v.ID, ref)
			}
		}
		for _, side := range [][]ReactionPart{r.Reactants, r.Products} {
			for _, part := range side {
				if part.Name == "" || part.Label == "" || part.Coefficient == "" || part.Coefficient == "undefined" || part.Model != "" && l.asset[part.Model] == nil {
					t.Errorf("%s invalid part %+v", v.ID, part)
				}
			}
		}
	}
	if count != 200 {
		t.Errorf("%d conversions", count)
	}
}
