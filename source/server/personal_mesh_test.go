package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"image/png"
	"os"
	"path/filepath"
	"testing"
)

// Exercise the same checked geometry, binary meshes and fallback camera as
// teacher-authored content without contacting PubChem or using a real profile.
// Optional outputs are for the independent Python/RDKit round-trip checker.
func TestPersonalNativeFixtures(t *testing.T) {
	lib := privateTesting(t)
	folder := os.Getenv("CHEM_QA_NATIVE")
	if folder != "" {
		entries, err := os.ReadDir(folder)
		if err != nil || len(entries) != 0 || !filepath.IsAbs(folder) {
			t.Fatal("provide an empty, absolute scratch directory", err)
		}
	}
	for _, sample := range []struct {
		key string
		id  PublicMolecule
	}{
		{"compound", bromoethane},
		{"lactate", PublicMolecule{CID: 107689, Formula: "C3H6O3", InChIKey: "JVTAAEKCZFNVCJ-REOHCLBHSA-N", Name: "(S)-乳酸"}},
	} {
		t.Run(sample.key, func(t *testing.T) {
			read := func(ext string) []byte {
				b, e := os.ReadFile(filepath.Join("testdata", sample.key+ext))
				if e != nil {
					t.Fatal(e)
				}
				return b
			}
			model, e := decodeCompound(sample.id, read(".json"), read(".sdf"))
			if e != nil {
				t.Fatal(e)
			}
			original, err := json.Marshal(model)
			if err != nil {
				t.Fatal(err)
			}
			seen := make(map[string]bool)
			for j, pose := range [][]float64{nil, {15, 74, -25}, {-90, 31, 113}} {
				style := Appearance{Orientation: pose}
				v := PersonalRevision{Input: SaveRevision{Content: &MaterialContent{Molecule: &sample.id}, Style: style}, Geometry: model}
				scene := composeScene(model, style)
				raw, e := lib.nativeModel(&v, scene)
				if e != nil {
					t.Fatal(e)
				}
				if !bytes.HasPrefix(raw, []byte("glTF")) || !bytes.Contains(raw, []byte(sample.id.InChIKey)) {
					t.Fatal("missing native identity")
				}
				if seen[string(raw)] {
					t.Fatal("same native file after changing initial pose")
				}
				seen[string(raw)] = true
				image := scene.render(800)
				if _, e = pptxFraming(raw, image.Bounds().Dx(), image.Bounds().Dy()); e != nil {
					t.Fatal(e)
				}
				if folder != "" {
					save := func(ext string, b []byte) {
						f := filepath.Join(folder, fmt.Sprintf("%s-%d.%s", sample.key, j, ext))
						if e := os.WriteFile(f, b, 0600); e != nil {
							t.Fatal(e)
						}
					}
					var preview bytes.Buffer
					if e = png.Encode(&preview, image); e != nil {
						t.Fatal(e)
					}
					save("glb", raw)
					save("png", preview.Bytes())
				}
				after, e := json.Marshal(model)
				if e != nil || !bytes.Equal(original, after) {
					t.Fatal("style changed source geometry")
				}
			}
		})
	}
}
