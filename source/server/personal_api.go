package main

import (
	"context"
	"encoding/base64"
	"encoding/json"
	"errors"
	"fmt"
	"github.com/modelcontextprotocol/go-sdk/mcp"
	"net/http"
	"path/filepath"
	"strings"
)

type personalDetail struct {
	Revision    *PersonalRevision `json:"revision"`
	Summary     RevisionSummary   `json:"summary"`
	Digest      string            `json:"digest"`
	Parent      *RevisionSummary  `json:"previous,omitempty"`
	Prior       *PersonalRevision `json:"prior,omitempty"`
	Changed     bool              `json:"contentChanged"`
	Preview     string            `json:"preview,omitempty"`
	Guide       string            `json:"guide"`
	PreviewPath string            `json:"previewPath,omitempty"`
	StepCount   int               `json:"stepCount"`
	choiceStamp string
}

func (l *Library) detailOf(idx revisionIndex, entry *revisionEntry, includePrevious bool) (personalDetail, error) {
	v := entry.rev
	d := personalDetail{Revision: v, StepCount: v.countSteps(), choiceStamp: idx.choiceStamp(v.Family), Summary: entry.summary(), Digest: entry.digest, Guide: "只有“已选用”版本默认参与后续检索。守恒和结构检查不能证明实际反应或引文成立，仍须核实条件、来源和版面。"}
	if old := idx.entries[v.Input.Parent]; old != nil {
		sum := old.summary()
		d.Parent = &sum
		d.Changed = v.ScientificHash != old.rev.ScientificHash
		if includePrevious {
			d.Prior = old.rev
		}
	}
	return d, nil
}
func (l *Library) readPersonal(id string, previous bool) (personalDetail, error) {
	idx, e := l.personalIndex()
	if e != nil {
		return personalDetail{}, e
	}
	entry, e := idx.get(id)
	if e != nil {
		return personalDetail{}, e
	}
	return l.detailOf(idx, entry, previous)
}
func (l *Library) privatePreview(v *PersonalRevision, n int) ([]byte, error) {
	if len(v.PreviewDigests) > 0 {
		return l.savedPreview(v, n)
	}
	if e := l.validateRevision(v); e != nil {
		return nil, e
	}
	if n < 0 || n > 12 {
		return nil, errors.New("请检查分步图序号")
	}
	art, e := l.originalView(v)
	if e != nil {
		return nil, e
	}
	frame, _, e := l.drawRevision(v, n, art)
	if e != nil {
		return nil, e
	}
	return jpgPreview(frame, 1450)
}
func (l *Library) registerPersonal(s *mcp.Server, readings *readingLog) {
	type req = *mcp.CallToolRequest
	mcp.AddTool(s, tool("search_personal_materials", "查教师的独立资料", "查找老师的资料分组、已选版本和来源。allVersions=true 才包含待复核草稿、旧版及已停用版本。不得把草稿当成教材事实。", true), func(_ context.Context, _ req, in PersonalSearch) (*mcp.CallToolResult, any, error) {
		return result(l.personalSearch(in))
	})
	mcp.AddTool(s, tool("read_personal_material", "读个人版本与证据", "指定版本读取完整数据、修订来源和检验结果，image=true 取得配图及可用的本机 previewPath，按 step=0 至 stepCount 逐一看图。向老师展示时在对话里直接附校样，不能改动原预览。引用和修改前应独立回查证据及适用条件。", true), func(_ context.Context, _ req, in PersonalRead) (*mcp.CallToolResult, any, error) {
		d, e := l.readPersonal(in.ID, false)
		if e != nil || !in.Image {
			return result(d, e)
		}
		b, e := l.privatePreview(d.Revision, in.Step)
		if e != nil {
			return nil, nil, e
		}
		if len(d.Revision.PreviewDigests) > 0 {
			d.PreviewPath = filepath.Join(l.workspace, personalFolder, cachedPreviewName(in.ID, in.Step))
		}
		r, _, e := result(d, nil)
		if e != nil {
			return nil, nil, e
		}
		readings.notePreview(d, in.Step)
		r.Content = append(r.Content, &mcp.ImageContent{MIMEType: "image/jpeg", Data: b})
		return r, nil, nil
	})
	save := tool("save_personal_material", "新建有依据的个人版本", "老师要求新增、修改或扩充时，每次保存前用 image=true 回查底稿、分步图、各条教材证据和上版（模型另加 geometry=true），直接支持的 PubChem、NIST 证据即使同时引用教材也须逐条用 read_chemistry_reference 查阅，其他文献独立查原文。实际查阅后按科学规范独立复核。保存全新本机草稿，保留原件及全部历史。只改外观时指定 parent 和 styleOnly=true。只有明确指定 molecule 时请求 PubChem 的公开数字 CID，接口不发送私有文档。给老师在对话里看稿。只有老师看过后明确选用才可调用 set_personal_choice。", false)
	yes := true
	save.Annotations.OpenWorldHint = &yes
	mcp.AddTool(s, save, func(ctx context.Context, _ req, in SaveRevision) (*mcp.CallToolResult, any, error) {
		v, e := l.checkedSave(ctx, in, readings)
		if e != nil {
			return nil, nil, e
		}
		return result(map[string]any{"id": v.ID, "family": v.Family, "parent": in.Parent, "status": "草稿", "checks": v.Checks, "source": v.Source, "styleOnly": in.StyleOnly, "guide": "原件和历史已保留。用 read_personal_material 带 image=true 检查总览和每一步，在当前对话呈现实际校样及来源。只改稿到此即可。老师看过后若明确要求以后使用这版，重新核实底稿和依据，再用 set_personal_choice 转达决定。无需打开网页。"}, nil)
	})
	l.registerChoice(s, readings)
}

// The local classroom GUI remains usable without an AI client.
func (l *Library) personalWeb(w http.ResponseWriter, r *http.Request, readings *readingLog) {
	body := json.NewDecoder(http.MaxBytesReader(w, r.Body, 180<<10))
	body.DisallowUnknownFields()
	var value any
	var err error
	bad := errors.New("无法读取本机资料请求，请核实参数")
	switch strings.TrimPrefix(r.URL.Path, "/api/personal/") {
	case "list":
		var in PersonalSearch
		if body.Decode(&in) != nil {
			err = bad
			break
		}
		value, err = l.personalSearch(in)
	case "read":
		var in PersonalRead
		if body.Decode(&in) != nil {
			err = bad
			break
		}
		var d personalDetail
		d, err = l.readPersonal(in.ID, true)
		if err == nil && in.Image {
			var b []byte
			b, err = l.privatePreview(d.Revision, in.Step)
			if err == nil {
				readings.note(parentRead(d.Revision.ID, d.Digest, in.Step))
				d.Preview = "data:image/jpeg;base64," + base64.StdEncoding.EncodeToString(b)
			}
		}
		value = d
	case "reference-support":
		// Classify a public URL locally. Does not fetch or credit a reading.
		var in publicQuery
		if body.Decode(&in) != nil {
			err = bad
			break
		}
		_, e := publicRequest(in.Ref)
		value = map[string]bool{"supported": e == nil}
	case "evidence", "reference":
		var in publicQuery
		if body.Decode(&in) != nil {
			err = bad
			break
		}
		if strings.HasSuffix(r.URL.Path, "/reference") {
			value, err = readPublic(r.Context(), in.Ref)
		} else {
			value, err = l.sourceView(in.Ref)
		}
		if err == nil {
			readings.note(readRef(in.Ref))
		}
	case "preview", "preflight":
		var in SaveRevision
		if body.Decode(&in) != nil {
			err = bad
			break
		}

		var v *PersonalRevision
		v, err = l.newRevision(context.WithValue(r.Context(), offlinePreviewKey{}, true), in)
		if strings.HasSuffix(r.URL.Path, "/preflight") {
			if errors.Is(err, errNewMolecule) {
				err = nil
			}
			if err == nil {
				_, err = l.requiredReadings(in, false, nil)
			}
			value = map[string]bool{"ok": err == nil}
			break
		}
		if err == nil {
			var b []byte
			b, err = l.privatePreview(v, 0)
			if err == nil {
				value = map[string]any{"preview": "data:image/jpeg;base64," + base64.StdEncoding.EncodeToString(b), "checks": v.Checks}
			}
		}
	case "save":
		var in SaveRevision
		if e := body.Decode(&in); e != nil {
			err = fmt.Errorf("资料格式错误，请按个人资料规范核对字段")
		}
		if err == nil {
			value, err = l.checkedSave(r.Context(), in, readings)
		}
	case "choose":
		var in approvalInput
		if body.Decode(&in) != nil {
			err = bad
			break
		}
		value, err = l.checkedUse(in, readings)
	case "stage":
		var in PersonalRead
		if body.Decode(&in) != nil {
			err = bad
			break
		}
		var d personalDetail
		d, err = l.readPersonal(in.ID, false)
		if err == nil {
			err = l.validateRevision(d.Revision)
		}
		if err == nil {
			art, e := l.originalView(d.Revision)
			if e != nil {
				err = e
				break
			}
			b, e := l.revisionHTML(d.Revision, art, d.Summary.Status)
			if e != nil {
				err = e
				break
			}
			value = map[string]string{"html": string(b)}
		}
	default:
		err = errors.New("无此个人资料操作")
	}
	if err != nil {
		writeJSON(w, 422, map[string]string{"message": err.Error()})
		return
	}
	writeJSON(w, 200, value)
}
