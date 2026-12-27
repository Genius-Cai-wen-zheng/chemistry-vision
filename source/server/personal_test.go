package main

import (
	"bytes"
	"context"
	"encoding/xml"
	"image"
	"image/png"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func privateTesting(t *testing.T) *Library {
	t.Helper()
	l := *library(t)
	l.workspace = t.TempDir()
	return &l
}
func testDraft() SaveRevision {
	return SaveRevision{Base: "explore/x3-no2@3", Content: &MaterialContent{
		Group: "反应原理", Title: "压缩后，颜色怎样变化？", Lessons: []string{"322"}, Tags: []string{"二氧化氮", "化学平衡", "压强"},
		Summary: "恒温压缩的瞬间，NO₂ 浓度升高。随后反应向气体物质的量减小的方向进行，NO₂ 浓度回落。", Scope: "采用教材表值演算，温度为 298 K，体积由 1 L 变为 0.5 L。比较颜色时光程相同。", StepFrames: []int{-1, 2},
		Panels:    []Panel{{Heading: "扰动瞬间", Text: "体积减半的瞬间，混合气体的组成暂时不变，各物质浓度加倍。"}},
		Reactions: []ChemicalStatement{{"2NO2(g) ⇌ N2O4(g)", "等温密闭系统，只考虑这一对可逆反应"}}},
		Reason: "把三个阶段分开讲", Verified: "按初始平衡与新平衡区分浓度和物质的量，核查气体体积。", Evidence: []EvidenceRef{{Ref: "B3-P66", Locator: "表 2-2-4", Finding: "常数随温度而变化，恒温下仍需比较浓度商。"}}}
}
func TestDraftVersionSafety(t *testing.T) {
	l := privateTesting(t)
	ctx := context.Background()
	in := testDraft()
	bad := in
	bad.Evidence = nil
	if _, e := l.writeRevision(ctx, bad); e == nil {
		t.Fatal("no evidence")
	}
	bad = in
	bad.Style = Appearance{Background: "#ffffff", Ink: "#fdfdfd"}
	if _, e := l.writeRevision(ctx, bad); e == nil {
		t.Fatal("unreadable theme")
	}
	bad = in
	bad.Evidence = []EvidenceRef{{Ref: "B3-P66", Quote: "随便写一个从来没有的句子", Finding: "不应能完成添加"}}
	if _, e := l.writeRevision(ctx, bad); e == nil {
		t.Fatal("forged quote")
	}
	orig, e := l.writeRevision(ctx, in)
	if e != nil {
		t.Fatal(e)
	}
	dir := filepath.Join(l.workspace, personalFolder)
	file := filepath.Join(dir, orig.ID+".json")
	before, e := os.ReadFile(file)
	if e != nil {
		t.Fatal(e)
	}
	in2 := SaveRevision{StyleOnly: true, Parent: orig.ID, Style: Appearance{Layout: "left", Background: "#102940", Accent: "#68ebcf", Ink: "#f8fbff", Size: 118}, Reason: "用深色背景，文字放到左边", Verified: in.Verified, Evidence: in.Evidence}
	second, e := l.writeRevision(ctx, in2)
	if e != nil {
		t.Fatal(e)
	}
	if second.ScientificHash != orig.ScientificHash || second.Depth != 2 || second.Family != orig.ID || second.ID == orig.ID {
		t.Fatal("version mismatch")
	}
	if len(l.relevantPersonal("二氧化氮", "")) != 0 {
		t.Fatal("draft leaked")
	}
	all, e := l.personalSearch(PersonalSearch{AllVersions: true, Lesson: "322"})
	if e != nil || all.Total != 2 {
		t.Fatal("versions missing", e)
	}
	selection := func(key string, want bool) {
		idx, err := l.personalIndex()
		if err != nil {
			t.Fatal(err)
		}
		if _, e := l.reviewRevision(approvalInput{key, idx.entries[key].digest, want, "核对了条件、计量关系和三个阶段的浓度"}); e != nil {
			t.Fatal(e)
		}
		hits := l.relevantPersonal("帮我提取二氧化氮的资料", "322")
		if want && (len(hits) != 1 || hits[0].ID != key) || !want && len(hits) > 0 {
			t.Fatal("wrong revision in use", hits)
		}
	}
	selection(orig.ID, true)
	selection(second.ID, true)
	selection(second.ID, false)
	selection(orig.ID, true)
	if raw, e := os.ReadFile(file); e != nil || !bytes.Equal(raw, before) {
		t.Fatal("original modified")
	}
	if e := os.WriteFile(file, append(before, ' '), 0600); e != nil {
		t.Fatal(e)
	}
	if len(l.relevantPersonal("", "")) != 0 {
		t.Fatal("tampered file")
	}
}
func TestClassroomArtwork(t *testing.T) {
	l := privateTesting(t)
	a, e := l.writeRevision(context.Background(), testDraft())
	if e != nil {
		t.Fatal(e)
	}
	path := os.Getenv("CHEM_QA_ART")
	if path == "" {
		path = t.TempDir()
	}
	os.MkdirAll(path, 0700)
	save := func(n string, im image.Image) {
		f, e := os.Create(filepath.Join(path, n+".png"))
		if e != nil {
			t.Fatal(e)
		}
		defer f.Close()
		if e = png.Encode(f, im); e != nil {
			t.Fatal(e)
		}
	}
	card := func(v *PersonalRevision, n string, k int) {
		art, e := l.originalView(v)
		if e != nil {
			t.Fatal(e)
		}
		im, vector, e := l.drawRevision(v, k, art)
		if e != nil {
			t.Fatal(e)
		}
		var root struct{ XMLName xml.Name }
		if xml.Unmarshal(vector, &root) != nil || root.XMLName.Local != "svg" {
			t.Fatal("invalid card XML")
		}
		save(n, im)
		os.WriteFile(filepath.Join(path, n+".svg"), vector, 0600)
	}
	card(a, "no2", 0)
	a.Input.Style = Appearance{Layout: "left", Ink: "#F5F8FF", Background: "#0B2236", Accent: "#63e5c4", Ratio: "16:9", Size: 108}
	card(a, "no2eq", 1)
	a.Input.Style.Ratio = "4:3"
	a.Input.Style.Layout = "stack"
	card(a, "no2stack", 2)
	a.Input.Base = ""
	a.Input.Style.Layout = "center"
	a.Input.Style.Size = 112
	card(a, "plain", 0)
	info, _ := os.ReadFile("testdata/compound.json")
	sdf, _ := os.ReadFile("testdata/compound.sdf")
	g, e := decodeCompound(bromoethane, info, sdf)
	if e != nil {
		t.Fatal(e)
	}
	a.Input.Content = &MaterialContent{Title: "溴乙烷中的溴连在哪里？", Group: "有机化学", Molecule: &bromoethane, Summary: "溴原子与一个饱和碳原子直接相连。可比较两个碳原子周围的原子和空间取向。", Scope: "仅示一个计算构象。原子球的颜色与半径用于辨认。"}
	a.Source = "B5-P55"
	a.Input.Style.Ratio = "16:9"
	a.Input.Style.Layout = "right"
	a.Geometry = g
	card(a, "newmodel", 0)
	for i, pose := range [][]float64{nil, {15, 74, -25}} {
		a.Input.Style.Orientation = pose
		s := composeScene(g, a.Input.Style)
		model, e := l.nativeModel(a, s)
		if e != nil {
			t.Fatal(e)
		}
		im := s.render(1100)
		if _, e := pptxFraming(model, im.Bounds().Dx(), im.Bounds().Dy()); e != nil {
			t.Fatal("camera", e)
		}
		name := []string{"model", "model2"}[i]
		save(name, im)
		os.WriteFile(filepath.Join(path, name+".glb"), model, 0600)
		if !strings.Contains(string(model), bromoethane.InChIKey) {
			t.Error("missing source")
		}
	}
}
