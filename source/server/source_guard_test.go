package main

import (
	"bytes"
	"context"
	"encoding/json"
	"net/url"
	"os"
	"path/filepath"
	"strings"
	"testing"
	"time"
)

func TestEquationGuard(t *testing.T) {
	for _, bad := range []string{"分解： H₂O₂ = H₂O + O₂", "H₂ ＋ O₂ ＝ H₂O", "H₂ + O₂ → 2 H₂O", "2NO₂ ⇋ N₂O₄", "H2O2→2H2O", "Zn → Zn²⁺ + 2e⁻", "Na⁺＋Cl⁻⇌NaCl", "H₂O=H₂", "H2+O2=H2O", "Ag⁺ + Cl⁻ ↔ AgCl↓", "CO + O₂⟶CO₂"} {
		if !containsEquation(bad) {
			t.Errorf("equation missed %q", bad)
		}
	}
	for _, good := range []string{"C=C", "H₂C=CH₂", "比较 Q=K 时的浓度", "O=C=O", "D＝m/V", "pH=7", "c(N₂O₄)/c²(NO₂)=6.80", "c(OH⁻) + c(NO₃⁻) 与阳离子浓度相等", "T=298 K，p°=1 bar"} {
		if containsEquation(good) {
			t.Errorf("false alarm %q", good)
		}
	}
	c := testDraft().Content
	c.Reactions[0].Condition = "另外 H₂ + O₂ → H₂O"
	if _, e := checkMaterialContent(library(t), c); e == nil {
		t.Fatal("condition bypass")
	}
}
func TestExternalSources(t *testing.T) {
	bad := []string{"https://example.invalid/chemistry?token=PRIVATE", "https://" + url.UserPassword("guest", "test-fixture").String() + "@pubchem.ncbi.nlm.nih.gov/compound/6332", "https://127.0.0.1/a", "https://localhost:5555/a", "https://site.example.org/api", "https://localhost.local/a", "https://pubchem.ncbi.nlm.nih.gov/compound/6332?%74oken=abc", "https://example.edu/item?api_key=abc", "https://example.edu/item#access_token=xyz", "https://example.edu/item?code=abc", "https://chem.org/item?email=person%40provider.org", "javascript:alert(1)"}
	for _, s := range bad {
		if validPublicURL(s) {
			t.Errorf("accepted %q", s)
		}
	}
	for _, s := range []string{"https://doi.org/10.1093/chemle/upad001", "https://goldbook.iupac.org/terms/view/R05326", "https://cccbdb.nist.gov/exp2x.asp?casno=71432&charge=0"} {
		if !validPublicURL(s) {
			t.Errorf("missed valid citation %q", s)
		}
		if _, e := publicRequest(s); e == nil {
			t.Error("unapproved local fetch", s)
		}
	}
	for _, s := range []string{"https://pubchem.ncbi.nlm.nih.gov/compound/6332", "https://webbook.nist.gov/cgi/cbook.cgi?ID=C10544726&Units=SI&Mask=1#Thermo-Gas"} {
		if _, e := publicRequest(s); e != nil {
			t.Errorf("%q: %v", s, e)
		}
	}
	for _, s := range []string{"https://pubchem.ncbi.nlm.nih.gov/compound/6332?note=student", "https://webbook.nist.gov/cgi/cbook.cgi?ID=C11115&key=secret", "https://pubchem.ncbi.nlm.nih.gov.attacker.edu/compound/6332", "https://webbook.nist.gov/cgi/cbook.cgi?ID=C10544726&Units=SI&Mask=1&class=abc"} {
		if _, e := publicRequest(s); e == nil {
			t.Errorf("unexpected outbound %q", s)
		}
	}
}
func TestTeacherSourceGuard(t *testing.T) {
	l := privateTesting(t)
	check := func(quote, found string) error {
		return l.checkReferences([]EvidenceRef{{Ref: "B3-P66#2", Quote: quote, Finding: found}}, "", "")
	}
	for _, x := range []struct{ quote, found string }{{"", "表中 298 K 的 K 为 680"}, {"", "表中记录 298 K 时 0.601 L·mol⁻¹"}, {"冷水", "表内数值需要核对。"}} {
		if e := check(x.quote, x.found); e == nil {
			t.Error("false match", x)
		}
	}
	for _, found := range []string{"表中 K 随温度变化，298 K 对应 6.80 L·mol⁻¹。", "表 2-2-4 在 298 K 一行的值为 6.80", "温度升高，常数减小。", "333 K 时为 0.601 L·mol⁻¹。"} {
		if e := check("6.80", found); e != nil {
			t.Error(found, e)
		}
	}
	v := &CompoundRecord{Name: "Bromoethane"}
	m := bromoethane
	if e := l.checkCompoundName(m, v); e != nil {
		t.Fatal(e)
	}
	m.Name = "溴甲烷"
	if l.checkCompoundName(m, v) == nil {
		t.Fatal("misnamed compound")
	}
}
func TestAccessRecords(t *testing.T) {
	l := privateTesting(t)
	log := newReadingLog()
	draft := testDraft()
	wanted, e := l.requiredReadings(draft, false, nil)
	if e != nil || len(wanted) != 3 {
		t.Fatal(e, wanted)
	}
	if _, e = log.reserve(wanted); e == nil {
		t.Fatal("unread")
	}
	for _, x := range wanted {
		log.note(x.key)
	}
	if _, e = newReadingLog().reserve(wanted); e == nil {
		t.Fatal("other session")
	}
	done, e := log.reserve(wanted)
	if e != nil {
		t.Fatal(e)
	}
	if _, e = log.reserve(wanted); e == nil {
		t.Fatal("another in progress")
	}
	done(false)
	done, e = log.reserve(wanted)
	if e != nil {
		t.Fatal(e)
	}
	done(true)
	if _, e = log.reserve(wanted); e == nil {
		t.Fatal("repeat save needs a new read")
	}
	for _, x := range wanted {
		log.seen[x.key] = time.Now().Add(-61 * time.Minute)
	}
	if _, e = log.reserve(wanted); e == nil {
		t.Fatal("expired")
	}
}
func TestMaterialLineageAndProof(t *testing.T) {
	ctx := context.Background()
	l := privateTesting(t)
	d := testDraft()
	v, e := l.writeRevision(ctx, d)
	if e != nil {
		t.Fatal(e)
	}
	first, e := l.readPersonal(v.ID, false)
	if e != nil {
		t.Fatal(e)
	}
	change := SaveRevision{Parent: v.ID, Reason: "对照外观", StyleOnly: true, Style: Appearance{Size: 101}, Evidence: append([]EvidenceRef(nil), v.Input.Evidence...), Verified: d.Verified}
	change.Evidence[0].Finding = "将核查结论改成无关推论。"
	if _, e = l.newRevision(ctx, change); e == nil {
		t.Fatal("style changed evidence")
	}
	change.Evidence = v.Input.Evidence
	next, e := l.writeRevision(ctx, change)
	if e != nil {
		t.Fatal(e)
	}
	last, e := l.readPersonal(next.ID, true)
	if e != nil {
		t.Fatal(e)
	}
	if last.Changed || next.ParentDigest != first.Digest {
		t.Fatal("style mismatch")
	}
	path := filepath.Join(l.workspace, personalFolder, v.ID+".json")
	if e = os.Rename(path, path+".preserved"); e != nil {
		t.Fatal(e)
	}
	if _, e = l.reviewRevision(approvalInput{ID: next.ID, Digest: last.Digest, Use: true, Note: "不应通过"}); e == nil {
		t.Fatal("no parent")
	}
	if e = os.Rename(path+".preserved", path); e != nil {
		t.Fatal(e)
	}
	if n, e := l.personalSearch(PersonalSearch{}); e != nil || n.Total > 0 {
		t.Fatal("hidden approval", n)
	}
	snap := filepath.Join(l.workspace, personalFolder, cachedPreviewName(next.ID, 1))
	if e = os.WriteFile(snap, []byte("bad"), 0600); e != nil {
		t.Fatal(e)
	}
	if _, e = l.reviewRevision(approvalInput{ID: next.ID, Digest: last.Digest, Use: true, Note: "不应通过"}); e == nil {
		t.Fatal("changed snapshot")
	}
}
func TestPublicClassroomData(t *testing.T) {
	l := privateTesting(t)
	in := testDraft()
	in.Base = ""
	in.Content.StepFrames = nil
	in.Evidence = []EvidenceRef{{Ref: "https://webbook.nist.gov/cgi/cbook.cgi?ID=C10102440&Units=SI&Mask=1", Title: "NIST WebBook", Finding: "核对二氧化氮气相数据。", Locator: "Gas phase thermochemistry"}}
	v, e := l.newRevision(context.Background(), in)
	if e != nil {
		t.Fatal(e)
	}
	html, e := l.revisionHTML(v, nil)
	if e != nil {
		t.Fatal(e)
	}
	raw := string(html)
	if strings.Contains(raw, in.Verified) || strings.Contains(raw, in.Reason) {
		t.Fatal("private data exported")
	}
	if !bytes.Contains(html, []byte(`"images":{}`)) {
		t.Fatal("included uncited pages")
	}
	all, _ := json.Marshal(publicRevision(v))
	if bytes.Contains(all, []byte(in.Verified)) {
		t.Fatal("private notes in data")
	}
}

func TestLiveNIST(t *testing.T) {
	if os.Getenv("TEST_NIST") != "yes" {
		t.Skip("set TEST_NIST=yes for a live, public WebBook request")
	}
	d, err := readPublic(context.Background(), "https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Units=SI&Mask=1")
	if err != nil {
		t.Fatal(err)
	}
	if !strings.Contains(strings.ToLower(d.Title), "water") || !strings.Contains(d.Text, "7732-18-5") || !strings.Contains(d.Text, "Gas phase") {
		t.Fatalf("expected gas-phase water record, got %.180s", d.Text)
	}
	t.Log(d.Title, d.Time, len(d.Text))
}
