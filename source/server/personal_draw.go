package main

import (
	"bytes"
	"encoding/base64"
	"errors"
	"fmt"
	"html"
	"image"
	"image/color"
	"image/png"
	"math"
	"os"
	"path/filepath"
	"sort"
	"strconv"
	"strings"
	"sync"
	"unicode"

	"golang.org/x/image/draw"
	"golang.org/x/image/font"
	"golang.org/x/image/font/opentype"
	"golang.org/x/image/math/fixed"
	"golang.org/x/image/webp"
)

// One layout pass emits both a scalable illustration and its Office fallback.
// CJK width and chemical super/subscripts are measured before wrapping.
var previewFonts sync.Map

type recordCanvas struct {
	w, h        int
	image       *image.RGBA
	svg         strings.Builder
	fonts       [2]*opentype.Font
	faces       map[[2]int]font.Face
	trouble     error
	scienceWrap bool
}

func (l *Library) pageCanvas(s Appearance) (*recordCanvas, error) {
	width, height := 1920, 1080
	if s.Ratio == "4:3" {
		width, height = 1600, 1200
	} else if s.Ratio == "1:1" {
		width, height = 1440, 1440
	}
	c := &recordCanvas{w: width, h: height, image: image.NewRGBA(image.Rect(0, 0, width, height)), faces: map[[2]int]font.Face{}}
	for k, weight := range []string{"Regular", "Bold"} {
		path := filepath.Join(l.root, "data", "fonts", "NotoSansCJKsc-"+weight+".otf")
		cached, ok := previewFonts.Load(path)
		if !ok {
			raw, e := os.ReadFile(path)
			if e != nil {
				return nil, errors.New("缺少离线中文字体，请完整安装")
			}
			f, e := opentype.Parse(raw)
			if e != nil {
				return nil, e
			}
			cached, _ = previewFonts.LoadOrStore(path, f)
		}
		c.fonts[k] = cached.(*opentype.Font)
	}
	fmt.Fprintf(&c.svg, `<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="%d" height="%d" viewBox="0 0 %d %d" font-family="Noto Sans CJK SC, Microsoft YaHei, sans-serif">`, width, height, width, height)
	c.box(0, 0, width, height, s.Background)
	return c, nil
}
func (c *recordCanvas) close() {
	for _, f := range c.faces {
		f.Close()
	}
}
func (c *recordCanvas) face(size, bold int) font.Face {
	key := [2]int{size, bold}
	if f := c.faces[key]; f != nil {
		return f
	}
	f, e := opentype.NewFace(c.fonts[bold], &opentype.FaceOptions{Size: float64(size), DPI: 72, Hinting: font.HintingNone})
	if e != nil {
		panic(e)
	}
	c.faces[key] = f
	return f
}
func asColor(text string) *image.Uniform {
	c := colorComponents(text)
	return image.NewUniform(color.RGBA{uint8(math.Round(c[0] * 255)), uint8(math.Round(c[1] * 255)), uint8(math.Round(c[2] * 255)), 255})
}
func (c *recordCanvas) box(x, y, w, h int, col string) {
	draw.Draw(c.image, image.Rect(x, y, x+w, y+h), asColor(col), image.Point{}, draw.Src)
	fmt.Fprintf(&c.svg, `<rect x="%d" y="%d" width="%d" height="%d" fill="%s"/>`, x, y, w, h, col)
}
func runSymbol(r rune, size int) (rune, int, int) {
	if strings.ContainsRune(subDigits+"₋₊", r) {
		return []rune(numberStyle(string(r), subDigits+"₋₊", "0123456789−+"))[0], size * 7 / 10, size * 21 / 100
	}
	if strings.ContainsRune(superDigits+"⁻⁺", r) {
		return []rune(numberStyle(string(r), superDigits+"⁻⁺", "0123456789−+"))[0], size * 7 / 10, -size * 39 / 100
	}
	return r, size, 0
}
func (c *recordCanvas) character(r rune, size, bold int) (rune, int, int, fixed.Int26_6) {
	ch, h, dy := runSymbol(r, size)
	f := c.face(h, bold)
	adv, ok := f.GlyphAdvance(ch)
	if !ok && c.trouble == nil {
		c.trouble = fmt.Errorf("离线配图暂不支持字符 %q，请换用通行写法", string(ch))
	}
	return ch, h, dy, adv
}
func (c *recordCanvas) measure(s string, size, bold int) int {
	var w fixed.Int26_6
	for _, r := range s {
		_, _, _, delta := c.character(r, size, bold)
		w += delta
	}
	return w.Ceil()
}
func (c *recordCanvas) text(x, y int, s string, size, bold int, col string) {
	start := fixed.I(x)
	for _, r := range s {
		ch, h, dy, adv := c.character(r, size, bold)
		pen := font.Drawer{Dst: c.image, Src: asColor(col), Face: c.face(h, bold), Dot: fixed.Point26_6{X: start, Y: fixed.I(y + dy)}}
		pen.DrawString(string(ch))
		if !unicode.IsSpace(ch) {
			fmt.Fprintf(&c.svg, `<text x="%.2f" y="%d" font-weight="%d" font-size="%d" fill="%s">%s</text>`, float64(start)/64, y+dy, 400+300*bold, h, col, html.EscapeString(string(ch)))
		}
		start += adv
	}
}
func (c *recordCanvas) line(x, y, w, size, bold int, s, col string, center bool) {
	if s == "" {
		return
	}
	for size > 18 && c.measure(s, size, bold) > w {
		size--
	}
	width := c.measure(s, size, bold)
	if width > w {
		c.trouble = errors.New("图上文字过长，请缩短标题、方程式或条件")
	}
	if center {
		x += (w - width) / 2
	}
	c.text(x, y, s, size, bold, col)
}
func wordJoin(a, b rune) bool {
	if strings.ContainsRune("。，、℃；：？！）》】」”％%）.,!?)]", b) || strings.ContainsRune("（《【“「([", a) {
		return true
	}
	part := func(r rune) bool {
		return r < 128 && r != ' ' || strings.ContainsRune(subDigits+superDigits+"⁺⁻·", r)
	}
	return part(a) && part(b)
}

// Keep a measured value, its unit, and the bonds in e.g. H—O—H together
// on a line. Earlier drafts retain their original page layout.
func (c *recordCanvas) joined(words []rune, end int) bool {
	a, b := words[end-1], words[end]
	if wordJoin(a, b) {
		return true
	}
	if !c.scienceWrap {
		return false
	}
	if strings.ContainsRune("°Å‰", b) || a == '°' && b == 'C' {
		return true
	}
	formula := func(r rune) bool {
		return r >= 'A' && r <= 'Z' || r >= 'a' && r <= 'z' || unicode.IsDigit(r) || strings.ContainsRune(subDigits+superDigits+"⁺⁻", r)
	}
	if strings.ContainsRune("—–≡", b) && formula(a) || strings.ContainsRune("—–≡", a) && formula(b) {
		return true
	}
	if a == ' ' {
		end--
	}
	if end == 0 || end >= len(words) || words[end] != ' ' || !unicode.IsDigit(words[end-1]) {
		return false
	}
	unit := words[end+1:]
	if len(unit) == 0 {
		return false
	}
	return strings.ContainsRune("°℃Åμ%", unit[0]) || unit[0] >= 'A' && unit[0] <= 'Z' || unit[0] >= 'a' && unit[0] <= 'z'
}
func (c *recordCanvas) wrap(s string, width, size, bold int) []string {
	words := []rune(strings.Join(strings.Fields(s), " "))
	var out []string
	for len(words) > 0 {
		var taken fixed.Int26_6
		end, breakAt := 0, 0
		for j, ch := range words {
			_, _, _, advance := c.character(ch, size, bold)
			if taken+advance > fixed.I(width) {
				break
			}
			taken += advance
			end = j + 1
			if end == len(words) || !c.joined(words, end) {
				breakAt = end
			}
		}
		if breakAt > 0 {
			end = breakAt
		}
		if end < 1 {
			end = 1
		}
		out = append(out, strings.TrimSpace(string(words[:end])))
		words = words[end:]
	}
	return out
}
func (c *recordCanvas) embed(im image.Image, x, y, width, height int) error {
	src := im.Bounds()
	factor := min(float64(width)/float64(src.Dx()), float64(height)/float64(src.Dy()))
	w, h := max(1, int(float64(src.Dx())*factor)), max(1, int(float64(src.Dy())*factor))
	x += (width - w) / 2
	y += (height - h) / 2
	pix := image.NewRGBA(image.Rect(0, 0, w, h))
	draw.CatmullRom.Scale(pix, pix.Bounds(), im, src, draw.Src, nil)
	draw.Draw(c.image, image.Rect(x, y, x+w, y+h), pix, image.Point{}, draw.Over)
	var buf bytes.Buffer
	encoder := png.Encoder{CompressionLevel: png.BestSpeed}
	if e := encoder.Encode(&buf, pix); e != nil {
		return e
	}
	fmt.Fprintf(&c.svg, `<image x="%d" y="%d" width="%d" height="%d" xlink:href="data:image/png;base64,%s"/>`, x, y, w, h, base64.StdEncoding.EncodeToString(buf.Bytes()))
	return nil
}
func (l *Library) originalView(v *PersonalRevision) (image.Image, error) {
	base := v.Input.Base
	if v.Geometry != nil {
		return composeScene(v.Geometry, v.Input.Style).render(1240), nil
	}
	if base == "" {
		return nil, nil
	}
	visual, step, _ := strings.Cut(base, "@")
	if a := l.asset[visual]; a != nil {
		n, _ := strconv.Atoi(step)
		return l.frameImage(a, n)
	}
	p := l.page[v.Source]
	uri, e := l.pageData(p)
	if e != nil {
		return nil, e
	}
	im, e := webp.Decode(base64.NewDecoder(base64.StdEncoding, strings.NewReader(strings.TrimPrefix(uri, "data:image/webp;base64,"))))
	if e != nil {
		return nil, e
	}
	fullRangeWebP(im)
	box := im.Bounds()
	if f := l.figure[base]; f != nil {
		r := f.Crop
		pos := func(n, d int) int { return (n*d + 500) / 1000 }
		box = image.Rect(pos(r[0], box.Dx()), pos(r[1], box.Dy()), pos(r[0]+r[2], box.Dx()), pos(r[1]+r[3], box.Dy()))
	}
	crop := image.NewRGBA(image.Rect(0, 0, box.Dx(), box.Dy()))
	draw.Draw(crop, crop.Bounds(), im, box.Min, draw.Src)
	if l.Books[p.Book-1].Periodic == p.PDF {
		return rotatePage(crop), nil
	}
	return crop, nil
}

type lessonBlock struct{ label, content string }

func (c *recordCanvas) explain(blocks []lessonBlock, style Appearance, x, y, w, h int, center bool) error {
	size := 46 * style.Size / 100
	lines := make([][]string, len(blocks))
	height := 0
	for ; size >= 21; size-- {
		height = 0
		for i, blk := range blocks {
			lines[i] = c.wrap(blk.content, w, size, 0)
			height += size + 15 + len(lines[i])*size*147/100 + size*3/4
		}
		if height <= h {
			break
		}
	}
	if height > h {
		return errors.New("内容太密，请缩短核心解释或把详情放进详细说明")
	}
	top := y + (h-height)/2
	for i, b := range blocks {
		labelSize := min(34, max(22, size*3/4))
		c.line(x, top+size, w, labelSize, 1, b.label, style.Accent, center)
		top += size + 15
		for _, s := range lines[i] {
			c.line(x, top+size, w, size, 0, s, style.Ink, center)
			top += size * 147 / 100
		}
		top += size * 3 / 4
	}
	return nil
}
func (l *Library) drawRevision(v *PersonalRevision, step int, art image.Image) (image.Image, []byte, error) {
	art, e := l.stepPicture(v, step, art)
	if e != nil {
		return nil, nil, e
	}
	s, d := v.Input.Style, v.Input.Content
	c, e := l.pageCanvas(s)
	if e != nil {
		return nil, nil, e
	}
	defer c.close()
	c.scienceWrap = v.DetailedCredit
	pad := c.w / 22
	w := c.w - 2*pad
	source, e := l.revisionStepPage(v, step)
	if e != nil {
		return nil, nil, e
	}
	credit := v.Input.Evidence[0].Title
	if v.Input.Base != "" {
		credit = caption(l.page[source], l.Books)
		stepNumber := step
		vis, n, step := strings.Cut(v.Input.Base, "@")
		if a := l.asset[vis]; a != nil {
			credit += "　·　教学演示「" + a.Name + "」"
			if sel := l.stepSelection(v, stepNumber); sel > 0 {
				credit += " 第 " + strconv.Itoa(sel) + " 步"
			} else if step && art != nil {
				credit += " 第 " + n + " 步"
			}
		} else if f := l.figure[v.Input.Base]; f != nil {
			credit += "　·　" + f.Name
		}
	}
	if v.Geometry != nil {
		credit = fmt.Sprintf("PubChem CID %d　·　%s　·　%s　·　三维计算构象", v.Geometry.CID, v.Geometry.Name, numberStyle(v.Geometry.Formula, "0123456789", subDigits))
	}
	eyebrow := "个人资料　/　" + d.Group
	if step > 0 {
		eyebrow += fmt.Sprintf("　·　第 %d 步", step)
	}
	c.box(pad, 51, 58, 9, s.Accent)
	c.line(pad+78, 68, w*69/100, 30, 1, eyebrow, s.Accent, false)
	mark := "关联　" + l.page[source].Location
	if len(l.citedPages(v)) == 0 {
		mark = "拓展资料"
	}
	markWidth := c.measure(mark, 23, 0)
	if markWidth > w*30/100 {
		mark = "关联　" + source
		markWidth = c.measure(mark, 23, 0)
	}
	c.text(c.w-pad-markWidth, 67, mark, 23, 0, s.Ink)
	center := s.Layout == "center"
	c.line(pad, 171, w, 78*s.Size/100, 1, d.Title, s.Ink, center)
	c.box(pad, 212, w, 3, s.Accent)
	top := 240
	bottom := c.h - 134
	b := []lessonBlock{{"核心解释", d.Summary}, {"适用条件", d.Scope}}
	var equation string
	if step > 0 {
		if step <= len(v.Checks) {
			equation = v.Checks[step-1].Display
			b = []lessonBlock{{"反应条件", d.Reactions[step-1].Condition}, {"适用范围", d.Scope}}
		} else if j := step - 1 - len(v.Checks); j < len(d.Panels) {
			item := d.Panels[j]
			b = []lessonBlock{{item.Heading, item.Text}, {"适用范围", d.Scope}}
		} else {
			return nil, nil, errors.New("分步位置超出个人资料范围")
		}
	} else if art == nil && len(v.Checks) == 1 {
		equation = v.Checks[0].Display
		b = append(b[:1], lessonBlock{"反应条件与范围", d.Reactions[0].Condition + "　" + d.Scope})
	}
	if equation != "" {
		c.line(pad, top+112, w, 83*s.Size/100, 1, equation, s.Ink, true)
		top += 162
	}
	x, tw := pad, w
	h := bottom - top
	if art != nil {
		stacked := center || s.Layout == "stack"
		var fw, fh, fx int
		if stacked {
			fw = w
			fh = h * 54 / 100
			fx = pad
		} else {
			fw = w * 55 / 100
			fh = h
			fx = pad
			tw = w - fw - 62
			if s.Layout == "right" {
				x = pad + fw + 62
			} else {
				fx = pad + tw + 62
			}
		}
		c.box(fx, top, fw, fh, "#ffffff")
		if e = c.embed(art, fx+18, top+20, fw-36, fh-40); e != nil {
			return nil, nil, e
		}
		if stacked {
			top += fh + 20
			h = bottom - top
		}
	} else {
		tw = w * 89 / 100
		if center {
			x = pad + (w-tw)/2
		}
	}
	if e = c.explain(b, s, x, top, tw, h, center); e != nil {
		return nil, nil, e
	}
	c.box(pad, c.h-99, w, 2, s.Accent)
	if v.DetailedCredit {
		label := "资料　"
		if v.Input.Base != "" {
			label = "底稿关联　"
		} else if v.Geometry != nil {
			label = "构象来源　"
		}
		c.line(pad, c.h-60, w, 23, 0, label+credit, s.Ink, false)
		summary := l.creditList(v)
		if c.measure(summary, 18, 0) > w {
			summary = "查阅　" + strings.Join(l.citedPages(v), "、") + "　·　完整依据见个人稿"
		}
		c.line(pad, c.h-25, w, 23, 0, summary, s.Ink, false)
	} else {
		// Keep output of older signed-off versions consistent with their snapshots.
		c.line(pad, c.h-47, w, 24, 0, "依据　"+credit, s.Ink, false)
	}
	if c.trouble != nil {
		return nil, nil, c.trouble
	}
	c.svg.WriteString("</svg>")
	return c.image, []byte(c.svg.String()), nil
}

// A model's curriculum link may point at an example experiment. Do not make
// that page appear to be the sole source of the numerical values in the text.
func (l *Library) creditList(v *PersonalRevision) string {
	type pages struct{ paper, pdf []int }
	groups := make([]pages, len(l.Books))
	for _, id := range l.citedPages(v) {
		p := l.page[id]
		group := &groups[p.Book-1]
		if p.Paper > 0 {
			group.paper = append(group.paper, p.Paper)
		} else {
			group.pdf = append(group.pdf, p.PDF)
		}
	}
	var sources []string
	list := func(ns []int) string {
		sort.Ints(ns)
		parts := make([]string, len(ns))
		for i, n := range ns {
			parts[i] = strconv.Itoa(n)
		}
		return strings.Join(parts, "、") + " 页"
	}
	for i, g := range groups {
		var refs []string
		if len(g.paper) > 0 {
			refs = append(refs, "第 "+list(g.paper))
		}
		if len(g.pdf) > 0 {
			refs = append(refs, "PDF 第 "+list(g.pdf))
		}
		if len(refs) > 0 {
			sources = append(sources, l.Books[i].Short+" "+strings.Join(refs, "，"))
		}
	}
	others := 0
	for _, e := range v.Input.Evidence {
		if l.page[e.Ref] == nil && l.figure[e.Ref] == nil {
			others++
		}
	}
	if others > 0 {
		sources = append(sources, fmt.Sprintf("公开资料 %d 项", others))
	}
	return "查阅　" + strings.Join(sources, "　·　")
}
