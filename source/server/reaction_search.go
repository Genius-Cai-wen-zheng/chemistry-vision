package main

import (
	"regexp"
	"strings"
	"unicode"
)

// Deliberately keep conditions separate from the two sides of a reaction.
// For instance, an ethanol solution need not produce any ethanol.
type ReactionPart struct {
	Symbol      string `json:"symbol,omitempty"`
	Name        string `json:"name"`
	Label       string `json:"label"`
	Coefficient string `json:"coefficient"`
	Formula     string `json:"formula,omitempty"`
	Model       string `json:"model,omitempty"`
}
type Conversion struct {
	Group      string         `json:"group"`
	Type       string         `json:"type"`
	Conditions string         `json:"conditions"`
	Equation   string         `json:"equation"`
	Reactants  []ReactionPart `json:"reactants"`
	Products   []ReactionPart `json:"products"`
	Sources    []string       `json:"sources"`
}

var transition = regexp.MustCompile(`转化为|转化成|转变为|转变成|转为|制取|制得|制成|制备|得到|生成|合成出|变成|→|⟶|->|=>|到|制`)

const methodKeys = `氧化|还原|水解|消去|取代|加成|加氢|脱水|酯化|加聚|缩聚|缩合|脱羧|中和|酯交换|分解|裂化|置换`

var treatment = regexp.MustCompile(`(?:通过|经|发生|的)?(?:催化)?(` + methodKeys + `)(?:反应)?(?:后)?$`)

// Teachers often give just three search terms. Require an explicit process,
// a delimiter and exactly two substances to avoid inferring a product when
// the last keyword denotes a solvent, support or an unrelated condition.
var keywordReaction = regexp.MustCompile(`^([^\s,，、;；]{1,45})[\s,，、;；]+((?:催化)?(?:` + methodKeys + `)(?:反应)?)[\s,，、;；]+([^\s,，、;；]{1,45})[。?？]?$`)
var excludeProduct = regexp.MustCompile(`^(?:溶液|作溶剂|钠|钾|酯|醚|胺|氧化物|[A-Za-z0-9])`)

func conditionsKey(s string) string {
	return strings.Map(func(r rune) rune {
		if unicode.IsSpace(r) {
			return -1
		}
		return r
	}, notationChars(s))
}

type directedTerms struct {
	left, right string
	keywords    bool
}

func transferQuery(s string) *directedTerms {
	s = strings.TrimSpace(excerpt(s, 5000))
	if m := keywordReaction.FindStringSubmatch(notationChars(s)); m != nil {
		return &directedTerms{m[1] + m[2], strings.TrimRight(m[3], "。?？"), true}
	}
	parts := transition.Split(conditionsKey(s), 3)
	if len(parts) != 2 || parts[0] == "" || parts[1] == "" || strings.HasPrefix(parts[1], "作") || strings.HasPrefix(parts[1], "备课") {
		return nil
	}
	return &directedTerms{parts[0], parts[1], false}
}

func (c *Conversion) direction(pair *directedTerms) int {
	if c == nil || pair == nil {
		return 0
	}
	left := pair.left
	if method := treatment.FindStringSubmatch(left); method != nil {
		if !strings.Contains(c.Type, method[1]) && !(method[1] == "脱水" && c.Type == "消去") && !(method[1] == "加氢" && strings.Contains(c.Type, "加成")) {
			return 0
		}
		left = strings.TrimSuffix(left, method[0])
	}
	strength := 0
	matches := func(name string) bool {
		return name != "" && (left == name || !pair.keywords && strings.HasSuffix(left, name))
	}
	if c.Group == "卤代烃" && matches("卤代烃") {
		strength = 1
	}
	for _, part := range c.Reactants {
		for _, name := range []string{part.Name, part.Label, part.Formula} {
			if key := conditionsKey(name); matches(key) {
				strength = 2
			}
		}
	}
	if strength == 0 {
		return 0
	}
	for _, part := range c.Products {
		for _, name := range []string{part.Name, part.Label, part.Formula} {
			key := conditionsKey(name)
			rest, ok := strings.CutPrefix(pair.right, key)
			if key != "" && ok && (rest == "" || !pair.keywords && !excludeProduct.MatchString(rest)) {
				return strength
			}
		}
	}
	return 0
}
