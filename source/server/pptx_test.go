package main

import (
	"archive/zip"
	"bytes"
	"context"
	"encoding/xml"
	"fmt"
	"image"
	"io"
	"math"
	"os"
	"path/filepath"
	"runtime"
	"slices"
	"strings"
	"testing"
)

// Every shipped GLB must agree with the framing of its own illustration,
// including the individual components of paired comparisons.
func TestPPTXAllModels(t *testing.T) {
	l := library(t)
	count := 0
	for _, a := range l.Assets {
		if !slices.Contains(a.Formats, "glb") || len(a.Parts) != 0 {
			continue
		}
		model, e := l.materialFile(a, "glb")
		if e != nil {
			t.Error(e)
			continue
		}
		raw, e := l.materialFile(a, "webp")
		if e != nil {
			t.Error(e)
			continue
		}
		cfg, _, e := image.DecodeConfig(bytes.NewReader(raw))
		if e != nil {
			t.Errorf("%s: %v", a.ID, e)
			continue
		}
		cam, e := pptxFraming(model, cfg.Width, cfg.Height)
		if e != nil || cam.meters <= 0 {
			t.Errorf("model %s / %d × %d: %v", a.ID, cfg.Width, cfg.Height, e)
			continue
		}
		count++
	}
	if count == 0 {
		t.Error("no models")
	}
	t.Logf("%d GLB files", count)
}

// Small package fragments for exercising byte-preserving changes. A complete
// authored deck is checked independently by tools/check_pptx.py.
const (
	pptxTestFirst  = "ppt/slides/slide9.xml"
	pptxTestSecond = "ppt/slides/slide1.xml"
	pptxTestAnchor = `<x:sp><x:nvSpPr><x:cNvPr id="12" name="示范 &amp; 模型"/><x:cNvSpPr/><x:nvPr/></x:nvSpPr><x:spPr><d:xfrm><d:off x="50000" y="40000"/><d:ext cx="4000000" cy="3600000"/></d:xfrm><d:prstGeom prst="rect"><d:avLst/></d:prstGeom></x:spPr><x:txBody><d:bodyPr/><d:lstStyle/><d:p/></x:txBody></x:sp>`
)

func pptxTestParts() map[string]string {
	const head = `<x:sld xmlns:x="` + nsP + `" xmlns:d="` + nsA + `" xmlns:z="` + nsR + `" show="0"><x:cSld><x:spTree><x:nvGrpSpPr><x:cNvPr id="1" name=""/><x:cNvGrpSpPr/><x:nvPr/></x:nvGrpSpPr><x:grpSpPr/><!-- </x:spTree> -->`
	const tail = `<x:extLst/></x:spTree></x:cSld><x:extLst/></x:sld>`
	return map[string]string{
		pptxTypes:                           `<Types xmlns="` + nsCT + `"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/ppt/presentation.xml" ContentType="` + pptxMainType + `"/><Override PartName="/` + pptxTestFirst + `" ContentType="` + pptxSlideType + `"/><Override PartName="/` + pptxTestSecond + `" ContentType="` + pptxSlideType + `"/></Types>`,
		"_rels/.rels":                       `<Relationships xmlns="` + nsPKG + `"><Relationship Id="deck" Target="/ppt/presentation.xml" Type="` + nsR + `/officeDocument"/></Relationships>`,
		pptxMain:                            `<presentation xmlns="` + nsP + `" xmlns:rel="` + nsR + `"><sldIdLst><sldId id="500" rel:id="end"/><sldId id="256" rel:id="start"/></sldIdLst><sldSz cx="10000000" cy="6000000"/></presentation>`,
		pptxRelationshipFile(pptxMain):      `<Relationships xmlns="` + nsPKG + `"><Relationship Id="start" Target="slides/slide1.xml" Type="` + nsR + `/slide"/><Relationship Id="end" Target="slides/slide9.xml" Type="` + nsR + `/slide"/></Relationships>`,
		pptxTestFirst:                       head + pptxTestAnchor + tail,
		pptxTestSecond:                      head + tail,
		pptxRelationshipFile(pptxTestFirst): "<g:Relationships\nxmlns:g=\"" + nsPKG + "\" />",
		"ppt/notesSlides/notesSlide9.xml":   `<notes>讲稿内容 &amp; 公式 H₂O</notes>`,
	}
}

func pptxTestZip(t *testing.T, parts map[string]string) []byte {
	t.Helper()
	var b bytes.Buffer
	w := zip.NewWriter(&b)
	for name, src := range parts {
		f, e := w.CreateHeader(&zip.FileHeader{Name: name, Method: zip.Store})
		if e != nil {
			t.Fatal(e)
		}
		if _, e = io.WriteString(f, src); e != nil {
			t.Fatal(e)
		}
	}
	if e := w.Close(); e != nil {
		t.Fatal(e)
	}
	return b.Bytes()
}

func pptxTestSave(t *testing.T, name string, data []byte) {
	t.Helper()
	if e := os.MkdirAll(filepath.Dir(name), 0700); e != nil {
		t.Fatal(e)
	}
	if e := os.WriteFile(name, data, 0600); e != nil {
		t.Fatal(e)
	}
}
func pptxTestRead(t *testing.T, name string) []byte {
	t.Helper()
	data, e := os.ReadFile(name)
	if e != nil {
		t.Fatal(e)
	}
	return data
}
func pptxTestWorkspace(t *testing.T) (*Library, InsertInput, string) {
	t.Helper()
	l := &Library{workspace: filepath.Join(t.TempDir(), "化学 备课")}
	batch := "中文 批次"
	dir := filepath.Join(l.workspace, "备课素材", batch)
	img, e := pptxEncode(image.NewRGBA(image.Rect(0, 0, 120, 60)))
	if e != nil {
		t.Fatal(e)
	}
	pptxTestSave(t, filepath.Join(dir, "P-B4-P57.png"), img)
	pptxTestSave(t, filepath.Join(dir, "materials.json"), []byte(`{"materials":[{"name":"成键 & 结构","id":"B4-P57","files":{"png":"P-B4-P57.png"},"width":120,"height":60}]}`))
	in := InsertInput{Batch: batch, Template: "原文 稿.pptx", Output: "课程 1.pptx", Placements: []Placement{{Filename: "P-B4-P57.png", Slide: 1, Width: 500, Height: 500}}}
	pptxTestSave(t, filepath.Join(l.workspace, "教案", in.Template), pptxTestZip(t, pptxTestParts()))
	return l, in, dir
}
func pptxTestInsert(t *testing.T, l *Library, in InsertInput) (insertReport, *pptxPackage) {
	t.Helper()
	v, err := l.insertPPTX(t.Context(), in)
	if err != nil {
		t.Fatal(err)
	}
	rep := v.(insertReport)
	doc, e := pptxOpen(t.Context(), pptxTestRead(t, rep.Path))
	if e != nil {
		t.Fatal(e)
	}
	for _, f := range doc.zip.File {
		if f.Flags&8 != 0 {
			t.Fatalf("unexpected trailing data descriptor in %s", f.Name)
		}
	}
	return rep, doc
}

func TestPPTXCoordinatesOrderAndPreservation(t *testing.T) {
	l, in, dir := pptxTestWorkspace(t)
	orig := filepath.Join(l.workspace, "教案", in.Template)
	raw := pptxTestRead(t, orig)
	in.Batch = dir
	in.Placements = []Placement{
		{Filename: "P-B4-P57.png", Slide: 2, Left: 450.25, Top: 300, Width: 549.75, Height: 400},
		{Filename: "P-B4-P57.png", Slide: 1, ShapeName: "示范 & 模型", Alt: `“H₂O” & "氢" <水>`},
		{Filename: "P-B4-P57.png", Slide: 1, Left: 500, Top: 500, Width: 500, Height: 500},
	}
	report, doc := pptxTestInsert(t, l, in)
	if report.Path != filepath.Join(dir, in.Output) || report.Slides != 2 || report.Size != [2]int64{10000000, 6000000} || len(report.Inserted) != 3 || len(report.Warnings) != 2 {
		t.Fatalf("%+v", report)
	}
	want := [][4]int64{{4851250, 1800000, 4800000, 2400000}, {50000, 840000, 4000000, 2000000}, {5000000, 3250000, 5000000, 2500000}}
	for i, v := range report.Inserted {
		if v.Frame != want[i] || v.Slide != in.Placements[i].Slide || v.ShapeID != []uint32{2, 12, 2}[i] {
			t.Fatalf("placement %d: %+v", i, v)
		}
	}
	part := doc.xml[pptxTestFirst].data
	if bytes.Contains(part, []byte(pptxTestAnchor)) || !bytes.Contains(part, []byte(`<!-- </x:spTree> -->`)) || !bytes.Contains(part, []byte(`</p:pic><x:extLst/></x:spTree>`)) {
		t.Fatal("unexpected XML patch")
	}
	var alt string
	_, e := pptxWalk(part, func(_ []xml.Name, tok xml.Token, _, _ int) error {
		if shape, ok := tok.(xml.StartElement); ok && pptxIs(shape.Name, nsP, "cNvPr") && pptxNum(shape, "id") == 12 {
			alt = pptxAttr(shape, "", "descr")
		}
		return nil
	})
	if e != nil || alt != in.Placements[1].Alt {
		t.Fatalf("invalid alt: %q %v", alt, e)
	}
	for _, s := range doc.slides {
		if len(doc.rels[s]) != 1 || doc.rels[s]["rId1"].target != "ppt/media/chemview1.png" {
			t.Errorf("missing image: %+v", doc.rels[s])
		}
	}
	for name, want := range pptxTestParts() {
		if name == pptxTypes || strings.HasPrefix(name, "ppt/slides/") {
			continue
		}
		r, e := doc.parts[name].Open()
		if e != nil {
			t.Fatal(e)
		}
		data, e := io.ReadAll(r)
		r.Close()
		if e != nil || string(data) != want {
			t.Fatalf("modified %s", name)
		}
	}
	if !bytes.Equal(pptxTestRead(t, orig), raw) {
		t.Fatal("modified teacher source")
	}
	if _, e := l.insertPPTX(t.Context(), in); e == nil {
		t.Fatal("overwrote existing file")
	}
	in.Template, in.Output = in.Output, ""
	in.Placements = in.Placements[:1]
	next, _ := pptxTestInsert(t, l, in)
	if next.Path == report.Path || filepath.Dir(next.Path) != dir {
		t.Fatal("bad generated name")
	}
}

func TestPPTXBatchBounds(t *testing.T) {
	l, in, dir := pptxTestWorkspace(t)
	reject := func(arg InsertInput) {
		t.Helper()
		if _, e := l.insertPPTX(t.Context(), arg); e == nil || strings.Contains(e.Error(), l.workspace) {
			t.Fatalf("unsafe or leaking error for %+v: %v", arg, e)
		}
	}
	for _, s := range []string{"", "..", ".", "/tmp", "a/b", `a\b`, `\\host\share`, `C:\b`, "x:y", "x.", "x ", " a", "a\x00z", "a\u202ez", "CON", "aux.PPtX", "LPT².xyz", "NUL .pptx", "com8", "PRN", "a*b", "<test>", "?"} {
		if pptxLeaf(s) {
			t.Errorf("unsafe filename %q", s)
		}
	}
	for _, s := range []string{filepath.Join(l.workspace, in.Batch), dir + string(filepath.Separator) + "..", filepath.Dir(dir), "../" + in.Batch, "子目录/" + in.Batch, dir + string(filepath.Separator)} {
		arg := in
		arg.Batch = s
		reject(arg)
	}
	for _, s := range []string{"~$打开.pptx", "教师.pptm", "教师.pptx.exe", ".pptx", "../原文 稿.pptx", "C:\\document.pptx", "*.pptx", "原文 稿.pptX"} {
		arg := in
		arg.Output = s
		reject(arg)
	}
	for _, mod := range []func(*Placement){
		func(p *Placement) { p.Slide = 0 }, func(p *Placement) { p.Slide = 3 }, func(p *Placement) { p.Width = 0 }, func(p *Placement) { p.Left = -1 }, func(p *Placement) { p.Top = math.NaN() }, func(p *Placement) { p.Top = math.Inf(1) }, func(p *Placement) { p.Left = 500.01 }, func(p *Placement) { p.Height = 1e-19 }, func(p *Placement) { p.ShapeName = "示范 & 模型" }, func(p *Placement) { p.Alt = "hello\nworld" }, func(p *Placement) { p.Filename = "P-B4-P58.png" }, func(p *Placement) { p.Filename = "../P-B4-P57.png" }, func(p *Placement) { p.Filename = "bad.json" },
	} {
		arg := in
		arg.Placements = slices.Clone(in.Placements)
		mod(&arg.Placements[0])
		reject(arg)
	}
	arg := in
	arg.Placements = nil
	reject(arg)
	arg.Placements = make([]Placement, 121)
	reject(arg)
	orig := filepath.Join(l.workspace, "教案", in.Template)
	raw := pptxTestRead(t, orig)
	pptxTestSave(t, filepath.Join(dir, in.Template), raw)
	reject(in)
	if _, err := os.Lstat(filepath.Join(dir, in.Output)); !os.IsNotExist(err) {
		t.Fatal("rejected insert left an output")
	}
	ctx, cancel := context.WithCancel(t.Context())
	cancel()
	if _, err := l.insertPPTX(ctx, in); err != context.Canceled {
		t.Errorf("canceled call: %v", err)
	}
}

func TestPPTXRejectSymlinks(t *testing.T) {
	if runtime.GOOS == "windows" {
		t.Skip("creating symlinks requires privileges")
	}
	for _, part := range []string{"教案", "备课素材", "batch", "source", "target", "P-B4-P57.png", "materials.json"} {
		t.Run(part, func(t *testing.T) {
			l, in, dir := pptxTestWorkspace(t)
			link := filepath.Join(dir, part)
			switch part {
			case "教案", "备课素材":
				link = filepath.Join(l.workspace, part)
			case "batch":
				link = dir
			case "source":
				link = filepath.Join(l.workspace, "教案", in.Template)
			case "target":
				link = filepath.Join(dir, in.Output)
			}
			if part != "target" {
				if err := os.Rename(link, link+".moved"); err != nil {
					t.Fatal(err)
				}
			}
			if err := os.Symlink(link+".moved", link); err != nil {
				t.Fatal(err)
			}
			if _, e := l.insertPPTX(t.Context(), in); e == nil {
				t.Fatal("followed symlink")
			}
			if part == "target" {
				if _, e := os.Lstat(link + ".moved"); !os.IsNotExist(e) {
					t.Fatal("created linked target")
				}
			}
		})
	}
}

func TestPPTXRejectInvalidAnchors(t *testing.T) {
	l, in, dir := pptxTestWorkspace(t)
	in.Placements = []Placement{{Filename: "P-B4-P57.png", Slide: 1, ShapeName: "示范 & 模型"}}
	for _, shape := range []string{"", pptxTestAnchor + pptxTestAnchor, "<x:grpSp>" + pptxTestAnchor + "</x:grpSp>", strings.Replace(pptxTestAnchor, "<d:p/>", "<d:p><d:r><d:t>教师内容</d:t></d:r></d:p>", 1), strings.Replace(pptxTestAnchor, `prst="rect"`, `prst="ellipse"`, 1), strings.Replace(pptxTestAnchor, "<d:xfrm>", `<d:xfrm rot="90">`, 1), strings.Replace(pptxTestAnchor, `x="50000"`, `x="-5"`, 1), strings.Replace(pptxTestAnchor, `id="12"`, `id="1"`, 1)} {
		parts := pptxTestParts()
		parts[pptxTestFirst] = strings.Replace(parts[pptxTestFirst], pptxTestAnchor, shape, 1)
		pptxTestSave(t, filepath.Join(l.workspace, "教案", in.Template), pptxTestZip(t, parts))
		if _, err := l.insertPPTX(t.Context(), in); err == nil {
			t.Fatal("replaced unsupported anchor")
		}
	}
	if _, e := os.Lstat(filepath.Join(dir, in.Output)); !os.IsNotExist(e) {
		t.Fatal("left partial output")
	}
}

func TestPPTXRejectUnsafeOrDamaged(t *testing.T) {
	const extra = `<Relationships xmlns="` + nsPKG + `"><Relationship Id="rId8" Type="` + nsR
	bad := []struct{ file, data string }{
		{"ppt/vbaProject.bin", "test"},
		{"ppt/activeX/control.xml", "<control/>"},
		{"ppt/embeddings/extra.docx", "test"},
		{"../escape.png", "test"},
		{"ppt/SLIDES/slide9.xml", "<x/>"},
		{pptxTypes, strings.Replace(pptxTestParts()[pptxTypes], pptxMainType, "application/vnd.ms-powerpoint.presentation.macroEnabled.main+xml", 1)},
		{pptxMain, strings.Replace(pptxTestParts()[pptxMain], `id="500"`, `id="256"`, 1)},
		{pptxMain, strings.Replace(pptxTestParts()[pptxMain], `rel:id="end"`, `rel:id="absent"`, 1)},
		{pptxTestFirst, strings.Replace(pptxTestParts()[pptxTestFirst], "<x:grpSpPr/>", `<d:blip z:embed="missing"/>`, 1)},
		{pptxTestFirst, strings.Replace(pptxTestParts()[pptxTestFirst], "<x:grpSpPr/>", `<d:hlinkClick action="ppaction://program"/>`, 1)},
		{pptxTestFirst, "<!DOCTYPE example>" + pptxTestParts()[pptxTestFirst]},
		{pptxTestFirst, pptxTestParts()[pptxTestFirst] + "<x/>"},
		{pptxTestFirst, "<x:broken>"},
		{pptxTestFirst, strings.Replace(pptxTestParts()[pptxTestFirst], "<x:grpSpPr/>", "<x:grpSpPr/><bogus:broken/>", 1)},
		{pptxRelationshipFile(pptxTestFirst), extra + `/hyperlink" TargetMode="External" Target="file:///x"/></Relationships>`},
		{pptxRelationshipFile(pptxTestFirst), extra + `/image" TargetMode="External" Target="https://example.org/remote.png"/></Relationships>`},
		{pptxRelationshipFile(pptxTestFirst), extra + `/image" Target="../../../../escape.png"/></Relationships>`},
		{pptxRelationshipFile(pptxTestFirst), extra + `/image" Target="../media/missing.png"/></Relationships>`},
		{pptxRelationshipFile(pptxTestFirst), extra + `/image" Target="slide1.xml"/><Relationship Id="rId8" Type="` + nsR + `/slide" Target="slide1.xml"/></Relationships>`},
		{"ppt/media/bad.svg", `<svg><script>text</script></svg>`},
		{"ppt/media/bad.svg", `<svg><style>g{background:url(https://example.org/remote.jpg)}</style></svg>`},
	}
	for i, v := range bad {
		parts := pptxTestParts()
		parts[v.file] = v.data
		if _, err := pptxOpen(t.Context(), pptxTestZip(t, parts)); err == nil {
			t.Errorf("accepted invalid fixture %d: %s", i, v.file)
		}
	}
	p := pptxTestParts()
	p[pptxRelationshipFile(pptxTestFirst)] = extra + `/hyperlink" TargetMode="External" Target="https://example.org/reference"/></Relationships>`
	b := pptxTestZip(t, p)
	if doc, e := pptxOpen(t.Context(), b); e != nil || !doc.webLinks {
		t.Fatalf("valid web citation %v", e)
	}
	i := bytes.Index(b, []byte("讲稿内容"))
	if i < 0 {
		t.Fatal("bad fixture")
	}
	b[i] = 'A'
	for _, data := range [][]byte{b, b[:30], nil} {
		if _, e := pptxOpen(t.Context(), data); e == nil {
			t.Error("corrupt package accepted")
		}
	}
}

func TestPPTXActualExport(t *testing.T) {
	l := *library(t)
	l.workspace = t.TempDir()
	m, err := l.exportMaterials(t.Context(), MaterialsInput{Title: "水和晶体", Visuals: []string{"lab/mol/H2O/CO2", "lab/solid/NaCl"}, VisualFormats: []string{"glb", "png", "html"}})
	if err != nil {
		t.Fatal(err)
	}
	input := InsertInput{Batch: m.Folder, Template: "母版.pptx"}
	pptxTestSave(t, filepath.Join(m.Folder, input.Template), pptxTestZip(t, pptxTestParts()))
	for i, file := range []string{"V01-1.glb", "V01-2.glb", "V02.glb", "V01-1.png", "V01.html", "V02.glb"} {
		input.Placements = append(input.Placements, Placement{Slide: i/3 + 1, Filename: file, Left: float64(i%3) * 325, Top: 30, Width: 320, Height: 930})
	}
	rep, out := pptxTestInsert(t, &l, input)
	if len(out.localLinks) != 1 || out.localLinks[0] != "V01.html" {
		t.Fatal("bad HTML link")
	}
	var glbs, pngs int
	for n := range out.parts {
		switch out.contentType(n) {
		case "model/gltf-binary":
			glbs++
		case "image/png":
			pngs++
		}
	}
	if glbs != 3 || pngs != 4 {
		t.Fatalf("want 3 models and 4 previews; got %d and %d", glbs, pngs)
	}
	for i, s := range out.slides {
		body := string(out.xml[s].data)
		n := []int{3, 1}[i]
		for _, token := range []string{"<am3d:model3d ", "<am3d:blip ", "<mc:Fallback>"} {
			if strings.Count(body, token) != n {
				t.Fatal("missing 3D markup")
			}
		}
	}
	input.Template = filepath.Base(rep.Path)
	input.Placements = input.Placements[:1]
	_, next := pptxTestInsert(t, &l, input)
	if len(next.parts) != len(out.parts)+2 {
		t.Fatal("unexpected media when preserving existing HTML")
	}
	for _, name := range []string{"V01-1.glb", "V01-1.png", "V01.html", "materials.json"} {
		fn := filepath.Join(m.Folder, name)
		raw := pptxTestRead(t, fn)
		pptxTestSave(t, fn, append(raw, 0))
		if _, e := l.insertPPTX(t.Context(), input); e == nil {
			t.Errorf("accepted damaged %s", name)
		}
		pptxTestSave(t, fn, raw)
	}
	// Selecting only GLB still needs a raster fallback in the presentation.
	only, err := l.exportMaterials(t.Context(), MaterialsInput{Visuals: []string{"lab/mol/H2O"}, VisualFormats: []string{"glb"}})
	if err != nil {
		t.Fatal(err)
	}
	pptxTestSave(t, filepath.Join(only.Folder, "原件.pptx"), pptxTestZip(t, pptxTestParts()))
	_, doc := pptxTestInsert(t, &l, InsertInput{Batch: only.Folder, Template: "原件.pptx", Placements: []Placement{{Slide: 1, Width: 1000, Height: 1000, Filename: "V01.glb"}}})
	if len(doc.rels[pptxTestFirst]) != 2 {
		t.Error("missing generated raster")
	}
	if _, err := os.Lstat(filepath.Join(only.Folder, "V01.png")); !os.IsNotExist(err) {
		t.Error("unexpected side file")
	}
}

func TestPPTXAllVectors(t *testing.T) {
	l := library(t)
	count := 0
	for _, a := range l.Assets {
		if !slices.Contains(a.Formats, "svg") {
			continue
		}
		for frame := 0; frame <= a.StepCount; frame++ {
			prefix := ""
			if frame > 0 {
				prefix = fmt.Sprintf("s%02d.", frame)
			}
			raw, e := l.materialFile(a, prefix+"svg")
			if e != nil {
				t.Error(e)
				continue
			}
			raster, e := l.materialFile(a, prefix+"webp")
			if e != nil {
				t.Error(e)
				continue
			}
			cfg, _, e := image.DecodeConfig(bytes.NewReader(raster))
			if e != nil {
				t.Error(e)
				continue
			}
			if e = pptxSVG(raw, cfg.Width, cfg.Height); e != nil {
				t.Errorf("SVG %s/%d: %v", a.ID, frame, e)
			}
			count++
		}
	}
	if count == 0 {
		t.Fatal("no vector images")
	}
	t.Logf("%d SVGs", count)
}

func TestPPTXInteractive(t *testing.T) {
	for _, selfClose := range []bool{true, false} {
		l, in, _ := pptxTestWorkspace(t)
		parts := pptxTestParts()
		tutorial := strings.Replace(pptxTestAnchor, "<d:p/>", "<d:p><d:r><d:t>课件里的原按钮</d:t></d:r></d:p>", 1)
		if !selfClose {
			tutorial = strings.Replace(tutorial, `模型"/>`, `模型"><d:extLst/></x:cNvPr>`, 1)
		}
		parts[pptxTestFirst] = strings.Replace(parts[pptxTestFirst], pptxTestAnchor, tutorial, 1)
		pptxTestSave(t, filepath.Join(l.workspace, "教案", in.Template), pptxTestZip(t, parts))
		in.Jumps = []PPTXJump{{Slide: 1, ShapeName: "示范 & 模型", JumpToSlide: 2}}
		in.Placements = nil
		rep, doc := pptxTestInsert(t, l, in)
		if len(rep.Linked) != 1 || rep.Linked[0].ShapeID != 12 || rep.Linked[0].JumpToSlide != 2 || len(rep.Inserted) != 0 {
			t.Fatalf("%+v", rep)
		}
		page := string(doc.xml[pptxTestFirst].data)
		if !strings.Contains(page, "课件里的原按钮") || !strings.Contains(page, `action="ppaction://hlinksldjump"`) || !selfClose && !strings.Contains(page, `/><d:extLst/></x:cNvPr>`) {
			t.Error("changed text, lost action or broke extLst")
		}
		if r := doc.rels[pptxTestFirst]["rId1"]; r.kind != nsR+"/slide" || r.target != pptxTestSecond {
			t.Errorf("%+v", r)
		}
		in.Template, in.Output = in.Output, ""
		if _, e := l.insertPPTX(t.Context(), in); e == nil {
			t.Error("replaced a previous action")
		}
		in.Jumps = nil
		in.Placements = []Placement{
			{Filename: "P-B4-P57.png", Slide: 2, Width: 500, Height: 500, JumpToSlide: 1, RevealOnClick: true},
			{Filename: "P-B4-P57.png", Slide: 2, Width: 500, Left: 500, Height: 500},
			{Filename: "P-B4-P57.png", Slide: 2, Width: 500, Height: 500, Top: 500, RevealOnClick: true},
		}
		rep, doc = pptxTestInsert(t, l, in)
		page = string(doc.xml[pptxTestSecond].data)
		if strings.Count(page, `nodeType="clickEffect"`) != 2 || strings.Count(page, "<p:timing ") != 1 || !strings.Contains(page, `<p:spTgt spid="2"`) || !strings.Contains(page, `<p:spTgt spid="4"`) || strings.Contains(page, `<p:spTgt spid="3"`) {
			t.Error("unexpected effects")
		}
		if r := doc.rels[pptxTestSecond]["rId2"]; r.kind != nsR+"/slide" || r.target != pptxTestFirst {
			t.Errorf("bad reverse relation: %+v", r)
		}
		scan, e := pptxScanSlide(doc.xml[pptxTestSecond].data)
		if e != nil {
			t.Fatal(e)
		}
		for id, n := range scan.timeIDs {
			if n != 1 {
				t.Errorf("time ID %d used %d times", id, n)
			}
		}
		in.Template = filepath.Base(rep.Path)
		if _, e = l.insertPPTX(t.Context(), in); e == nil {
			t.Error("replaced existing page animation")
		}
		in.Placements = in.Placements[1:2]
		_, next := pptxTestInsert(t, l, in)
		if strings.Count(string(next.xml[pptxTestSecond].data), `nodeType="clickEffect"`) != 2 {
			t.Fatal("original effects changed")
		}
	}
}

func TestPPTXRejectInteractionConflict(t *testing.T) {
	l, in, _ := pptxTestWorkspace(t)
	good := PPTXJump{Slide: 1, ShapeName: "示范 & 模型", JumpToSlide: 2}
	for _, j := range [][]PPTXJump{{good, good}, {{Slide: 1, ShapeName: "没有这个按钮", JumpToSlide: 2}}, {{Slide: 0, ShapeName: "示范 & 模型", JumpToSlide: 1}}, {{Slide: 1, ShapeName: "示范 & 模型", JumpToSlide: 1}}, {{Slide: 1, ShapeName: "示范 & 模型", JumpToSlide: 3}}} {
		in.Jumps = j
		if _, e := l.insertPPTX(t.Context(), in); e == nil {
			t.Fatalf("accepted %+v", j)
		}
	}
	in.Jumps = []PPTXJump{good}
	in.Placements = []Placement{{Slide: 1, Filename: "P-B4-P57.png", ShapeName: good.ShapeName}}
	if _, e := l.insertPPTX(t.Context(), in); e == nil {
		t.Error("button linked and replaced")
	}
	for _, ext := range []string{"html", "glb", "mp4"} {
		pos := Placement{Filename: "V01." + ext, Slide: 1, Width: 100, Height: 100, JumpToSlide: 2}
		if e := pos.validate(); e == nil {
			t.Errorf("incompatible jump with %s", ext)
		}
		pos.JumpToSlide, pos.RevealOnClick = 0, true
		if e := pos.validate(); e == nil {
			t.Errorf("incompatible animation with %s", ext)
		}
	}
}

func TestPPTXSinglePublish(t *testing.T) {
	l, in, dir := pptxTestWorkspace(t)
	const writers = 5
	done := make(chan error, writers)
	for range writers {
		go func() { _, e := l.insertPPTX(t.Context(), in); done <- e }()
	}
	published := 0
	for range writers {
		if <-done == nil {
			published++
		}
	}
	if published != 1 {
		t.Fatalf("published %d copies", published)
	}
	_, e := pptxOpen(t.Context(), pptxTestRead(t, filepath.Join(dir, in.Output)))
	if e != nil {
		t.Fatal(e)
	}
	// Cancellation must leave the folder without any incomplete target.
	root, e := os.OpenRoot(dir)
	if e != nil {
		t.Fatal(e)
	}
	defer root.Close()
	source, e := pptxOpen(t.Context(), pptxTestZip(t, pptxTestParts()))
	if e != nil {
		t.Fatal(e)
	}
	ctx, cancel := context.WithCancel(t.Context())
	cancel()
	if _, e = source.save(ctx, root, "未完成.pptx"); e != context.Canceled {
		t.Fatal(e)
	}
	if _, e := root.Lstat("未完成.pptx"); !os.IsNotExist(e) {
		t.Fatal("partial target")
	}
}

func TestPPTXVideoPosters(t *testing.T) {
	img := image.NewNRGBA(image.Rect(0, 0, 900, 900))
	raw, e := pptxEncode(img)
	if e != nil {
		t.Fatal(e)
	}
	for _, v := range [][4]int{{1600, 900, 1600, 900}, {900, 1600, 900, 1600}, {900, 900, 900, 900}} {
		out, e := pptxPoster(img, raw, v[0], v[1])
		if e != nil {
			t.Fatal(e)
		}
		data, e := pptxPNG(out)
		if e != nil || data.Bounds().Dx() != v[2] || data.Bounds().Dy() != v[3] {
			t.Fatalf("bad poster: %v", e)
		}
	}
	for _, v := range []string{"invalid", ".", "\x00\x00\x00\x01ftyp", "\x00\x00\x00\x02mdat", "1234moov12345", ""} {
		if x, y := pptxVideoSize([]byte(v)); x != 0 || y != 0 {
			t.Fatal("accepted malformed movie")
		}
	}
	l := library(t)
	count := 0
	for _, a := range l.Assets {
		if !slices.Contains(a.Formats, "mp4") {
			continue
		}
		clip, e := l.materialFile(a, "mp4")
		if e != nil {
			t.Error(e)
			continue
		}
		x, y := pptxVideoSize(clip)
		if min(x, y) <= 0 {
			t.Errorf("invalid H.264 video for %s", a.ID)
		}
		count++
	}
	t.Logf("%d library H.264 videos", count)
}

func TestPPTXInteractiveHTMLButton(t *testing.T) {
	l := *library(t)
	l.workspace = t.TempDir()
	m, err := l.exportMaterials(t.Context(), MaterialsInput{Title: "按钮与离线演示", Visuals: []string{"lab/mol/H2O/CO2"}, VisualFormats: []string{"html"}})
	if err != nil {
		t.Fatal(err)
	}
	link := PPTXJump{Slide: 1, ShapeName: "示范 & 模型", OpenHTML: "V01.html"}
	in := InsertInput{Batch: m.Folder, Template: "课堂.pptx", Jumps: []PPTXJump{link}}
	pptxTestSave(t, filepath.Join(m.Folder, in.Template), pptxTestZip(t, pptxTestParts()))
	report, doc := pptxTestInsert(t, &l, in)
	if len(doc.localLinks) != 1 || doc.localLinks[0] != "V01.html" || len(report.Linked) != 1 || report.Linked[0].OpenHTML != "V01.html" || report.Linked[0].ShapeID != 12 || len(report.Inserted) != 0 {
		t.Fatalf("expected verified HTML button without new image: %+v", report)
	}
	for _, target := range []string{"", "V02.html", "V01.html#model", "../V01.html", "https://example.com/V01.html", "V01.glb", "V1.html", "V01.html?mode=1"} {
		in.Jumps[0].OpenHTML = target
		if _, e := l.insertPPTX(t.Context(), in); e == nil {
			t.Errorf("accepted inappropriate HTML %q", target)
		}
	}
	in.Jumps[0] = link
	in.Jumps[0].JumpToSlide = 2
	if _, e := l.insertPPTX(t.Context(), in); e == nil {
		t.Error("two distinct click actions accepted")
	}
	in.Jumps[0] = link
	fn := filepath.Join(m.Folder, link.OpenHTML)
	pptxTestSave(t, fn, append(pptxTestRead(t, fn), ' '))
	if _, e := l.insertPPTX(t.Context(), in); e == nil {
		t.Error("modified file accepted")
	}
}
