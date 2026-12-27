package main

import (
	"os"
	"path/filepath"
)

const installMarker = ".chemview-managed"

func installedArea(root string) string {
	versions := filepath.Dir(root)
	if filepath.Base(versions) != "app" {
		return ""
	}
	home := filepath.Dir(versions)
	if filepath.Base(home) != "ChemistryVision" {
		return ""
	}
	b, e := os.ReadFile(filepath.Join(root, installMarker))
	if e == nil && string(b) == "chemistry-vision v1\n" {
		return home
	}
	return ""
}
