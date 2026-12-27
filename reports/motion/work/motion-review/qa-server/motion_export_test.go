package main

import (
	"bytes"
	"context"
	"encoding/json"
	"fmt"
	"image/png"
	"os"
	"path/filepath"
	"slices"
	"strings"
	"testing"
)

func TestMotionStepsExport(t *testing.T) {
	path, e := filepath.Abs("../../../dist")
	if e != nil {
		t.Fatal(e)
	}
	l, e := load(path)
	if e != nil {
		t.Fatal(e)
	}
	l.workspace, e = filepath.Abs("../export")
	if e != nil {
		t.Fatal(e)
	}
	ids := []string{"demos/motion", "demos/motion/1", "demos/motion/2", "demos/motion/3", "demos/motion/4", "demos/ph", "demos/ions", "demos/cell", "demos/cell/electrolysis", "demos/balance"}
	counts := []int{6, 6, 5, 5, 6, 9, 5, 5, 5, 6}
	for i, id := range ids {
		a := l.asset[id]
		if a == nil {
			t.Fatal(id)
		}
		if a.StepCount != counts[i] || !slices.Contains(a.Formats, "steps") {
			t.Fatalf("%s count=%d formats=%v", id, a.StepCount, a.Formats)
		}
	}
	in := MaterialsInput{Title: "动态演示核验", Visuals: ids, VisualFormats: []string{"steps"}}
	result, e := l.exportMaterials(context.Background(), in)
	if e != nil {
		t.Fatal(e)
	}
	if len(result.Materials) != len(ids) {
		t.Fatal(len(result.Materials))
	}
	n, vec := 0, 0
	for i, m := range result.Materials {
		a := l.asset[m.ID]
		frames, e := l.frames(a)
		if e != nil {
			t.Fatal(e)
		}
		if len(m.Steps) != a.StepCount || len(frames) != a.StepCount || ids[i] != m.ID {
			t.Fatal(m.ID)
		}
		d := MaterialContent{Title: a.Name, Summary: frames[0].Explanation, Scope: frames[0].Caption, Group: "动态演示"}
		for j, entry := range m.Steps {
			if entry.ID != fmt.Sprintf("%s@%d", m.ID, j+1) || entry.Name != frames[j].Name {
				t.Fatal(entry.ID)
			}
			b, e := os.ReadFile(filepath.Join(result.Folder, entry.Files["png"]))
			if e != nil {
				t.Fatal(e)
			}
			cfg, e := png.DecodeConfig(bytes.NewReader(b))
			if e != nil || cfg.Width < 2300 || cfg.Height < 1350 || cfg.Width != entry.Width || cfg.Height != entry.Height {
				t.Fatal(entry.ID, cfg, e)
			}
			n++
			if svg, ok := entry.Files["svg"]; ok {
				if strings.HasPrefix(m.ID, "demos/motion") {
					t.Fatal("unexpected vector " + entry.ID)
				}
				v, e := os.ReadFile(filepath.Join(result.Folder, svg))
				if e != nil {
					t.Fatal(e)
				}
				expected, e := l.materialFile(a, fmt.Sprintf("s%02d.svg", j+1))
				if e != nil || !bytes.Equal(v, expected) {
					t.Fatal(entry.ID, e)
				}
				vec++
			} else if !strings.HasPrefix(m.ID, "demos/motion") {
				t.Fatal("missing vector " + entry.ID)
			}
			if j > 0 {
				d.StepFrames = append(d.StepFrames, j+1)
				d.Panels = append(d.Panels, Panel{Heading: frames[j].Name, Text: frames[j].Explanation})
			}
		}
		v := PersonalRevision{Input: SaveRevision{Base: a.ID + "@1", Content: &d, Style: Appearance{Layout: "right", Size: 100}}}
		im, e := l.frameImage(a, 1)
		if e != nil {
			t.Fatal(e)
		}
		html, e := l.revisionHTML(&v, im)
		if e != nil || !bytes.Contains(html, []byte(`"sequence":[1,2,`)) {
			t.Fatal(m.ID, e)
		}
		e = os.WriteFile(filepath.Join(l.workspace, a.Key+".html"), html, 0600)
		if e != nil {
			t.Fatal(e)
		}
		t.Log(m.ID, len(m.Steps), "rendered", len(html))
	}
	if n != 58 || vec != 30 {
		t.Fatalf("png=%d svg=%d", n, vec)
	}
	b, e := json.MarshalIndent(result, "", "  ")
	if e != nil {
		t.Fatal(e)
	}
	e = os.WriteFile(filepath.Join(l.workspace, "export.json"), b, 0600)
	if e != nil {
		t.Fatal(e)
	}
	t.Log("Real server material export", n, "PNG", vec, "SVG", result.Folder)
}
