package main

import (
	"fmt"
	"math"
	"regexp"
	"sort"
	"strings"
)

// Every source region uses thousandths of a PDF page.
func validCrop(a []int) bool {
	return len(a) == 4 && a[0] >= 0 && a[1] >= 0 && a[2] >= 10 && a[3] >= 10 && a[0] <= 990 && a[1] <= 990 && a[2] <= 1000-a[0] && a[3] <= 1000-a[1]
}

type FigureInput struct {
	Query  string `json:"query,omitempty" jsonschema:"查图表号、标题、内容关键词、化学式或 code，如 铜锌原电池、图2-2-17。可留空按书页顺序列出"`
	Book   int    `json:"book,omitempty" jsonschema:"限定册次，1、2 是必修第一、二册，3、4、5 是选择性必修 1、2、3"`
	Lesson string `json:"lesson,omitempty" jsonschema:"限定课目 ID，来自 get_lesson"`
	Source string `json:"source,omitempty" jsonschema:"检索页标识，如 B4-P57。限定在该原页"`
	Kind   string `json:"kind,omitempty" jsonschema:"可限定类别，如 插图、表格、续表、实验、结构式、反应式。留空跨类别"`
	Offset int    `json:"offset,omitempty" jsonschema:"略过前几项，默认 0"`
	Limit  int    `json:"limit,omitempty" jsonschema:"最多输出 36 项，默认 8"`
}
type FigureHit struct {
	*Figure
	Location  string `json:"location"`
	Lesson    string `json:"lesson,omitempty"`
	Match     string `json:"match,omitempty"`
	Companion string `json:"companion,omitempty"`
	score     float64
}
type FigureList struct {
	Count int         `json:"total"`
	Hits  []FigureHit `json:"figures"`
	Next  int         `json:"nextOffset,omitempty"`
	Guide string      `json:"guide"`
}

var figureNum = regexp.MustCompile(`^[图表]\d+-\d+-\d+(?:\(续\))?$`)

func (l *Library) companion(f *Figure) string {
	if f.Kind != "表格" && f.Kind != "续表" {
		return ""
	}
	p := l.page[f.Source]
	step := 1
	name := f.Name + "（续）"
	if f.Kind == "续表" {
		name = strings.TrimSuffix(f.Name, "（续）")
		step = -1
	}
	if next := l.page[fmt.Sprintf("B%d-D%d", p.Book, p.PDF+step)]; next != nil {
		for _, v := range next.Figures {
			if v.Name == name {
				return v.Code
			}
		}
	}
	return ""
}
func (l *Library) figures(in FigureInput) (FigureList, error) {
	result := FigureList{Hits: []FigureHit{}, Guide: "用 read_chemistry_page 的 figure 填 code 并指定 image=true 核图。需要文件时把 code 放入 export_materials 的 figures。companion 指向跨页表的另一部分。若有 tabular，用对应的 figure 查表，可得 columns、rows 与提示。"}
	in.Lesson = strings.ToUpper(strings.TrimSpace(in.Lesson))
	in.Source = strings.ToUpper(strings.TrimSpace(in.Source))
	if in.Offset < 0 || in.Book < 0 || in.Book > 5 || in.Lesson != "" && l.lesson[in.Lesson] == nil || in.Source != "" && l.page[in.Source] == nil {
		return result, fmt.Errorf("请核对册次、课目、页标识或起始位置")
	}
	query := strings.TrimSpace(excerpt(in.Query, 500))
	q := clean(query)
	loc := locate(query, in.Book)
	q = dashNormalizer.Replace(q)
	if loc.figure != "" && !strings.Contains(q, "#") {
		q = loc.figure
	}
	raw := q
	if exact := l.exactCompound(query); exact != "" {
		q = notation(exact)
	}
	number := figureNum.MatchString(q)
	code := strings.Contains(q, "#")
	tokens := l.tokens(query)
	all := []FigureHit{}
	for _, p := range l.Pages {
		if in.Source != "" && l.page[in.Source] != p || in.Lesson != "" && p.Lesson != in.Lesson || in.Book > 0 && p.Book != in.Book || len(p.Figures) == 0 || !loc.matches(p) {
			continue
		}
		for i := range p.Figures {
			f := &p.Figures[i]
			if in.Kind != "" && in.Kind != f.Kind {
				continue
			}
			score, match := 0., ""
			if raw != "" {
				if code && clean(f.Code) != q || number && clean(f.Name) != q && clean(f.Name) != q+"(续)" {
					continue
				}
				switch {
				case clean(f.Code) == q || clean(f.Name) == q || clean(f.Caption) == q:
					score = 10000
					match = "编号或标题"
				case clean(f.Name) == q+"(续)":
					score = 9990
					match = "续表"
				case l.page[strings.ToUpper(query)] == p:
					score = 5000
					match = "所在页"
				case strings.Contains(f.index, q):
					score = 108
					match = "图表"
				}
				direct, around := 0., 0.
				for _, t := range tokens {
					if strings.Contains(f.index, t.term) {
						direct += t.weight * 2.6
					}
					if strings.Contains(p.head, t.term) {
						around += t.weight * .57
					} else if strings.Contains(p.full, t.term) {
						around += t.weight * .18
					}
				}
				if direct == 0 && score == 0 {
					// Do not attach every picture on a page for incidental body mentions.
					if around == 0 || !strings.Contains(p.head, q) && !strings.Contains(p.full, q) {
						continue
					}
					score = math.Min(around, 12)
					match = "同页提及，须核图"
				} else {
					if match == "" {
						match = "图表关联"
					}
					score += direct + math.Min(around, 30)
				}
			}
			all = append(all, FigureHit{f, p.Location, p.Lesson, match, l.companion(f), score})
		}
	}
	sort.SliceStable(all, func(i, j int) bool { return all[i].score > all[j].score })
	result.Count = len(all)
	first := min(in.Offset, len(all))
	end := min(first+capLimit(in.Limit, 8, 36), len(all))
	result.Hits = all[first:end]
	if end < len(all) {
		result.Next = end
	}
	return result, nil
}
