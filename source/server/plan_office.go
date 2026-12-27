package main

import (
	"archive/zip"
	"bytes"
	"encoding/xml"
	"errors"
	"fmt"
	"io"
	"path"
	"strings"
)

type officeParts struct {
	parts    map[string]*zip.File
	left     uint64
	pictures []planPicture
}

func newParts(b []byte) (*officeParts, error) {
	z, e := zip.NewReader(bytes.NewReader(b), int64(len(b)))
	if e != nil || len(z.File) > 10000 {
		return nil, errors.New("无法读取 Office 文档，请检查是否为加密、损坏或过大的文件")
	}
	o := &officeParts{parts: make(map[string]*zip.File), left: 24 << 20}
	for _, f := range z.File {
		if !strings.HasSuffix(f.Name, ".xml") && !strings.HasSuffix(f.Name, ".rels") && !strings.HasPrefix(f.Name, "word/media/") && !strings.HasPrefix(f.Name, "ppt/media/") {
			continue
		}
		if _, ok := o.parts[f.Name]; ok {
			return nil, errors.New("文档中有重复的结构文件")
		}
		o.parts[f.Name] = f
	}
	return o, nil
}
func (o *officeParts) tokens(name string, fn func(xml.Token)) error {
	f := o.parts[name]
	if f == nil {
		return fmt.Errorf("文档缺少正文或目录 %s", name)
	}
	if f.UncompressedSize64 > o.left || f.UncompressedSize64 > 12<<20 {
		return errors.New("正文数据过大，请分段导出教案")
	}
	o.left -= f.UncompressedSize64
	r, e := f.Open()
	if e != nil {
		return e
	}
	defer r.Close()
	dec := xml.NewDecoder(io.LimitReader(r, int64(f.UncompressedSize64)+1))
	for {
		t, e := dec.Token()
		if e == io.EOF {
			break
		}
		if e != nil {
			return e
		}
		fn(t)
	}
	return nil
}

// XML text runs retain tabs and paragraph boundaries. Never resolve an
// external relationship, execute a macro, or extract the archive on disk.
func (o *officeParts) text(name string, notes bool, page int, rels map[string]relationship) (string, error) {
	var b strings.Builder
	capture, skip := false, false
	base, sign := "", ""
	cell, pic := 0, 0
	var scripts []string
	err := o.tokens(name, func(tok xml.Token) {
		switch t := tok.(type) {
		case xml.StartElement:
			switch t.Name.Local {
			case "tc":
				cell++
			case "sub":
				scripts = append(scripts, "subscript")
			case "sup":
				scripts = append(scripts, "superscript")
			case "num", "den":
				if strings.Contains(t.Name.Space, "math") {
					b.WriteString("(")
				}
			case "blip", "imagedata":
				if !skip {
					for _, a := range t.Attr {
						if a.Name.Local == "embed" || a.Name.Local == "link" || t.Name.Local == "imagedata" && a.Name.Local == "id" {
							pic++
							o.markImage(&b, rels[a.Value], page, notes, pic)
							break
						}
					}
				}
			case "ph":
				if notes {
					for _, a := range t.Attr {
						if a.Name.Local == "type" && a.Value != "body" {
							skip = true
						}
					}
				}
			case "vertAlign":
				for _, a := range t.Attr {
					if a.Name.Local == "val" {
						base = a.Value
					}
				}
			case "rPr":
				for _, a := range t.Attr {
					if a.Name.Local == "baseline" {
						if strings.HasPrefix(a.Value, "-") {
							base = "subscript"
						} else if a.Value != "0" {
							base = "superscript"
						}
					}
				}
			case "t":
				capture = true
			case "br", "cr":
				b.WriteString("\n")
			case "tab":
				b.WriteString("\t")
			}
		case xml.CharData:
			if capture && !skip {
				s := string(t)
				style := base
				if style == "" && len(scripts) > 0 {
					style = scripts[len(scripts)-1]
				}
				switch style {
				case "subscript":
					sign = "₀₁₂₃₄₅₆₇₈₉₊₋"
				case "superscript":
					sign = "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻"
				default:
					sign = ""
				}
				if sign != "" {
					s = strings.Map(func(r rune) rune {
						if i := strings.IndexRune("0123456789+-", r); i >= 0 {
							return []rune(sign)[i]
						}
						return r
					}, s)
				}
				b.WriteString(s)
			}
		case xml.EndElement:
			switch t.Name.Local {
			case "t":
				capture = false
			case "sub", "sup":
				if len(scripts) > 0 {
					scripts = scripts[:len(scripts)-1]
				}
			case "num":
				if strings.Contains(t.Name.Space, "math") {
					b.WriteString(")/")
				}
			case "den":
				if strings.Contains(t.Name.Space, "math") {
					b.WriteString(")")
				}
			case "p":
				if cell > 0 {
					b.WriteString(" ")
				} else {
					b.WriteString("\n")
				}
			case "tr":
				b.WriteString("\n")
			case "tc":
				if cell > 0 {
					cell--
				}
				b.WriteString("\t")
			case "r":
				base = ""
			case "sp":
				skip = false
			}
		}
	})
	return strings.TrimSpace(strings.ReplaceAll(strings.ReplaceAll(b.String(), " \t", "\t"), "\t\n", "\n")), err
}

type relationship struct{ target, kind string }

func (o *officeParts) links(file string) (map[string]relationship, error) {
	rels := make(map[string]relationship)
	name := path.Join(path.Dir(file), "_rels", path.Base(file)+".rels")
	if o.parts[name] == nil {
		return rels, nil
	}
	e := o.tokens(name, func(t xml.Token) {
		s, ok := t.(xml.StartElement)
		if !ok || s.Name.Local != "Relationship" {
			return
		}
		var id, kind, target string
		for _, a := range s.Attr {
			switch a.Name.Local {
			case "Id":
				id = a.Value
			case "Type":
				kind = path.Base(a.Value)
			case "Target":
				target = a.Value
			case "TargetMode":
				if a.Value == "External" {
					return
				}
			}
		}
		if strings.HasPrefix(target, "/") {
			target = path.Clean(strings.TrimPrefix(target, "/"))
		} else {
			target = path.Join(path.Dir(file), target)
		}
		if id != "" && (strings.HasPrefix(target, "ppt/") || strings.HasPrefix(target, "word/")) {
			rels[id] = relationship{target, kind}
		}
	})
	return rels, e
}

func (o *officeParts) slides(index int) (planText, error) {
	const main = "ppt/presentation.xml"
	out := planText{Notice: "按放映次序提取幻灯片文本与讲者备注。动画、图形、复杂公式及部分表格排版可能缺失。若需检查原貌，请用导出的 PDF。"}
	rels, e := o.links(main)
	if e != nil {
		return out, e
	}
	names := []string{}
	e = o.tokens(main, func(tok xml.Token) {
		t, ok := tok.(xml.StartElement)
		if !ok || t.Name.Local != "sldId" {
			return
		}
		name := ""
		for _, a := range t.Attr {
			if a.Name.Local == "id" && a.Name.Space != "" && rels[a.Value].kind == "slide" {
				name = rels[a.Value].target
			}
		}
		names = append(names, name)
	})
	if e != nil {
		return out, e
	}
	if len(names) == 0 || len(names) > 300 {
		return out, errors.New("PPTX 需包含 1 至 300 张幻灯片")
	}
	out.Pages = len(names)
	if index > len(names) {
		return out, fmt.Errorf("课件只有 %d 张幻灯片", len(names))
	}
	var result strings.Builder
	for i, name := range names {
		if index > 0 && i+1 != index {
			continue
		}
		if !strings.HasPrefix(name, "ppt/slides/") {
			return out, fmt.Errorf("第 %d 张幻灯片位置缺失", i+1)
		}
		links, e := o.links(name)
		if e != nil {
			return out, e
		}
		s, e := o.text(name, false, i+1, links)
		if e != nil {
			return out, e
		}
		for _, rel := range links {
			if rel.kind == "notesSlide" && strings.HasPrefix(rel.target, "ppt/notesSlides/") {
				lnk, err := o.links(rel.target)
				if err != nil {
					return out, err
				}
				note, e := o.text(rel.target, true, i+1, lnk)
				if e != nil {
					return out, e
				}
				if note != "" {
					s += "\n【讲者备注】\n" + note
				}
			}
		}
		if s == "" {
			s = "此页未提取到文字，可能含图片。"
		}
		fmt.Fprintf(&result, "【幻灯片 %d】\n%s\n\n", i+1, s)
	}
	out.Text = result.String()
	return out, nil
}
