package main

import (
	"regexp"
	"strings"
	"unicode/utf8"
)

// The text layer can switch between a name and a formula on consecutive
// lines. Reward passages in which the qualifications of the question
// occur together. These are *search cues*, never chemical equivalence,
// a proposed reaction, a quote or a computed result. Complete title links
// and explicit book/lesson filters take precedence.
type cue []string
type passage []cue

func (c cue) present(index string) bool {
	for _, k := range c {
		if strings.Contains(index, k) {
			return true
		}
	}
	return false
}

// Separate formulas from ordinary words to keep CO, Co, CO2 distinct.
// The reagent and the redox conditions are independent requirements.
var families = []struct {
	main       cue
	qualifiers passage
}{
	{cue{"高锰酸钾", notation("KMnO4")}, passage{
		{"酸性"}, {"酸性条件"}, {"氧化剂"}, {"还原剂"}, {"氧化还原反应"},
		{"褪色"}, {"碘化钾", notation("KI")}, {"硫酸亚铁", notation("FeSO4")},
		{"过氧化氢", "双氧水", notation("H2O2")},
		{"乙烯", notation("C2H4")}, {"乙醇", "酒精", notation("C2H5OH"), notation("CH3CH2OH")},
		{"乙炔", notation("C2H2")}, {"乙醛", notation("CH3CHO")}, {"甲苯"},
	}},
	{cue{"衍射"}, passage{
		{"键长"}, {"键角"}, {"周期性"}, {"晶胞参数"}, {"原子位置", "原子的位置", "原子坐标"},
		{"结构测定", "测定分子", "确定晶体结构", "测定晶体结构", "测定原子"},
		{"青蒿素"}, {"电子云密度"}, {"结构数据库"},
	}},
	{cue{"遗传信息"}, passage{
		{"传递", "转移"}, {"碱基"}, {"配对"}, {"序列"}, {"分子载体"}, {"核酸"},
		{notation("DNA")}, {notation("RNA")}, {"转录"}, {"表达"}, {"氢键"},
	}},
}

func questionCues(q string) []passage {
	text := clean(q) + formulaIndex(q)
	var out []passage
	for _, f := range families {
		if !f.main.present(text) {
			continue
		}
		want := passage{f.main}
		for _, c := range f.qualifiers {
			if c.present(text) {
				want = append(want, c)
			}
		}
		// A redox "role" can be on either side. Retrieve both designations
		// without assuming which applies in the given chemical environment.
		if len(want) == 1 && f.main[0] == "高锰酸钾" && strings.Contains(text, "角色") {
			want = append(want, cue{"氧化剂", "还原剂"})
		}
		out = append(out, want)
	}
	return out
}

func (terms passage) count(text string) int {
	if !terms[0].present(text) {
		return 0
	}
	n := 1
	for _, c := range terms[1:] {
		if c.present(text) {
			n++
		}
	}
	return n
}

// Some pages contain several picture labels and formulas before the first
// sentence stop. Inspect overlapping runs within each sentence and keep
// chemical words whole, so a window cut cannot turn CO2 into CO.
func (terms passage) nearby(text string) (int, string) {
	latin := func(r rune) bool { return (r >= 'A' && r <= 'Z') || (r >= 'a' && r <= 'z') || (r >= '0' && r <= '9') }
	nearest := 1
	var lead string
	for _, s := range strings.FieldsFunc(text, func(c rune) bool { return strings.ContainsRune("。！？；?!;", c) }) {
		r := []rune(strings.Join(strings.Fields(s), " "))
		for start := 0; start < len(r); start += 48 {
			left, right := start, min(start+96, len(r))
			for left > 0 && latin(r[left]) && latin(r[left-1]) {
				left--
			}
			for right < len(r) && latin(r[right-1]) && latin(r[right]) {
				right++
			}
			part := string(r[left:right])
			line := clean(part)
			if n := terms.count(line + formulaIndex(part)); n > nearest {
				nearest, lead = n, line
			}
			if right == len(r) {
				break
			}
		}
	}
	return nearest, lead
}

// Give priority to mentions in a single passage, not just on the same page.
// A local match also positions the displayed excerpt in the original text.
func passageBoost(groups []passage, p *Page, base float64) (float64, string) {
	score := 0.
	var best string
	bestCoverage := 0.
	for _, terms := range groups {
		matched := terms.count(p.full)
		if matched == 0 {
			continue
		}
		coverage := float64(matched) / float64(len(terms))
		score += (base*.8 + 48*float64(matched)) * coverage * coverage
		if matched < 2 {
			continue
		}
		nearest, lead := terms.nearby(p.Text)
		if nearest < 2 {
			continue
		}
		overlap := float64(nearest) / float64(len(terms))
		score += 36 * float64(nearest) * overlap * overlap
		if overlap > bestCoverage {
			bestCoverage = overlap
			best = lead
		}
	}
	return score, best
}

// A table can separate two parts of the answer (for instance B4 p.44,
// bond length and bond angle). Keep the original order, indicate omissions,
// and include only whole, short sentences present in the source.
var sentence = regexp.MustCompile(`[^。！？；?!;]+[。！？；?!;]`)

func searchExcerpt(p *Page, match string, cues []passage, focused bool) string {
	plain := snippet(p.Text, match, focused)
	if !focused {
		return plain
	}
	for _, terms := range cues {
		total := terms.count(p.full)
		if total < 3 || terms.count(clean(plain)+formulaIndex(plain)) == total {
			continue
		}
		var previous []string
		for _, s := range sentence.FindAllString(strings.Join(strings.Fields(p.Text), " "), -1) {
			s = strings.TrimSpace(s)
			if utf8.RuneCountInString(s) > 127 {
				continue
			}
			count := terms.count(clean(s) + formulaIndex(s))
			if count < 2 {
				continue
			}
			if count == total {
				return "…" + s + "…"
			}
			for _, first := range previous {
				pair := first + " … " + s
				if terms.count(clean(pair)+formulaIndex(pair)) == total {
					return "…" + pair + "…"
				}
			}
			previous = append(previous, s)
		}
	}
	return plain
}
