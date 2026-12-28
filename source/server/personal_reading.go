package main

import (
	"context"
	"encoding/base64"
	"errors"
	"fmt"
	"slices"
	"strconv"
	"strings"
	"sync"
	"time"
)

// Per stdio process or local GUI server. There is no tracking file, account,
// or shared approval between teachers. Delivery is evidence of access only.
type readingLog struct {
	lock sync.Mutex
	seen map[string]time.Time
}

func newReadingLog() *readingLog { return &readingLog{seen: make(map[string]time.Time)} }
func (r *readingLog) note(key string) {
	r.lock.Lock()
	defer r.lock.Unlock()
	now := time.Now()
	if len(r.seen) > 400 {
		for k, t := range r.seen {
			if now.Sub(t) > time.Hour {
				delete(r.seen, k)
			}
		}
	}
	r.seen[key] = now
}
func withFrame(ref string, n int) string {
	if n > 0 {
		return fmt.Sprintf("%s@%d", ref, n)
	}
	return ref
}
func parentRead(id, digest string, n int) string { return withFrame(id, n) + ":" + digest }
func readRef(s string) string {
	if k, _, ok := strings.Cut(s, "#"); ok && strings.HasPrefix(k, "https://") {
		return k
	}
	return s
}

type readRequirement struct{ key, hint string }

func (r *readingLog) reserve(want []readRequirement) (func(bool), error) {
	r.lock.Lock()
	defer r.lock.Unlock()
	taken := map[string]time.Time{}
	var missing []string
	for _, item := range want {
		if _, ok := taken[item.key]; ok {
			continue
		}
		stamp, ok := r.seen[item.key]
		if !ok || time.Since(stamp) > time.Hour {
			if !slices.Contains(missing, item.hint) {
				missing = append(missing, item.hint)
			}
			continue
		}
		taken[item.key] = stamp
	}
	if len(missing) > 0 {
		return nil, fmt.Errorf("请在本次操作中实际查阅以下资料后再继续（本连接近一小时内，每次另存或选用都须重新核查）　%s", strings.Join(missing, "，"))
	}
	for k := range taken {
		delete(r.seen, k)
	}
	return func(ok bool) {
		if ok {
			return
		}
		r.lock.Lock()
		defer r.lock.Unlock()
		for k, t := range taken {
			if t.After(r.seen[k]) {
				r.seen[k] = t
			}
		}
	}, nil
}

// Read every cited local image and every frame actually used. Read at least
// one verifiable source. Other public references are retained as manual sources.
func (l *Library) requiredReadings(in SaveRevision, accept bool, version *personalDetail) ([]readRequirement, error) {
	var needed []readRequirement
	add := func(s, hint string) { needed = append(needed, readRequirement{s, hint}) }
	anchor := false
	if accept {
		if version == nil {
			return nil, errors.New("未指定版本")
		}
		v := version.Revision
		for i := 0; i <= v.countSteps(); i++ {
			add(parentRead(v.ID, version.Digest, i), fmt.Sprintf("read_personal_material(%s，step=%d，image=true)", v.ID, i))
		}
	} else if in.Parent != "" {
		old, e := l.readPersonal(in.Parent, false)
		if e != nil {
			return nil, e
		}
		add(parentRead(in.Parent, old.Digest, 0), "read_personal_material("+in.Parent+"，image=true)")
		in.Base = old.Revision.Input.Base
		if in.StyleOnly {
			in.Content = old.Revision.Input.Content
		}
	}
	if in.Content == nil {
		return nil, errors.New("请提供 content")
	}
	name, _, _ := strings.Cut(in.Base, "@")
	if a := l.asset[name]; a != nil {
		visual := func(id string) {
			_, part, _ := strings.Cut(id, "@")
			hint := "read_visual(" + a.ID
			if part != "" {
				hint += "，step=" + part
			}
			add(id, hint+"，image=true，geometry=true)")
		}
		visual(in.Base)
		for _, n := range in.Content.StepFrames {
			if n > 0 {
				visual(withFrame(a.ID, n))
			}
		}
	} else if in.Base != "" {
		add(in.Base, "read_chemistry_page("+in.Base+"，image=true)")
	}
	// All directly readable sources need independent access records, including
	// mixed textbook + public evidence. A brand-new model is the sole exception:
	// lookupCompound fetches this exact CID during the same save operation.
	autoCID := ""
	if m := in.Content.Molecule; m != nil {
		cid := "https://pubchem.ncbi.nlm.nih.gov/compound/" + strconv.Itoa(m.CID)
		if !slices.ContainsFunc(in.Evidence, func(x EvidenceRef) bool { return readRef(strings.TrimSpace(x.Ref)) == cid }) {
			return nil, errors.New("新建分子或修改其版本，依据须包含具体物质 " + cid + " 及查阅发现")
		}
		if !accept && in.Parent == "" {
			autoCID = cid
		}
	}
	for _, item := range in.Evidence {
		ref := strings.TrimSpace(item.Ref)
		if l.page[ref] != nil || l.figure[ref] != nil {
			key := "source"
			if l.figure[ref] != nil {
				key = "figure"
			}
			add(ref, "read_chemistry_page("+key+"="+ref+"，image=true)")
			anchor = true
		} else if _, err := publicRequest(ref); err == nil {
			source := readRef(ref)
			if source != autoCID {
				add(source, "read_chemistry_reference("+source+")")
			}
			anchor = true
		}
	}
	if !anchor {
		return nil, errors.New("请至少实际核对一条相关教材原页、图表或可直接读取的公开资料（PubChem、NIST）。其他公开文献也可补充记录。")
	}
	return needed, nil
}
func (l *Library) checkedSave(ctx context.Context, in SaveRevision, r *readingLog) (*PersonalRevision, error) {
	required, e := l.requiredReadings(in, false, nil)
	if e != nil {
		return nil, e
	}
	done, e := r.reserve(required)
	if e != nil {
		return nil, e
	}
	v, e := l.writeRevision(ctx, in)
	done(e == nil)
	return v, e
}
func (l *Library) checkedUse(in approvalInput, r *readingLog) (reviewEvent, error) {
	return l.checkedReview(in, r, "", "")
}
func (l *Library) checkedReview(in approvalInput, r *readingLog, via, stamp string) (reviewEvent, error) {
	if !in.Use {
		return l.recordReview(in, via, stamp)
	}
	d, e := l.readPersonal(in.ID, false)
	if e != nil {
		return reviewEvent{}, e
	}
	required, e := l.requiredReadings(d.Revision.Input, true, &d)
	if e != nil {
		return reviewEvent{}, e
	}
	done, e := r.reserve(required)
	if e != nil {
		return reviewEvent{}, e
	}
	v, e := l.recordReview(in, via, stamp)
	done(e == nil)
	return v, e
}
func (l *Library) sourceView(ref string) (map[string]any, error) {
	_, src, e := l.baseSignature(ref)
	if e != nil || src == "" {
		return nil, errors.New("请检查原图、演示编号或教材页号")
	}
	art, e := l.originalView(&PersonalRevision{Source: src, Input: SaveRevision{Base: ref}})
	if e != nil || art == nil {
		return nil, errors.New("缺少所选的教材原图或演示")
	}
	b, e := jpgPreview(art, 1500)
	if e != nil {
		return nil, e
	}
	p := l.page[src]
	result := map[string]any{"title": caption(p, l.Books), "source": src, "ref": ref, "preview": "data:image/jpeg;base64," + base64.StdEncoding.EncodeToString(b), "support": p.Support}
	key, part, _ := strings.Cut(ref, "@")
	if a := l.asset[key]; a != nil {
		result["title"] = a.Name
		result["guide"] = strings.TrimSpace(a.Guide + " " + a.Origin)
		if part != "" {
			n, _ := strconv.Atoi(part)
			frames, e := l.frames(a)
			if e != nil || n < 1 || n > len(frames) {
				return nil, errors.New("找不到此步")
			}
			result["title"] = a.Name + " · " + frames[n-1].Name
			result["guide"] = strings.TrimSpace(frames[n-1].Caption + " " + frames[n-1].Explanation)
			result["frame"] = frames[n-1]
		}
	} else if f := l.figure[ref]; f != nil {
		result["title"] = strings.TrimSpace(caption(p, l.Books) + " · " + f.Name + " " + f.Caption)
		result["table"] = l.Tables[ref]
	}
	return result, nil
}
