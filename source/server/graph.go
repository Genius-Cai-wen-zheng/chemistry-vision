package main

import (
	"errors"
	"fmt"
	"slices"
	"strings"
)

type TeachingPath struct {
	Group    string   `json:"group"`
	Title    string   `json:"title"`
	Question string   `json:"question"`
	Summary  string   `json:"summary"`
	IDs      []string `json:"ids"`
	Visuals  []string `json:"visuals"`
}
type TraceInput struct {
	Route int    `json:"route,omitempty" jsonschema:"查看主题串讲的编号。留空列出所有路线，或用 from、to 查询自定路线"`
	From  string `json:"from,omitempty" jsonschema:"起点课目 ID，如 122。单独给出时列出包含该课的主题串讲"`
	To    string `json:"to,omitempty" jsonschema:"终点课目 ID，如 334。与 from 同时指定，用课间联系生成短路线"`
}

func connection(e map[string]string, start string) string {
	if e["from"] == start {
		return e["to"]
	}
	if e["to"] == start {
		return e["from"]
	}
	return ""
}
func (l *Library) between(a, b string) []string {
	queue := [][]string{{a}}
	seen := map[string]bool{a: true}
	for len(queue) > 0 {
		chain := queue[0]
		queue = queue[1:]
		x := chain[len(chain)-1]
		if x == b {
			return chain
		}
		for _, edge := range l.lesson[x].Relation {
			y := connection(edge, x)
			if l.lesson[y] != nil && !seen[y] {
				seen[y] = true
				queue = append(queue, append(slices.Clone(chain), y))
			}
		}
	}
	return nil
}
func (l *Library) trace(in TraceInput) (any, error) {
	a, b := strings.ToUpper(strings.TrimSpace(in.From)), strings.ToUpper(strings.TrimSpace(in.To))
	if a != "" && l.lesson[a] == nil || b != "" && l.lesson[b] == nil {
		return nil, errors.New("请从 get_lesson 的目录选取起点和终点")
	}
	if b != "" && a == "" {
		return nil, errors.New("请同时提供起点 from")
	}
	if in.Route < 0 || in.Route > len(l.Threads) {
		return nil, fmt.Errorf("请在 1 至 %d 之间选择路线", len(l.Threads))
	}
	if in.Route > 0 && a != "" {
		return nil, errors.New("用 route 选择主题串讲，或仅用 from、to 自定起终点")
	}
	if in.Route == 0 && b == "" {
		options := []map[string]any{}
		for i, t := range l.Threads {
			if a == "" || slices.Contains(t.IDs, a) {
				options = append(options, map[string]any{"route": i + 1, "group": t.Group, "title": t.Title, "ids": t.IDs})
			}
		}
		return map[string]any{"routes": options, "tip": "提供 route 编号查看教学主问题、逐课演示和小结。"}, nil
	}
	t := TeachingPath{}
	if in.Route > 0 {
		t = l.Threads[in.Route-1]
	} else {
		t.IDs = l.between(a, b)
		if len(t.IDs) == 0 {
			return nil, errors.New("两课没有连通路线")
		}
		t.Title = l.lesson[a].Title + " → " + l.lesson[b].Title
	}
	steps := []map[string]any{}
	for i, id := range t.IDs {
		lesson := l.lesson[id]
		if lesson == nil {
			return nil, fmt.Errorf("课目无效 %s", id)
		}
		item := map[string]any{"id": id, "title": lesson.Title, "book": lesson.Book, "lessonQuestion": lesson.Question, "sources": []string{}}
		var refs []string
		for _, s := range lesson.Steps {
			refs = append(refs, s.Source)
		}
		item["sources"] = refs
		if len(t.Visuals) > i {
			visual := l.asset[t.Visuals[i]]
			if visual == nil || !slices.Contains(visual.Lessons, id) {
				return nil, fmt.Errorf("串讲演示缺失或关联无效 %s", t.Visuals[i])
			}
			item["visual"] = map[string]any{"id": visual.ID, "name": visual.Name, "source": visual.Source, "tip": visual.Tip}
		}
		if i+1 < len(t.IDs) {
			for _, e := range lesson.Relation {
				if connection(e, id) == t.IDs[i+1] {
					item["connection"] = e
					break
				}
			}
			if item["connection"] == nil {
				return nil, errors.New("无连续的课目关系")
			}
		}
		steps = append(steps, item)
	}
	return map[string]any{"title": t.Title, "question": t.Question, "summary": t.Summary, "steps": steps, "notice": "路线与小结为教学建议。自选起终点时取联系步数最少的一条路径。可逆向使用，保留老师原定顺序，关键事实须核对教材原页。"}, nil
}
