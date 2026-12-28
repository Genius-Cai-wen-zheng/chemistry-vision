package main

import (
	"bytes"
	"context"
	"crypto/rand"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"io/fs"
	"math"
	"os"
	"path/filepath"
	"regexp"
	"slices"
	"sort"
	"strconv"
	"strings"
	"time"
	"unicode"
	"unicode/utf8"
)

const personalFolder = "个人资料"
const revisionFormat = "chemistry-vision.material/v1"
const reviewFormat = "chemistry-vision.review/v1"
const personalLimit = 1 << 20

var revisionKey = regexp.MustCompile(`^CV-[0-9a-f]{20}$`)
var eventKey = regexp.MustCompile(`^review-[0-9]{19}-[0-9a-f]{20}\.json$`)
var rgbKey = regexp.MustCompile(`^#[a-fA-F0-9]{6}$`)

type EvidenceRef struct {
	Ref     string `json:"ref" jsonschema:"实际核对的教材页号、图表 code 或公开 HTTPS 来源的完整网址"`
	Title   string `json:"title,omitempty" jsonschema:"外部资料标题。教材来源由系统填入"`
	Finding string `json:"finding" jsonschema:"证据支持的具体信息，含限定条件。必须实际查阅，不能只写网址"`
	Quote   string `json:"quote,omitempty" jsonschema:"教材文字可给出 1 至 160 字原句核验。图表与外部资料用 finding 和记载位置"`
	Locator string `json:"locator,omitempty" jsonschema:"摘录位置或数据项，如表 2、实验条件或指定构象。未逐字引文时必填"`
}
type Panel struct {
	Heading string `json:"heading" jsonschema:"小标题"`
	Text    string `json:"text" jsonschema:"解释或观察，基于查阅结果，不混入未标注方程式"`
}
type Appearance struct {
	Layout      string    `json:"layout,omitempty" jsonschema:"right 左图右文，left 左文右图，stack 上图下文，center 上下居中。可为空"`
	Background  string    `json:"background,omitempty" jsonschema:"背景颜色 #RRGGBB"`
	Ink         string    `json:"ink,omitempty" jsonschema:"文字颜色 #RRGGBB，确保与背景有足够对比"`
	Accent      string    `json:"accent,omitempty" jsonschema:"强调色 #RRGGBB，只用于版面，不改元素图例和科学编码"`
	Size        int       `json:"size,omitempty" jsonschema:"文字比例百分数 85 到 140，默认 100，版面过满时自动适配"`
	Ratio       string    `json:"ratio,omitempty" jsonschema:"配图宽高比 16:9、4:3 或 1:1"`
	Orientation []float64 `json:"orientation,omitempty" jsonschema:"仅新建的 PubChem 分子可设 x、y、z 三个旋转角度，单位为度。仅整体刚性旋转"`
}
type MaterialContent struct {
	StepFrames []int               `json:"stepFrames,omitempty" jsonschema:"可选。按反应式在前、讲解分步在后的顺序，对每步指定原演示的 1 起分步图。-1 无图，0 明确复用总览图。未给出时动态素材每一步默认无图，避免错配"`
	Group      string              `json:"group" jsonschema:"教师自定资料分组，例如 分子结构"`
	Title      string              `json:"title" jsonschema:"自制素材标题，不把自编内容冒充原文"`
	Lessons    []string            `json:"lessons" jsonschema:"关联课目编号 1 至 10 项，例如 422"`
	Tags       []string            `json:"tags,omitempty" jsonschema:"用于后续检索的 0 至 16 个主题词"`
	Summary    string              `json:"summary" jsonschema:"要展示的核心解释，最多 128 个字"`
	Scope      string              `json:"scope" jsonschema:"适用条件、限制、简化或证据边界，最多 140 个字"`
	Body       string              `json:"body,omitempty" jsonschema:"可选详细讲解，最多 6000 字。原始文本中不嵌入代码"`
	Panels     []Panel             `json:"panels,omitempty" jsonschema:"分步解释、对照或过程，不超过 12 步"`
	Reactions  []ChemicalStatement `json:"reactions,omitempty" jsonschema:"涉及反应时，方程式都在此结构化输入。按原系数检查元素和电荷，另核查条件"`
	Molecule   *PublicMolecule     `json:"molecule,omitempty" jsonschema:"新模型选填此项。仅向 PubChem 提交公开数字 CID，检索三维构象并交叉检查，需联网。不能与 base 混用"`
}
type SaveRevision struct {
	Parent    string           `json:"parent,omitempty" jsonschema:"修改个人素材时指定要保留并从其派生的 CV-… 版本号。没有则新建"`
	Base      string           `json:"base,omitempty" jsonschema:"选用内置演示 ID、分步图 ID@序号、教材图号或页号作为不可变底稿。可留空。修改个人素材时沿用原底稿"`
	StyleOnly bool             `json:"styleOnly,omitempty" jsonschema:"只改已有个人版本的外观时设 true，需指定 parent，省略 content。内容和科学参数由系统完整复制"`
	Content   *MaterialContent `json:"content,omitempty" jsonschema:"新建或内容改写时提交完整内容"`
	Style     Appearance       `json:"style" jsonschema:"可调整排版、颜色、字级和画幅。省略值沿用上版或使用默认值"`
	Evidence  []EvidenceRef    `json:"evidence" jsonschema:"本次实际查阅的 1 至 12 条依据。改外观也须重查原资料和语境。使用原图或演示时包含其关联原页或图号"`
	Verified  string           `json:"verified" jsonschema:"写明实际做过的独立复核、条件与未决项，至少 8 个字"`
	Reason    string           `json:"reason" jsonschema:"新建意图或此次修改说明"`
}
type PersonalRevision struct {
	DetailedCredit bool             `json:"detailedCredit,omitempty"`
	ParentDigest   string           `json:"parentDigest,omitempty"`
	PreviewDigests []string         `json:"previewDigests,omitempty"`
	Format         string           `json:"format"`
	ID             string           `json:"id"`
	Family         string           `json:"family"`
	Created        string           `json:"created"`
	Depth          int              `json:"depth"`
	Source         string           `json:"source"`
	BaseHash       string           `json:"baseHash,omitempty"`
	ScientificHash string           `json:"scientificHash"`
	Input          SaveRevision     `json:"input"`
	Checks         []StatementCheck `json:"checks,omitempty"`
	Geometry       *CompoundRecord  `json:"geometry,omitempty"`
}
type reviewEvent struct {
	Format   string `json:"format"`
	Family   string `json:"family"`
	ID       string `json:"id"`
	Digest   string `json:"digest"`
	Reviewed string `json:"reviewed"`
	Via      string `json:"via,omitempty"`
	Use      bool   `json:"use"`
	Note     string `json:"note"`
}
type RevisionSummary struct {
	ID      string       `json:"id"`
	Family  string       `json:"family"`
	Parent  string       `json:"parent,omitempty"`
	Base    string       `json:"base,omitempty"`
	Created string       `json:"created"`
	Depth   int          `json:"depth"`
	Status  string       `json:"status"`
	Group   string       `json:"group"`
	Title   string       `json:"title"`
	Summary string       `json:"summary"`
	Lessons []string     `json:"lessons"`
	Tags    []string     `json:"tags,omitempty"`
	Source  string       `json:"source"`
	Review  *reviewEvent `json:"review,omitempty"`
}
type PersonalSearch struct {
	Query       string `json:"query,omitempty" jsonschema:"检索标题、主题词、课目、讲解、分组或来源。省略则列出最近的素材"`
	Lesson      string `json:"lesson,omitempty" jsonschema:"课目编号"`
	Group       string `json:"group,omitempty" jsonschema:"限指定的个人分组"`
	Family      string `json:"family,omitempty" jsonschema:"限定某份个人资料的修订系列"`
	AllVersions bool   `json:"allVersions,omitempty" jsonschema:"默认只列老师已选用版本。查找草稿、比较历史或继续改稿时设 true"`
	Limit       int    `json:"limit,omitempty" jsonschema:"最多返回 100 项，默认 16"`
	Offset      int    `json:"offset,omitempty" jsonschema:"分页起始偏移，默认 0"`
}
type PersonalResults struct {
	Total   int               `json:"total"`
	Items   []RevisionSummary `json:"items"`
	Skipped int               `json:"skipped,omitempty"`
	Next    int               `json:"next,omitempty"`
	Scope   string            `json:"scope"`
}
type PersonalRead struct {
	Step  int    `json:"step,omitempty" jsonschema:"预览图的序号，0 为总览，后面按 reactions 和 panels 的顺序从 1 计"`
	ID    string `json:"id" jsonschema:"个人资料的确切 CV-… 版本号"`
	Image bool   `json:"image,omitempty" jsonschema:"返回该版本的实际配图预览，检查取景、文字和条件"`
}
type revisionEntry struct {
	rev    *PersonalRevision
	digest string
	status string
	review *reviewEvent
}
type revisionIndex struct {
	entries map[string]*revisionEntry
	reviews map[string]*reviewEvent
	skipped int
}

func keySuffix() string {
	var b [10]byte
	if _, e := rand.Read(b[:]); e != nil {
		panic(e)
	}
	return hex.EncodeToString(b[:])
}
func valueDigest(b []byte) string { return fmt.Sprintf("%x", sha256.Sum256(b)) }
func (r *revisionEntry) summary() RevisionSummary {
	s := r.rev
	d := s.Input.Content
	return RevisionSummary{ID: s.ID, Family: s.Family, Parent: s.Input.Parent, Base: s.Input.Base, Created: s.Created, Depth: s.Depth, Status: r.status, Group: d.Group, Title: d.Title, Summary: d.Summary, Lessons: d.Lessons, Tags: d.Tags, Source: s.Source, Review: r.review}
}
func regularBytes(root *os.Root, name string, limit int64) ([]byte, error) {
	if !filepath.IsLocal(name) || filepath.Base(name) != name {
		return nil, fs.ErrInvalid
	}
	fi, e := root.Lstat(name)
	if e != nil {
		return nil, e
	}
	if !fi.Mode().IsRegular() || fi.Size() > limit {
		return nil, fs.ErrInvalid
	}
	f, e := root.Open(name)
	if e != nil {
		return nil, e
	}
	defer f.Close()
	b, e := io.ReadAll(io.LimitReader(f, limit+1))
	if int64(len(b)) > limit {
		return nil, fs.ErrInvalid
	}
	return b, e
}

// Private drafts are immutable data records. A revision is written under a new
// name. A separate append-only decision selects the current classroom version.
func (l *Library) personalIndex() (revisionIndex, error) {
	idx := revisionIndex{map[string]*revisionEntry{}, map[string]*reviewEvent{}, 0}
	root, e := l.subfolder(personalFolder, false)
	if os.IsNotExist(e) {
		return idx, nil
	}
	if e != nil {
		return idx, e
	}
	defer root.Close()
	files, e := fs.ReadDir(root.FS(), ".")
	if e != nil {
		return idx, e
	}
	prior := map[string]*reviewEvent{}
	for _, d := range files {
		k := d.Name()
		if eventKey.MatchString(k) {
			b, e := regularBytes(root, k, 8192)
			var event reviewEvent
			if e != nil || json.Unmarshal(b, &event) != nil || event.Format != reviewFormat || !revisionKey.MatchString(event.ID) || !revisionKey.MatchString(event.Family) {
				idx.skipped++
				continue
			}
			idx.reviews[event.Family] = &event
			if event.Use {
				prior[event.ID] = &event
			}
			continue
		}
		id := strings.TrimSuffix(k, ".json")
		if !revisionKey.MatchString(id) || k != id+".json" {
			continue
		}
		b, e := regularBytes(root, k, personalLimit)
		var v PersonalRevision
		if e != nil || json.Unmarshal(b, &v) != nil || v.Format != revisionFormat || v.ID != id || v.Input.Content == nil || !revisionKey.MatchString(v.Family) || v.Depth < 1 || l.page[v.Source] == nil {
			idx.skipped++
			continue
		}
		idx.entries[id] = &revisionEntry{rev: &v, digest: valueDigest(b), status: "草稿"}
	}
	checks := newMaterialCheck(l)
	for _, entry := range idx.entries {
		v := entry.rev
		if chainErr := idx.checkChain(entry); chainErr != nil {
			entry.status = chainErr.Error()
			continue
		}
		if old := prior[v.ID]; old != nil && old.Digest == entry.digest {
			entry.status = "曾选用"
			entry.review = old
		}
		if event := idx.reviews[v.Family]; event != nil && event.ID == v.ID {
			if event.Digest != entry.digest {
				entry.status = "文件已变动"
				continue
			}
			entry.review = event
			if event.Use {
				entry.status = "已选用"
				if l.verifyPictures(v) != nil {
					entry.status = "版本配图已变动"
				}
			} else {
				entry.status = "已停用"
			}
		}
		if v.BaseHash != "" {
			stamp, _, e := checks.fingerprint(v.Input)
			if e != nil || stamp != v.BaseHash {
				entry.status = "底稿有更新"
			}
		}
	}
	return idx, nil
}
func (idx revisionIndex) get(id string) (*revisionEntry, error) {
	v := idx.entries[id]
	if v == nil {
		return nil, errors.New("个人版本不存在，请先查询有效版本号")
	}
	return v, nil
}
func (idx revisionIndex) search(in PersonalSearch, chemical string) PersonalResults {
	out := PersonalResults{Items: []RevisionSummary{}, Skipped: idx.skipped, Scope: "个人素材是独立参考，草稿和曾用版本请勿自动当作当前资料。老师看过具体版本后可在 Kimi 对话中明确选择，或用本机界面选用。未选择的稿件不进入默认检索。"}
	score := map[string]int{}
	q := clean(in.Query)
	for id, e := range idx.entries {
		s := e.rev
		data := s.Input.Content
		if (!in.AllVersions && e.status != "已选用") || (in.Family != "" && s.Family != in.Family) || (in.Group != "" && data.Group != in.Group) || (in.Lesson != "" && !slices.Contains(data.Lessons, in.Lesson)) {
			continue
		}
		if q != "" {
			head := join(data.Group, data.Title, strings.Join(data.Tags, "|"), id, s.Input.Base, strings.Join(data.Lessons, "|"))
			body := join(data.Summary, data.Scope, data.Body, string(toJSON(data.Panels)), string(toJSON(data.Reactions)), string(toJSON(s.Input.Evidence)))
			if chemical != "" {
				text := strings.Join([]string{data.Title, data.Summary, data.Body, strings.Join(data.Tags, " "), data.Scope}, " ")
				for _, rx := range data.Reactions {
					text += " " + rx.Equation
				}
				for _, p := range data.Panels {
					text += " " + p.Heading + " " + p.Text
				}
				if data.Molecule != nil {
					text += " " + data.Molecule.Formula
				}
				if !strings.Contains(formulaIndex(text), notation(chemical)) {
					continue
				}
				score[id] += 160
			}
			if strings.Contains(head, q) {
				score[id] += 100
			}
			if strings.Contains(body, q) {
				score[id] += 25
			}
			for _, key := range append(slices.Clone(data.Tags), data.Title, s.Input.Base) {
				tag := clean(key)
				if utf8.RuneCountInString(tag) >= 2 && strings.Contains(q, tag) {
					score[id] += 10
				}
			}
			if score[id] == 0 {
				continue
			}
		}
		entrySummary := e.summary()
		entrySummary.Review = nil
		out.Items = append(out.Items, entrySummary)
	}
	sort.Slice(out.Items, func(i, j int) bool {
		x, y := out.Items[i], out.Items[j]
		if score[x.ID] != score[y.ID] {
			return score[x.ID] > score[y.ID]
		}
		if x.Created != y.Created {
			return x.Created > y.Created
		}
		return x.ID < y.ID
	})
	out.Total = len(out.Items)
	lo := min(max(0, in.Offset), out.Total)
	hi := min(out.Total, lo+capLimit(in.Limit, 16, 100))
	out.Items = out.Items[lo:hi]
	if hi < out.Total {
		out.Next = hi
	}
	return out
}
func (l *Library) personalSearch(in PersonalSearch) (PersonalResults, error) {
	if in.Offset < 0 || in.Limit < 0 || in.Limit > 100 || utf8.RuneCountInString(in.Query) > 480 || in.Lesson != "" && l.lesson[in.Lesson] == nil {
		return PersonalResults{}, errors.New("请检查关键词、课目与分页范围")
	}
	idx, e := l.personalIndex()
	if e != nil {
		return PersonalResults{}, e
	}
	return idx.search(in, l.exactCompound(in.Query)), nil
}
func (l *Library) relevantPersonal(q, lesson string) []RevisionSummary {
	out, e := l.personalSearch(PersonalSearch{Query: q, Lesson: lesson, Limit: 4})
	if e != nil {
		return nil
	}
	return out.Items
}

func (l *Library) baseSignature(base string) (string, string, error) {
	if base == "" {
		return "", "", nil
	}
	vis, num, step := strings.Cut(base, "@")
	if a := l.asset[vis]; a != nil {
		digest := sha256.New()
		source := a.Source
		digest.Write(toJSON([]any{a.ID, a.Source, a.Name, a.Tip, a.Guide, a.Origin, a.Parts, a.Question, a.Additional, a.Kind}))
		file := "webp"
		if m := l.models[a.ID]; len(m) > 0 {
			digest.Write(m)
		}
		for _, p := range a.Parts {
			digest.Write(l.models[p])
		}
		if step {
			n, e := strconv.Atoi(num)
			if e != nil || n < 1 || n > a.StepCount || strconv.Itoa(n) != num {
				return "", "", errors.New("分步图序号无效，请查 read_visual")
			}
			frames, e := l.frames(a)
			if e != nil {
				return "", "", e
			}
			source = frames[n-1].Source
			digest.Write(toJSON(frames[n-1]))
			full, e := l.materialFile(a, "steps.json")
			if e != nil {
				return "", "", e
			}
			digest.Write(full)
			file = fmt.Sprintf("s%02d.webp", n)
		}
		art, e := l.materialFile(a, file)
		if e != nil {
			return "", "", e
		}
		digest.Write(art)
		return hex.EncodeToString(digest.Sum(nil)), source, nil
	}
	var page *Page
	var fg *Figure
	if f := l.figure[base]; f != nil {
		page = l.page[f.Source]
		fg = f
	} else {
		page = l.page[base]
	}
	if page == nil {
		return "", "", errors.New("底稿须使用有效演示 ID、分步图 ID@序号、教材图号或页号")
	}
	raw, e := os.ReadFile(filepath.Join(l.root, "pages", strconv.Itoa(page.Book), strconv.Itoa(page.PDF)+".js"))
	if e != nil {
		return "", "", fmt.Errorf("无法读取关联教材原图 %s", page.ID)
	}
	return valueDigest(toJSON([]any{l.Books[page.Book-1].SHA256, page.ID, fg, page.Text, page.Support, l.Tables[base], valueDigest(raw)})), page.ID, nil
}
func checkText(label, text string, lo, hi int) error {
	n := utf8.RuneCountInString(strings.TrimSpace(text))
	if n < lo || n > hi || utf8.RuneCountInString(text) > hi || strings.IndexFunc(text, func(r rune) bool {
		return r != '\n' && r != '\r' && r != '\t' && unicode.IsControl(r) || unicode.Is(unicode.Cf, r)
	}) >= 0 {
		return fmt.Errorf("%s 请用 %d 至 %d 字规范文本", label, lo, hi)
	}
	return nil
}
func (l *Library) checkReferences(refs []EvidenceRef, base, source string) error {
	if len(refs) < 1 || len(refs) > 12 {
		return errors.New("每次新建和修改都要提交实际查阅的 1 至 12 条依据")
	}
	seen := map[string]bool{}
	for i := range refs {
		item := &refs[i]
		item.Ref = strings.TrimSpace(item.Ref)
		seen[item.Ref] = true
		if e := checkText("查阅发现", item.Finding, 5, 560); e != nil {
			return e
		}
		if e := checkText("证据位置", item.Locator, 0, 200); e != nil {
			return e
		}
		if e := checkText("短引", item.Quote, 0, 160); e != nil {
			return e
		}
		p := l.page[item.Ref]
		if f := l.figure[item.Ref]; f != nil {
			p = l.page[f.Source]
			seen[p.ID] = true
			item.Title = caption(p, l.Books) + " · " + f.Name + " " + f.Caption
			if item.Locator == "" {
				item.Locator = f.Name + " " + f.Caption
			}
		} else if p != nil {
			item.Title = caption(p, l.Books)
		}
		if strings.TrimSpace(item.Quote) == "" && strings.TrimSpace(item.Locator) == "" {
			return errors.New("每条依据请写清数据或图文位置。教材也可以提供短引核对")
		}
		if p != nil {
			table := item.Ref
			if citesNO2Table(*item) {
				table = "B3-P66#2"
			}
			if err := l.checkTableFinding(table, item.Finding); err != nil {
				return err
			}
			if item.Quote != "" {
				q := quoteNorm(item.Quote)
				if l.figure[item.Ref] != nil {
					if !l.figureQuote(item.Ref, q) {
						return fmt.Errorf("%s 只能逐字核验具体表头或数据格。图文依据请使用 locator，正文引文请另列整页", item.Ref)
					}
				} else if q == "" || !strings.Contains(quoteNorm(p.Text), q) {
					return fmt.Errorf("%s 的原句未在文本层匹配，若是图文证据请对照原图并填写 locator", item.Ref)
				}
			}
			continue
		}
		if !validPublicURL(item.Ref) || item.Quote != "" {
			return errors.New("外部依据请用公开 HTTPS 资料页，不带登录信息或临时访问令牌，填写 title、locator 和 finding。quote 仅用于教材")
		}
		if e := checkText("资料标题", item.Title, 2, 160); e != nil {
			return e
		}
	}
	if l.figure[base] != nil && !seen[base] {
		return errors.New("修改原图须核对底稿的具体图号 " + base)
	}
	if source != "" && !seen[source] {
		return errors.New("本次改稿应重新查阅底稿的关联教材 " + source)
	}
	return nil
}

func colorComponents(text string) [3]float64 {
	var c [3]float64
	if !rgbKey.MatchString(text) {
		return c
	}
	for i := range c {
		v, _ := strconv.ParseUint(text[1+2*i:3+2*i], 16, 8)
		c[i] = float64(v) / 255
	}
	return c
}
func lightness(s string) float64 {
	c := colorComponents(s)
	for i, v := range c {
		if v <= .04045 {
			c[i] = v / 12.92
		} else {
			c[i] = math.Pow((v+.055)/1.055, 2.4)
		}
	}
	return .2126*c[0] + .7152*c[1] + .0722*c[2]
}
func colorContrast(x, y string) float64 {
	a, b := lightness(x)+.05, lightness(y)+.05
	return max(a, b) / min(a, b)
}
func hydrateStyle(s *Appearance, old *Appearance, molecule bool) error {
	if old == nil {
		old = &Appearance{Layout: "right", Background: "#F4F8FA", Ink: "#183249", Accent: "#00685D", Size: 100, Ratio: "16:9"}
	}
	for dst, src := range map[*string]string{&s.Layout: old.Layout, &s.Background: old.Background, &s.Ink: old.Ink, &s.Accent: old.Accent, &s.Ratio: old.Ratio} {
		if *dst == "" {
			*dst = src
		}
	}
	if s.Size == 0 {
		s.Size = old.Size
	}
	if !slices.Contains([]string{"left", "right", "stack", "center"}, s.Layout) || !slices.Contains([]string{"16:9", "4:3", "1:1"}, s.Ratio) || s.Size < 85 || s.Size > 140 {
		return errors.New("请核对布局、画幅和文字比例")
	}
	for _, c := range []string{s.Background, s.Ink, s.Accent} {
		if !rgbKey.MatchString(c) {
			return errors.New("颜色应为 #RRGGBB")
		}
	}
	if colorContrast(s.Background, s.Ink) < 4.5 || colorContrast(s.Background, s.Accent) < 3 {
		return errors.New("文字与底色对比不足，正文至少 4.5∶1，强调色至少 3∶1")
	}
	if molecule && s.Orientation == nil {
		s.Orientation = slices.Clone(old.Orientation)
	}
	if len(s.Orientation) > 0 {
		if !molecule || len(s.Orientation) != 3 {
			return errors.New("只有新增分子的初始视角可指定三个旋转角度")
		}
		for _, v := range s.Orientation {
			if math.Abs(v) > 360 || math.IsNaN(v) {
				return errors.New("视角请用 -360 到 360 度")
			}
		}
	}
	return nil
}

func checkMaterialContent(l *Library, d *MaterialContent) ([]StatementCheck, error) {
	if d == nil {
		return nil, errors.New("请提供素材的完整 content")
	}
	texts := []struct {
		name, text string
		min, max   int
	}{{"资料分组", d.Group, 1, 36}, {"素材名", d.Title, 2, 54}, {"核心解释", d.Summary, 5, 128}, {"适用范围", d.Scope, 4, 140}, {"详细说明", d.Body, 0, 6000}}
	for _, t := range texts {
		if e := checkText(t.name, t.text, t.min, t.max); e != nil {
			return nil, e
		}
		if containsEquation(t.text) {
			return nil, errors.New("反应方程式请单列在 reactions 中并注明条件，便于核对元素和电荷")
		}
		if strings.ContainsAny(t.text, "\r\n\t") && t.name != "详细说明" {
			return nil, fmt.Errorf("%s 限一行", t.name)
		}
	}
	if len(d.Tags) > 16 || len(d.Lessons) < 1 || len(d.Lessons) > 10 || len(d.Panels)+len(d.Reactions) > 12 {
		return nil, errors.New("需 1 至 10 个关联课目、至多 16 个主题词，图解步骤和反应合计不超过 12 项")
	}
	for _, v := range d.Tags {
		if containsEquation(v) {
			return nil, errors.New("主题词请勿混入反应方程式")
		}
		if e := checkText("主题词", v, 1, 48); e != nil {
			return nil, e
		}
	}
	for _, id := range d.Lessons {
		if l.lesson[id] == nil {
			return nil, fmt.Errorf("请核实课目 %s", excerpt(id, 12))
		}
	}
	for _, part := range d.Panels {
		if containsEquation(part.Heading) || containsEquation(part.Text) {
			return nil, errors.New("分步中的反应方程式请移到 reactions 中，保留条件说明")
		}
		if e := checkText("小标题", part.Heading, 1, 36); e != nil {
			return nil, e
		}
		if e := checkText("分步说明", part.Text, 2, 160); e != nil {
			return nil, e
		}
	}
	var valid []StatementCheck
	for i, c := range d.Reactions {
		if containsEquation(c.Condition) {
			return nil, errors.New("请不要在条件中混入另一个方程式")
		}
		if e := checkText("反应条件", c.Condition, 2, 95); e != nil {
			return nil, e
		}
		proof, e := validateStatement(c)
		if e != nil {
			return nil, fmt.Errorf("第 %d 个反应，%w", i+1, e)
		}
		if e = checkKnownCondition(proof.Display, c.Condition); e != nil {
			return nil, fmt.Errorf("第 %d 个反应，%w", i+1, e)
		}
		valid = append(valid, proof)
	}
	return valid, nil
}

var errNewMolecule = errors.New("新增或更换分子会在另存时联网核查，请先核对资料")

type offlinePreviewKey struct{}

func (l *Library) newRevision(ctx context.Context, in SaveRevision) (*PersonalRevision, error) {
	v := &PersonalRevision{Format: revisionFormat, DetailedCredit: true, ID: "CV-" + keySuffix(), Depth: 1, Created: time.Now().UTC().Format(time.RFC3339Nano)}
	v.Family = v.ID
	var old *PersonalRevision
	var oldStyle *Appearance
	if in.Parent != "" {
		idx, e := l.personalIndex()
		if e != nil {
			return nil, e
		}
		entry, e := idx.get(in.Parent)
		if e != nil {
			return nil, e
		}
		if e = idx.checkChain(entry); e != nil {
			return nil, e
		}
		old = entry.rev
		v.ParentDigest = entry.digest
		oldStyle = &old.Input.Style
		v.Depth = old.Depth + 1
		v.Family = old.Family
		if in.Base != "" && in.Base != old.Input.Base {
			return nil, errors.New("沿用上版的底稿编号。改用另一底稿请新建系列")
		}
		in.Base = old.Input.Base
		if in.StyleOnly {
			if in.Content != nil {
				return nil, errors.New("只改风格时请省略 content")
			}
			in.Content = old.Input.Content
		}
	} else if in.StyleOnly {
		return nil, errors.New("只改风格需要给出已有个人素材版本号 parent")
	}
	if e := checkText("核查记录", in.Verified, 8, 1200); e != nil {
		return nil, e
	}
	if e := checkText("修改说明", in.Reason, 2, 300); e != nil {
		return nil, e
	}
	checks, e := checkMaterialContent(l, in.Content)
	if e != nil {
		return nil, e
	}
	v.Checks = checks
	stamp, source, e := l.materialFingerprint(in)
	if e != nil {
		return nil, e
	}
	if e = l.checkReferences(in.Evidence, in.Base, source); e != nil {
		return nil, e
	}
	if e = l.checkClassroomTable(in); e != nil {
		return nil, e
	}
	if old != nil && (in.StyleOnly || bytes.Equal(toJSON(in.Content), toJSON(old.Input.Content))) && !sameEvidence(in.Evidence, old.Input.Evidence) {
		return nil, errors.New("仅改外观须逐条沿用并复核原证据。需要纠正依据时同时修订相关内容或适用范围")
	}
	v.BaseHash = stamp
	if source == "" {
		k := l.lesson[in.Content.Lessons[0]]
		source = fmt.Sprintf("B%d-P%d", k.Book, k.Start)
		for _, ref := range in.Evidence {
			if p := l.page[ref.Ref]; p != nil {
				source = p.ID
				break
			}
			if f := l.figure[ref.Ref]; f != nil {
				source = f.Source
				break
			}
		}
	}
	if in.StyleOnly {
		source = old.Source
	}
	v.Source = source
	model := in.Content.Molecule
	if e = hydrateStyle(&in.Style, oldStyle, model != nil); e != nil {
		return nil, e
	}
	if model != nil {
		if in.Base != "" {
			return nil, errors.New("新增分子与已有演示应分别建档")
		}
		if e = validateCompoundID(*model); e != nil {
			return nil, e
		}
		if old != nil && old.Input.Content.Molecule != nil && *old.Input.Content.Molecule == *model && old.Geometry != nil && checkCompound(*model, old.Geometry) == nil {
			v.Geometry = old.Geometry
		} else {
			if ctx.Value(offlinePreviewKey{}) == true {
				return nil, errNewMolecule
			}
			v.Geometry, e = lookupCompound(ctx, *model)
			if e != nil {
				return nil, e
			}
		}
		if e = l.checkCompoundName(*model, v.Geometry); e != nil {
			return nil, e
		}
	}
	v.Input = in
	v.ScientificHash = valueDigest(toJSON([]any{v.Input.Base, v.BaseHash, v.Input.Content, v.Geometry, v.Input.Evidence}))
	if in.StyleOnly && (v.ScientificHash != old.ScientificHash || v.Source != old.Source) {
		return nil, errors.New("上版科学内容或定位与当前底稿不一致，请恢复原资料或完整复核后另存")
	}
	return v, nil
}
func (l *Library) writeRevision(ctx context.Context, in SaveRevision) (*PersonalRevision, error) {
	v, e := l.newRevision(ctx, in)
	if e != nil {
		return nil, e
	}
	// Check every printable asset, including the final step, before creating
	// any file. Otherwise an unsupported glyph could silently defeat export.
	art, e := l.originalView(v)
	if e != nil {
		return nil, e
	}
	var snapshots [][]byte
	for step := 0; step <= len(v.Input.Content.Panels)+len(v.Checks); step++ {
		if e = ctx.Err(); e != nil {
			return nil, e
		}
		img, _, e := l.drawRevision(v, step, art)
		if e != nil {
			return nil, fmt.Errorf("第 %d 张图无法输出，%w", step+1, e)
		}
		jpg, e := jpgPreview(img, 1450)
		if e != nil {
			return nil, e
		}
		snapshots = append(snapshots, jpg)
		v.PreviewDigests = append(v.PreviewDigests, valueDigest(jpg))
	}
	b := toJSON(v)
	if len(b) > personalLimit {
		return nil, errors.New("素材记录超过 1 MiB")
	}
	root, e := l.subfolder(personalFolder, true)
	if e != nil {
		return nil, e
	}
	defer root.Close()
	saved := []string{}
	ok := false
	defer func() {
		if !ok {
			for _, k := range saved {
				_ = root.Remove(k)
			}
		}
	}()
	for i, jpg := range snapshots {
		key := cachedPreviewName(v.ID, i)
		if e = writeExport(root, key, jpg); e != nil {
			return nil, e
		}
		saved = append(saved, key)
	}
	if e = writeExport(root, v.ID+".json", b); e != nil {
		return nil, e
	}
	ok = true
	return v, nil
}

type approvalInput struct {
	ID     string `json:"id"`
	Digest string `json:"digest"`
	Use    bool   `json:"use"`
	Note   string `json:"note"`
}

func (l *Library) reviewRevision(in approvalInput) (reviewEvent, error) {
	return l.recordReview(in, "", "")
}
func (l *Library) recordReview(in approvalInput, via, observed string) (reviewEvent, error) {
	var event reviewEvent
	// The GUI, Kimi Code and Kimi Work may be separate processes. Serialize
	// the fresh index read, version check and append across all three.
	root, e := l.subfolder(personalFolder, true)
	if e != nil {
		return event, e
	}
	defer root.Close()
	guard, e := root.OpenFile(".choice.lock", os.O_RDWR|os.O_CREATE, 0600)
	if e != nil {
		return event, e
	}
	defer guard.Close()
	if e = lockChoices(guard); e != nil {
		return event, fmt.Errorf("暂时不能独占选用记录，请稍后重新查看当前版本再决定：%w", e)
	}
	idx, e := l.personalIndex()
	if e != nil {
		return event, e
	}
	record, e := idx.get(in.ID)
	if e != nil {
		return event, e
	}
	v := record.rev
	if observed != "" && observed != idx.choiceStamp(v.Family) {
		return event, errors.New("当前选用记录已变化，请重新读回这个版本并核对老师希望保留哪一版")
	}
	if in.Digest != record.digest {
		return event, errors.New("版本已变动，请刷新后复核")
	}
	if e = checkText("复核意见", in.Note, 2, 320); e != nil {
		return event, e
	}
	if in.Use {
		if e = idx.checkChain(record); e != nil {
			return event, e
		}
		if !slices.Contains([]string{"草稿", "已停用", "曾选用", "已选用"}, record.status) {
			return event, errors.New("当前记录或底稿已变动，需复核后另存")
		}
		if e = l.verifyPictures(v); e != nil {
			return event, e
		}
		if e = l.validateRevision(v); e != nil {
			return event, e
		}
	} else if record.status != "已选用" {
		return event, errors.New("只可停止使用当前选定的版本")
	}
	now := time.Now().UTC()
	event = reviewEvent{Format: reviewFormat, Via: via, Family: v.Family, ID: v.ID, Digest: record.digest, Reviewed: now.Format(time.RFC3339Nano), Use: in.Use, Note: in.Note}
	e = writeExport(root, fmt.Sprintf("review-%019d-%s.json", now.UnixNano(), keySuffix()), toJSON(event))
	return event, e
}
func (l *Library) validateRevision(v *PersonalRevision) error {
	if v == nil || !revisionKey.MatchString(v.ID) || v.Input.Content == nil || l.page[v.Source] == nil {
		return errors.New("个人版本不完整")
	}
	a := v.Input
	checks, e := checkMaterialContent(l, a.Content)
	if e != nil {
		return e
	}
	if !bytes.Equal(toJSON(checks), toJSON(v.Checks)) {
		return errors.New("反应记录已变化，请重新校核")
	}
	if e = hydrateStyle(&a.Style, nil, v.Geometry != nil); e != nil {
		return e
	}
	base, source, e := l.materialFingerprint(a)
	if e != nil || base != v.BaseHash || source != "" && source != v.Source {
		return errors.New("关联底稿已更新，请重新查阅后另存新版本")
	}
	if e = l.checkReferences(slices.Clone(a.Evidence), a.Base, source); e != nil {
		return e
	}
	if e = l.checkClassroomTable(a); e != nil {
		return e
	}
	if m := a.Content.Molecule; m != nil {
		if e = l.checkCompoundName(*m, v.Geometry); e != nil {
			return e
		}
		if e = checkCompound(*m, v.Geometry); e != nil {
			return e
		}
	} else if v.Geometry != nil {
		return errors.New("分子来源记录不完整")
	}
	if valueDigest(toJSON([]any{a.Base, base, a.Content, v.Geometry, a.Evidence})) != v.ScientificHash {
		return errors.New("科学数据与保存时的核查记录不同，请另存复核")
	}
	return nil
}
