package main

import (
	"bytes"
	"encoding/binary"
	"encoding/xml"
	"errors"
	"fmt"
	"image"
	"image/draw"
	"image/png"
	"math"
	"os"
	"path/filepath"
	"regexp"
	"slices"
	"strconv"
	"strings"
	"unicode"
)

var (
	pptxAssetName    = regexp.MustCompile(`^[A-Za-z0-9_-]{1,96}\.(png|svg|mp4|glb|html)$`)
	pptxHTMLName     = regexp.MustCompile(`^[VU][0-9]{2}\.html$`)
	pptxInvalidMedia = errors.New("素材缺失或与本机资源库不匹配，请重新导出对应素材")
)

type pptxBatchFiles struct {
	library *Library
	root    *os.Root
	pkg     *pptxPackage
	items   []*materialRecord
	loaded  map[string]*pptxMaterial
}
type pptxMaterial struct {
	kind, caption     string
	preview, resource string
	width, height     int
	model             *pptxCamera
}

func (b *pptxBatchFiles) record(name, ext string) (*materialRecord, error) {
	var found *materialRecord
	for _, m := range b.items {
		if m == nil || len(m.Parts) > 8 || len(m.Steps) > 64 {
			return nil, pptxInvalidMedia
		}
		group := append([]*materialRecord{m}, m.Parts...)
		for _, v := range append(group, m.Steps...) {
			if v == nil || v.Files[ext] != name {
				continue
			}
			if found != nil || v.ID == "" || v.Name == "" || len(v.Name) > 2048 || strings.IndexFunc(v.Name, unicode.IsControl) >= 0 {
				return nil, pptxInvalidMedia
			}
			found = v
		}
	}
	if found == nil {
		return nil, errors.New("此文件不在本批次的 materials.json 中，请按 files、parts 或 steps 中的实际文件名选择")
	}
	return found, nil
}

func pptxPNG(raw []byte) (image.Image, error) {
	src := bytes.NewReader(raw)
	c, e := png.DecodeConfig(src)
	if e != nil || c.Width < 1 || c.Height < 1 || c.Width > 4096 || c.Height > 4096 {
		return nil, pptxInvalidMedia
	}
	src.Reset(raw)
	im, e := png.Decode(src)
	if e != nil || src.Len() != 0 {
		return nil, pptxInvalidMedia
	}
	return im, nil
}

func pptxEncode(img image.Image) ([]byte, error) {
	var buf bytes.Buffer
	writer := png.Encoder{CompressionLevel: png.BestSpeed}
	if writer.Encode(&buf, img) != nil {
		return nil, pptxInvalidMedia
	}
	return buf.Bytes(), nil
}

// The manifest organizes files, but must not turn this tool into a general
// local-file launcher. Links and binary media must be actual library exports.
func (b *pptxBatchFiles) verified(m *materialRecord, ext string) ([]byte, error) {
	l := b.library
	if ext == "html" && (!pptxHTMLName.MatchString(m.Files[ext]) || strings.HasPrefix(m.Files[ext], "U") != strings.HasPrefix(m.ID, "CV-")) {
		return nil, pptxInvalidMedia
	}
	if strings.HasPrefix(m.ID, "CV-") {
		return b.verifiedPersonal(m, ext)
	}
	id, suffix, step := strings.Cut(m.ID, "@")
	a := l.asset[id]
	name := m.Files[ext]
	if a == nil || !slices.Contains(a.Formats, ext) || ext == "html" && !pptxHTMLName.MatchString(name) {
		return nil, pptxInvalidMedia
	}
	if step {
		n, e := strconv.Atoi(suffix)
		if e != nil || n < 1 || n > 64 || n > a.StepCount || suffix != strconv.Itoa(n) || ext != "svg" {
			return nil, pptxInvalidMedia
		}
		ext = fmt.Sprintf("s%02d.svg", n)
	}
	raw, e := pptxRead(b.root, name, 96<<20)
	if e != nil {
		return nil, pptxInvalidMedia
	}
	var canonical []byte
	if ext == "html" {
		stage, e := os.ReadFile(filepath.Join(l.root, "data", "stage.html"))
		if e != nil {
			return nil, pptxInvalidMedia
		}
		canonical, e = l.demoHTML(a, stage)
		if e != nil {
			return nil, pptxInvalidMedia
		}
	} else {
		canonical, e = l.materialFile(a, ext)
	}
	if e != nil || !bytes.Equal(raw, canonical) {
		return nil, pptxInvalidMedia
	}
	return raw, nil
}

func (b *pptxBatchFiles) preview(m *materialRecord, kind string) (image.Image, []byte, error) {
	var img image.Image
	var canonical []byte
	if strings.HasPrefix(m.ID, "CV-") {
		var e error
		img, e = b.library.trustedPersonalPreview(m.ID)
		if e != nil {
			return nil, nil, e
		}
		canonical, e = pptxEncode(img)
		if e != nil {
			return nil, nil, e
		}
	} else if kind != "png" {
		id, suffix, step := strings.Cut(m.ID, "@")
		n := 0
		if step {
			n, _ = strconv.Atoi(suffix)
		}
		source := b.library.asset[id]
		if source == nil || n < 0 || n > source.StepCount {
			return nil, nil, pptxInvalidMedia
		}
		var e error
		img, e = b.library.frameImage(source, n)
		if e != nil {
			return nil, nil, pptxInvalidMedia
		}
		canonical, e = pptxEncode(img)
		if e != nil {
			return nil, nil, pptxInvalidMedia
		}
	}
	if name := m.Files["png"]; name != "" {
		if !pptxAssetName.MatchString(name) || !strings.HasSuffix(name, ".png") || strings.TrimSuffix(m.Files[kind], "."+kind)+".png" != name {
			return nil, nil, pptxInvalidMedia
		}
		raw, e := pptxRead(b.root, name, 32<<20)
		if e != nil {
			return nil, nil, pptxInvalidMedia
		}
		if m.PNGDigest != "" && valueDigest(raw) != m.PNGDigest {
			return nil, nil, pptxInvalidMedia
		}
		// A stale or swapped same-size preview can teach a different fact
		// when a classroom device follows the compatibility branch.
		if canonical != nil {
			if !bytes.Equal(raw, canonical) || img.Bounds().Dx() != m.Width || img.Bounds().Dy() != m.Height {
				return nil, nil, pptxInvalidMedia
			}
			return img, raw, nil
		}
		im, e := pptxPNG(raw)
		if e != nil || im.Bounds().Dx() != m.Width || im.Bounds().Dy() != m.Height {
			return nil, nil, pptxInvalidMedia
		}
		return im, raw, nil
	}
	// The teacher may have exported only GLB, MP4 or HTML. Derive the
	// fallback from the matching library preview without adding batch files.
	if kind == "png" || canonical == nil {
		return nil, nil, pptxInvalidMedia
	}
	return img, canonical, nil
}

func (b *pptxBatchFiles) load(name string) (*pptxMaterial, error) {
	if a := b.loaded[name]; a != nil {
		return a, nil
	}
	kind := strings.TrimPrefix(filepath.Ext(name), ".")
	m, e := b.record(name, kind)
	if e != nil {
		return nil, e
	}
	a := &pptxMaterial{kind: kind, caption: m.Name}
	var payload []byte
	if kind != "png" {
		payload, e = b.verified(m, kind)
		if e != nil {
			return nil, e
		}
	}
	im, preview, e := b.preview(m, kind)
	if e != nil {
		return nil, e
	}
	a.width, a.height = im.Bounds().Dx(), im.Bounds().Dy()
	previewKey := strings.TrimSuffix(name, "."+kind) + ".png"
	switch kind {
	case "glb":
		a.model, e = pptxFraming(payload, a.width, a.height)
		if e != nil {
			return nil, e
		}
		a.resource, e = b.pkg.addMedia(name, kind, payload)
	case "svg":
		structural := payload
		// A private vector is already compared byte-for-byte with the active
		// revision. Only its in-memory PNG on the fixed image element is extra.
		if strings.HasPrefix(m.ID, "CV-") {
			structural = personalEmbeddedPNG.ReplaceAll(payload, nil)
		}
		if err := pptxSVG(structural, a.width, a.height); err != nil {
			return nil, err
		}
		a.resource, e = b.pkg.addMedia(name, kind, payload)
	case "mp4":
		a.width, a.height = pptxVideoSize(payload)
		if a.width == 0 {
			return nil, errors.New("无法确定 H.264 视频的画面尺寸，请重新导出 MP4")
		}
		preview, e = pptxPoster(im, preview, a.width, a.height)
		if e != nil {
			return nil, e
		}
		previewKey = name + ".png"
		a.resource, e = b.pkg.addMedia(name, kind, payload)
	case "html":
		a.resource = name
	case "png":
	default:
		return nil, pptxInvalidMedia
	}
	if e != nil {
		return nil, e
	}
	a.preview, e = b.pkg.addMedia(previewKey, "png", preview)
	if e != nil {
		return nil, e
	}
	b.loaded[name] = a
	return a, nil
}

// Library diagrams are static SVGs with an explicit canvas. Require the
// independent PNG fallback to have the same proportions (within one pixel).
func pptxSVG(raw []byte, w, h int) error {
	if len(raw) > 16<<20 {
		return pptxTooLarge
	}
	const svg = "http://www.w3.org/2000/svg"
	_, e := pptxWalk(raw, func(parents []xml.Name, tok xml.Token, _, _ int) error {
		t, ok := tok.(xml.StartElement)
		if !ok {
			return nil
		}
		if t.Name.Space != svg || !pptxInactive(t, true) {
			return pptxInvalidMedia
		}
		switch t.Name.Local {
		case "svg", "g", "path", "rect", "circle", "ellipse", "line", "text", "tspan", "polygon", "polyline", "defs", "marker", "linearGradient", "radialGradient", "stop", "clipPath", "title", "desc":
		default:
			return pptxInvalidMedia
		}
		if len(parents) == 0 {
			width, hgt := pptxNum(t, "width"), pptxNum(t, "height")
			if t.Name.Local != "svg" || width < 1 || hgt < 1 || width > 32768 || hgt > 32768 || math.Abs(float64(width*int64(h)-hgt*int64(w))) > float64(max(width, hgt)) {
				return pptxInvalidMedia
			}
		}
		return nil
	})
	return e
}

// Locate a child box in a library MP4 (ISO BMFF). Bound every span, including
// boxes using extended lengths. This reader never invokes a codec or process.
func pptxBox(data []byte, kind string) (payload, rest []byte) {
	for len(data) >= 8 {
		n, header := uint64(binary.BigEndian.Uint32(data)), uint64(8)
		switch n {
		case 0:
			n = uint64(len(data))
		case 1:
			if len(data) < 16 {
				return nil, nil
			}
			n, header = binary.BigEndian.Uint64(data[8:]), 16
		}
		if n < header || n > uint64(len(data)) {
			return nil, nil
		}
		if string(data[4:8]) == kind {
			return data[header:n], data[n:]
		}
		data = data[n:]
	}
	return nil, nil
}
func pptxVideoSize(data []byte) (int, int) {
	ftyp, _ := pptxBox(data, "ftyp")
	mdat, _ := pptxBox(data, "mdat")
	if len(ftyp) < 8 || len(mdat) == 0 {
		return 0, 0
	}
	moov, _ := pptxBox(data, "moov")
	for len(moov) > 0 {
		trak, rest := pptxBox(moov, "trak")
		moov = rest
		mdia, _ := pptxBox(trak, "mdia")
		hdlr, _ := pptxBox(mdia, "hdlr")
		if len(hdlr) < 12 || string(hdlr[8:12]) != "vide" {
			continue
		}
		desc := mdia
		for _, tag := range []string{"minf", "stbl", "stsd"} {
			desc, _ = pptxBox(desc, tag)
		}
		if len(desc) < 8 {
			continue
		}
		avc, _ := pptxBox(desc[8:], "avc1")
		if len(avc) < 28 {
			continue
		}
		w, h := int(binary.BigEndian.Uint16(avc[24:])), int(binary.BigEndian.Uint16(avc[26:]))
		// tkhd holds the displayed size when sample pixels are not square.
		if tk, _ := pptxBox(trak, "tkhd"); len(tk) >= 84 {
			x, y := binary.BigEndian.Uint32(tk[len(tk)-8:])>>16, binary.BigEndian.Uint32(tk[len(tk)-4:])>>16
			if x > 0 && y > 0 {
				w, h = int(x), int(y)
			}
		}
		if w > 0 && h > 0 && w <= 8192 && h <= 8192 {
			return w, h
		}
	}
	return 0, 0
}

// A clip and its regular illustration need not have the same aspect ratio.
// Keep the original pixels and add transparent space around the poster only.
func pptxPoster(src image.Image, raw []byte, w, h int) ([]byte, error) {
	x, y := src.Bounds().Dx(), src.Bounds().Dy()
	if x*h == y*w {
		return raw, nil
	}
	width := max(x, int(math.Round(float64(y*w)/float64(h))))
	height := max(y, int(math.Round(float64(x*h)/float64(w))))
	if int64(width)*int64(height) > 24<<20 {
		return nil, pptxTooLarge
	}
	dst := image.NewNRGBA(image.Rect(0, 0, width, height))
	at := image.Pt((width-x)/2, (height-y)/2)
	draw.Draw(dst, image.Rectangle{Min: at, Max: at.Add(image.Pt(x, y))}, src, src.Bounds().Min, draw.Src)
	return pptxEncode(dst)
}
