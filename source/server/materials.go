package main

import (
	"bytes"
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"golang.org/x/image/draw"
	"golang.org/x/image/webp"
	"image"
	"image/color"
	"image/jpeg"
	"image/png"
	"math"
	"os"
	"path/filepath"
	"slices"
	"strings"
	"time"
	"unicode/utf8"
)

type Region struct {
	Source  string `json:"source" jsonschema:"原页编号"`
	Crop    []int  `json:"crop" jsonschema:"原始 PDF 页面上 [左,上,宽,高]，四个整数，分别按整页宽高的千分比。坐标原点在原图左上角"`
	Caption string `json:"caption,omitempty" jsonschema:"自选区域名称。请与书中原图题区别"`
}
type MaterialsInput struct {
	Personal      []string         `json:"personal,omitempty" jsonschema:"可选，至多 10 个教师已选用的精确个人版本号 CV-… 。含配图、分步图、原生或互动附件和依据。个人版导出始终保留整套附件"`
	StepSelection []FrameSelection `json:"stepSelection,omitempty" jsonschema:"可按需指定演示及 1 起的分步图序号，只导出指定步骤。演示须同时列入 visuals。序号从 read_visual 获得"`
	Title         string           `json:"title,omitempty" jsonschema:"选材文件夹名，如 分子极性。不要给路径。可留空"`
	Figures       []string         `json:"figures,omitempty" jsonschema:"find_figures 所得 code 数组。原书局部高清 PNG，例如 B4-P57#1"`
	Sources       []string         `json:"sources,omitempty" jsonschema:"需要整页 PNG 时提供原页编号数组，例如 B4-P57。局部图已含来源，无须再传"`
	Regions       []Region         `json:"regions,omitempty" jsonschema:"看过原页后按需另选范围。优先用 figures 的现有选区"`
	Visuals       []string         `json:"visuals,omitempty" jsonschema:"find_visuals 得到的演示 ID 数组。附离线交互网页、静态配图及可用的模型数据等"`
	Lessons       []string         `json:"lessons,omitempty" jsonschema:"需要完整教学参考与主题索引时提供 get_lesson 课目 ID 数组。不会自动下载本课全部图片"`
	Resolution    int              `json:"resolution,omitempty" jsonschema:"教材 PNG 长边参考像素，默认 2000，可指定 600 到 3200。插图原始清晰度有限"`
	VisualFormats []string         `json:"visualFormats,omitempty" jsonschema:"可选，选择 png、html、glb、json、mp4、svg 等格式。另加 steps 取得所有预设分步 PNG 和可用 SVG。默认仅输出常规格式，不展开分步。对照模型分开导出独立文件"`
}
type materialRecord struct {
	PNGDigest string            `json:"pngSHA256,omitempty"`
	ID        string            `json:"id"`
	Type      string            `json:"type"`
	Name      string            `json:"name"`
	Source    string            `json:"source,omitempty"`
	Location  string            `json:"location,omitempty"`
	Lesson    string            `json:"lesson,omitempty"`
	Citation  string            `json:"citation,omitempty"`
	Related   []string          `json:"related,omitempty"`
	Origin    string            `json:"origin,omitempty"`
	Companion string            `json:"companion,omitempty"`
	Crop      []int             `json:"crop,omitempty"`
	Rotation  int               `json:"rotateClockwise,omitempty"`
	Width     int               `json:"width,omitempty"`
	Height    int               `json:"height,omitempty"`
	Files     map[string]string `json:"files"`
	Steps     []*materialRecord `json:"steps,omitempty"`
	Parts     []*materialRecord `json:"parts,omitempty"`
	ImageURL  string            `json:"-"`
}
type materialResult struct {
	Folder    string            `json:"folder"`
	Manifest  string            `json:"manifest"`
	Readme    string            `json:"readme"`
	Materials []*materialRecord `json:"materials"`
	Warnings  []string          `json:"warnings,omitempty"`
	Guide     string            `json:"guide"`
}
type ExportDetails struct {
	Input     MaterialsInput    `json:"selection"`
	Materials []*materialRecord `json:"materials"`
	Books     []Book            `json:"bibliography"`
	Context   map[string]any    `json:"context"`
	Warnings  []string          `json:"warnings,omitempty"`
	Notes     string            `json:"notes"`
}

var kinds = []string{"png", "html", "json", "glb", "mp4", "svg"}

func caption(p *Page, books []Book) string {
	book := books[p.Book-1]
	part := fmt.Sprintf("PDF 第 %d 页", p.PDF)
	if p.Paper > 0 {
		part = fmt.Sprintf("第 %d 页", p.Paper)
	}
	return fmt.Sprintf("山东科学技术出版社《%s》%s", book.Title, part)
}
func (l *Library) graphic(p *Page, id, kind, name string, c []int, base string) *materialRecord {
	m := &materialRecord{ID: id, Name: name, Type: kind, Source: p.ID, Lesson: p.Lesson, Location: p.Location, Citation: caption(p, l.Books), Crop: c, Files: map[string]string{"png": base + ".png"}}
	return m
}
func writeExport(root *os.Root, name string, content []byte) error {
	if !filepath.IsLocal(name) || filepath.Base(name) != name {
		return errors.New("素材文件名异常")
	}
	f, e := root.OpenFile(name, os.O_CREATE|os.O_EXCL|os.O_WRONLY, 0600)
	if e != nil {
		return e
	}
	_, e = f.Write(content)
	closeErr := f.Close()
	if e == nil {
		return closeErr
	}
	return e
}
func savePNG(root *os.Root, r *materialRecord, im image.Image) error {
	var buf bytes.Buffer
	enc := png.Encoder{CompressionLevel: png.BestSpeed}
	if err := enc.Encode(&buf, im); err != nil {
		return err
	}
	r.Width, r.Height = im.Bounds().Dx(), im.Bounds().Dy()
	r.PNGDigest = valueDigest(buf.Bytes())
	return writeExport(root, r.Files["png"], buf.Bytes())
}
func toJSON(v any) []byte {
	b, e := json.MarshalIndent(v, "", "  ")
	if e != nil {
		panic(e)
	}
	return b
}

func (l *Library) materialFile(a *Asset, ext string) ([]byte, error) {
	f := filepath.Join(l.root, "data", "media", a.Key+"."+ext)
	inf, e := os.Lstat(f)
	if e != nil || !inf.Mode().IsRegular() || inf.Size() > 96<<20 {
		return nil, fmt.Errorf("缺少 %s 的 %s 素材，请完整解压", a.Name, ext)
	}
	return os.ReadFile(f)
}
func (l *Library) illustration(a *Asset) (image.Image, error) {
	return l.frameImage(a, 0)
}
func (l *Library) frameImage(a *Asset, step int) (image.Image, error) {
	suffix := "webp"
	if step > 0 {
		suffix = fmt.Sprintf("s%02d.webp", step)
	}
	v, e := l.materialFile(a, suffix)
	if e != nil {
		return nil, e
	}
	im, e := webp.Decode(bytes.NewReader(v))
	if e == nil {
		fullRangeWebP(im)
	}
	return im, e
}
func jpgPreview(im image.Image, size int) ([]byte, error) {
	box := im.Bounds()
	scale := math.Min(1, float64(size)/float64(max(box.Dx(), box.Dy())))
	dst := image.NewRGBA(image.Rect(0, 0, max(1, int(float64(box.Dx())*scale)), max(1, int(float64(box.Dy())*scale))))
	draw.Draw(dst, dst.Bounds(), image.NewUniform(color.White), image.Point{}, draw.Src)
	draw.CatmullRom.Scale(dst, dst.Bounds(), im, box, draw.Over, nil)
	var out bytes.Buffer
	e := jpeg.Encode(&out, dst, &jpeg.Options{Quality: 91})
	return out.Bytes(), e
}
func (l *Library) demoHTML(a *Asset, tmpl []byte) ([]byte, error) {
	mark := []byte("__CHEM_ASSET_8B3D__")
	if bytes.Count(tmpl, mark) != 1 {
		return nil, errors.New("课堂演示组件版本不匹配")
	}
	imgs := map[string]string{}
	for _, id := range append([]string{a.Source}, a.Additional...) {
		p := l.page[id]
		if p == nil {
			return nil, fmt.Errorf("找不到 %s 的关联教材", a.ID)
		}
		value, e := l.pageData(p)
		if e != nil {
			return nil, e
		}
		imgs[id] = value
	}
	data := map[string]any{"asset": a, "images": imgs}
	if a.StepCount > 0 {
		frames, err := l.frameInputs(a)
		if err != nil {
			return nil, err
		}
		inputs := make([][][2]float64, len(frames))
		for i, f := range frames {
			inputs[i] = f.Input
		}
		data["states"] = inputs
	}
	blob, e := json.Marshal(data)
	if e != nil {
		return nil, e
	}
	return bytes.Replace(tmpl, mark, blob, 1), nil
}

func (l *Library) visualExport(root *os.Root, a *Asset, tmpl []byte, prefix string, formats []string) (*materialRecord, error) {
	p := l.page[a.Source]
	v := &materialRecord{ID: a.ID, Name: a.Name, Type: a.Category, Source: p.ID, Location: p.Location, Lesson: p.Lesson, Citation: caption(p, l.Books), Related: a.Additional, Origin: a.Origin, Files: map[string]string{}}
	allow := func(s string) bool {
		return (len(formats) == 0 || slices.Contains(formats, s)) && slices.Contains(a.Formats, s)
	}
	for _, ext := range kinds {
		if !allow(ext) {
			continue
		}
		name := prefix + "." + ext
		var b []byte
		var e error
		switch ext {
		case "png":
			im, err := l.illustration(a)
			if err != nil {
				return nil, err
			}
			v.Files[ext] = name
			if err = savePNG(root, v, im); err != nil {
				return nil, err
			}
			continue
		case "html":
			b, e = l.demoHTML(a, tmpl)
		case "json":
			if len(a.Parts) > 0 {
				continue
			}
			if d := l.models[a.ID]; len(d) > 0 {
				b = toJSON(d)
			} else {
				return nil, fmt.Errorf("%s 的数据不完整", a.ID)
			}
		case "glb":
			if len(a.Parts) > 0 {
				continue
			}
			fallthrough
		default:
			b, e = l.materialFile(a, ext)
		}
		if e != nil {
			return nil, e
		}
		if e = writeExport(root, name, b); e != nil {
			return nil, e
		}
		v.Files[ext] = name
	}
	if len(a.Parts) > 0 {
		var single []string
		for _, format := range []string{"png", "json", "glb"} {
			if allow(format) {
				single = append(single, format)
			}
		}
		if len(single) > 0 {
			for i, id := range a.Parts {
				ref := l.asset[id]
				if ref == nil || ref.Kind != "mol" {
					return nil, errors.New("对照素材索引异常")
				}
				part, e := l.visualExport(root, ref, nil, fmt.Sprintf("%s-%d", prefix, i+1), single)
				if e != nil {
					return nil, e
				}
				v.Parts = append(v.Parts, part)
			}
		}
	}
	return v, nil
}

func (l *Library) exportMaterials(ctx context.Context, in MaterialsInput) (out materialResult, err error) {
	count := len(in.Figures) + len(in.Sources) + len(in.Visuals) + len(in.Regions) + len(in.Lessons) + len(in.Personal)
	if count < 1 || count > 60 || len(in.Visuals) > 24 {
		return out, errors.New("每次选择 1 至 60 项素材，其中演示至多 24 个。更多可分批取用")
	}
	if in.Resolution == 0 {
		in.Resolution = 2000
	}
	if in.Resolution < 600 || in.Resolution > 3200 {
		return out, errors.New("教材图长边范围为 600 至 3200 像素")
	}
	for _, ext := range in.VisualFormats {
		if ext != "steps" && !slices.Contains(kinds, ext) {
			return out, fmt.Errorf("未知格式 %s", excerpt(ext, 20))
		}
	}
	if utf8.RuneCountInString(in.Title) > 100 || strings.ContainsAny(in.Title, "/\\:\r\n") {
		return out, errors.New("标题请用简短文字，不带路径和换行")
	}
	personal, err := l.selectedRevisions(in.Personal)
	if err != nil {
		return out, err
	}
	contextData := map[string]any{}
	var jobs [6][]pageJob
	var result []*materialRecord
	images := func(p *Page, m *materialRecord, hints any) {
		jobs[p.Book] = append(jobs[p.Book], pageJob{p, m})
		result = append(result, m)
		contextData[m.ID] = hints
	}
	ids := map[string]bool{}
	norm := func(k string) string { return strings.ToUpper(strings.TrimSpace(k)) }
	for _, v := range in.Figures {
		f := l.figure[norm(v)]
		if f == nil {
			return out, fmt.Errorf("图表编号无效 %s，请通过 find_figures 获取", excerpt(v, 60))
		}
		if ids[f.Code] {
			continue
		}
		ids[f.Code] = true
		p := l.page[f.Source]
		m := l.graphic(p, f.Code, "教材"+f.Kind, f.Name+"　"+f.Caption, f.Crop, "F-"+strings.Replace(f.Code, "#", "-", 1))
		if f.Kind == "插图" || f.Kind == "表格" || f.Kind == "续表" {
			m.Citation += "，" + f.Name
		}
		m.Companion = l.companion(f)
		images(p, m, map[string]any{"figure": f, "table": l.Tables[f.Code], "support": p.Support, "lesson": p.Lesson, "topics": p.Topics, "pageGuide": p.Guide})
	}
	for _, s := range in.Sources {
		p := l.page[norm(s)]
		if p == nil {
			return out, fmt.Errorf("原页编号无效 %s", excerpt(s, 60))
		}
		if ids[p.ID] {
			continue
		}
		ids[p.ID] = true
		m := l.graphic(p, p.ID, "教材原页", p.Title, nil, "P-"+p.ID)
		images(p, m, p)
	}
	for i, r := range in.Regions {
		p := l.page[norm(r.Source)]
		if p == nil || !validCrop(r.Crop) || utf8.RuneCountInString(r.Caption) > 120 || strings.ContainsAny(r.Caption, "\r\n") {
			return out, fmt.Errorf("第 %d 个自选区域无效，请核对页码、标题和千分比坐标", i+1)
		}
		if r.Caption == "" {
			r.Caption = "自选区域"
		}
		id := fmt.Sprintf("R%02d-%s", i+1, p.ID)
		images(p, l.graphic(p, id, "自选区域", r.Caption, r.Crop, id), map[string]any{"topics": p.Topics, "pageGuide": p.Guide})
	}
	for _, s := range in.Lessons {
		k := l.lesson[norm(s)]
		if k == nil {
			return out, fmt.Errorf("请通过 get_lesson 查课目编号 %s", excerpt(s, 50))
		}
		if ids[k.ID] {
			continue
		}
		ids[k.ID] = true
		m := &materialRecord{ID: k.ID, Name: k.Title, Type: "课目参考", Lesson: k.ID, Location: fmt.Sprintf("%s · 第 %d–%d 页", l.Books[k.Book-1].Short, k.Start, k.End), Files: map[string]string{"json": "L-" + k.ID + ".json"}}
		result = append(result, m)
		contextData[k.ID] = k
	}
	warnings := map[string]bool{}
	warnSource := func(id string) {
		if p := l.page[id]; p != nil && p.Support != nil && p.Support.Caution != "" && !warnings[p.ID] {
			warnings[p.ID] = true
			out.Warnings = append(out.Warnings, p.ID+"　"+p.Support.Caution)
		}
	}
	for _, m := range result {
		warnSource(m.Source)
	}
	var demos []*Asset
	for _, s := range in.Visuals {
		a := l.asset[strings.TrimSpace(s)]
		if a == nil {
			return out, fmt.Errorf("请通过 find_visuals 查演示编号 %s", excerpt(s, 60))
		}
		if ids[a.ID] {
			continue
		}
		ids[a.ID] = true
		if len(in.VisualFormats) > 0 && !slices.ContainsFunc(in.VisualFormats, func(ex string) bool { return slices.Contains(a.Formats, ex) }) {
			return out, fmt.Errorf("%s 无所选格式，可用 %s", a.ID, strings.Join(a.Formats, "、"))
		}
		warnSource(a.Source)
		for _, id := range a.Additional {
			warnSource(id)
		}
		demos = append(demos, a)
		contextData[a.ID] = a
	}
	chosen, e := selectedFrames(demos, in)
	if e != nil {
		return out, e
	}
	for _, m := range result {
		if m.Companion != "" && !ids[m.Companion] {
			out.Warnings = append(out.Warnings, "跨页表格 "+m.ID+" 另有对应部分 "+m.Companion)
		}
	}
	parent, e := l.subfolder("备课素材", true)
	if e != nil {
		return out, e
	}
	defer parent.Close()
	stem := strings.TrimSpace(safeFile.ReplaceAllString(in.Title, "-"))
	if stem == "" {
		stem = "化学"
	}
	// Export into a fresh private subfolder. Never replace a teacher's previous files.
	name := time.Now().Format("20060102-150405") + "-" + strings.TrimSuffix(excerpt(stem, 22), "…")
	dir := name
	for j := 0; ; j++ {
		if j > 0 {
			dir = fmt.Sprintf("%s-%d", name, j+1)
		}
		e = parent.Mkdir(dir, 0700)
		if e == nil {
			break
		}
		if !os.IsExist(e) || j > 200 {
			return out, e
		}
	}
	done := false
	defer func() {
		if r := recover(); r != nil {
			err = errors.New("未能完整导出本批素材，请缩小选材范围后再试")
		}
		if !done {
			_ = parent.RemoveAll(dir)
		}
	}()
	root, e := parent.OpenRoot(dir)
	if e != nil {
		return out, e
	}
	defer root.Close()
	out.Folder = filepath.Join(l.workspace, "备课素材", dir)
	for _, m := range result {
		if t := l.Tables[m.ID]; t != nil {
			if e := exportTable(root, m, t); e != nil {
				return out, e
			}
		}
		if m.Type == "课目参考" {
			if e := writeExport(root, m.Files["json"], toJSON(contextData[m.ID])); e != nil {
				return out, e
			}
		}
	}
	for _, batch := range jobs {
		if e = l.renderBook(ctx, batch, in.Resolution, root); e != nil {
			return out, e
		}
	}
	var stage []byte
	if len(demos) > 0 && (len(in.VisualFormats) == 0 || slices.Contains(in.VisualFormats, "html")) {
		stage, e = os.ReadFile(filepath.Join(l.root, "data", "stage.html"))
		if e != nil {
			return out, e
		}
	}
	for i, a := range demos {
		if e = ctx.Err(); e != nil {
			return out, e
		}
		m, e := l.visualExport(root, a, stage, fmt.Sprintf("V%02d", i+1), in.VisualFormats)
		if e != nil {
			return out, e
		}
		if err = l.exportFrames(ctx, root, m, a, chosen[a.ID], fmt.Sprintf("V%02d", i+1), contextData); err != nil {
			return out, err
		}
		result = append(result, m)
	}
	for i, v := range personal {
		m, e := l.exportRevision(ctx, root, v, fmt.Sprintf("U%02d", i+1))
		if e != nil {
			return out, e
		}
		contextData[v.ID] = l.exportableRevision(v)
		result = append(result, m)
	}
	out.Materials = result
	out.Readme = "资料说明.md"
	out.Manifest = "materials.json"
	out.Guide = "路径相对 folder。图片、模型与交互文件独立取用。尺寸、版式、配色、字体、母版、页数和交付格式由老师和 Kimi Work 或 Kimi Code 决定。教材截图可直接插入。演示为教学辅助，关联原页不一定有同一模型或数据。"
	detail := ExportDetails{in, result, l.Books, contextData, out.Warnings, "教材来源与模型来源分开列示。文本层可能漏字或损失角标，请按图核实。crop 为原始 PDF 的千分比 [左,上,宽,高]。"}
	if e = writeExport(root, out.Manifest, toJSON(detail)); e != nil {
		return out, e
	}
	if e = writeExport(root, out.Readme, []byte(materialGuide(out, in.Title))); e != nil {
		return out, e
	}
	done = true
	return out, nil
}

func materialGuide(out materialResult, title string) string {
	if title == "" {
		title = "化学备课素材"
	}
	var b strings.Builder
	fmt.Fprintf(&b, "# %s\n\n", mdText(title))
	b.WriteString("图片、三维模型与课堂演示可分别使用。详细来源、坐标、图表编号和知识点见 `materials.json`。教材页码采用纸书页码，PDF 顺序页另列。教材文字层中的化学式、条件、数字和上下标请按原图核对。\n\n")
	b.WriteString("表格的 JSON 附原值与核对提示。TSV 可导入电子表格，建议选 UTF-8 和文本列以保留符号及精度。\n\n用 Edge 或 Chrome 直接打开 HTML 可操作演示。GLB 可在支持三维对象的软件中插入。PNG 可直接配图。比较图中的模型分别适配取景框，不宜据画面估算相对大小。移动含外部链接的课件时，请一并携带所链接的文件。\n\n")
	for _, w := range out.Warnings {
		fmt.Fprintf(&b, "- %s\n", mdText(w))
	}
	for i, m := range out.Materials {
		fmt.Fprintf(&b, "\n## %d　%s\n\n", i+1, mdText(m.Name))
		if m.Citation != "" {
			prefix := "原图出处"
			if m.Type == "个人素材" {
				prefix = "教师资料"
			}
			if strings.Contains(m.ID, "/") || m.ID == "table" {
				prefix = "关联教材"
			}
			fmt.Fprintf(&b, "%s　%s  \n", prefix, mdText(m.Citation))
		}
		if m.Origin != "" {
			fmt.Fprintf(&b, "模型依据　%s  \n", mdText(m.Origin))
		}
		fmt.Fprintf(&b, "%s　`%s`\n\n", m.Location, m.ID)
		for _, r := range append(append([]*materialRecord{m}, m.Parts...), m.Steps...) {
			if r != m {
				fmt.Fprintf(&b, "- %s　%s　", mdText(r.ID), mdText(r.Name))
			}
			for _, kind := range append(kinds, "tsv") {
				if u := r.Files[kind]; u != "" {
					fmt.Fprintf(&b, "[%s](%s)　", u, u)
				}
			}
			fmt.Fprint(&b, "\n\n")
		}
	}
	return b.String()
}
func mdText(s string) string {
	return strings.NewReplacer("<", "&lt;", ">", "&gt;", "[", "\\[", "]", "\\]", "`", "\\`").Replace(s)
}
