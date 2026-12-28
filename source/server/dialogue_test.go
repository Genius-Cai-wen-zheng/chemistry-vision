package main

import (
	"archive/zip"
	"bytes"
	"context"
	"encoding/base64"
	"errors"
	"io"
	"os"
	"path/filepath"
	"slices"
	"strings"
	"testing"
	"time"
)

func TestConversationChoice(t *testing.T) {
	l := privateTesting(t)
	v, err := l.writeRevision(t.Context(), testDraft())
	if err != nil {
		t.Fatal(err)
	}
	d, err := l.readPersonal(v.ID, false)
	if err != nil || d.StepCount != 2 {
		t.Fatal(err, d.StepCount)
	}
	r := newReadingLog()
	in := PersonalChoice{ID: v.ID, Digest: d.Digest, Action: "select", Note: "老师选定了恒温压缩的分步版本", TeacherRequested: true}
	reject := func(choice PersonalChoice, log *readingLog) {
		t.Helper()
		if got, e := l.setPersonalChoice(choice, log); e == nil {
			t.Fatal("unexpected change", got)
		}
	}
	reject(in, r)
	r.notePreview(d, 0)
	reject(in, r)
	required, err := l.requiredReadings(v.Input, true, &d)
	if err != nil {
		t.Fatal(err)
	}
	for _, ref := range required {
		r.note(ref.key)
	}
	reject(in, newReadingLog())
	for _, mutate := range []func(*PersonalChoice){
		func(x *PersonalChoice) { x.TeacherRequested = false },
		func(x *PersonalChoice) { x.Action = "auto" },
		func(x *PersonalChoice) { x.Note = " " },
		func(x *PersonalChoice) { x.Digest = v.ScientificHash },
		func(x *PersonalChoice) { x.Action = "stop" },
	} {
		bad := in
		mutate(&bad)
		reject(bad, r)
	}
	if len(l.relevantPersonal("二氧化氮", "322")) != 0 {
		t.Fatal("draft should stay out of automatic retrieval")
	}
	oldRead := newReadingLog()
	oldRead.notePreview(d, 0)
	for _, ref := range required {
		oldRead.note(ref.key)
	}
	r.seen[required[1].key] = time.Now().Add(-61 * time.Minute)
	reject(in, r)
	r.note(required[1].key)
	ev, e := l.setPersonalChoice(in, r)
	if e != nil || !ev.Use || ev.Via != "kimi" || ev.Digest != in.Digest {
		t.Fatal("explicit selection", e, ev)
	}
	if hits := l.relevantPersonal("二氧化氮", "322"); len(hits) != 1 || hits[0].ID != v.ID || hits[0].Review != nil {
		t.Fatal(hits)
	}
	reject(in, r)
	in.Action = "stop"
	reject(in, oldRead)
	reject(in, r)
	d, e = l.readPersonal(v.ID, false)
	if e != nil || d.Summary.Review == nil || d.Summary.Review.Via != "kimi" || d.Summary.Review.Note != in.Note {
		t.Fatal("review available only at explicit read", e)
	}
	r.notePreview(d, 0)
	if ev, e = l.setPersonalChoice(in, r); e != nil || ev.Use || ev.Via != "kimi" {
		t.Fatal("stop", e)
	}
	in.Action = "select"
	reject(in, oldRead)
	if len(l.relevantPersonal("二氧化氮", "322")) != 0 {
		t.Fatal("stopped material is still selected")
	}
	if d, e = l.readPersonal(v.ID, false); e != nil || d.Digest != in.Digest || l.verifyPictures(d.Revision) != nil {
		t.Fatal("lost original", e)
	}
}

func TestConversationHTML(t *testing.T) {
	l := privateTesting(t)
	ctx := t.Context()
	materials, err := l.exportMaterials(ctx, MaterialsInput{Visuals: []string{"lab/mol/H2O"}, VisualFormats: []string{"html", "png", "glb"}})
	if err != nil {
		t.Fatal(err)
	}
	dir := materials.Folder
	src := `<!doctype html><html lang="zh"><meta charset="utf-8"><title>水的键角</title><div id="lesson" style="color:#123456">H₂O</div><iframe src="{{cv:V01.html}}#model?labels=1"></iframe><img src="{{cv:V01.png}}"><script type="application/octet-stream">{{cv64:V01.glb}}</script></html>`
	in := HTMLInput{Batch: dir, Markup: src, Output: "水的键角.html"}
	raw := func(file string) []byte { return pptxTestRead(t, filepath.Join(dir, file)) }
	want := src
	for _, ext := range []string{"html", "glb", "png"} {
		key := "{{cv:V01." + ext + "}}"
		head := "data:" + courseMime[ext] + ";base64,"
		if ext == "glb" {
			key = "{{cv64:V01.glb}}"
			head = ""
		}
		want = strings.Replace(want, key, head+base64.StdEncoding.EncodeToString(raw("V01."+ext)), 1)
	}
	got, err := l.assembleHTML(ctx, in)
	if err != nil || len(got.Slots) != 3 || got.Bytes != len(want) || got.Digest != valueDigest([]byte(want)) || string(raw(in.Output)) != want {
		t.Fatal("inline markup", err, got.Bytes, len(want))
	}
	if _, err = l.assembleHTML(ctx, in); err == nil {
		t.Fatal("overwrote original")
	}
	in.Output = "另存·第二版.html"
	in.Template = "自选模板.html"
	in.Markup = ""
	pptxTestSave(t, filepath.Join(dir, in.Template), []byte(src))
	if _, err = l.assembleHTML(ctx, in); err != nil || string(raw(in.Output)) != want || string(raw(in.Template)) != src {
		t.Fatal("style or source not preserved", err)
	}
	in.Output = "不应出现.html"
	for _, mutate := range []func(*HTMLInput){
		func(x *HTMLInput) { x.Template = "../模板.html" },
		func(x *HTMLInput) { x.Batch = ".." },
		func(x *HTMLInput) { x.Markup = src },
		func(x *HTMLInput) { x.Template = "" },
		func(x *HTMLInput) { x.Output = "V03.html" },
		func(x *HTMLInput) { x.Output = "CON.html" },
		func(x *HTMLInput) { x.Output = "../escape.html" },
		func(x *HTMLInput) { x.Output = x.Template },
	} {
		bad := in
		mutate(&bad)
		if _, e := l.assembleHTML(ctx, bad); e == nil {
			t.Fatal("unsafe name or ambiguous input", bad.Output)
		}
	}
	in.Template = ""
	for _, v := range []string{"bad", "{{cv:../V01.html}}", "{{cv:V01.png}}{{cv:missing.html}}", "{{cv64:V02.glb}}", "{{cv:V01.png}}{{cv:javascript:x}}", strings.Repeat("{{cv:V01.png}}", 121)} {
		in.Markup = v
		if _, e := l.assembleHTML(ctx, in); e == nil {
			t.Fatal("accepted invalid slot", v[:min(64, len(v))])
		}
	}
	for _, name := range []string{"V01.html", "V01.glb", "V01.png"} {
		original := raw(name)
		alt := slices.Clone(original)
		alt[len(alt)/2] ^= 1
		pptxTestSave(t, filepath.Join(dir, name), alt)
		in.Markup = "{{cv:" + name + "}}"
		if _, e := l.assembleHTML(ctx, in); e == nil {
			t.Fatal("changed material inserted", name)
		}
		pptxTestSave(t, filepath.Join(dir, name), original)
	}
	if _, e := os.Stat(filepath.Join(dir, in.Output)); !errors.Is(e, os.ErrNotExist) {
		t.Fatal("partial output left behind", e)
	}
	stop, cancel := context.WithCancel(ctx)
	cancel()
	if _, e := l.assembleHTML(stop, in); !errors.Is(e, context.Canceled) {
		t.Fatal("ignored cancellation", e)
	}
}

func TestConversationPPTXBundle(t *testing.T) {
	l := privateTesting(t)
	materials, err := l.exportMaterials(t.Context(), MaterialsInput{Visuals: []string{"lab/mol/H2O", "lab/mol/NH3", "lab/mol/CH4"}, VisualFormats: []string{"html", "glb"}})
	if err != nil {
		t.Fatal(err)
	}
	dir := materials.Folder
	in := InsertInput{Batch: dir, Template: "教师模板.pptx", Output: "今天的课.pptx", Package: true,
		Jumps:      []PPTXJump{{Slide: 1, ShapeName: "示范 & 模型", OpenHTML: "V02.html"}},
		Placements: []Placement{{Filename: "V01.html", Slide: 2, Width: 500, Height: 500}, {Filename: "V02.html", Slide: 2, Left: 500, Width: 500, Height: 500}, {Filename: "V02.glb", Slide: 1, Width: 500, Height: 500}},
	}
	pptxTestSave(t, filepath.Join(dir, in.Template), pptxTestZip(t, pptxTestParts()))
	pptxTestSave(t, filepath.Join(dir, "私人备课记录.txt"), []byte("非交付文件"))
	rep, doc := pptxTestInsert(t, l, in)
	if len(doc.localLinks) != 2 || rep.Archive == "" || !slices.Equal(rep.Attachments, []string{"V01.html", "V02.html"}) {
		t.Fatal(rep.Archive, rep.Attachments, rep.Warnings)
	}
	check := func(r insertReport) {
		t.Helper()
		z, e := zip.OpenReader(r.Archive)
		if e != nil {
			t.Fatal(e)
		}
		defer z.Close()
		if len(z.File) != 3 {
			t.Fatal("included unnecessary files")
		}
		expected := []string{filepath.Base(r.Path), "V01.html", "V02.html"}
		for i, f := range z.File {
			if f.Name != expected[i] {
				t.Fatal("wrong files", f.Name)
			}
			stream, e := f.Open()
			if e != nil {
				t.Fatal(e)
			}
			got, e := io.ReadAll(stream)
			stream.Close()
			if e != nil || !bytes.Equal(got, pptxTestRead(t, filepath.Join(dir, f.Name))) {
				t.Fatal("archive bytes", f.Name, e)
			}
		}
	}
	check(rep)
	in.Template = in.Output
	in.Output = "续改.pptx"
	in.Jumps = nil
	in.Placements = in.Placements[2:]
	rep2, _ := pptxTestInsert(t, l, in)
	check(rep2)
	check(rep)
	in.Output = "保留.pptx"
	reserved := filepath.Join(dir, "保留.zip")
	pptxTestSave(t, reserved, []byte("不要覆盖"))
	rep3, _ := pptxTestInsert(t, l, in)
	if rep3.Archive != "" || !strings.Contains(strings.Join(rep3.Warnings, " "), "ZIP 未成功") || string(pptxTestRead(t, reserved)) != "不要覆盖" {
		t.Fatal("prior archive replaced or silent failure")
	}
}

func TestConversationCreditSeparation(t *testing.T) {
	l := privateTesting(t)
	draft := testDraft()
	draft.Content = &MaterialContent{Group: "分子结构", Title: "旋转水分子", Lessons: []string{"422"}, Summary: "水分子的 H—O—H 键角约为 104.5°。", Scope: "气相分子构型。下方底稿关联页介绍液流偏转。"}
	draft.Base = "lab/mol/H2O"
	draft.Reason = "对照水分子的几何形状和极性实验"
	draft.Verified = "已核对实验与键角数据取自不同教材页，页面关联不等同测量依据。"
	draft.Evidence = []EvidenceRef{
		{Ref: "B4-P57", Locator: "分子极性实验", Finding: "水分子模型关联的极性实验页，关注液流的偏转现象。"},
		{Ref: "B4-P54", Locator: "水的结构", Finding: "水分子的 H—O—H 角约为 104.5°。"},
		{Ref: "B4-P52", Locator: "分子构型", Finding: "结合三维模型理解成键方向与分子的空间结构。"},
	}
	v, err := l.newRevision(t.Context(), draft)
	if err != nil {
		t.Fatal(err)
	}
	want := "查阅　选择性必修 2 第 52、54、57 页"
	if !v.DetailedCredit || l.creditList(v) != want || v.Source != "B4-P57" {
		t.Fatal(l.creditList(v), v.Source)
	}
	src, err := l.originalView(v)
	if err != nil {
		t.Fatal(err)
	}
	_, svg, err := l.drawRevision(v, 0, src)
	if err != nil {
		t.Fatal(err)
	}
	var text strings.Builder
	for _, part := range strings.Split(string(svg), "</text>") {
		if i := strings.LastIndexByte(part, '>'); i >= 0 {
			text.WriteString(part[i+1:])
		}
	}
	footer := text.String()
	if !strings.Contains(footer, "底稿关联") || !strings.Contains(footer, "52、54、57页") {
		t.Fatal(footer)
	}
	v.Input.Evidence[0], v.Input.Evidence[2] = v.Input.Evidence[2], v.Input.Evidence[0]
	if l.creditList(v) != want {
		t.Fatal("order dependent")
	}
}

func TestConversationKeepUnits(t *testing.T) {
	l := privateTesting(t)
	v, e := l.newRevision(t.Context(), testDraft())
	if e != nil {
		t.Fatal(e)
	}
	c, e := l.pageCanvas(v.Input.Style)
	if e != nil {
		t.Fatal(e)
	}
	defer c.close()
	c.scienceWrap = true
	for _, value := range []string{"104.5°", "106.7°", "1.087 Å", "298 K", "H—O—H", "CO₃²⁻", "25 °C", "0.5 mol·L⁻¹"} {
		for _, fontSize := range []int{24, 39, 46, 64} {
			text := "测量所示" + value + "。"
			w := c.measure(text, fontSize, 0)
			for width := max(w-3*fontSize, c.measure(value+"。", fontSize, 0)); width < w; width += 4 {
				lines := c.wrap(text, width, fontSize, 0)
				if !slices.ContainsFunc(lines, func(line string) bool { return strings.Contains(line, value) }) {
					t.Fatalf("%s split into %q at %d", value, lines, width)
				}
			}
		}
	}
	if c.trouble != nil {
		t.Fatal(c.trouble)
	}
}
