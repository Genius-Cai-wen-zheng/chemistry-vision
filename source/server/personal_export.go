package main

import (
	"bytes"
	"context"
	"encoding/base64"
	"encoding/json"
	"errors"
	"fmt"
	"image"
	"image/png"
	"os"
	"path/filepath"
	"regexp"
	"slices"
	"strconv"
	"strings"
)

func (l *Library) citedPages(v *PersonalRevision) []string {
	pages := []string{}
	for _, x := range v.Input.Evidence {
		k := x.Ref
		if f := l.figure[k]; f != nil {
			k = f.Source
		}
		if l.page[k] != nil && !slices.Contains(pages, k) {
			pages = append(pages, k)
		}
	}
	return pages
}
func pictureURI(picture image.Image) (string, error) {
	if picture == nil {
		return "", nil
	}
	var buf bytes.Buffer
	enc := png.Encoder{CompressionLevel: png.BestSpeed}
	if e := enc.Encode(&buf, picture); e != nil {
		return "", e
	}
	return "data:image/png;base64," + base64.StdEncoding.EncodeToString(buf.Bytes()), nil
}

func (l *Library) revisionHTML(v *PersonalRevision, picture image.Image, status ...string) ([]byte, error) {
	stage, e := os.ReadFile(filepath.Join(l.root, "data", "stage.html"))
	if e != nil {
		return nil, e
	}
	mark := []byte("__CHEM_ASSET_8B3D__")
	if bytes.Count(stage, mark) != 1 {
		return nil, errors.New("请检查课堂演示组件")
	}
	input := v.Input
	d := input.Content
	a := Asset{Name: d.Title, ID: "study", Question: d.Summary, Tip: d.Scope}
	readings := map[string]string{}
	public := l.exportableRevision(v)
	info := map[string]any{"revision": public}
	if len(status) > 0 && status[0] != "已选用" {
		info["status"] = status[0]
	}
	key, num, _ := strings.Cut(input.Base, "@")
	base, _ := strconv.Atoi(num)
	var frames []frameInput
	if demo := l.asset[key]; demo != nil {
		a = *demo
		if a.StepCount > 0 {
			var e error
			frames, e = l.frameInputs(demo)
			if e != nil {
				return nil, e
			}
			if base < 0 || base > len(frames) {
				return nil, errors.New("分步演示位置无效")
			}
		}
	}
	if v.Geometry != nil {
		a.ID = "lab/mol/" + v.ID
		a.Origin = "PubChem 三维计算构象 · " + v.Geometry.Name + " · CID " + strconv.Itoa(v.Geometry.CID)
		info["pose"] = composeScene(v.Geometry, input.Style).rotation
	}
	// The classroom export carries only explicitly cited textbook pages.
	a.Additional = nil
	sources := l.citedPages(v)
	if len(sources) > 0 {
		a.Source = sources[0]
		if slices.Contains(sources, v.Source) {
			a.Source = v.Source
		}
		for _, id := range sources {
			if id != a.Source {
				a.Additional = append(a.Additional, id)
			}
			uri, e := l.pageData(l.page[id])
			if e != nil {
				return nil, e
			}
			readings[id] = uri
		}
		p := l.page[a.Source]
		info["ref"] = []int{p.Book - 1, p.PDF - l.Books[p.Book-1].Offset}
	} else {
		a.Source = ""
	}
	// One unique raster per selected state, and the exact control vector for
	// opening it live. Never inherit an unrelated picture in a later step.
	pictures := map[int]string{}
	vectors := map[int][][2]float64{}
	sequence := make([]int, v.countSteps()+1)
	stepPages := make([]string, len(sequence))
	for i := range sequence {
		if len(sources) > 0 {
			page, err := l.revisionStepPage(v, i)
			if err != nil {
				return nil, err
			}
			stepPages[i] = page
		}
		selection := l.stepSelection(v, i)
		if selection == 0 {
			selection = base
		}
		sequence[i] = selection
		if selection < 0 || picture == nil {
			continue
		}
		if _, exists := pictures[selection]; exists {
			continue
		}
		piece, e := l.stepPicture(v, i, picture)
		if e != nil {
			return nil, e
		}
		uri, e := pictureURI(piece)
		if e != nil {
			return nil, e
		}
		pictures[selection] = uri
		if selection > 0 {
			if selection > len(frames) {
				return nil, errors.New("讲解卡的状态超出范围")
			}
			vectors[selection] = frames[selection-1].Input
		}
	}
	info["pictures"] = pictures
	info["sequence"] = sequence
	info["stepPages"] = stepPages
	info["vectors"] = vectors
	info["state"] = vectors[base]

	raw, e := json.Marshal(map[string]any{"asset": a, "images": readings, "teacher": info})
	if e != nil {
		return nil, e
	}
	return bytes.Replace(stage, mark, raw, 1), nil
}
func (l *Library) selectedRevisions(ids []string) ([]*PersonalRevision, error) {
	if len(ids) == 0 {
		return nil, nil
	}
	if len(ids) > 10 {
		return nil, errors.New("每次最多导出 10 个个人素材版本")
	}
	idx, e := l.personalIndex()
	if e != nil {
		return nil, e
	}
	var list []*PersonalRevision
	seen := map[string]bool{}
	for _, id := range ids {
		if seen[id] {
			continue
		}
		seen[id] = true
		entry, e := idx.get(id)
		if e != nil {
			return nil, e
		}
		if entry.status != "已选用" {
			return nil, fmt.Errorf("%s 尚未选用。可在对话中用 read_personal_material 显示校样。经老师明确选择后再调用 set_personal_choice，也可在本机个人资料中选用", id)
		}
		v := entry.rev
		if e = l.validateRevision(v); e != nil {
			return nil, e
		}
		list = append(list, v)
	}
	return list, nil
}
func (l *Library) exportRevision(ctx context.Context, root *os.Root, v *PersonalRevision, prefix string) (*materialRecord, error) {
	d := v.Input.Content
	p := l.page[v.Source]
	m := &materialRecord{ID: v.ID, Type: "个人素材", Name: d.Title, Source: v.Source, Location: p.Location, Origin: "教师选用的个人版本。证据、适用范围与科学数据见 JSON", Citation: "关联教材　" + caption(p, l.Books), Files: map[string]string{}}
	public := l.exportableRevision(v)
	if public.Source == "" {
		m.Source = ""
		m.Location = ""
		m.Citation = v.Input.Evidence[0].Title
	}
	art, e := l.originalView(v)
	if e != nil {
		return nil, e
	}
	for step := 0; step <= len(v.Checks)+len(d.Panels); step++ {
		if e = ctx.Err(); e != nil {
			return nil, e
		}
		im, vector, e := l.drawRevision(v, step, art)
		if e != nil {
			return nil, e
		}
		item := m
		file := prefix
		if step > 0 {
			name := ""
			if step <= len(v.Checks) {
				name = v.Checks[step-1].Display
			} else {
				name = d.Panels[step-len(v.Checks)-1].Heading
			}
			item = &materialRecord{ID: fmt.Sprintf("%s@%d", v.ID, step), Type: "个人分步图", Name: name, Source: m.Source, Files: map[string]string{}}
			if item.Source != "" {
				page, err := l.revisionStepPage(v, step)
				if err != nil {
					return nil, err
				}
				item.Source = page
				item.Location = l.page[page].Location
				item.Citation = "关联教材　" + caption(l.page[page], l.Books)
			}
			m.Steps = append(m.Steps, item)
			file += fmt.Sprintf("-S%02d", step)
		}
		item.Files["png"] = file + ".png"
		item.Files["svg"] = file + ".svg"
		if e = savePNG(root, item, im); e != nil {
			return nil, e
		}
		if e = writeExport(root, item.Files["svg"], vector); e != nil {
			return nil, e
		}
	}
	page, e := l.revisionHTML(v, art)
	if e != nil {
		return nil, e
	}
	m.Files["html"] = prefix + ".html"
	m.Files["json"] = prefix + ".json"
	if e = writeExport(root, m.Files["html"], page); e != nil {
		return nil, e
	}
	if e = writeExport(root, m.Files["json"], toJSON(public)); e != nil {
		return nil, e
	}
	if v.Geometry != nil {
		scene := composeScene(v.Geometry, v.Input.Style)
		b, e := l.nativeModel(v, scene)
		if e != nil {
			return nil, e
		}
		k := &materialRecord{ID: v.ID + "@model", Type: "新建分子", Name: d.Molecule.Name, Origin: "PubChem CID " + strconv.Itoa(v.Geometry.CID) + " 三维计算构象", Source: m.Source, Files: map[string]string{"glb": prefix + "-3D.glb", "png": prefix + "-3D.png"}}
		if e = writeExport(root, k.Files["glb"], b); e != nil {
			return nil, e
		}
		if e = savePNG(root, k, art); e != nil {
			return nil, e
		}
		m.Parts = append(m.Parts, k)
	} else if id, _, _ := strings.Cut(v.Input.Base, "@"); l.asset[id] != nil {
		a := l.asset[id]
		if slices.Contains(a.Formats, "glb") || slices.Contains(a.Formats, "mp4") {
			raw, e := l.visualExport(root, a, nil, prefix+"-Base", []string{"glb", "mp4", "png", "json"})
			if e != nil {
				return nil, e
			}
			m.Parts = append(m.Parts, raw.Parts...)
			raw.Parts = nil
			m.Parts = append(m.Parts, raw)
		}
	}
	return m, nil
}

// Verify active-content attachments independently of an editable export
// manifest. Only the bundled renderer may provide executable slide links.
func (l *Library) trustedPersonalFile(id, ext string) ([]byte, error) {
	key, part, step := strings.Cut(id, "@")
	vs, e := l.selectedRevisions([]string{key})
	if e != nil {
		return nil, e
	}
	v := vs[0]
	if part == "model" && ext == "glb" && v.Geometry != nil {
		return l.nativeModel(v, composeScene(v.Geometry, v.Input.Style))
	}
	image, e := l.originalView(v)
	if e != nil {
		return nil, e
	}
	if ext == "html" && !step {
		return l.revisionHTML(v, image)
	}
	if ext == "svg" {
		n := 0
		if step {
			n, e = strconv.Atoi(part)
			if e != nil || n < 1 || n > 12 || part != strconv.Itoa(n) {
				return nil, pptxInvalidMedia
			}
		}
		_, pic, e := l.drawRevision(v, n, image)
		return pic, e
	}
	return nil, pptxInvalidMedia
}
func (b *pptxBatchFiles) verifiedPersonal(m *materialRecord, ext string) ([]byte, error) {
	file := m.Files[ext]
	if !pptxAssetName.MatchString(file) || !strings.HasPrefix(file, "U") || filepath.Ext(file) != "."+ext {
		return nil, pptxInvalidMedia
	}
	raw, e := pptxRead(b.root, file, 96<<20)
	if e != nil {
		return nil, e
	}
	expected, e := b.library.trustedPersonalFile(m.ID, ext)
	if e != nil || !bytes.Equal(raw, expected) {
		return nil, errors.New("个人版本未选用、资源已变更或文件不匹配，请重新核实并导出")
	}
	return raw, nil
}

var personalEmbeddedPNG = regexp.MustCompile(`<image x="[0-9]+" y="[0-9]+" width="[0-9]+" height="[0-9]+" xlink:href="data:image/png;base64,[A-Za-z0-9+/]+={0,2}"/>`)

func (l *Library) trustedPersonalPreview(id string) (image.Image, error) {
	key, part, step := strings.Cut(id, "@")
	vs, e := l.selectedRevisions([]string{key})
	if e != nil {
		return nil, e
	}
	v := vs[0]
	art, e := l.originalView(v)
	if e != nil {
		return nil, e
	}
	if part == "model" && v.Geometry != nil {
		return art, nil
	}
	n := 0
	if step {
		n, e = strconv.Atoi(part)
		if e != nil || n < 1 || n > 12 || part != strconv.Itoa(n) {
			return nil, pptxInvalidMedia
		}
	}
	im, _, e := l.drawRevision(v, n, art)
	return im, e
}
