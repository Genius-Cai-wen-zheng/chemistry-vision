package main

import (
	"bytes"
	"encoding/base64"
	"encoding/json"
	"errors"
	"fmt"
	"golang.org/x/text/unicode/norm"
	"math"
	"os"
	"path/filepath"
	"regexp"
	"slices"
	"sort"
	"strings"
	"unicode"
	"unicode/utf8"
)

type Book struct {
	Asset    string `json:"asset"`
	SHA256   string `json:"sha256"`
	PageURL  string `json:"page"`
	Periodic int    `json:"periodic"`
	Title    string `json:"title"`
	Short    string `json:"short"`
	Pages    int    `json:"pages"`
	Offset   int    `json:"offset"`
	Last     int    `json:"last"`
}
type Figure struct {
	Tabular  string `json:"tabular,omitempty"`
	Code     string `json:"code"`
	Source   string `json:"source"`
	Kind     string `json:"kind"`
	Crop     []int  `json:"crop"`
	Keywords string `json:"keywords,omitempty"`
	index    string
	Name     string  `json:"name"`
	Caption  string  `json:"caption"`
	X        float64 `json:"x"`
	Y        float64 `json:"y"`
}
type PageNote struct {
	AuthorityName string   `json:"authorityName,omitempty"`
	AlsoName      string   `json:"alsoName,omitempty"`
	Tags          string   `json:"tags,omitempty"`
	Brief         string   `json:"brief,omitempty"`
	Caution       string   `json:"caution,omitempty"`
	Connect       []string `json:"connect,omitempty"`
	Authority     string   `json:"authority,omitempty"`
	Also          string   `json:"also,omitempty"`
}
type Page struct {
	Support                *PageNote `json:"support,omitempty"`
	Guide                  []Topic   `json:"guide,omitempty"`
	ID                     string    `json:"id"`
	Book                   int       `json:"book"`
	PDF                    int       `json:"pdf"`
	Paper                  int       `json:"paper"`
	Location               string    `json:"location"`
	Title                  string    `json:"title"`
	Lesson                 string    `json:"lesson,omitempty"`
	Text                   string    `json:"text"`
	Topics                 []string  `json:"topics"`
	Figures                []Figure  `json:"figures"`
	full, head, fig, terms string
}
type Step struct {
	Title    string `json:"title"`
	Point    string `json:"point"`
	Task     string `json:"task"`
	Note     string `json:"note"`
	Source   string `json:"source"`
	Evidence string `json:"evidence"`
}
type Topic struct {
	Mode    string   `json:"mode"`
	Hint    string   `json:"hint,omitempty"`
	Visuals []string `json:"visuals,omitempty"`
	Source  string   `json:"source"`
	Text    string   `json:"text"`
}
type Curation struct {
	Step   int    `json:"step"`
	Visual string `json:"visual"`
}
type Lesson struct {
	Curation []Curation          `json:"curation"`
	ID       string              `json:"id"`
	Title    string              `json:"title"`
	Book     int                 `json:"book"`
	Chapter  string              `json:"chapter"`
	Sec      string              `json:"sec"`
	Start    int                 `json:"start"`
	End      int                 `json:"end"`
	Topic    string              `json:"topic"`
	Question string              `json:"question"`
	Terms    []string            `json:"terms"`
	Steps    []Step              `json:"steps"`
	Pitfall  string              `json:"pitfall"`
	Takeaway string              `json:"takeaway"`
	Board    string              `json:"board"`
	Topics   []Topic             `json:"topics"`
	Relation []map[string]string `json:"relation"`
}
type Asset struct {
	LinkedModels    []string    `json:"linkedModels,omitempty"`
	ModelNote       string      `json:"modelNote,omitempty"`
	Reaction        *Conversion `json:"reaction,omitempty"`
	Key             string      `json:"key"`
	StepCount       int         `json:"stepCount,omitempty"`
	Kind            string      `json:"kind"`
	Question        string      `json:"question,omitempty"`
	Guide           string      `json:"guide,omitempty"`
	Parts           []string    `json:"parts,omitempty"`
	Formats         []string    `json:"formats,omitempty"`
	Additional      []string    `json:"additional,omitempty"`
	ID              string      `json:"id"`
	Name            string      `json:"name"`
	Category        string      `json:"category"`
	Source          string      `json:"source"`
	Keywords        []string    `json:"keywords"`
	Tip             string      `json:"tip"`
	Lessons         []string    `json:"lessons"`
	Origin          string      `json:"origin,omitempty"`
	head, terms     string
	tipKey, nameKey string
}
type Library struct {
	Tables     map[string]*TableData
	models     map[string]json.RawMessage
	Threads    []TeachingPath
	Version    int
	Vocabulary [][]string
	groups     map[string][]string
	lower      map[string]string
	Books      []Book
	Assets     []*Asset
	Lessons    []*Lesson
	Pages      []*Page
	root       string
	workspace  string
	figure     map[string]*Figure
	asset      map[string]*Asset
	page       map[string]*Page
	lesson     map[string]*Lesson
	words      []string
	titles     map[string][]titleEntry
}

var chargePattern = regexp.MustCompile(`\^([0-9]{0,2}[+-])`)

func notationChars(s string) string {
	s = norm.NFKC.String(s)
	s = strings.ReplaceAll(s, "−", "-")
	if strings.Contains(s, "^") {
		s = chargePattern.ReplaceAllString(s, "$1")
	}
	return s
}
func clean(s string) string {
	return strings.Map(func(r rune) rune {
		if unicode.IsSpace(r) || r == '\uFEFF' || r == '\u200B' {
			return -1
		}
		return unicode.ToLower(r)
	}, notationChars(s))
}
func excerpt(s string, limit int) string {
	if utf8.RuneCountInString(s) <= limit {
		return s
	}
	return string([]rune(s)[:limit]) + "…"
}
func join(values ...string) string { return clean(strings.Join(values, "|")) }
func load(root string) (*Library, error) {
	b, err := os.ReadFile(filepath.Join(root, "data", "library.json"))
	if err != nil {
		return nil, fmt.Errorf("请完整解压化学视界。无法读取教材索引 %w", err)
	}
	l := &Library{root: root, workspace: root, figure: map[string]*Figure{}, asset: map[string]*Asset{}, page: map[string]*Page{}, lesson: map[string]*Lesson{}}
	if err = json.Unmarshal(b, l); err != nil {
		return nil, err
	}
	if l.Version != 1 || len(l.Pages) != 778 || len(l.Books) != 5 || len(l.Lessons) != 65 {
		return nil, errors.New("教材索引不完整或与当前程序版本不匹配")
	}
	if raw, e := os.ReadFile(filepath.Join(root, "data", "models.json")); e != nil || json.Unmarshal(raw, &l.models) != nil {
		return nil, errors.New("缺少模型数据")
	}
	for i, book := range l.Books {
		if book.Asset != fmt.Sprintf("%d-Chemistry-%02d.pdf", 26+i, i+1) {
			return nil, errors.New("原书索引不符")
		}
	}
	if w := installedArea(root); w != "" {
		l.workspace = w
	}
	l.buildLexicon()
	vocab := map[string]bool{}
	for _, a := range l.Assets {
		if len(a.Key) != 18 || strings.Trim(a.Key, "0123456789abcdef") != "" || l.asset[a.ID] != nil {
			return nil, errors.New("演示编号异常 " + a.ID)
		}
		a.head = join(a.Name, a.ID) + formulaIndex(a.Name)
		a.tipKey, a.nameKey = clean(a.Tip), clean(a.Name)
		a.terms = join(a.Keywords...) + formulaIndex(strings.Join(a.Keywords, "|"))
		l.asset[a.ID] = a
		for _, w := range a.Keywords {
			if n := clean(w); utf8.RuneCountInString(n) > 1 {
				vocab[n] = true
			}
		}
	}
	for _, k := range l.Lessons {
		l.lesson[k.ID] = k
		for _, w := range append(slices.Clone(k.Terms), k.Title) {
			if n := clean(w); utf8.RuneCountInString(n) > 1 {
				vocab[n] = true
			}
		}
	}
	for w := range vocab {
		l.words = append(l.words, w)
	}
	slices.Sort(l.words)
	for _, p := range l.Pages {
		if p.Book < 1 || p.Book > 5 || p.PDF < 1 || p.PDF > l.Books[p.Book-1].Pages {
			return nil, errors.New("书册索引错误")
		}
		l.page[p.ID] = p
		l.page[fmt.Sprintf("B%d-D%d", p.Book, p.PDF)] = p
		p.full = clean(p.Text) + formulaIndex(p.Text)
		p.head = join(p.Title, strings.Join(p.Topics, "|")) + formulaIndex(strings.Join(p.Topics, "|"))
		if p.Support != nil {
			p.head += "|" + join(p.Support.Tags) + formulaIndex(p.Support.Tags)
		}
		if k := l.lesson[p.Lesson]; k != nil {
			p.terms = join(k.Terms...)
			for _, t := range k.Topics {
				if t.Source == p.ID {
					p.Guide = append(p.Guide, t)
				}
			}
			for _, x := range k.Steps {
				if x.Source == p.ID {
					p.head += "|" + join(x.Title, x.Point, x.Task, x.Note)
				}
			}
		}
		for j := range p.Figures {
			f := &p.Figures[j]
			if f.Source != p.ID || f.Code != fmt.Sprintf("%s#%d", p.ID, j+1) || f.Caption == "" || f.Kind == "" || !validCrop(f.Crop) || l.figure[f.Code] != nil {
				return nil, fmt.Errorf("教材图表索引异常 %s %s", p.ID, f.Name)
			}
			f.index = join(f.Name, f.Caption, f.Keywords) + formulaIndex(f.Caption+"|"+f.Keywords)
			l.figure[f.Code] = f
			p.fig += "|" + f.index
		}
	}
	l.indexTitles()
	if err := l.linkTables(); err != nil {
		return nil, err
	}
	return l, nil
}
func (l *Library) pageData(p *Page) (string, error) {
	key := fmt.Sprintf("%d/%d", p.Book, p.PDF)
	b, err := os.ReadFile(filepath.Join(l.root, "pages", key+".js"))
	if err != nil {
		return "", fmt.Errorf("缺少教材图像 %s。请完整解压应用", p.ID)
	}
	pre := []byte(`window.chemPage("` + key + `","data:image/webp;base64,`)
	post := []byte(`");`)
	if !bytes.HasPrefix(b, pre) || !bytes.HasSuffix(b, post) {
		return "", errors.New("教材图像格式错误")
	}
	encoded := b[len(pre) : len(b)-len(post)]
	raw, err := base64.StdEncoding.DecodeString(string(encoded))
	if err != nil || len(raw) < 20 || string(raw[0:4]) != "RIFF" || string(raw[8:12]) != "WEBP" {
		return "", errors.New("教材图像损坏")
	}
	return "data:image/webp;base64," + string(encoded), nil
}

var phrases = regexp.MustCompile(`[\p{Han}]+|[a-zA-Z][0-9A-Za-z]*|[0-9]+-[0-9]+-[0-9]+`)
var ignore = regexp.MustCompile(`^(老师|这节|一节|一堂|教学|教案|课件|知识|讲解|然后|要求|分钟|学生|希望|演示|请用|想讲|什么|怎么|重点|制作|需要|通过|结合|详细|提供|分析|导入|最后|掌握|我的|本课|进行|原文|教材|引入|课堂|使用|设计|高中|一个|问题|理解|实验)$`)

type token struct {
	term   string
	weight float64
}

func (l *Library) tokens(query string) []token {
	query = excerpt(query, 5000)
	q := clean(query)
	weights := map[string]float64{}
	add := func(s string, v float64) {
		if s != "" && weights[s] < v {
			weights[s] = v
		}
	}
	size := utf8.RuneCountInString(q)
	l.concepts(query, add)
	if size <= 36 && l.exactCompound(query) == "" && !pureLatin.MatchString(q) {
		add(q, 12)
	}
	for _, w := range l.words {
		if !pureLatin.MatchString(w) && strings.Contains(q, w) && !ignore.MatchString(w) {
			add(w, 2.5+math.Min(4, float64(utf8.RuneCountInString(w))*.7))
		}
	}
	for _, match := range phrases.FindAllString(q, -1) {
		if ignore.MatchString(match) || pureLatin.MatchString(match) {
			continue
		}
		r := []rune(match)
		if len(r) <= 10 && len(r) > 1 {
			add(match, 3)
		}
		if r[0] < 128 {
			continue
		}
		for i := 0; i+1 < len(r); i++ {
			if w := string(r[i : i+2]); !ignore.MatchString(w) {
				add(w, .8)
			}
		}
	}
	keys := make([]string, 0, len(weights))
	for w := range weights {
		keys = append(keys, w)
	}
	slices.Sort(keys)
	sort.SliceStable(keys, func(i, j int) bool { return weights[keys[i]] > weights[keys[j]] })
	tokens := []token{}
	for _, k := range keys[:min(len(keys), 72)] {
		df := 0
		for _, p := range l.Pages {
			if strings.Contains(p.full, k) || strings.Contains(p.head, k) || strings.Contains(p.fig, k) {
				df++
			}
		}
		if df == 0 {
			for _, a := range l.Assets {
				if strings.Contains(a.head, k) || strings.Contains(a.terms, k) {
					df++
					break
				}
			}
		}
		if df < 1 {
			continue
		}
		tokens = append(tokens, token{k, weights[k] * math.Log(1+800/float64(2+df))})
	}
	sort.SliceStable(tokens, func(i, j int) bool { return tokens[i].weight > tokens[j].weight })
	return tokens
}

type PageHit struct {
	Support  *PageNote `json:"support,omitempty"`
	ID       string    `json:"source"`
	Location string    `json:"location"`
	Lesson   string    `json:"lesson,omitempty"`
	Title    string    `json:"title"`
	Topics   []string  `json:"topics,omitempty"`
	Figures  []string  `json:"figures,omitempty"`
	Snippet  string    `json:"snippet"`
	score    float64
}

// When the matching line is a label or part of an equation, the conclusion
// can immediately follow it. Keep the adjacent sentence, with a hard bound
// on what an MCP search returns. Page coordinates remain the source of truth.
func clipSnippet(t string, limit int, focused bool) string {
	if focused {
		r := []rune(t)
		end := min(len(r), limit+100)
		for i := limit - 1; i < end; i++ {
			if strings.ContainsRune("。？！", r[i]) {
				return string(r[:i+1])
			}
		}
		limit += 100
	}
	return excerpt(t, limit)
}

func snippet(text, match string, focused bool) string {
	// Preserve original chemical notation for matching quotes as far as the PDF text layer allows.
	t := strings.Join(strings.Fields(text), " ")
	if match == "" {
		return clipSnippet(t, 170, focused)
	}
	n := clean(t)
	cut := strings.Index(n, strings.ToLower(strings.Trim(match, "\x01\x02")))
	if cut < 0 {
		return clipSnippet(t, 170, focused)
	}
	at := utf8.RuneCountInString(n[:cut])
	r := []rune(t)
	left := 0
	for j, c := range r {
		if at <= 35 {
			left = j
			break
		}
		if !unicode.IsSpace(c) {
			at--
		}
	}
	if left > 0 {
		return "…" + clipSnippet(string(r[left:]), 155, focused)
	}
	return clipSnippet(t, 170, focused)
}
func (l *Library) search(q string, b int, lesson string, figures bool, limit int) []PageHit {
	loc := locate(q, b)
	toks := l.tokens(q)
	named := l.named(q, lesson)
	cues := questionCues(q)
	cq, formula, keyword := clean(q), l.exactCompound(q), keyFor(strings.TrimSpace(q))
	anchors := map[string]float64{}
	pair := transferQuery(q)
	for _, a := range l.Assets {
		if m := a.Reaction.direction(pair); m > 0 {
			for j, id := range a.Reaction.Sources {
				value := float64(m*98 + 120)
				if j == 0 {
					value += 325
				}
				anchors[id] = math.Max(anchors[id], value)
			}
		}
		if a.Name == "" {
			continue
		}
		if a.nameKey == cq {
			anchors[a.Source] = 36
		}
		if a.Category == "分子" && len(a.Keywords) > 1 {
			if keyword == keyFor(a.Keywords[0]) {
				anchors[a.Source] = math.Max(anchors[a.Source], 36)
			} else if formula != "" && formula == a.Keywords[1] {
				anchors[a.Source] = math.Max(anchors[a.Source], 64)
			}
		}
	}

	all := []PageHit{}
	for _, p := range l.Pages {
		if b > 0 && p.Book != b || lesson != "" && lesson != p.Lesson || figures && len(p.Figures) == 0 || !loc.matches(p) {
			continue
		}
		score := 0.
		matched := ""
		if loc.paper != 0 || loc.pdf != 0 || loc.figure != "" || loc.section != "" || l.page[strings.ToUpper(strings.TrimSpace(q))] == p {
			score += 1e4
		}
		if loc.section != "" && l.lesson[loc.section] != nil && p.Paper == l.lesson[loc.section].Start {
			score += 1e4
		}
		for _, t := range toks {
			n := strings.Count(p.full, t.term)
			if n > 0 {
				if matched == "" {
					matched = t.term
				}
				score += t.weight * (1 + math.Log(float64(n))*.45)
			}
			if strings.Contains(p.fig, t.term) {
				if figures {
					score += t.weight * 5
				} else {
					score += t.weight * 2
				}
			}
			if strings.Contains(p.head, t.term) {
				score += t.weight * 1.6
			}
			if strings.Contains(p.terms, t.term) && (n > 0 || strings.Contains(p.head, t.term)) {
				score += t.weight * .6
			}
		}
		if score > 0 || pair != nil && anchors[p.ID] > 0 {
			if p.Support != nil {
				idx := join(p.Support.Tags) + formulaIndex(p.Support.Tags)
				count := 0
				for _, t := range toks {
					if strings.Contains(idx, t.term) {
						count++
					}
				}
				if count >= 2 {
					score *= 1.28
				}
			}
			score += anchors[p.ID]
			if !strings.Contains(q, "练习") && len(p.Topics) > 0 && strings.Contains(p.Topics[0], "练习") {
				score *= .7
			}
		}
		extra, focus := passageBoost(cues, p, score)
		score += extra
		if focus != "" {
			matched = focus
		}
		if score == 0 && cq != "" && named.pages[p.ID] == 0 {
			continue
		}
		if p.Paper == 0 && score < 1e4 {
			score *= .23
		}
		if p.Lesson == "" && score < 1e4 {
			score *= .58
		}
		figs := []string{}
		for _, f := range p.Figures {
			figs = append(figs, f.Code+" "+f.Name+" "+f.Caption)
		}
		all = append(all, PageHit{p.Support, p.ID, p.Location, p.Lesson, p.Title, p.Topics, figs, searchExcerpt(p, matched, cues, focus != ""), score})
	}
	sort.SliceStable(all, func(i, j int) bool {
		a, b := named.pages[all[i].ID], named.pages[all[j].ID]
		if a != b {
			return a > b
		}
		return all[i].score > all[j].score
	})
	if b > 0 || lesson != "" || len(all) <= limit {
		return all[:min(len(all), limit)]
	}
	// Retain strong cross-volume matches without padding results with incidental mentions.
	seen := map[int]bool{}
	lessonsSeen := map[string]int{}
	chosen := map[string]bool{}
	out := []PageHit{}
	for j, h := range all {
		vol := l.page[h.ID].Book
		if (j >= min(3, limit) || lessonsSeen[h.Lesson] >= 2) && (seen[vol] || h.score < all[0].score*.30) {
			continue
		}
		seen[vol] = true
		lessonsSeen[h.Lesson]++
		chosen[h.ID] = true
		out = append(out, h)
		if len(out) >= limit {
			return out
		}
	}
	for _, h := range all {
		if !chosen[h.ID] {
			out = append(out, h)
			if len(out) == limit {
				break
			}
		}
	}
	return out
}
func (l *Library) media(query, lesson string, limit int) []*Asset {
	tokens := l.tokens(query)
	named := l.named(query, lesson)
	pair := transferQuery(query)
	q := clean(query)
	strict := l.exactCompound(query)
	if strict != "" {
		q = notation(strict)
	}
	scores := map[string]float64{}
	assets := []*Asset{}
	contextWeights := map[string]float64{}
	if k := l.lesson[lesson]; k != nil && q != "" {
		for _, x := range k.Topics {
			scale := 1.
			if x.Mode == "相关" {
				scale = .45
			}
			text := clean(x.Text) + formulaIndex(x.Text)
			relevance := 0.
			for _, t := range tokens {
				if strings.Contains(text, t.term) {
					relevance += t.weight
				}
			}
			for _, id := range x.Visuals {
				contextWeights[id] = math.Max(contextWeights[id], math.Min(48, relevance*scale*.68))
			}
		}
	}
	if k := l.lesson[lesson]; k != nil && q == "" {
		for i, v := range k.Curation {
			contextWeights[v.Visual] = float64(250 - 30*i)
		}
	}
	for _, a := range l.Assets {
		related := slices.Contains(a.Lessons, lesson) && lesson != ""
		score := 0.
		if related {
			score += contextWeights[a.ID]
			score += 6
			if a.Category == "教材探究" {
				if q == "" {
					score += 20
				} else {
					score += 3
				}
			}
		}
		score += float64(a.Reaction.direction(pair)) * 580
		if strings.EqualFold(a.ID, query) {
			score += 10000
		}
		if q != "" && len(a.Keywords) > 0 && (keyFor(a.Keywords[0]) == q || a.Category == "分子" && len(a.Keywords) > 1 && keyFor(a.Keywords[1]) == q) {
			score += 200
		}
		if q != "" && strings.Contains(a.head, q) {
			score += 150
		}
		hits := 0
		keywords := "|" + a.terms + "|"
		for _, t := range tokens {
			switch {
			case strings.Contains(a.head, t.term):
				score += t.weight * 2.5
				hits++
			case strings.Contains(keywords, "|"+t.term+"|"):
				score += t.weight * 1.6
				hits++
			case strings.Contains(a.terms, t.term):
				score += t.weight
				hits++
			case strings.Contains(a.tipKey, t.term):
				score += t.weight * .5
			}
		}
		if hits > 1 {
			score *= 1 + float64(min(hits-1, 4))*.18
		}
		if named.visuals[a.ID] > 0 || score > 0 && (q == "" || hits > 0 || score > 15) || q == "" && lesson == "" {
			scores[a.ID] = score
			assets = append(assets, a)
		}
	}
	sort.SliceStable(assets, func(i, j int) bool {
		a, b := named.visuals[assets[i].ID], named.visuals[assets[j].ID]
		if a != b {
			return a > b
		}
		return scores[assets[i].ID] > scores[assets[j].ID]
	})
	return assets[:min(limit, len(assets))]
}
