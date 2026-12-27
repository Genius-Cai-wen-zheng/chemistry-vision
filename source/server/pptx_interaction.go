package main

import (
	"bytes"
	"encoding/xml"
	"errors"
	"fmt"
	"strings"
)

// Restrict actions to deck pages or verified offline exports. A button can contain the
// teacher's text, accessibility metadata, custom geometry and unknown effects.
type pptxJumpJob struct {
	PPTXJump
	index int
}
type pptxLinked struct {
	PPTXJump
	ShapeID uint32 `json:"shapeId"`
}

func (s *pptxSlideLinks) jump(page int) string {
	id := s.ref(nsR+"/slide", s.slides[page-1])
	return fmt.Sprintf(`<a:hlinkClick xmlns:a="%s" xmlns:r="%s" r:id="%s" action="ppaction://hlinksldjump"/>`, nsA, nsR, id)
}

type pptxButton struct {
	id         uint32
	name       string
	start, end int
	invalid    bool
}

func pptxButtons(data []byte) (map[string]*pptxButton, error) {
	var b *pptxButton
	buttons := map[string]*pptxButton{}
	controlled := map[uint32]bool{}
	_, err := pptxWalk(data, func(a []xml.Name, tok xml.Token, start, end int) error {
		switch t := tok.(type) {
		case xml.StartElement:
			if pptxIs(t.Name, nsP, "spTgt") {
				controlled[uint32(pptxNum(t, "spid"))] = true
			}
			if pptxChain(a, "sld", "cSld", "spTree") && (pptxIs(t.Name, nsP, "sp") || pptxIs(t.Name, nsP, "pic")) {
				b = &pptxButton{}
			}
			if b == nil {
				return nil
			}
			if pptxIs(t.Name, nsP, "cNvPr") && (pptxChain(a, "sld", "cSld", "spTree", "sp", "nvSpPr") || pptxChain(a, "sld", "cSld", "spTree", "pic", "nvPicPr")) {
				hidden := pptxAttr(t, "", "hidden")
				if b.start != 0 || hidden == "1" || hidden == "true" {
					b.invalid = true
				}
				b.id = uint32(pptxNum(t, "id"))
				b.name = pptxAttr(t, "", "name")
				b.start, b.end = start, end
			}
			switch t.Name.Local {
			case "hlinkClick", "hlinkHover", "hlinkMouseOver", "videoFile", "audioFile", "wavAudioFile", "media", "oleObj", "contentPart", "AlternateContent", "graphic", "ph":
				b.invalid = true
			}
		case xml.EndElement:
			if b != nil && pptxChain(a, "sld", "cSld", "spTree") {
				buttons[b.name] = b
				b = nil
			}
		}
		return nil
	})
	if err != nil {
		return nil, err
	}
	for _, b := range buttons {
		if controlled[b.id] {
			b.invalid = true
		}
	}
	return buttons, nil
}

func (s *pptxSlide) jumpPatches(data []byte, jobs []pptxJob, jumps []pptxJumpJob, links *pptxSlideLinks, out *insertReport) ([]pptxPatch, error) {
	if len(jumps) == 0 {
		return nil, nil
	}
	buttons, err := pptxButtons(data)
	if err != nil {
		return nil, err
	}
	for _, p := range jobs {
		delete(buttons, p.ShapeName)
	}
	var patches []pptxPatch
	for _, j := range jumps {
		b := buttons[j.ShapeName]
		if b == nil || b.invalid || b.id == 0 || s.ids[b.id] != 1 || s.names[j.ShapeName] != 1 {
			return nil, fmt.Errorf("jumps 第 %d 项需要一个独立、同页唯一且没有既有动作的文字按钮、形状或普通图像。正在替换的素材请直接设置 jumpToSlide", j.index+1)
		}
		delete(buttons, j.ShapeName)
		var click string
		if j.OpenHTML != "" {
			click = fmt.Sprintf(`<a:hlinkClick xmlns:a="%s" xmlns:r="%s" r:id="%s" tooltip="打开同目录的离线演示"/>`, nsA, nsR, links.ref(nsR+"/hyperlink", j.OpenHTML))
		} else {
			click = links.jump(j.JumpToSlide)
		}
		// hlinkClick is the first child of cNvPr, preceding any extLst.
		// Preserve even local xmlns mappings when expanding an empty tag.
		tag := data[b.start:b.end]
		if bytes.HasSuffix(tag, []byte("/>")) {
			x := pptxXML{data: tag, close: len(tag), selfClosing: true}
			patches = append(patches, pptxPatch{b.start, b.end, string(x.appendXML(click))})
		} else {
			patches = append(patches, pptxPatch{b.end, b.end, click})
		}
		out.Linked[j.index] = pptxLinked{j.PPTXJump, b.id}
	}
	return patches, nil
}

// One standard PowerPoint Appear entrance per advance in the main sequence.
// Keep the original deck's timelines off limits. The media nodes of videos
// added in the same call are siblings of the sequence, not entrance steps.
func (s *pptxSlide) entrances(ids []uint32) (string, error) {
	if len(ids) == 0 {
		return "", nil
	}
	if s.timing {
		return "", errors.New("此页已有动画，请在无动画的页面设置 revealOnClick，或移除本次单击出现选项以保留原时间线")
	}
	next := func() uint32 { return pptxNextID(s.timeIDs) }
	var seq strings.Builder
	fmt.Fprintf(&seq, `<p:seq concurrent="1" nextAc="seek"><p:cTn id="%d" dur="indefinite" nodeType="mainSeq"><p:childTnLst>`, next())
	for _, id := range ids {
		fmt.Fprintf(&seq, `<p:par><p:cTn id="%d" fill="hold"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst><p:childTnLst>`, next())
		fmt.Fprintf(&seq, `<p:par><p:cTn id="%d" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>`, next())
		fmt.Fprintf(&seq, `<p:par><p:cTn id="%d" presetID="1" presetClass="entr" presetSubtype="0" fill="hold" nodeType="clickEffect"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>`, next())
		fmt.Fprintf(&seq, `<p:set><p:cBhvr><p:cTn id="%d" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn><p:tgtEl><p:spTgt spid="%d"/></p:tgtEl><p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr><p:to><p:strVal val="visible"/></p:to></p:set>`, next(), id)
		seq.WriteString(strings.Repeat(`</p:childTnLst></p:cTn></p:par>`, 3))
	}
	seq.WriteString(`</p:childTnLst></p:cTn><p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst><p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq>`)
	return seq.String(), nil
}
