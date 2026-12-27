package main

import (
	"bytes"
	"crypto/sha256"
	"encoding/hex"
	"errors"
	"fmt"
	"image"
	"image/jpeg"
	"os"
	"path/filepath"
	"slices"
	"strings"
)

// Each version retains print previews under an independent, non-executable name.
// A reference to a new visual can never change the picture on an old version.
func cachedPreviewName(id string, n int) string { return fmt.Sprintf("%s-preview-%02d.jpg", id, n) }

func (l *Library) savedPreview(v *PersonalRevision, n int) ([]byte, error) {
	if n < 0 || n > 12 || !revisionKey.MatchString(v.ID) || n >= len(v.PreviewDigests) {
		return nil, errors.New("版本预览记录缺失，请检查对应文件")
	}
	root, e := l.subfolder(personalFolder, false)
	if e != nil {
		return nil, e
	}
	defer root.Close()
	raw, e := regularBytes(root, cachedPreviewName(v.ID, n), 10<<20)
	if e != nil || valueDigest(raw) != v.PreviewDigests[n] {
		return nil, errors.New("版本配图快照已变动，请从备份恢复")
	}
	cfg, e := jpeg.DecodeConfig(bytes.NewReader(raw))
	if e != nil || cfg.Width > 1500 || cfg.Height > 1500 {
		return nil, errors.New("无法识别版本配图")
	}
	return raw, nil
}
func (l *Library) verifyPictures(v *PersonalRevision) error {
	if len(v.PreviewDigests) != v.countSteps()+1 {
		return errors.New("配图快照不完整")
	}
	for i := range v.PreviewDigests {
		if _, e := l.savedPreview(v, i); e != nil {
			return e
		}
	}
	return nil
}
func (v *PersonalRevision) countSteps() int {
	return len(v.Input.Content.Panels) + len(v.Input.Content.Reactions)
}

// The parent digest makes the whole chain verifiable without a single mutable
// "latest" file. A missing or replaced ancestor suspends *all* its descendants.
func (idx revisionIndex) checkChain(entry *revisionEntry) error {
	for depth := 0; depth <= len(idx.entries); depth++ {
		v := entry.rev
		if v.Input.Parent == "" {
			if v.Family != v.ID || v.Depth != 1 || v.ParentDigest != "" || v.Input.StyleOnly {
				return errors.New("版本起点有变动")
			}
			return nil
		}
		p := idx.entries[v.Input.Parent]
		if p == nil {
			return errors.New("缺少上版")
		}
		if p.digest != v.ParentDigest || p.rev.Family != v.Family || v.Depth != p.rev.Depth+1 || v.Input.Base != p.rev.Input.Base {
			return errors.New("上版有变动")
		}
		if v.Input.StyleOnly && (p.rev.ScientificHash != v.ScientificHash || !sameEvidence(v.Input.Evidence, p.rev.Input.Evidence)) {
			return errors.New("外观版的内容有变动")
		}
		entry = p
	}
	return errors.New("版本链异常")
}
func sameEvidence(x, y []EvidenceRef) bool { return bytes.Equal(toJSON(x), toJSON(y)) }

// Cache within one index read only. Even two individual visits in the same
// session recheck the local files; no reliance on mutable file timestamps.
type checkedBase struct{ signature, source string }
type materialCheck struct {
	*Library
	engine string
	books  map[string]checkedBase
}

func newMaterialCheck(l *Library) *materialCheck {
	return &materialCheck{Library: l, books: map[string]checkedBase{}}
}
func (c *materialCheck) signature(s string) (string, string, error) {
	if hit, ok := c.books[s]; ok {
		return hit.signature, hit.source, nil
	}
	base, source, err := c.baseSignature(s)
	if err == nil {
		c.books[s] = checkedBase{base, source}
	}
	return base, source, err
}

// A caption/ID alone is insufficient when geometry, simulator or state changes.
func (l *Library) materialFingerprint(in SaveRevision) (string, string, error) {
	return newMaterialCheck(l).fingerprint(in)
}
func (l *materialCheck) fingerprint(in SaveRevision) (string, string, error) {
	base, source, e := l.signature(in.Base)
	if e != nil || in.Content == nil {
		return base, source, e
	}
	v := &PersonalRevision{Input: in}
	picks := in.Content.StepFrames
	if len(picks) > 0 && len(picks) != v.countSteps() {
		return "", "", errors.New("按反应式、讲解步骤的顺序，为每张分步图指定图号。留空则不复用动态演示的固定状态")
	}
	if len(picks) > 12 {
		return "", "", errors.New("请确认分步图的总数")
	}
	h := sha256.New()
	h.Write([]byte(base))
	visual, _, _ := strings.Cut(in.Base, "@")
	a := l.asset[visual]
	if a != nil {
		// Includes the engine and embedded numerical data, plus actual selected
		// WebP files and control vectors. Non-visual format changes do not matter.
		if l.engine == "" {
			engine, e := os.ReadFile(filepath.Join(l.root, "data", "stage.html"))
			if e != nil {
				return "", "", e
			}
			// Leading or trailing transport whitespace is outside the HTML document.
			l.engine = valueDigest(bytes.TrimSpace(engine))
		}
		h.Write([]byte(l.engine))
	}
	cited := l.citedPages(v)
	for _, n := range picks {
		if n == 0 || n == -1 {
			continue
		}
		if a == nil || n < 1 || n > a.StepCount {
			return "", "", errors.New("选择本演示已有的分步图序号，隐藏配图用 -1")
		}
		stamp, stepSource, e := l.signature(fmt.Sprintf("%s@%d", visual, n))
		if e != nil {
			return "", "", e
		}
		if stepSource != "" && stepSource != source && !slices.Contains(cited, stepSource) {
			return "", "", fmt.Errorf("演示第 %d 步另有出处，请核对并在 evidence 列入 %s", n, stepSource)
		}
		h.Write([]byte(stamp))
	}
	for _, ref := range in.Evidence {
		id := strings.TrimSpace(ref.Ref)
		if l.figure[id] != nil || l.page[id] != nil {
			stamp, _, e := l.signature(id)
			if e != nil {
				return "", "", e
			}
			h.Write([]byte(stamp))
		}
	}
	return hex.EncodeToString(h.Sum(nil)), source, nil
}

// Explicit step assignment wins. Never silently show "new equilibrium" in an
// "instantaneous perturbation" step or imply the wrong reaction intermediate.
func (l *Library) stepSelection(v *PersonalRevision, n int) int {
	if n == 0 {
		return 0
	}
	picks := v.Input.Content.StepFrames
	if n <= len(picks) && n > 0 {
		return picks[n-1]
	}
	id, _, _ := strings.Cut(v.Input.Base, "@")
	if a := l.asset[id]; a != nil && (a.StepCount > 0 || a.Kind == "demo" || a.Kind == "extra") {
		return -1
	}
	return 0
}
func (l *Library) stepPicture(v *PersonalRevision, n int, main image.Image) (image.Image, error) {
	which := l.stepSelection(v, n)
	if which < 0 {
		return nil, nil
	}
	if which == 0 {
		return main, nil
	}
	id, _, _ := strings.Cut(v.Input.Base, "@")
	a := l.asset[id]
	if a == nil || a.StepCount < which {
		return nil, errors.New("未找到该步对应的原配图")
	}
	return l.frameImage(a, which)
}
func publicRevision(v *PersonalRevision) *PersonalRevision {
	c := *v
	c.Input.Reason = ""
	c.Input.Verified = ""
	c.PreviewDigests = nil
	c.ParentDigest = ""
	return &c
}

// Use the same public view in the batch manifest, JSON file and interactive
// presentation. A lesson fallback is for internal navigation, never a citation.
func (l *Library) exportableRevision(v *PersonalRevision) *PersonalRevision {
	public := publicRevision(v)
	if len(l.citedPages(v)) == 0 {
		public.Source = ""
	}
	return public
}

// Keep the actual page for every picture on screen, in the print credit,
// and in the materials manifest. Unillustrated commentary keeps its base page.
func (l *Library) revisionStepPage(v *PersonalRevision, n int) (string, error) {
	sel := l.stepSelection(v, n)
	if sel < 1 {
		return v.Source, nil
	}
	id, _, _ := strings.Cut(v.Input.Base, "@")
	a := l.asset[id]
	if a == nil || sel > a.StepCount {
		return "", errors.New("分步图的关联教材缺失")
	}
	frames, e := l.frames(a)
	if e != nil {
		return "", e
	}
	return frames[sel-1].Source, nil
}
