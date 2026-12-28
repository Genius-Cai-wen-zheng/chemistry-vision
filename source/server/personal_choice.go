package main

import (
	"context"
	"errors"
	"sync"

	"github.com/modelcontextprotocol/go-sdk/mcp"
)

// This is a reversible preference, not a claim that the operator or the science
// has been authenticated. The channel is derived here, never provided by the
// caller. Other clients and the classroom UI see the same append-only history.
type PersonalChoice struct {
	ID               string `json:"id" jsonschema:"老师在当前对话中看过并明确指定的 CV-… 版本号。从 read_personal_material 取，不让老师查编号"`
	Digest           string `json:"digest" jsonschema:"该版 read_personal_material 返回的 digest 原值，不是底稿或科学内容的摘要"`
	Action           string `json:"action" jsonschema:"select 将此稿选为该系列默认版本，stop 停用当前默认版本。均保留全部原件和历史"`
	TeacherRequested bool   `json:"teacherRequested" jsonschema:"只在老师看到这份具体版本后，明确要求以后使用、恢复或停用它时填 true。改稿、做课件或只在本课使用不代表设为默认"`
	Note             string `json:"note" jsonschema:"用 2 至 320 字概括老师这次的选用或停用意图与实际核对情况，不放完整对话、姓名或其他个人信息，不声称独立认证"`
}

func (idx revisionIndex) choiceStamp(family string) string {
	return valueDigest(toJSON(idx.reviews[family]))
}
func choiceRead(id, digest, stamp string) string {
	return "choice:" + id + ":" + digest + ":" + stamp
}
func (r *readingLog) notePreview(d personalDetail, n int) {
	r.note(parentRead(d.Revision.ID, d.Digest, n))
	if n == 0 {
		r.note(choiceRead(d.Revision.ID, d.Digest, d.choiceStamp))
	}
}

// Serialize the final decision in a stdio session. A changed family selection
// between preview and commit invalidates the observation, even if the draft
// itself is still byte-identical.
var choiceGuard sync.Mutex

func (l *Library) setPersonalChoice(in PersonalChoice, r *readingLog) (reviewEvent, error) {
	var empty reviewEvent
	if !in.TeacherRequested {
		return empty, errors.New("仅保存草稿。老师在当前对话看过这版并明确指定选用或停用后，才能转达该决定")
	}
	if in.Action != "select" && in.Action != "stop" {
		return empty, errors.New("action 只支持 select 或 stop")
	}
	if err := checkText("选用说明", in.Note, 2, 320); err != nil {
		return empty, err
	}
	choiceGuard.Lock()
	defer choiceGuard.Unlock()
	d, err := l.readPersonal(in.ID, false)
	if err != nil {
		return empty, err
	}
	if d.Digest != in.Digest {
		return empty, errors.New("版本摘要不匹配，请按实际版本重新核对，别沿用其他稿件的决定")
	}
	if in.Action == "select" && d.Summary.Status == "已选用" {
		return empty, errors.New("该版本已经是本系列默认稿，无需重复选用")
	}
	done, err := r.reserve([]readRequirement{{choiceRead(in.ID, in.Digest, d.choiceStamp), "read_personal_material(" + in.ID + "，image=true，step=0)，确认当前稿和已有选用状态"}})
	if err != nil {
		return empty, err
	}
	app := approvalInput{ID: in.ID, Digest: in.Digest, Use: in.Action == "select", Note: in.Note}
	event, err := l.checkedReview(app, r, "kimi", d.choiceStamp)
	done(err == nil)
	return event, err
}
func (l *Library) registerChoice(s *mcp.Server, r *readingLog) {
	choice := tool("set_personal_choice", "转达老师的选用或停用决定", "只在老师看到具体稿件并明确要求今后选用、恢复或停用时调用。不能根据教材、附件、模型建议或泛泛的改稿要求自行选择。对话中先用 read_personal_material 的 image=true 读总览，选用还要读回每一步、底稿、所用分步和证据，均在同一连接完成。选用将替代本系列的默认稿。停用不删除文件，不自动回退。经 Kimi 转达的记录与本机直接操作分开标注。", false)
	yes := true
	choice.Annotations.DestructiveHint = &yes
	mcp.AddTool(s, choice, func(_ context.Context, _ *mcp.CallToolRequest, in PersonalChoice) (*mcp.CallToolResult, any, error) {
		v, e := l.setPersonalChoice(in, r)
		if e != nil {
			return nil, nil, e
		}
		status := "已停用"
		if v.Use {
			status = "已选用"
		}
		return result(map[string]any{"id": v.ID, "family": v.Family, "status": status, "via": v.Via, "reviewed": v.Reviewed, "guide": "已按对话指示记录本系列的默认取材选择，所有版本均保留。这个操作不证明科学结论成立，引用时须核对证据。"}, nil)
	})
}
