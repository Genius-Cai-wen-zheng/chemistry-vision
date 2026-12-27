package main

import (
	"strings"
)

// A catalog title identifies a curated link, even when the textbook uses
// different words. The link can be a teaching association. It is not proof
// that the illustration, coordinates or entire title occur on the page.
type titleEntry struct {
	source  string
	lesson  string // only topics require disambiguation by lesson
	visuals []string
	exact   bool
}

type titleMatches struct {
	pages   map[string]int
	visuals map[string]int
}

func titleKey(text string) string {
	// Normalize subscript typography and spaces, never element case.
	return strings.Join(strings.Fields(notationChars(text)), "")
}

func (l *Library) indexTitles() {
	l.titles = make(map[string][]titleEntry)
	add := func(k string, e titleEntry) {
		if key := titleKey(k); key != "" {
			l.titles[key] = append(l.titles[key], e)
		}
	}
	for _, a := range l.Assets {
		entry := titleEntry{source: a.Source, visuals: []string{a.ID}, exact: true}
		add(a.ID, entry)
		add(a.Name, entry)
		if title, ok := strings.CutPrefix(a.Name, "讲评 · "); ok {
			add(title, entry)
		}
	}
	for _, lesson := range l.Lessons {
		for _, t := range lesson.Topics {
			add(t.Text, titleEntry{source: t.Source, lesson: lesson.ID, visuals: t.Visuals})
		}
	}
}

// Quoted titles in a teaching brief must be complete. Do not infer an
// entry from a short substring (e.g. a compound name in a reaction).
var titleCloses = map[rune]rune{'「': '」', '『': '』', '“': '”', '《': '》', '"': '"', '‘': '’'}

// A title can itself contain paired Chinese quotes, as in
// 课堂上用“物质分类与碳的“价—类”二维图”. Resolve only complete
// outer titles. A missing quote on one line must not consume the next.
func quotedTitles(query string, resolve func(string)) {
	closing := []rune{}
	s := []rune(query)
	start, count := 0, 0
	for i, r := range s {
		if r == '\n' || r == '\r' || i-start > 121 {
			closing = closing[:0]
		}
		if n := len(closing); n > 0 && closing[n-1] == r {
			closing = closing[:n-1]
			if n == 1 {
				resolve(string(s[start+1 : i]))
				count++
				if count >= 32 {
					return
				}
			}
		} else if end, ok := titleCloses[r]; ok {
			if len(closing) == 0 {
				start = i
			}
			closing = append(closing, end)
		}
	}
}

func (l *Library) named(query, lesson string) titleMatches {
	var m titleMatches
	resolve := func(title string) {
		entries := l.titles[titleKey(title)]
		if len(entries) == 0 {
			return
		}
		unique := true
		for _, e := range entries {
			if e.source != entries[0].source {
				unique = false
				break
			}
		}
		for _, e := range entries {
			// "练习与活动" occurs across 45 units. Never pin a random unit.
			if !unique && (lesson == "" || lesson != e.lesson) {
				continue
			}
			if m.pages == nil {
				m = titleMatches{map[string]int{}, map[string]int{}}
			}
			priority := 1
			if e.exact {
				priority = 2
			}
			m.pages[e.source] = max(m.pages[e.source], priority)
			for _, v := range e.visuals {
				m.visuals[v] = max(m.visuals[v], priority)
			}
		}
	}
	q := excerpt(query, 5000)
	resolve(q)
	if len(m.pages) == 0 {
		quotedTitles(q, resolve)
	}
	return m
}
