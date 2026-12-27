package main

import (
	"golang.org/x/text/unicode/norm"
	"regexp"
	"strings"
	"unicode/utf8"
)

var latinWord = regexp.MustCompile(`[A-Za-z][A-Za-z0-9]*`)
var pureLatin = regexp.MustCompile(`^[A-Za-z][A-Za-z0-9]*$`)
var chemNotation = regexp.MustCompile(`^(?:[A-Z][a-z]?\d*)+$`)
var multiHan = regexp.MustCompile(`[\p{Han}]{2,}`)

// Delimit whole chemical tokens to keep CO, Co and CO2 distinct. Keep general
// concept matching independent of chemical notation and the case of IDs.
func notation(s string) string { return "\x01" + s + "\x02" }
func formulaIndex(text string) string {
	var out strings.Builder
	for _, w := range latinWord.FindAllString(norm.NFKC.String(text), -1) {
		out.WriteString(notation(w))
	}
	return out.String()
}
func (l *Library) buildLexicon() {
	l.groups = map[string][]string{}
	l.lower = map[string]string{}
	for _, arr := range l.Vocabulary {
		for _, name := range arr {
			w := norm.NFKC.String(name)
			if !pureLatin.MatchString(w) {
				continue
			}
			l.groups[w] = arr
			low := strings.ToLower(w)
			if prev, seen := l.lower[low]; seen && prev != w {
				l.lower[low] = ""
			} else {
				l.lower[low] = w
			}
		}
	}
}
func (l *Library) special(w string) string {
	if _, ok := l.groups[w]; ok {
		return w
	}
	if a := l.lower[strings.ToLower(w)]; a != "" {
		return a
	}
	if chemNotation.MatchString(w) {
		return w
	}
	return ""
}
func keyFor(w string) string {
	if pureLatin.MatchString(w) && chemNotation.MatchString(w) {
		return notation(w)
	}
	return clean(w)
}
func (l *Library) concepts(raw string, add func(string, float64)) {
	t := notationChars(raw)
	q := clean(t)
	match := map[string]bool{}
	for _, part := range latinWord.FindAllString(t, -1) {
		if w := l.special(part); w != "" {
			match[w] = true
			strength := 6.
			if strings.EqualFold(w, strings.TrimSpace(t)) {
				strength = 12
			}
			add(keyFor(w), strength)
		} else if len(part) > 1 {
			add(clean(part), 4)
		}
	}
	for _, group := range l.Vocabulary {
		top := 0.
		for _, w := range group {
			k := clean(w)
			if pureLatin.MatchString(w) {
				if match[w] {
					top = 4.5
				}
			} else if k == q {
				top = 4.5
			} else if utf8.RuneCountInString(k) > 1 && strings.Contains(q, k) {
				top = 3
			}
		}
		if top == 0 {
			continue
		}
		for _, w := range group {
			if utf8.RuneCountInString(w) == 1 && q != clean(w) {
				if !pureLatin.MatchString(w) {
					add(w, top*.46)
				}
				continue
			}
			add(keyFor(w), top)
		}
	}
	// Capture an exact molecule pair in Chinese even when both names are a
	// single character and were not recognized by the bigram tokenizer.
	for _, word := range []string{"水", "氨", "苯", "氮", "氢", "氧", "氯"} {
		if strings.Contains(q, word+"分子") || strings.Contains(q, word+"的键角") || strings.HasPrefix(q, word+"与") || strings.HasPrefix(q, word+"和") {
			add(word, 3.5)
		}
	}
}
func (l *Library) exactCompound(raw string) string {
	w := strings.TrimSpace(norm.NFKC.String(raw))
	if !pureLatin.MatchString(w) {
		return ""
	}
	if a := l.special(w); a != "" && chemNotation.MatchString(a) {
		return a
	}
	return ""
}
