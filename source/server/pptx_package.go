package main

import (
	"archive/zip"
	"bytes"
	"compress/flate"
	"context"
	"encoding/xml"
	"errors"
	"fmt"
	"hash/crc32"
	"io"
	"net/url"
	"path"
	"slices"
	"strconv"
	"strings"
	"time"
	"unicode"
	"unicode/utf8"
)

const (
	nsP           = "http://schemas.openxmlformats.org/presentationml/2006/main"
	nsA           = "http://schemas.openxmlformats.org/drawingml/2006/main"
	nsR           = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
	nsPKG         = "http://schemas.openxmlformats.org/package/2006/relationships"
	nsCT          = "http://schemas.openxmlformats.org/package/2006/content-types"
	nsMC          = "http://schemas.openxmlformats.org/markup-compatibility/2006"
	ns3D          = "http://schemas.microsoft.com/office/drawing/2017/model3d"
	nsSVG         = "http://schemas.microsoft.com/office/drawing/2016/SVG/main"
	nsA14         = "http://schemas.microsoft.com/office/drawing/2010/main"
	nsP14         = "http://schemas.microsoft.com/office/powerpoint/2010/main"
	rel3D         = "http://schemas.microsoft.com/office/2017/06/relationships/model3d"
	relMedia      = "http://schemas.microsoft.com/office/2007/relationships/media"
	pptxMain      = "ppt/presentation.xml"
	pptxTypes     = "[Content_Types].xml"
	pptxSheet     = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
	pptxMainType  = "application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"
	pptxSlideType = "application/vnd.openxmlformats-officedocument.presentationml.slide+xml"
)

var (
	pptxMalformed = errors.New("原件的 PPTX 结构不完整或不受支持，请用 PowerPoint 另存为常规 .pptx")
	pptxUnsafe    = errors.New("原件包含宏、活动对象、签名或不安全链接等不支持的内容，请选用可信的普通 .pptx 文件")
	pptxTooLarge  = errors.New("课件内容过多，请精简原件或分批插入素材")
)

type pptxXML struct {
	data         []byte
	root         xml.Name
	start, close int
	selfClosing  bool
}

// Keep raw prefixes, namespace declarations, markup compatibility and every
// unknown extension byte-for-byte. encoding/xml supplies expanded names and
// offsets only; it never serializes an imported document.
type pptxVisit func(parents []xml.Name, tok xml.Token, start, end int) error

func pptxWalk(data []byte, visit pptxVisit) (pptxXML, error) {
	dec := xml.NewDecoder(bytes.NewReader(data))
	x := pptxXML{data: data}
	var stack []xml.Name
	// encoding/xml intentionally accepts unbound prefixes. OPC parts must
	// be namespace-well-formed, including branches the host will ignore.
	const xmlNS = "http://www.w3.org/XML/1998/namespace"
	active := map[string]int{"": 1, xmlNS: 1, "xmlns": 1}
	var declared [128][]string
	hadDeclaration := false
	for {
		start := int(dec.InputOffset())
		tok, e := dec.Token()
		if e == io.EOF {
			break
		}
		if e != nil {
			return x, pptxMalformed
		}
		end := int(dec.InputOffset())
		switch t := tok.(type) {
		case xml.Directive:
			return x, pptxUnsafe
		case xml.ProcInst:
			if t.Target != "xml" || x.root.Local != "" || hadDeclaration {
				return x, pptxUnsafe
			}
			hadDeclaration = true
		case xml.StartElement:
			if len(stack) == 0 {
				if x.root.Local != "" {
					return x, pptxMalformed
				}
				x.root, x.start = t.Name, start
			}
			if len(stack) >= 128 || len(t.Attr) > 256 {
				return x, pptxTooLarge
			}
			scope := declared[len(stack)][:0]
			for _, a := range t.Attr {
				if a.Name.Space == "xmlns" || a.Name.Space == "" && a.Name.Local == "xmlns" {
					if a.Name.Space == "xmlns" && (a.Value == "" || a.Name.Local == "xmlns" || a.Name.Local == "xml" && a.Value != xmlNS) {
						return x, pptxMalformed
					}
					active[a.Value]++
					scope = append(scope, a.Value)
				}
			}
			declared[len(stack)] = scope
			if active[t.Name.Space] == 0 {
				return x, pptxMalformed
			}
			for _, a := range t.Attr {
				if active[a.Name.Space] == 0 {
					return x, pptxMalformed
				}
			}
			if len(t.Attr) > 1 {
				attrs := map[xml.Name]bool{}
				for _, a := range t.Attr {
					if attrs[a.Name] {
						return x, pptxMalformed
					}
					attrs[a.Name] = true
				}
			}
			if visit != nil {
				if e = visit(stack, t, start, end); e != nil {
					return x, e
				}
			}
			stack = append(stack, t.Name)
			continue
		case xml.EndElement:
			if len(stack) == 0 {
				return x, pptxMalformed
			}
			stack = stack[:len(stack)-1]
			for _, ns := range declared[len(stack)] {
				active[ns]--
			}
			if len(stack) == 0 {
				x.close = start
				x.selfClosing = start == end
			}
		case xml.CharData:
			if len(stack) == 0 && len(bytes.TrimSpace(bytes.TrimPrefix(t, []byte("\ufeff")))) != 0 {
				return x, pptxMalformed
			}
		}
		if visit != nil {
			if e = visit(stack, tok, start, end); e != nil {
				return x, e
			}
		}
	}
	if x.close == 0 || len(stack) != 0 {
		return x, pptxMalformed
	}
	return x, nil
}

func (x pptxXML) appendXML(children string) []byte {
	// A namespace-prefixed or self-closing Relationships root is legal too.
	i := x.close
	if x.selfClosing {
		qname, _, _ := strings.Cut(string(x.data[x.start+1:i-2]), " ")
		qname = strings.Fields(qname)[0]
		return []byte(string(x.data[:i-2]) + ">" + children + "</" + qname + ">" + string(x.data[i:]))
	}
	return []byte(string(x.data[:i]) + children + string(x.data[i:]))
}

func pptxAttr(t xml.StartElement, space, local string) string {
	for _, a := range t.Attr {
		if a.Name.Space == space && a.Name.Local == local {
			return a.Value
		}
	}
	return ""
}
func pptxNum(t xml.StartElement, local string) int64 {
	v, e := strconv.ParseInt(pptxAttr(t, "", local), 10, 64)
	if e != nil {
		return -1
	}
	return v
}
func pptxIs(n xml.Name, ns, tag string) bool { return n.Space == ns && n.Local == tag }
func pptxChain(a []xml.Name, labels ...string) bool {
	if len(a) != len(labels) {
		return false
	}
	for i, l := range labels {
		if !pptxIs(a[i], nsP, l) {
			return false
		}
	}
	return true
}
func pptxEscape(s string) string {
	var b strings.Builder
	_ = xml.EscapeText(&b, []byte(s))
	return b.String()
}

type pptxPackage struct {
	zip        *zip.Reader
	parts      map[string]*zip.File
	roots      map[string]xml.Name
	xml        map[string]pptxXML
	def, over  map[string]string
	rels       map[string]map[string]relationship
	used       map[string]bool
	changed    map[string][]byte
	media      map[string]string
	types      strings.Builder
	slides     []string
	size       [2]int64
	remaining  int
	webLinks   bool
	localLinks []string
}

func pptxRelationshipFile(part string) string {
	return path.Join(path.Dir(part), "_rels", path.Base(part)+".rels")
}
func pptxOwner(name string) string {
	if name == "_rels/.rels" {
		return ""
	}
	if path.Base(path.Dir(name)) != "_rels" {
		return "-"
	}
	return path.Join(path.Dir(path.Dir(name)), strings.TrimSuffix(path.Base(name), ".rels"))
}

// Resolve internal OPC relationships within the ZIP namespace, never against
// the filesystem. Normal ../media links are common; escaping the root is not.
func pptxPart(base, target string) (string, error) {
	s, err := url.PathUnescape(target)
	if err != nil || s == "" || strings.ContainsAny(s, ":\\?#%") || strings.HasPrefix(s, "//") || strings.IndexFunc(s, unicode.IsControl) >= 0 {
		return "", pptxUnsafe
	}
	if strings.HasPrefix(s, "/") {
		base = ""
		s = s[1:]
	}
	n := path.Join(path.Dir(base), s)
	if n == ".." || n == "." || strings.HasPrefix(n, "../") || strings.HasPrefix(n, "/") {
		return "", pptxUnsafe
	}
	return n, nil
}

func pptxNameOK(name string) bool {
	if len(name) == 0 || len(name) > 1024 || !utf8.ValidString(name) || strings.HasPrefix(name, "/") || path.Clean(name) != name {
		return false
	}
	n, e := pptxPart("", name)
	if e != nil || n != name {
		return false
	}
	for _, s := range strings.Split(name, "/") {
		if !pptxLeaf(s) {
			return false
		}
	}
	return true
}

func pptxDanger(s string) bool {
	v := strings.ToLower(s)
	for _, token := range []string{"vba", "activex", "macro", "oleobject", "attachedtemplate", "customui", "webextension", "digital-signature", "_xmlsignatures", "externallink", "querytable", "javascript", "ms-office.active", "/controls/", "/control", "/embeddole", "xlm-sheet"} {
		if strings.Contains(v, token) {
			return true
		}
	}
	return false
}

func (d *pptxPackage) contentType(name string) string {
	if ct := d.over[name]; ct != "" {
		return ct
	}
	return d.def[strings.ToLower(strings.TrimPrefix(path.Ext(name), "."))]
}

func (d *pptxPackage) typeDecl(t xml.StartElement) error {
	ct := pptxAttr(t, "", "ContentType")
	if ct == "" || pptxDanger(ct) {
		return pptxUnsafe
	}
	if pptxIs(t.Name, nsCT, "Default") {
		ext := strings.ToLower(pptxAttr(t, "", "Extension"))
		if ext == "" || d.def[ext] != "" {
			return pptxMalformed
		}
		d.def[ext] = ct
	} else if pptxIs(t.Name, nsCT, "Override") {
		raw := pptxAttr(t, "", "PartName")
		n, e := pptxPart("", raw)
		if e != nil || !strings.HasPrefix(raw, "/") || d.over[n] != "" {
			return pptxMalformed
		}
		d.over[n] = ct
		d.used[strings.ToLower(n)] = true
	} else {
		return pptxMalformed
	}
	return nil
}

func (d *pptxPackage) relation(owner string, t xml.StartElement, book bool) error {
	if !pptxIs(t.Name, nsPKG, "Relationship") {
		return pptxMalformed
	}
	id := pptxAttr(t, "", "Id")
	kind := pptxAttr(t, "", "Type")
	target := pptxAttr(t, "", "Target")
	if id == "" || kind == "" || target == "" || d.rels[owner][id].kind != "" {
		return pptxMalformed
	}
	if pptxDanger(kind) {
		return pptxUnsafe
	}
	switch pptxAttr(t, "", "TargetMode") {
	case "", "Internal":
		n, e := pptxPart(owner, target)
		if e != nil {
			return e
		}
		if d.parts[n] == nil {
			return pptxMalformed
		}
		if kind == nsR+"/package" && (book || path.Ext(n) != ".xlsx") {
			return pptxUnsafe
		}
		target = n
	case "External":
		// Keep manually activated web citations; never retain automatic
		// external media, OLE links, absolute local paths or network shares.
		if kind != nsR+"/hyperlink" {
			return pptxUnsafe
		}
		u, e := url.Parse(target)
		if e == nil && (u.Scheme == "https" || u.Scheme == "http") && u.Hostname() != "" && u.User == nil && !strings.Contains(target, `\`) {
			d.webLinks = true
		} else if !book && pptxHTMLName.MatchString(target) {
			if !slices.Contains(d.localLinks, target) {
				d.localLinks = append(d.localLinks, target)
			}
		} else {
			return pptxUnsafe
		}
	default:
		return pptxUnsafe
	}
	d.rels[owner][id] = relationship{target: target, kind: kind}
	return nil
}

func pptxInactive(t xml.StartElement, svg bool) bool {
	switch strings.ToLower(t.Name.Local) {
	case "oleobj", "oleobject", "control", "ocx", "script", "foreignobject", "webextension", "ddelink", "olelink", "externalbook", "attachedtemplate":
		return false
	}
	for _, a := range t.Attr {
		if a.Name.Local == "action" {
			action, _, _ := strings.Cut(strings.ToLower(a.Value), "?")
			switch action {
			case "", "ppaction://media", "ppaction://noaction", "ppaction://hlinksldjump", "ppaction://hlinkshowjump", "ppaction://customshow":
			default:
				return false
			}
		}
		if svg {
			key := strings.ToLower(a.Name.Local)
			v := strings.ToLower(strings.TrimSpace(a.Value))
			if strings.HasPrefix(key, "on") || key == "href" && !strings.HasPrefix(v, "#") && !strings.HasPrefix(v, "data:image/png;base64,") && !strings.HasPrefix(v, "data:image/jpeg;base64,") ||
				!pptxSVGSafe(v) {
				return false
			}
		}
	}
	return true
}

func pptxSVGSafe(s string) bool {
	v := strings.ToLower(s)
	if strings.Contains(v, "javascript:") || strings.Contains(v, "@import") || strings.Contains(v, "expression(") {
		return false
	}
	for {
		_, after, ok := strings.Cut(v, "url(")
		if !ok {
			return true
		}
		if !strings.HasPrefix(strings.TrimLeft(strings.TrimSpace(after), "'\""), "#") {
			return false
		}
		v = after
	}
}

// Office files are never extracted. Inspect all XML and verify checksums on
// untouched media before copying compressed parts. Embedded chart data may use
// a second, bounded plain XLSX package; arbitrary embedded files are refused.
func pptxInspect(ctx context.Context, data []byte, book bool) (*pptxPackage, error) {
	z, e := zip.NewReader(bytes.NewReader(data), int64(len(data)))
	if e != nil || len(z.File) == 0 || len(z.File) > 12000 {
		return nil, pptxMalformed
	}
	d := &pptxPackage{zip: z, parts: map[string]*zip.File{}, roots: map[string]xml.Name{}, xml: map[string]pptxXML{}, def: map[string]string{}, over: map[string]string{}, rels: map[string]map[string]relationship{}, used: map[string]bool{}, changed: map[string][]byte{}, media: map[string]string{}, remaining: pptxTotalLimit - len(data)}
	total, xmlLeft, embedded := uint64(512<<20), uint64(64<<20), uint64(32<<20)
	compressedLeft := uint64(len(data))
	booksLeft, nestedLeft := 64, uint64(96<<20)
	refs := make(map[string]map[string]bool)
	if book {
		total, xmlLeft = 48<<20, 24<<20
	}
	for _, f := range z.File {
		name := strings.TrimSuffix(f.Name, "/")
		if f.CompressedSize64 > compressedLeft {
			return nil, pptxMalformed
		}
		compressedLeft -= f.CompressedSize64
		if !pptxNameOK(name) || pptxDanger(name) || f.Flags&1 != 0 || f.Method != zip.Store && f.Method != zip.Deflate {
			return nil, pptxUnsafe
		}
		if f.FileInfo().IsDir() {
			if f.UncompressedSize64 > 0 || !strings.HasSuffix(f.Name, "/") {
				return nil, pptxMalformed
			}
			continue
		}
		if !f.Mode().IsRegular() {
			return nil, pptxUnsafe
		}
		lower := strings.ToLower(name)
		if d.used[lower] {
			return nil, pptxMalformed
		}
		d.used[lower] = true
		if f.UncompressedSize64 > total {
			return nil, pptxTooLarge
		}
		total -= f.UncompressedSize64
		d.parts[name] = f
	}
	for name, f := range d.parts {
		if e = ctx.Err(); e != nil {
			return nil, e
		}
		ext := strings.ToLower(path.Ext(name))
		size := f.UncompressedSize64
		switch ext {
		case ".xml", ".rels", ".svg", ".vml":
			if size > 16<<20 || size > xmlLeft {
				return nil, pptxTooLarge
			}
			xmlLeft -= size
		case ".xlsx":
			if book || !strings.HasPrefix(name, "ppt/embeddings/") || size > embedded || booksLeft <= 0 {
				return nil, pptxUnsafe
			}
			embedded -= size
			booksLeft--
		case ".png", ".jpg", ".jpeg", ".gif", ".emf", ".wmf", ".bmp", ".tiff", ".tif", ".webp", ".wdp", ".mp3", ".wav", ".mp4", ".m4v", ".m4a", ".mov", ".wmv", ".avi", ".wma", ".glb", ".fntdata", ".odttf", ".ttf", ".eot", ".ink", ".hdp", ".otf":
		case ".bin":
			if !strings.Contains(name, "/printerSettings/") {
				return nil, pptxUnsafe
			}
		default:
			return nil, pptxUnsafe
		}
		rc, err := f.Open()
		if err != nil {
			return nil, pptxMalformed
		}
		var content []byte
		if ext == ".xml" || ext == ".rels" || ext == ".svg" || ext == ".vml" || ext == ".xlsx" {
			content, err = io.ReadAll(io.LimitReader(rc, int64(size)+1))
		} else {
			_, err = io.Copy(io.Discard, rc)
		}
		_ = rc.Close()
		if err != nil {
			return nil, pptxMalformed
		}
		if content == nil {
			continue
		}
		if ext == ".xlsx" {
			child, e := pptxInspect(ctx, content, true)
			if e != nil {
				return nil, e
			}
			for _, f := range child.parts {
				if f.UncompressedSize64 > nestedLeft {
					return nil, pptxTooLarge
				}
				nestedLeft -= f.UncompressedSize64
			}
			d.webLinks = d.webLinks || child.webLinks
			continue
		}
		owner := ""
		if ext == ".rels" {
			owner = pptxOwner(name)
			if owner != "" && d.parts[owner] == nil || d.rels[owner] != nil {
				return nil, pptxMalformed
			}
			d.rels[owner] = map[string]relationship{}
		}
		x, err := pptxWalk(content, func(a []xml.Name, tok xml.Token, _, _ int) error {
			t, ok := tok.(xml.StartElement)
			if !ok {
				if text, ok := tok.(xml.CharData); ok && ext == ".svg" && !pptxSVGSafe(string(text)) {
					return pptxUnsafe
				}
				return nil
			}
			if !pptxInactive(t, ext == ".svg") {
				return pptxUnsafe
			}
			if len(a) > 0 && (name == pptxTypes || ext == ".rels") {
				if len(a) != 1 {
					return pptxMalformed
				}
				if name == pptxTypes {
					return d.typeDecl(t)
				}
				return d.relation(owner, t, book)
			}
			// An empty click ID with ppaction://media is standard Office
			// markup. A non-empty relationship ID must resolve in this part.
			for _, attr := range t.Attr {
				if attr.Name.Space != nsR || attr.Value == "" {
					continue
				}
				if refs[name] == nil {
					refs[name] = make(map[string]bool)
				}
				refs[name][attr.Value] = true
			}
			return nil
		})
		if err != nil {
			return nil, err
		}
		d.roots[name] = x.root
		if ext == ".rels" && !pptxIs(x.root, nsPKG, "Relationships") {
			return nil, pptxMalformed
		}
		if name == pptxTypes || name == pptxMain || strings.HasPrefix(name, "ppt/slides/") {
			d.xml[name] = x
		}
	}
	if !pptxIs(d.roots[pptxTypes], nsCT, "Types") {
		return nil, pptxMalformed
	}
	for name, ids := range refs {
		for id := range ids {
			if d.rels[name][id].kind == "" {
				return nil, pptxMalformed
			}
		}
	}
	main, ct := pptxMain, pptxMainType
	if book {
		main, ct = "xl/workbook.xml", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"
	}
	var found bool
	for _, r := range d.rels[""] {
		if r.kind == nsR+"/officeDocument" {
			if found || r.target != main {
				return nil, pptxMalformed
			}
			found = true
		}
	}
	if !found || d.contentType(main) != ct {
		return nil, pptxMalformed
	}
	for n := range d.parts {
		if n == pptxTypes {
			continue
		}
		t := d.contentType(n)
		if t == "" || path.Ext(n) == ".xlsx" && t != pptxSheet {
			return nil, pptxMalformed
		}
	}
	return d, nil
}

func pptxOpen(ctx context.Context, data []byte) (*pptxPackage, error) {
	d, e := pptxInspect(ctx, data, false)
	if e != nil {
		return nil, e
	}
	seen := map[string]bool{}
	ids := map[int64]bool{}
	_, e = pptxWalk(d.xml[pptxMain].data, func(a []xml.Name, tok xml.Token, _, _ int) error {
		t, ok := tok.(xml.StartElement)
		if !ok {
			return nil
		}
		switch {
		case pptxChain(a, "presentation") && pptxIs(t.Name, nsP, "sldSz"):
			if d.size[0] != 0 {
				return pptxMalformed
			}
			d.size = [2]int64{pptxNum(t, "cx"), pptxNum(t, "cy")}
		case pptxChain(a, "presentation", "sldIdLst") && pptxIs(t.Name, nsP, "sldId"):
			r := d.rels[pptxMain][pptxAttr(t, nsR, "id")]
			n := r.target
			id := pptxNum(t, "id")
			if id < 256 || id >= 1<<31 || ids[id] || r.kind != nsR+"/slide" || path.Dir(n) != "ppt/slides" || seen[n] || d.contentType(n) != pptxSlideType || !pptxIs(d.roots[n], nsP, "sld") {
				return pptxMalformed
			}
			ids[id] = true
			seen[n] = true
			d.slides = append(d.slides, n)
		}
		return nil
	})
	if e != nil {
		return nil, e
	}
	if len(d.slides) == 0 || len(d.slides) > 300 {
		return nil, errors.New("PPTX 应包含 1 至 300 张幻灯片")
	}
	for _, v := range d.size {
		if v < 1 || v > 51206400 {
			return nil, errors.New("无法确认原件的页面尺寸，请先在 PowerPoint 中设置幻灯片大小")
		}
	}
	return d, nil
}

func (d *pptxPackage) addMedia(key, kind string, data []byte) (string, error) {
	if n := d.media[key]; n != "" {
		if !bytes.Equal(d.changed[n], data) {
			return "", pptxInvalidMedia
		}
		return n, nil
	}
	if len(data) > d.remaining {
		return "", pptxTooLarge
	}
	d.remaining -= len(data)
	var name string
	for i := len(d.media) + 1; ; i++ {
		name = fmt.Sprintf("ppt/media/chemview%d.%s", i, kind)
		if !d.used[name] {
			break
		}
	}
	d.used[name] = true
	d.changed[name] = data
	d.media[key] = name
	ct := map[string]string{"png": "image/png", "svg": "image/svg+xml", "glb": "model/gltf-binary", "mp4": "video/mp4"}[kind]
	if d.def[kind] != ct {
		fmt.Fprintf(&d.types, `<Override xmlns="%s" PartName="/%s" ContentType="%s"/>`, nsCT, name, ct)
	}
	return name, nil
}

// ZIP readers in some classroom software cannot stream stored entries with
// bit 3 set (sizes in trailing data descriptors). Supply complete local headers
// for every part. The raw bytes of untouched entries are copied as-is.
func pptxWritePart(zw *zip.Writer, name string, data []byte) error {
	h := zip.FileHeader{Name: name, Method: zip.Store, ReaderVersion: 20, CreatorVersion: 20}
	h.SetModTime(time.Now())
	h.UncompressedSize64 = uint64(len(data))
	h.CRC32 = crc32.ChecksumIEEE(data)
	if path.Ext(name) != ".png" && path.Ext(name) != ".mp4" {
		var compressed bytes.Buffer
		w, e := flate.NewWriter(&compressed, flate.DefaultCompression)
		if e != nil {
			return e
		}
		if _, e = w.Write(data); e != nil {
			return e
		}
		if e = w.Close(); e != nil {
			return e
		}
		h.Method = zip.Deflate
		data = compressed.Bytes()
	}
	h.CompressedSize64 = uint64(len(data))
	w, e := zw.CreateRaw(&h)
	if e != nil {
		return e
	}
	_, e = w.Write(data)
	return e
}

func (d *pptxPackage) write(ctx context.Context, to io.Writer) error {
	if d.types.Len() > 0 {
		d.changed[pptxTypes] = d.xml[pptxTypes].appendXML(d.types.String())
	}
	zw := zip.NewWriter(to)
	for _, f := range d.zip.File {
		if err := ctx.Err(); err != nil {
			return err
		}
		if _, changed := d.changed[f.Name]; changed {
			continue
		}
		h := f.FileHeader
		h.Flags &^= 8
		// No ZIP64 or filename override fields are needed in a bounded
		// OOXML package. Keep the original DOS time and encoded part name.
		h.Extra = nil
		// Some ZIP writers emit a two-byte deflated stream even for empty
		// directories. Copy would try to write those bytes to a dirWriter.
		if f.FileInfo().IsDir() {
			if _, e := zw.CreateHeader(&h); e != nil {
				return e
			}
			continue
		}
		reader, e := f.OpenRaw()
		if e != nil {
			return e
		}
		w, e := zw.CreateRaw(&h)
		if e != nil {
			return e
		}
		if _, e = io.Copy(w, reader); e != nil {
			return e
		}
	}
	names := make([]string, 0, len(d.changed))
	for n := range d.changed {
		names = append(names, n)
	}
	slices.Sort(names)
	for _, n := range names {
		if err := ctx.Err(); err != nil {
			return err
		}
		if e := pptxWritePart(zw, n, d.changed[n]); e != nil {
			return e
		}
	}
	return zw.Close()
}
