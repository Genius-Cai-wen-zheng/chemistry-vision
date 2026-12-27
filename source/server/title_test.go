package main

import (
	"strings"
	"testing"
)

func TestNamedCatalog(t *testing.T) {
	l := library(t)
	count := 0
	for _, a := range l.Assets {
		for _, title := range []string{a.ID, a.Name, "高中化学课要讲「" + a.Name + "」，帮我查资料。"} {
			links := l.named(title, "")
			if links.pages[a.Source] != 2 || links.visuals[a.ID] != 2 {
				t.Errorf("missing exact match %s: %q", a.ID, title)
			}
		}
		count++
	}
	for _, lesson := range l.Lessons {
		for _, topic := range lesson.Topics {
			links := l.named("准备“"+topic.Text+"”的课堂演示", lesson.ID)
			if links.pages[topic.Source] == 0 {
				t.Errorf("topic %q lost page %s", topic.Text, topic.Source)
			}
			for _, v := range topic.Visuals {
				if links.visuals[v] == 0 {
					t.Errorf("topic %q lost visual %s", topic.Text, v)
				}
			}
			count++
		}
	}
	for _, q := range []string{"「过长的未闭合片段\n“水 · H₂O”", "「水 · H₂O」和“从晶体衍射到结构数据库”", "用‘水 · H₂O’讲课"} {
		if l.named(q, "").visuals["lab/mol/H2O"] != 2 {
			t.Errorf("missing quoted model %q", q)
		}
	}
	if count != 2122 {
		t.Fatal(count)
	}
	for _, q := range []string{"练习与活动", "请讲「练习与活动」", "如何理解「高锰酸钾中的两种角」", "lab/mol/Co", "水 · h2o", "CO", "Co", "对比两种结构数据库"} {
		if h := l.named(q, ""); len(h.pages) > 0 || len(h.visuals) > 0 {
			t.Errorf("unsafe exact match for %q: %v", q, h)
		}
	}
	if len(l.named("练习与活动", "123").pages) != 1 {
		t.Error("lesson missing from a repeated exercise title")
	}
	if titleKey("CO") == titleKey("Co") {
		t.Error("changed element case")
	}
	if titleKey("H₂O") != titleKey("H2O") {
		t.Error("inconsistent typography")
	}
}

func TestNamedQueries(t *testing.T) {
	l := library(t)
	for _, c := range []struct{ q, source, visual string }{
		{"高中化学课要讲「讲评 · 高锰酸钾中的两种角色」，帮我查资料并做一页课件。", "B1-P74", "explore/x1-walk123"},
		{"高锰酸钾中的两种角色", "B1-P74", "explore/x1-walk123"},
		{"请查《从晶体衍射到结构数据库》", "B4-P123", "explore/x4-structuredb"},
		{"高中化学课要讲『碱基互补配对及遗传信息』，给我一张图。", "B5-P85", "explore/x5-pairing"},
		{"课上投屏：\"水 · H₂O\"", "B4-P57", "lab/mol/H2O"},
		{"lab/mol/H2O", "B4-P57", "lab/mol/H2O"},
	} {
		pages := l.search(c.q, 0, "", false, 3)
		visuals := l.media(c.q, "", 5)
		if len(pages) == 0 || pages[0].ID != c.source {
			t.Errorf("first source not %s: %q", c.source, c.q)
		}
		if len(visuals) == 0 || visuals[0].ID != c.visual {
			t.Errorf("first visual not %s: %q", c.visual, c.q)
		}
		for _, p := range l.search(c.q, 2, "", false, 3) {
			if !strings.HasPrefix(p.ID, "B2-") {
				t.Errorf("book filter ignored: %s", p.ID)
			}
		}
		if len(pages) > 0 && len(visuals) > 0 {
			t.Logf("%q -> %s, %s", c.q, pages[0].ID, visuals[0].ID)
		}
	}
}
