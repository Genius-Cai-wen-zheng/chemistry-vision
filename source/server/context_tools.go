package main

import (
	"context"
	"encoding/json"
	"fmt"
	"path/filepath"
	"strings"
	"unicode/utf8"

	"github.com/modelcontextprotocol/go-sdk/mcp"
)

type InspectInput struct {
	Step     int    `json:"step,omitempty" jsonschema:"有 stepCount 时，指定 1 起的分步图序号，读取该步参数、提问、讲解与教材出处。分步引用优先用 state.source 和 stateReference。与 image 合用可看该步。默认给出状态目录"`
	ID       string `json:"id" jsonschema:"find_visuals 得到的单个 ID"`
	Image    bool   `json:"image,omitempty" jsonschema:"true 返回演示或模型配图预览。取高清文件用 export_materials"`
	Geometry bool   `json:"geometry,omitempty" jsonschema:"对模型返回来源、分子坐标、连接表和按原坐标计算的距离与键角。比较图给出两份。对晶体或轨道则提供模型说明"`
}
type Citation struct {
	Source string `json:"source" jsonschema:"教材编号，如 B4-P57"`
	Figure string `json:"figure,omitempty" jsonschema:"可带图表 code，核对所属页"`
	Quote  string `json:"quote,omitempty" jsonschema:"可选逐字引文，至多 160 字。忽略空白字符匹配文本层。不要用意译"`
}
type CheckInput struct {
	Citations []Citation `json:"citations" jsonschema:"待核对的页号、图号与引文，1 至 80 条"`
}
type Checked struct {
	Citation
	OK       bool   `json:"ok"`
	Location string `json:"location,omitempty"`
	Credit   string `json:"credit,omitempty"`
	Issue    string `json:"issue,omitempty"`
}

func (l *Library) checkEvidence(in CheckInput) (any, error) {
	if len(in.Citations) == 0 || len(in.Citations) > 80 {
		return nil, fmt.Errorf("每次核对 1 至 80 项")
	}
	all := true
	results := []Checked{}
	for _, t := range in.Citations {
		r := Checked{Citation: t}
		p := l.page[strings.ToUpper(strings.TrimSpace(t.Source))]
		if p == nil {
			r.Issue = "原页编号无效"
		} else {
			r.Source = p.ID
			r.Location = p.Location
			r.Credit = caption(p, l.Books)
			if t.Figure != "" {
				f := l.figure[strings.ToUpper(strings.TrimSpace(t.Figure))]
				if f == nil || f.Source != p.ID {
					r.Issue = "所选图表不属于此页"
				} else if f.Kind == "插图" || f.Kind == "表格" || f.Kind == "续表" {
					r.Credit += "，" + f.Name
				}
			}
			if t.Quote != "" {
				q := quoteNorm(t.Quote)
				switch {
				case utf8.RuneCountInString(q) > 160 || q == "":
					r.Issue += " 请提供 1 至 160 字原句"
				case t.Figure != "":
					if !l.figureQuote(strings.ToUpper(strings.TrimSpace(t.Figure)), q) {
						r.Issue += " 引文未匹配该表的具体表头或数据格。图片请目视核对，正文另列原页"
					}
				case !strings.Contains(quoteNorm(p.Text), q):
					r.Issue += " 文本层未匹配原句，请按原图复核"
				}
			}
		}
		r.Issue = strings.TrimSpace(r.Issue)
		r.OK = r.Issue == ""
		if !r.OK {
			all = false
		}
		results = append(results, r)
	}
	return map[string]any{"ok": all, "checked": results, "scope": "只核对页号、图表归属、正文文字层或表格数据格的逐字匹配。数值、公式、条件和上下文仍要看原图，概括与推理需独立核实。"}, nil
}
func (l *Library) registerContext(s *mcp.Server, readings *readingLog) {
	type req = *mcp.CallToolRequest
	mcp.AddTool(s, tool("library_overview", "查看化学参考库", "确认当前连接、五册书目、教材定位方式、各类素材数量及教师工作文件夹。仅返回目录，无个人文件内容。", true), func(_ context.Context, _ req, in struct{}) (*mcp.CallToolResult, any, error) {
		counts := map[string]int{}
		for _, a := range l.Assets {
			counts[a.Category]++
		}
		figures := map[string]int{}
		for _, f := range l.figure {
			figures[f.Kind]++
		}
		return result(map[string]any{"name": "化学视界", "skill": skillName, "workspace": l.workspace, "database": filepath.Join(l.root, "data", "chemistry.sqlite"), "catalog": filepath.Join(l.root, "data", "library.json"), "models": filepath.Join(l.root, "data", "models.json"), "application": l.root, "plans": "教案", "exports": "备课素材", "books": l.Books, "lessonCount": len(l.Lessons), "pages": len(l.Pages), "visuals": counts, "figures": figures, "guide": "本库是私有参考源之一。允许联合网络检索、公开资料和独立推理，区分各自出处。用 get_lesson 查课目，search_chemistry 搜课堂问题，find_figures 查图表，find_visuals 定位演示。"}, nil)
	})
	mcp.AddTool(s, tool("read_visual", "查看模型和演示依据", "给出素材的操作提示、科学边界、可用格式和关联原页。linkedModels 是同主题的拓展模型编号，逐个调用 read_visual 或 export_materials。image 取预览，geometry 取真实模型坐标、连接或结构信息。", true), func(_ context.Context, _ req, in InspectInput) (*mcp.CallToolResult, any, error) {
		a := l.asset[strings.TrimSpace(in.ID)]
		if a == nil {
			return nil, nil, fmt.Errorf("无此演示，请通过 find_visuals 获取 id")
		}
		p := l.page[a.Source]
		payload := map[string]any{"visual": a, "reference": caption(p, l.Books), "location": p.Location, "guide": "关联教材表示主题出处。模拟数据和三维构型的依据另见 origin、guide 或 geometry。读取实物文件请用 export_materials。"}
		support := map[string]*PageNote{}
		for _, key := range append([]string{a.Source}, a.Additional...) {
			if pg := l.page[key]; pg != nil && pg.Support != nil {
				support[key] = pg.Support
			}
		}
		if len(support) > 0 {
			payload["pageNotes"] = support
		}
		if len(a.LinkedModels) > 0 {
			payload["modelNote"] = a.ModelNote + " linkedModels 是同主题的模型 ID。可分别读取或导出。不能据关联关系断定模型参与某一步反应。"
		}
		if in.Step < 0 || in.Step > a.StepCount {
			return nil, nil, fmt.Errorf("此演示共 %d 个分步状态，请核对 step", a.StepCount)
		}
		if a.StepCount > 0 {
			frames, err := l.frames(a)
			if err != nil {
				return nil, nil, err
			}
			labels := make([]string, len(frames))
			for i, v := range frames {
				labels[i] = fmt.Sprintf("%d　%s", i+1, v.Name)
			}
			payload["steps"] = labels
			if in.Step > 0 {
				selected := frames[in.Step-1]
				payload["state"] = selected
				pg := l.page[selected.Source]
				payload["stateReference"] = caption(pg, l.Books)
				payload["stateLocation"] = pg.Location
				if pg.Support != nil {
					payload["stateNote"] = pg.Support
				}
			}
		}
		if in.Geometry {
			refs := map[string]json.RawMessage{}
			for _, id := range append([]string{a.ID}, a.Parts...) {
				if meta := l.models[id]; len(meta) > 0 {
					refs[id] = meta
				}
			}
			if len(refs) > 0 {
				payload["geometry"] = refs
			} else if len(a.LinkedModels) == 0 {
				payload["modelNote"] = "此演示不提供单个粒子结构表。"
			}
		}
		r, _, e := result(payload, nil)
		if e != nil || !in.Image {
			return r, nil, e
		}
		im, e := l.frameImage(a, in.Step)
		if e != nil {
			return nil, nil, e
		}
		raw, e := jpgPreview(im, 1250)
		if e != nil {
			return nil, nil, e
		}
		if in.Geometry || (len(l.models[a.ID]) == 0 && len(a.Parts) == 0) {
			readings.note(withFrame(a.ID, in.Step))
		}
		r.Content = append(r.Content, &mcp.ImageContent{MIMEType: "image/jpeg", Data: raw})
		return r, nil, nil
	})
	mcp.AddTool(s, tool("check_citations", "校验教材依据", "按条检查页码、图表归属和短引文。不会替你判断科学结论是否成立。", true), func(_ context.Context, _ req, in CheckInput) (*mcp.CallToolResult, any, error) {
		return result(l.checkEvidence(in))
	})
	mcp.AddTool(s, tool("insert_pptx", "将素材插入已有课件", "可选兼容工具。优先由当前演示文稿插件取用文件。需要补入已有 PPTX 时，把 export_materials 导出的 PNG、SVG、分步图、GLB 三维模型、MP4 或带本地链接的交互演示按指定页和区域插入普通 PPTX。支持点按揭示、文稿内跳转和让已有按钮通过 jumps.openHTML 打开本批离线演示，保留原稿和老师的风格。配有互动网页时设 package=true 另取 archive 随堂包。", false), func(ctx context.Context, _ req, in InsertInput) (*mcp.CallToolResult, any, error) {
		return result(l.insertPPTX(ctx, in))
	})
	mcp.AddTool(s, tool("assemble_html", "嵌入素材并另存网页课件", "可选兼容工具。仅处理已有 HTML 原稿，用 {{cv:V01.html}} 或 {{cv64:V01.html}} 等标记定位实际文件。将本批次的模型、演示、图像或视频原字节嵌入新文件。只传入可信原稿，工具不执行页面。返回新文件路径，原稿保留。", false), func(ctx context.Context, _ req, in HTMLInput) (*mcp.CallToolResult, any, error) {
		return result(l.assembleHTML(ctx, in))
	})
	mcp.AddTool(s, tool("export_materials", "取用备课素材", "需要实际文件时，在本机「备课素材」新建文件夹，输出所选教材原图 PNG、模型 GLB 与透明 PNG、可嵌入网页课件的离线交互 HTML、可用视频与分步图等，并附路径、图号、出处与数据。可供任何模板的课件或讲义使用。", false), func(ctx context.Context, _ req, in MaterialsInput) (*mcp.CallToolResult, any, error) {
		return result(l.exportMaterials(ctx, in))
	})
}
