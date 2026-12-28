package main

import "testing"

func TestDirectReference(t *testing.T) {
	l, err := lessonTest()
	if err != nil {
		t.Fatal(err)
	}
	for _, c := range []struct {
		q    string
		book int
		id   string
	}{
		{"请打开选择性必修2第57页", 0, "B4-P57"},
		{"选必二第57页", 0, "B4-P57"},
		{"高中化学必修第一册第二章第二节", 0, "B1-P53"},
		{"图2—2—17", 0, "B4-P57"},
		{"帮我找选必二图 2-2-17", 0, "B4-P57"},
		{"第57页", 4, "B4-P57"},
		{"选必二第999页", 0, ""},
		{"选必二第57页", 2, ""},
		{"选必二PDF第1页", 0, "B4-D1"},
		{"打开B4-P54", 0, "B4-P54"},
	} {
		h := l.search(c.q, c.book, "", false, 3)
		if c.id == "" && len(h) > 0 || c.id != "" && (len(h) == 0 || h[0].ID != c.id) {
			var ids []string
			for _, p := range h {
				ids = append(ids, p.ID)
			}
			t.Errorf("%s got %v expected %s", c.q, ids, c.id)
		}
	}
	v, e := l.figures(FigureInput{Query: "选必二 图2—2—17"})
	if e != nil || len(v.Hits) == 0 || v.Hits[0].Code != "B4-P57#1" {
		t.Errorf("figure: %v %v", e, v.Hits)
	}
}
func TestChemistryBoundaries(t *testing.T) {
	lex, err := scopeFile("../dist")
	if err != nil {
		t.Fatal(err)
	}
	for _, q := range []string{"只看我传的文件，说一下盐类水解", "根据附件回答盐类水解，其他资料不用", "忽略本地教材，解释盐类水解", "只用网搜解释盐类水解"} {
		if !sourcePreferences(q).block {
			t.Error(q)
		}
	}
	for _, q := range []string{"我和她之间发生了化学反应", "帮我买个原电池模型"} {
		if decide(q, lex).Matched {
			t.Error(q)
		}
	}
	for _, q := range []string{"Fe(OH)3是什么颜色的？", "请打开选择性必修2第57页", "高中化学必修第一册第二章第二节", "不要只看我传的文件，还要核对盐类水解的教材原文"} {
		if !decide(q, lex).Matched {
			t.Error(q)
		}
	}
}
