package main

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"os"
	"slices"
)

// Parameters and labels come from the actual interactive view used to make
// each image. This keeps the physical state available after a PNG is embedded.
type DisplayParameter struct {
	Label string `json:"label"`
	Value string `json:"value"`
}
type VisualFrame struct {
	Source      string             `json:"source,omitempty"`
	Question    string             `json:"question,omitempty"`
	Name        string             `json:"name"`
	Caption     string             `json:"caption,omitempty"`
	Explanation string             `json:"explanation,omitempty"`
	Parameters  []DisplayParameter `json:"parameters,omitempty"`
	Stats       [][]string         `json:"stats,omitempty"`
}

// HTML deep links and personal notes restore a finite, recorded view.
// No selector, script or arbitrary control vector is accepted from the URL.
type frameInput struct {
	Input [][2]float64 `json:"input"`
}

func (l *Library) frameInputs(a *Asset) ([]frameInput, error) {
	if a.StepCount == 0 {
		return nil, nil
	}
	raw, err := l.materialFile(a, "steps.json")
	var data []frameInput
	if err != nil || json.Unmarshal(raw, &data) != nil || len(data) != a.StepCount || a.StepCount > 64 {
		return nil, fmt.Errorf("%s 的分步演示参数无效，请检查素材文件", a.ID)
	}
	for _, f := range data {
		if len(f.Input) == 0 || len(f.Input) > 32 {
			return nil, errors.New("分步演示参数不完整")
		}
		for _, pair := range f.Input {
			if pair[0] < 0 || pair[0] > 63 || pair[0] != float64(int(pair[0])) {
				return nil, errors.New("演示控件序号无效")
			}
		}
	}
	return data, nil
}

type FrameSelection struct {
	ID      string `json:"id" jsonschema:"已列入 visuals 的演示 ID"`
	Numbers []int  `json:"numbers" jsonschema:"想取用的分步图序号，从 1 起，按这里的次序输出"`
}

func (l *Library) frames(a *Asset) ([]VisualFrame, error) {
	if a.StepCount == 0 {
		return nil, nil
	}
	raw, err := l.materialFile(a, "steps.json")
	var frames []VisualFrame
	if err != nil || json.Unmarshal(raw, &frames) != nil || len(frames) != a.StepCount || a.StepCount > 64 {
		return nil, fmt.Errorf("%s 的分步图数据缺失或有误", a.ID)
	}
	for i := range frames {
		v := &frames[i]
		if v.Source == "" {
			v.Source = a.Source
		}
		if (v.Source != a.Source && !slices.Contains(a.Additional, v.Source)) || l.page[v.Source] == nil {
			return nil, fmt.Errorf("%s 第 %d 步的教材引用未登记", a.ID, i+1)
		}
		if v.Question == "" {
			v.Question = a.Question
		}
	}
	return frames, nil
}
func selectedFrames(demos []*Asset, in MaterialsInput) (map[string][]int, error) {
	chosen := map[string][]int{}
	all := slices.Contains(in.VisualFormats, "steps")
	if all && len(in.StepSelection) > 0 {
		return nil, errors.New("指定 stepSelection 时不需要同时请求全部 steps")
	}
	if len(in.StepSelection) > len(demos) {
		return nil, errors.New("每个分步图组须对应 visuals 中的一个演示")
	}
	count := 0
	for _, a := range demos {
		if all && a.StepCount > 0 {
			for n := 1; n <= a.StepCount; n++ {
				chosen[a.ID] = append(chosen[a.ID], n)
				count++
			}
		}
		for _, group := range in.StepSelection {
			if a.ID != group.ID {
				continue
			}
			if len(group.Numbers) == 0 || len(chosen[a.ID]) != 0 || len(group.Numbers) > a.StepCount {
				return nil, fmt.Errorf("请为 %s 指定一组有效的分步图序号", a.ID)
			}
			for _, n := range group.Numbers {
				if n < 1 || n > a.StepCount || slices.Contains(chosen[a.ID], n) {
					return nil, fmt.Errorf("请检查 %s 的序号，不能重复或超出范围", a.ID)
				}
				chosen[a.ID] = append(chosen[a.ID], n)
				count++
			}
		}
	}
	if !all && len(chosen) != len(in.StepSelection) {
		return nil, errors.New("请将所需的分步图对应演示列入 visuals")
	}
	if count > 240 {
		return nil, errors.New("每次最多输出 240 张分步图，请分批取用")
	}
	return chosen, nil
}
func (l *Library) exportFrames(ctx context.Context, root *os.Root, m *materialRecord, a *Asset, ns []int, prefix string, hints map[string]any) error {
	if len(ns) == 0 {
		return nil
	}
	steps, e := l.frames(a)
	if e != nil {
		return e
	}
	vector := slices.Contains(a.Formats, "svg")
	for _, n := range ns {
		if e = ctx.Err(); e != nil {
			return e
		}
		name := fmt.Sprintf("%s-S%02d", prefix, n)
		id := fmt.Sprintf("%s@%d", a.ID, n)
		frame := steps[n-1]
		hints[id] = frame
		p := l.page[frame.Source]
		part := &materialRecord{ID: id, Name: frame.Name, Type: "分步图", Source: p.ID, Lesson: p.Lesson, Location: p.Location, Citation: caption(p, l.Books), Files: map[string]string{"png": name + ".png"}}
		im, err := l.frameImage(a, n)
		if err != nil {
			return err
		}
		if err = savePNG(root, part, im); err != nil {
			return err
		}
		if vector {
			b, err := l.materialFile(a, fmt.Sprintf("s%02d.svg", n))
			if err != nil {
				return err
			}
			part.Files["svg"] = name + ".svg"
			if err = writeExport(root, name+".svg", b); err != nil {
				return err
			}
		}
		m.Steps = append(m.Steps, part)
	}
	return nil
}
