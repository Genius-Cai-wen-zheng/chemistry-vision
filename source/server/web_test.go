package main

import (
	"fmt"
	"os"
	"path/filepath"
	"slices"
	"strings"
	"testing"
)

func TestKimiVersions(t *testing.T) {
	for _, test := range []struct {
		version string
		mode    string
	}{
		{"2.11.0", "modern"}, {"kimi, version 1.50.0", "legacy"}, {"kimi 1.52.0", "error"},
		{"Kimi Code v2.2.0", "modern"}, {"Unknown", "error"}, {"untrusted\nkimi 1.49.0", "legacy"},
	} {
		args, e := cliArgs(test.version)
		mode := "modern"
		if e != nil {
			mode = "error"
		} else if slices.Contains(args, "--mcp-config-file") {
			mode = "legacy"
		}
		if mode != test.mode {
			t.Error(test.version, mode)
		}
	}
}
func TestSetup(t *testing.T) {
	temp := t.TempDir()
	lib := Library{root: temp}
	exe := filepath.Join(temp, "chemview.exe")
	if err := lib.config(exe); err != nil {
		t.Fatal(err)
	}
	config := filepath.Join(temp, ".kimi-code", "mcp.json")
	if err := lib.config(exe); err != nil {
		t.Fatal(err)
	}
	if err := lib.config(filepath.Join(temp, "移动的 项目", "chemview.exe")); err != nil {
		t.Fatal(err)
	}
	for _, other := range []string{`{"mcpServers":{"other":{}}}`, "not json"} {
		if err := os.WriteFile(config, []byte(other), 0600); err != nil {
			t.Fatal(err)
		}
		if err := lib.config(exe); err == nil {
			t.Error("expected error")
		}
		b, _ := os.ReadFile(config)
		if string(b) != other {
			t.Fatal("changed other config")
		}
	}
}
func TestExactFormulas(t *testing.T) {
	l := library(t)
	for _, q := range []string{"CO", "Co", "CO₂", "NO", "H₂O", "N₂", "NaCl", "Cl₂", "HCl"} {
		tok := notation(normWord(q))
		hits := l.search(q, 0, "", false, 5)
		if len(hits) == 0 {
			t.Error("no results", q)
			continue
		}
		p := l.page[hits[0].ID]
		terms := l.groups[normWord(q)]
		included := strings.Contains(p.full, tok)
		for _, term := range terms {
			if strings.Contains(p.full, keyFor(term)) || strings.Contains(p.head, keyFor(term)) {
				included = true
			}
		}
		if !included {
			t.Error(fmt.Sprint("unmatched ", q, hits[0].ID))
		}
		if q == "Co" || q == "CO" {
			for _, a := range l.media(q, "", 10) {
				if a.ID == "lab/mol/CO2" || a.ID == "demos/organic/5" {
					t.Error(q, a.ID)
				}
			}
		}
	}
}
func normWord(q string) string { return strings.NewReplacer("₂", "2", "₃", "3").Replace(q) }
