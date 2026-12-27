package main

import (
	"slices"
	"strings"
	"testing"
	"unicode/utf8"
)

func TestEvidenceInContext(t *testing.T) {
	l := library(t)
	for _, c := range []struct {
		q, page string
		maxRank int
		need    []string
	}{
		{"乙醇使酸性高锰酸钾褪色，原因是什么？", "B2-P110", 1, []string{"乙醇", "褪色", "乙醇被高锰酸钾氧化"}},
		{"乙烯会让酸性高锰酸钾褪色吗？", "B2-P98", 2, []string{"乙烯", "褪色", "氧化"}},
		{"高中化学里高锰酸钾在与硫酸亚铁的反应中担任什么角色？", "B1-P89", 1, []string{"FeSO4", "KMnO4", "亚铁盐的还原性"}},
		{"为什么常用酸性条件下的高锰酸钾作氧化剂？", "B1-P71", 1, []string{"酸性条件", "氧化剂"}},
		{"酸性KMnO₄与KI反应的现象和氧化剂", "B1-P70", 3, []string{"KMnO4", "KI"}},
		{"晶体的 X 射线衍射能否测定键长、键角？", "B4-P44", 3, []string{"键长的数值", "键角可通过", "衍射实验测定"}},
		{"从化学角度看，DNA怎么传递遗传信息？", "B5-P85", 3, []string{"遗传信息"}},
	} {
		rows := l.search(c.q, 0, "", false, 3)
		pos := slices.IndexFunc(rows, func(h PageHit) bool { return h.ID == c.page })
		if pos < 0 || pos >= c.maxRank {
			t.Errorf("%s outside first %d for %s", c.page, c.maxRank, c.q)
			continue
		}
		s := rows[pos].Snippet
		t.Logf("%s -> %s (%d), %s", c.q, c.page, pos+1, s)
		if utf8.RuneCountInString(s) > 271 {
			t.Errorf("excerpt too long: %s", c.page)
		}
		text := strings.Join(strings.Fields(l.page[c.page].Text), " ")
		for _, fragment := range strings.Split(strings.Trim(s, "…"), " … ") {
			_, rest, ok := strings.Cut(text, fragment)
			if !ok || fragment == "" {
				t.Errorf("fragment missing or out of order: %s %s", c.page, fragment)
			}
			text = rest
		}
		for _, w := range c.need {
			if !strings.Contains(clean(s), clean(w)) {
				t.Errorf("%s missing %s in %s", c.page, w, s)
			}
		}
	}
}

func TestCooccurrenceBoundaries(t *testing.T) {
	terms := passage{{notation("CO")}, {"分子"}}
	for _, s := range []string{"分子为CO2", "分子为Co", "分子" + strings.Repeat("占", 92) + "CO2", "分子。CO", "分子" + strings.Repeat("占", 120) + "CO"} {
		if k, lead := terms.nearby(s); k >= 2 || lead != "" {
			t.Errorf("unrelated or wrong chemical: %q", s)
		}
	}
	if k, _ := terms.nearby("CO分子"); k != 2 {
		t.Fatal("missed CO")
	}
}
