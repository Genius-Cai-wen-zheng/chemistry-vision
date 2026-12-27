package main

import (
	"context"
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

var bromoethane = PublicMolecule{CID: 6332, Formula: "C2H5Br", InChIKey: "RDHPKYGYEGBMSE-UHFFFAOYSA-N", Name: "溴乙烷"}

func TestReadCompound(t *testing.T) {
	dir := "testdata"
	info, e := os.ReadFile(filepath.Join(dir, "compound.json"))
	if e != nil {
		t.Fatal(e)
	}
	sdf, e := os.ReadFile(filepath.Join(dir, "compound.sdf"))
	if e != nil {
		t.Fatal(e)
	}
	m, e := decodeCompound(bromoethane, info, sdf)
	if e != nil {
		t.Fatal(e)
	}
	if len(m.Atoms) != 8 || len(m.Distances) != 7 || len(m.Angles) != 12 || m.Name != "Ethyl Bromide" {
		t.Errorf("unexpected structure %v", m)
	}
	if checkCompound(bromoethane, m) != nil {
		t.Fatal("inconsistent validation")
	}
	m.Atoms[2].XYZ[0] += 0.01
	if checkCompound(bromoethane, m) == nil {
		t.Fatal("distance mismatch")
	}
	bad := bromoethane
	bad.CID++
	if _, err := decodeCompound(bad, info, sdf); err == nil {
		t.Error("bad CID")
	}
	for _, pair := range [][2]string{{"3D", "2D"}, {"\n6332\n", "\n889\n"}, {"    1.5219", "    8.5219"}, {" Br ", " Cl "}, {"<PUBCHEM_ATOM_UDEF_STEREO_COUNT>\n0", "<PUBCHEM_ATOM_UDEF_STEREO_COUNT>\n1"}} {
		if _, err := decodeCompound(bromoethane, info, []byte(strings.Replace(string(sdf), pair[0], pair[1], 1))); err == nil {
			t.Error("accepted incorrect input", pair)
		}
	}
}
func TestCompoundOnline(t *testing.T) {
	if os.Getenv("TEST_PUBCHEM") != "yes" {
		t.Skip("requires opt-in to public request")
	}
	m, e := lookupCompound(context.Background(), bromoethane)
	if e != nil {
		t.Fatal(e)
	}
	if e = checkCompound(bromoethane, m); e != nil {
		t.Fatal(e)
	}
	t.Logf("PubChem CID %d with %d atoms, %d measured bonds and %d angles", m.CID, len(m.Atoms), len(m.Bonds), len(m.Angles))
}
func TestLocalConformerSet(t *testing.T) {
	dir := os.Getenv("PUBCHEM_FIXTURES")
	if dir == "" {
		t.Skip("optional additional molecular source records")
	}
	files, _ := filepath.Glob(filepath.Join(dir, "*-pc.json"))
	errors := map[string]int{}
	pass := 0
	for _, file := range files {
		sdf, e := os.ReadFile(strings.TrimSuffix(file, "-pc.json") + ".sdf")
		if e != nil {
			continue
		}
		raw, _ := os.ReadFile(file)
		var rec struct {
			PropertyTable struct {
				Properties []struct {
					CID                               int
					MolecularFormula, InChIKey, Title string
				}
			}
		}
		if json.Unmarshal(raw, &rec) != nil || len(rec.PropertyTable.Properties) == 0 {
			continue
		}
		x := rec.PropertyTable.Properties[0]
		m := PublicMolecule{x.CID, x.MolecularFormula, x.InChIKey, x.Title}
		got, e := decodeCompound(m, raw, sdf)
		if e != nil {
			errors[fmt.Sprint(e)]++
			continue
		}
		if e = checkCompound(m, got); e != nil {
			t.Errorf("%s %s", file, e)
		}
		pass++
	}
	if pass == 0 {
		t.Fatal("missing usable test records")
	}
	t.Logf("accepted %d, skipped or refused %v", pass, errors)
}

func TestCoordinateIdentity(t *testing.T) {
	sample := func(stem string, m PublicMolecule) (*CompoundRecord, error) {
		a, e := os.ReadFile(filepath.Join("testdata", stem+".sdf"))
		if e != nil {
			t.Fatal(e)
		}
		b, e := os.ReadFile(filepath.Join("testdata", stem+".json"))
		if e != nil {
			t.Fatal(e)
		}
		return decodeCompound(m, b, a)
	}
	_, e := sample("conflict", PublicMolecule{CID: 444972, Formula: "C4H4O4", InChIKey: "VZCYOOQTPOCHFL-OWOJBTEDSA-N", Name: "富马酸"})
	if e == nil || !strings.Contains(e.Error(), "复原的 InChIKey") {
		t.Fatalf("incorrect E/Z was not detected: %v", e)
	}
	id := PublicMolecule{CID: 107689, Formula: "C3H6O3", InChIKey: "JVTAAEKCZFNVCJ-REOHCLBHSA-N", Name: "(S)-乳酸"}
	v, e := sample("lactate", id)
	if e != nil {
		t.Fatal(e)
	}
	// Reflection preserves *all* distances and angles, but inverts chirality.
	for i := range v.Atoms {
		v.Atoms[i].XYZ[0] *= -1
	}
	if e = checkCompound(id, v); e == nil || !strings.Contains(e.Error(), "复原的 InChIKey") {
		t.Errorf("R/S changed undetected: %v", e)
	}
	for i := range v.Atoms {
		v.Atoms[i].XYZ[1] *= -1
	}
	if e = checkCompound(id, v); e != nil {
		t.Errorf("proper rotation: %v", e)
	}
}
