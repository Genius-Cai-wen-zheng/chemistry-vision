package main

import (
	"bytes"
	"encoding/xml"
	"errors"
	"fmt"
	"math"
	"net/url"
	"path"
	"slices"
	"strconv"
	"strings"
)

const (
	pptxNamespaces = `xmlns:p="` + nsP + `" xmlns:a="` + nsA + `" xmlns:r="` + nsR + `"`
	pptxRect       = `<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>`
)

type pptxPatch struct {
	start, end int
	value      string
}
type pptxAnchor struct {
	start, end int
	id         uint32
	name       string
	box        [4]int64
	invalid    bool
	rect       bool
}
type pptxSlide struct {
	shapeAt, timingAt, videoAt int
	timing, hidden             bool
	ids, timeIDs               map[uint32]int
	names                      map[string]int
	anchors                    map[string]*pptxAnchor
}

func pptxTransformed(t xml.StartElement) bool {
	for _, key := range []string{"rot", "flipH", "flipV"} {
		val := pptxAttr(t, "", key)
		if val != "" && val != "0" && val != "false" {
			return true
		}
	}
	return false
}
func (a *pptxAnchor) inspect(parents []xml.Name, t xml.StartElement) {
	if pptxChain(parents, "sld", "cSld", "spTree", "sp", "nvSpPr") && pptxIs(t.Name, nsP, "cNvPr") {
		a.id = uint32(pptxNum(t, "id"))
		a.name = pptxAttr(t, "", "name")
	}
	// Never replace a real teaching object, text, a group, a picture or a
	// placeholder relying on inherited dimensions.
	switch t.Name.Local {
	case "custGeom", "blip", "hlinkClick", "hlinkHover", "fld", "contentPart", "AlternateContent", "graphic", "oleObj", "videoFile", "audioFile":
		a.invalid = true
	case "prstGeom":
		if !pptxIs(t.Name, nsA, "prstGeom") || pptxAttr(t, "", "prst") != "rect" {
			a.invalid = true
		} else {
			a.rect = true
		}
	case "xfrm":
		if pptxTransformed(t) {
			a.invalid = true
		}
	}
	if len(parents) == 6 && pptxIs(parents[4], nsP, "spPr") && pptxIs(parents[5], nsA, "xfrm") {
		if pptxIs(t.Name, nsA, "off") {
			a.box[0], a.box[1] = pptxNum(t, "x"), pptxNum(t, "y")
		}
		if pptxIs(t.Name, nsA, "ext") {
			a.box[2], a.box[3] = pptxNum(t, "cx"), pptxNum(t, "cy")
		}
	}
}

func pptxScanSlide(data []byte) (*pptxSlide, error) {
	s := &pptxSlide{ids: map[uint32]int{}, timeIDs: map[uint32]int{}, names: map[string]int{}, anchors: map[string]*pptxAnchor{}}
	var shape *pptxAnchor
	var trees int
	var canvas, child [4]int64
	_, e := pptxWalk(data, func(a []xml.Name, tok xml.Token, start, end int) error {
		switch t := tok.(type) {
		case xml.StartElement:
			if len(a) == 0 {
				v := pptxAttr(t, "", "show")
				s.hidden = v == "0" || v == "false"
			}
			if pptxIs(t.Name, nsP, "cNvPr") || pptxIs(t.Name, nsP, "cTn") {
				id := pptxNum(t, "id")
				if id < 0 || id > math.MaxUint32 {
					return pptxMalformed
				}
				if t.Name.Local == "cTn" {
					s.timeIDs[uint32(id)]++
				} else {
					s.ids[uint32(id)]++
					s.names[pptxAttr(t, "", "name")]++
				}
			}
			if pptxChain(a, "sld") {
				if pptxIs(t.Name, nsP, "extLst") {
					s.timingAt = start
				}
			}
			if pptxIs(t.Name, nsP, "timing") {
				s.timing = true
			}
			if pptxChain(a, "sld", "cSld", "spTree") {
				if pptxIs(t.Name, nsP, "extLst") {
					s.shapeAt = start
				}
				if pptxIs(t.Name, nsP, "sp") {
					shape = &pptxAnchor{start: start, box: [4]int64{-1, -1, 0, 0}}
				}
			}
			if pptxChain(a, "sld", "cSld", "spTree", "grpSpPr") && pptxIs(t.Name, nsA, "xfrm") && pptxTransformed(t) {
				return errors.New("页面整体经过旋转或翻转，无法按原页定位")
			}
			if len(a) == 5 && pptxChain(a[:4], "sld", "cSld", "spTree", "grpSpPr") && pptxIs(a[4], nsA, "xfrm") {
				switch t.Name.Local {
				case "off":
					canvas[0], canvas[1] = pptxNum(t, "x"), pptxNum(t, "y")
				case "ext":
					canvas[2], canvas[3] = pptxNum(t, "cx"), pptxNum(t, "cy")
				case "chOff":
					child[0], child[1] = pptxNum(t, "x"), pptxNum(t, "y")
				case "chExt":
					child[2], child[3] = pptxNum(t, "cx"), pptxNum(t, "cy")
				}
			}
			if shape != nil {
				shape.inspect(a, t)
			}
		case xml.CharData:
			if shape != nil && len(bytes.TrimSpace(t)) > 0 {
				shape.invalid = true
			}
		case xml.EndElement:
			if shape != nil && pptxChain(a, "sld", "cSld", "spTree") && pptxIs(t.Name, nsP, "sp") {
				shape.end = end
				s.anchors[shape.name] = shape
				shape = nil
			}
			if pptxChain(a, "sld", "cSld") && pptxIs(t.Name, nsP, "spTree") {
				trees++
				if start == end {
					return pptxMalformed
				}
				if s.shapeAt == 0 {
					s.shapeAt = start
				}
			}
			if len(a) == 0 && s.timingAt == 0 {
				s.timingAt = start
			}
			if pptxChain(a, "sld", "timing", "tnLst", "par", "cTn") && pptxIs(t.Name, nsP, "childTnLst") && s.videoAt == 0 && start != end {
				s.videoAt = start
			}
		}
		return nil
	})
	if e != nil {
		return nil, e
	}
	if trees != 1 || s.shapeAt == 0 {
		return nil, pptxMalformed
	}
	if canvas != child {
		return nil, errors.New("页面整体坐标已缩放，无法可靠定位，请恢复原始幻灯片坐标")
	}
	return s, nil
}

func pptxNextID(used map[uint32]int) uint32 {
	for id := uint32(1); ; id++ {
		if used[id] == 0 {
			used[id]++
			return id
		}
	}
}

func (s *pptxSlide) frame(j pptxJob, sz [2]int64) (pptxPatch, [4]int64, uint32, error) {
	patch := pptxPatch{s.shapeAt, s.shapeAt, ""}
	var box [4]int64
	var id uint32
	if j.ShapeName != "" {
		a := s.anchors[j.ShapeName]
		if a == nil || a.invalid || !a.rect || s.names[j.ShapeName] != 1 || s.ids[a.id] != 1 || a.id == 0 {
			return patch, box, 0, errors.New("未找到唯一的指定空白矩形，请核对对象名、文字、分组和旋转状态")
		}
		delete(s.anchors, j.ShapeName)
		patch.start, patch.end = a.start, a.end
		box, id = a.box, a.id
	} else {
		x := func(v float64) int64 { return int64(math.Round(v * float64(sz[0]) / 1000)) }
		y := func(v float64) int64 { return int64(math.Round(v * float64(sz[1]) / 1000)) }
		box = [4]int64{x(j.Left), y(j.Top), x(j.Left+j.Width) - x(j.Left), y(j.Top+j.Height) - y(j.Top)}
		id = pptxNextID(s.ids)
	}
	if box[0] < 0 || box[1] < 0 || box[2] <= 0 || box[3] <= 0 || box[0] > sz[0]-box[2] || box[1] > sz[1]-box[3] {
		return patch, box, 0, errors.New("占位矩形缺少明确的页面内位置或尺寸太小")
	}
	// Contain, never crop. Round each dimension only once at EMU resolution.
	w, h := float64(j.asset.width), float64(j.asset.height)
	scale := min(float64(box[2])/w, float64(box[3])/h)
	cx, cy := max(1, int64(math.Round(w*scale))), max(1, int64(math.Round(h*scale)))
	f := [4]int64{box[0] + (box[2]-cx)/2, box[1] + (box[3]-cy)/2, cx, cy}
	return patch, f, id, nil
}

type pptxSlideLinks struct {
	slides []string
	taken  map[string]relationship
	added  map[relationship]string
	next   int
	body   strings.Builder
}

func (s *pptxSlideLinks) ref(kind, target string) string {
	mode := ""
	if kind == nsR+"/hyperlink" {
		mode = ` TargetMode="External"`
	} else if kind == nsR+"/slide" {
		target = url.PathEscape(path.Base(target))
	} else {
		target = "../media/" + path.Base(target)
	}
	r := relationship{target: target, kind: kind}
	if id := s.added[r]; id != "" {
		return id
	}
	var id string
	for {
		s.next++
		id = "rId" + strconv.Itoa(s.next)
		if _, ok := s.taken[id]; !ok {
			break
		}
	}
	s.added[r] = id
	fmt.Fprintf(&s.body, `<Relationship xmlns="%s" Id="%s" Type="%s" Target="%s"%s/>`, nsPKG, id, kind, pptxEscape(target), mode)
	return id
}

func pptxTransform(r [4]int64) string {
	return fmt.Sprintf(`<a:off x="%d" y="%d"/><a:ext cx="%d" cy="%d"/>`, r[0], r[1], r[2], r[3])
}
func (j pptxJob) object(s *pptxSlideLinks, r [4]int64, id uint32) string {
	a := j.asset
	poster := s.ref(nsR+"/image", a.preview)
	control, media, blipExt := "", "", ""
	if j.JumpToSlide != 0 {
		control = s.jump(j.JumpToSlide)
	}
	switch a.kind {
	case "svg":
		// [MS-ODRAWXML] 2.26. The ordinary PNG blip is the fallback.
		blipExt = fmt.Sprintf(`<a:extLst><a:ext uri="{96DAC541-7B7A-43D3-8B79-37D633B846F1}"><asvg:svgBlip xmlns:asvg="%s" r:embed="%s"/></a:ext></a:extLst>`, nsSVG, s.ref(nsR+"/image", a.resource))
	case "html":
		control = fmt.Sprintf(`<a:hlinkClick r:id="%s" tooltip="打开同目录的离线演示"/>`, s.ref(nsR+"/hyperlink", a.resource))
	case "mp4":
		// [MS-PPTX] 2.2.4 and 3.2: both links are INTERNAL and address the
		// same movie. Older viewers can still draw the embedded poster.
		// Office 2010 requires the id attribute for this built-in action.
		// Its value is empty: the MP4 is addressed by the two links below,
		// not by a hyperlink. Also exercised with the Open XML SDK.
		control = `<a:hlinkClick r:id="" action="ppaction://media"/>`
		media = fmt.Sprintf(`<a:videoFile r:link="%s"/><p:extLst><p:ext uri="{DAA4B4D4-6D71-4841-9C94-3DE7FCFB9230}"><p14:media xmlns:p14="%s" r:embed="%s"/></p:ext></p:extLst>`, s.ref(nsR+"/video", a.resource), nsP14, s.ref(relMedia, a.resource))
		blipExt = `<a:extLst><a:ext uri="{28A0092B-C50C-407E-A947-70E740481C1C}"><a14:useLocalDpi val="0"/></a:ext></a:extLst>`
	}
	alt, name := j.Alt, j.ShapeName
	if alt == "" {
		alt = a.caption
	}
	if name == "" {
		name = fmt.Sprintf("化学视界 %d %s", id, excerpt(a.caption, 70))
	}
	nonVisual := func(action string) string {
		return fmt.Sprintf(`<p:cNvPr id="%d" name="%s" descr="%s">%s</p:cNvPr>`, id, pptxEscape(name), pptxEscape(alt), action)
	}
	picture := func(action, content, ext string) string {
		return fmt.Sprintf(`<p:pic %s><p:nvPicPr>%s<p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr>%s</p:nvPr></p:nvPicPr><p:blipFill><a:blip r:embed="%s">%s</a:blip><a:stretch><a:fillRect/></a:stretch></p:blipFill><p:spPr><a:xfrm>%s</a:xfrm>%s</p:spPr></p:pic>`, pptxNamespaces, nonVisual(action), content, poster, ext, pptxTransform(r), pptxRect)
	}
	image := picture(control, media, blipExt)
	if a.kind == "glb" {
		return a.model.objectXML(r, nonVisual(control), poster, s.ref(rel3D, a.resource), image)
	}
	if a.kind == "mp4" {
		// Keep a poster visible to readers without Office 2010 video and
		// local-DPI support, including static PDF conversion in Impress.
		return fmt.Sprintf(`<mc:AlternateContent xmlns:mc="%s"><mc:Choice xmlns:p14="%s" xmlns:a14="%s" Requires="p14 a14">%s</mc:Choice><mc:Fallback>%s</mc:Fallback></mc:AlternateContent>`, nsMC, nsP14, nsA14, image, picture("", "", ""))
	}
	return image
}

func (d *pptxPackage) editSlide(number int, name string, jobs []pptxJob, jumps []pptxJumpJob, out *insertReport) error {
	data := d.xml[name].data
	s, e := pptxScanSlide(data)
	if e != nil {
		return e
	}
	links := &pptxSlideLinks{slides: d.slides, taken: d.rels[name], added: map[relationship]string{}}
	changes, e := s.jumpPatches(data, jobs, jumps, links, out)
	if e != nil {
		return e
	}
	var video strings.Builder
	var reveals []uint32
	if s.hidden {
		out.Warnings = append(out.Warnings, fmt.Sprintf("第 %d 页在原件中为隐藏页，已保留隐藏状态。", number))
	}
	var rootID uint32
	if !s.timing {
		rootID = pptxNextID(s.timeIDs)
	}
	for _, j := range jobs {
		patch, r, id, e := s.frame(j, d.size)
		if e != nil {
			return fmt.Errorf("第 %d 项：%w", j.index+1, e)
		}
		patch.value = j.object(links, r, id)
		changes = append(changes, patch)
		if j.asset.kind == "mp4" {
			fmt.Fprintf(&video, `<p:video xmlns:p="%s"><p:cMediaNode><p:cTn id="%d" fill="hold" display="0"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst></p:cTn><p:tgtEl><p:spTgt spid="%d"/></p:tgtEl></p:cMediaNode></p:video>`, nsP, pptxNextID(s.timeIDs), id)
		}
		if j.RevealOnClick {
			reveals = append(reveals, id)
		}
		out.Inserted[j.index] = insertedPlacement{Slide: j.Slide, Filename: j.Filename, ShapeID: id, Frame: r, JumpToSlide: j.JumpToSlide, RevealOnClick: j.RevealOnClick}
	}
	sequence, e := s.entrances(reveals)
	if e != nil {
		return e
	}
	if video.Len() > 0 || sequence != "" {
		if !s.timing {
			nodes := fmt.Sprintf(`<p:timing xmlns:p="%s"><p:tnLst><p:par><p:cTn id="%d" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>%s%s</p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>`, nsP, rootID, sequence, video.String())
			changes = append(changes, pptxPatch{s.timingAt, s.timingAt, nodes})
		} else if s.videoAt != 0 {
			changes = append(changes, pptxPatch{s.videoAt, s.videoAt, video.String()})
		} else {
			out.Warnings = append(out.Warnings, fmt.Sprintf("第 %d 页保留原有特殊动画时间线。视频已嵌入，需试播并视情况在 PowerPoint 中设置单击播放。", number))
		}
	}
	// Stable insertion keeps the caller's z-order. Anchor replacements stay
	// in the source object's position, retaining its numeric ID for effects.
	slices.SortStableFunc(changes, func(x, y pptxPatch) int { return x.start - y.start })
	var result bytes.Buffer
	last := 0
	for _, c := range changes {
		if c.start < last || c.end > len(data) {
			return pptxMalformed
		}
		result.Write(data[last:c.start])
		result.WriteString(c.value)
		last = c.end
	}
	result.Write(data[last:])
	d.changed[name] = result.Bytes()
	relFile := pptxRelationshipFile(name)
	if old, ok := d.xml[relFile]; ok {
		d.changed[relFile] = old.appendXML(links.body.String())
	} else {
		d.changed[relFile] = []byte(`<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="` + nsPKG + `">` + links.body.String() + `</Relationships>`)
	}
	return nil
}
