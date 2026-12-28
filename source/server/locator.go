package main

import (
	"regexp"
	"strconv"
	"strings"
)

// Parse printed references before token ranking. A paper number is not the
// one-based PDF index. The edition's page table is the authority for both.
var (
	bookMarker     = regexp.MustCompile(`(选择性必修|选必|必修)第?([一二三123])册?`)
	paperMarker    = regexp.MustCompile(`(pdf(?:顺序)?|纸书|纸质|印刷)?第?([0-9]{1,4})页`)
	sectionMarker  = regexp.MustCompile(`第?([一二三123])章第?([一二三四五六123456])节`)
	numberMarker   = regexp.MustCompile(`[图表]\d+-\d+-\d+`)
	idMarker       = regexp.MustCompile(`(?:^|[^a-z0-9])b([1-5])-([pd])(\d+)(?:$|[^0-9])`)
	dashNormalizer = strings.NewReplacer("—", "-", "–", "-", "－", "-", "‑", "-")
)

type bookLocator struct {
	book, paper, pdf int
	section, figure  string
	impossible       bool
}

func ordinal(s string) int {
	if n, e := strconv.Atoi(s); e == nil {
		return n
	}
	for i, v := range []rune("一二三四五六") {
		if string(v) == s {
			return i + 1
		}
	}
	return 0
}

func locate(query string, book int) bookLocator {
	q := dashNormalizer.Replace(clean(query))
	var ref bookLocator
	if a := bookMarker.FindAllStringSubmatch(q, 2); len(a) == 1 {
		ref.book = ordinal(a[0][2])
		if a[0][1] != "必修" {
			ref.book += 2
		} else if ref.book > 2 {
			return bookLocator{impossible: true}
		}
	} else if len(a) > 1 {
		return ref
	}
	if m := idMarker.FindStringSubmatch(q); m != nil && strings.Count(q, "-p")+strings.Count(q, "-d") == 1 {
		n, _ := strconv.Atoi(m[3])
		if ref.book != 0 && ref.book != ordinal(m[1]) || n == 0 {
			return bookLocator{impossible: true}
		}
		ref.book = ordinal(m[1])
		if m[2] == "p" {
			ref.paper = n
		} else {
			ref.pdf = n
		}
	}
	volume := ref.book
	if volume == 0 {
		volume = book
	}
	if hits := numberMarker.FindAllString(q, 2); len(hits) == 1 {
		ref.figure = hits[0]
	}
	if volume > 0 {
		if m := sectionMarker.FindStringSubmatch(q); m != nil {
			ref.section = strconv.Itoa(volume) + strconv.Itoa(ordinal(m[1])) + strconv.Itoa(ordinal(m[2]))
		}
		if matches := paperMarker.FindAllStringSubmatch(q, 2); len(matches) == 1 && ref.paper == 0 && ref.pdf == 0 {
			m := matches[0]
			// Avoid mistaking a requested slide count for a textbook reference.
			if m[1] != "" || strings.Contains(m[0], "第") || bookMarker.ReplaceAllString(q, "") == m[0] {
				n, _ := strconv.Atoi(m[2])
				if n == 0 {
					ref.impossible = true
				} else if strings.HasPrefix(m[1], "pdf") {
					ref.pdf = n
				} else {
					ref.paper = n
				}
			}
		}
	}
	return ref
}
func (r bookLocator) matches(p *Page) bool {
	if r.impossible || r.book != 0 && r.book != p.Book || r.paper != 0 && r.paper != p.Paper || r.pdf != 0 && r.pdf != p.PDF || r.section != "" && p.Lesson != r.section {
		return false
	}
	if r.figure != "" {
		for _, f := range p.Figures {
			if strings.TrimSuffix(dashNormalizer.Replace(clean(f.Name)), "(续)") == r.figure {
				return true
			}
		}
		return false
	}
	return true
}
