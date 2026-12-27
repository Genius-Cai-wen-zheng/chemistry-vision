package main

import (
	"context"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func TestPrintedTableClaims(t *testing.T) {
	l := privateTesting(t)
	for _, s := range []string{
		"教材表列 298 K 时为 0.601，333 K 时为 6.80。",
		"298 K、333 K 的表值分别是 0.601 和 6.80",
		"表 2-2-4 的数据为 298 K 时 6.08。",
		"表中 333 K 时 K=6.80 L·mol⁻¹。",
		"按表格数据 298 K，K=0.601。",
		"表 2-2-4 在 298 ℃ 时平衡常数为 6.80 L·mol⁻¹。",
		"表 2-2-4 在 333 °C 时平衡常数为 0.601 L/mol。",
		"表 2-2-4 在 298 K 时平衡常数为 6.80 mol/L。",
		"表 2-2-4 在 333 K 时平衡常数为 0.601 mol·L⁻¹。",
		"表 2-2-4 在 298 K 时平衡常数为 6.80 kPa。",
		"表 2-2-4 在 298 K 时平衡常数为 0.601 L。",
		"表 2-2-4 在 298 K 时平衡常数为 0.601 L / mol。",
	} {
		for _, ref := range []string{"B3-P66", "B3-P66#2"} {
			in := testDraft()
			in.Evidence[0].Ref = ref
			in.Evidence[0].Finding = s
			if e := l.checkReferences(in.Evidence, "", ""); e == nil {
				t.Error("unchecked finding", s, ref)
			}
			for _, slot := range []*string{&in.Content.Summary, &in.Content.Title, &in.Content.Panels[0].Text, &in.Content.Scope, &in.Content.Body} {
				saved := *slot
				*slot = s
				if l.checkClassroomTable(in) == nil {
					t.Error("unchecked material", s, ref)
				}
				*slot = saved
			}
		}
	}
	for _, s := range []string{
		"按教材表列数据演算，298 K，气体体积由 1 L 变为 0.5 L，比较颜色时光程相同。",
		"表 2-2-4 的 298 K 和 333 K 两行分别为 6.80 和 0.601。",
		"表列 298、333 K 对应 6.80、0.601。",
		"表 2-2-4 在 333 K 时平衡常数为 0.601 mol⁻¹·L。",
		"表 2-2-4 在 298 K 时平衡常数为 6.80 L / mol。",
		"按教材表 2-2-4，298 K 时 K = 6.80 L·mol⁻¹。333 K 时 K=0.601 L·mol⁻¹。",
	} {
		if e := l.checkTableFinding("B3-P66#2", s); e != nil {
			t.Error(s, e)
		}
	}
	for _, s := range []string{"H₂O₂（催化）→ H₂O + O₂", "H₂O₂ ─加热→ H₂O + O₂↑", "H2 + O2 点燃→ H2O"} {
		if !containsEquation(s) {
			t.Error(s)
		}
	}
	c := testDraft().Content
	c.Reactions = []ChemicalStatement{{"2H2O(l) -> 2H2(g) + O2(g)", "常温常压、密闭避光且无任何能量输入，纯水自行分解"}}
	if _, e := checkMaterialContent(l, c); e == nil {
		t.Fatal("balanced but explicitly unsupported water splitting")
	}
	for _, s := range []string{"常温，纯水静置，不通电，避光。", "纯水常温，加入电解质，未接通直流电源。", "未通电，避光，无其他能量输入。"} {
		c.Reactions[0].Condition = s
		if _, e := checkMaterialContent(l, c); e == nil {
			t.Fatal(s)
		}
	}
	c.Reactions[0].Condition = "常温下水不会自发分解，须接通直流电源进行电解。"
	if _, e := checkMaterialContent(l, c); e != nil {
		t.Fatal(e)
	}
	c.Reactions[0].Condition = "常温下通直流电进行电解"
	if _, e := checkMaterialContent(l, c); e != nil {
		t.Fatal(e)
	}
}
func TestMixedReferenceReadings(t *testing.T) {
	l := privateTesting(t)
	s := testDraft()
	pub := "https://pubchem.ncbi.nlm.nih.gov/compound/6332"
	nist := "https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Units=SI&Mask=1"
	s.Evidence = append(s.Evidence, EvidenceRef{Ref: pub}, EvidenceRef{Ref: nist})
	req, e := l.requiredReadings(s, false, nil)
	if e != nil {
		t.Fatal(e)
	}
	log := newReadingLog()
	for _, v := range req {
		if !strings.HasPrefix(v.key, "https://") {
			log.note(v.key)
		}
	}
	for _, missing := range []string{pub, nist} {
		if _, e := log.reserve(req); e == nil || !strings.Contains(e.Error(), missing) {
			t.Fatal(missing, e)
		}
		log.note(missing)
	}
	if _, e := log.reserve(req); e != nil {
		t.Fatal(e)
	}
	if _, e := log.reserve(req); e == nil {
		t.Fatal("access reused")
	}
}
func TestAbsentOriginalPictureStopsReuse(t *testing.T) {
	l := privateTesting(t)
	v, e := l.writeRevision(context.Background(), testDraft())
	if e != nil {
		t.Fatal(e)
	}
	a, e := l.readPersonal(v.ID, false)
	if e != nil {
		t.Fatal(e)
	}
	if _, e = l.reviewRevision(approvalInput{ID: v.ID, Digest: a.Digest, Use: true, Note: "已核对测试条件"}); e != nil {
		t.Fatal(e)
	}
	if _, e = l.selectedRevisions([]string{v.ID}); e != nil {
		t.Fatal(e)
	}
	original := filepath.Join(l.workspace, personalFolder, cachedPreviewName(v.ID, 1))
	if e = os.Rename(original, original+".bak"); e != nil {
		t.Fatal(e)
	}
	if _, e = l.selectedRevisions([]string{v.ID}); e == nil {
		t.Fatal("exported a broken revision")
	}
	if q, e := l.personalSearch(PersonalSearch{}); e != nil || len(q.Items) != 0 {
		t.Fatal("returned a broken revision", e)
	}
	if e = os.Rename(original+".bak", original); e != nil {
		t.Fatal(e)
	}
	if _, e = l.selectedRevisions([]string{v.ID}); e != nil {
		t.Fatal(e)
	}
}
