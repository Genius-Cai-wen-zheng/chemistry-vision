package main

import (
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func TestInstallRepairReusesIntactBuild(t *testing.T) {
	versions := filepath.Join(t.TempDir(), "ChemistryVision", "app")
	stamp, exe := "release-A", "binary-A"
	d := manifest{Version: "1.0.0", Files: map[string]string{"index.html": digest([]byte("A"))}}
	hash := digest([]byte(stamp))
	pick := func() (string, bool) {
		path, ready, err := d.selectInstallFolder(versions, hash, digest([]byte(exe)))
		if err != nil {
			t.Fatal(err)
		}
		return path, ready
	}
	write := func(dir, name, data string) {
		t.Helper()
		if err := os.MkdirAll(dir, 0700); err != nil {
			t.Fatal(err)
		}
		if err := os.WriteFile(filepath.Join(dir, name), []byte(data), 0600); err != nil {
			t.Fatal(err)
		}
	}
	create := func(dir string) {
		write(dir, installMarker, "chemistry-vision v1\n")
		write(dir, releaseManifest, stamp)
		write(dir, nativeExecutable(), exe)
		write(dir, "index.html", "A")
	}
	if e := os.MkdirAll(versions, 0700); e != nil {
		t.Fatal(e)
	}
	base, ok := pick()
	if ok {
		t.Fatal("new must not exist")
	}
	create(base)
	if path, ok := pick(); !ok || path != base {
		t.Fatal(path)
	}
	write(base, "index.html", "B")
	repair, ok := pick()
	if ok || !strings.HasPrefix(repair, base+"-repair-") {
		t.Fatal(repair)
	}
	create(repair)
	create(base + "-repair-99999999-235959")
	write(base+"-repair-99999999-235959", releaseManifest, "release-B")
	create(base + "-repair-unmanaged")
	if path, ok := pick(); !ok || path != repair {
		t.Fatal(path)
	}
	if err := os.Rename(base, base+".saved"); err != nil {
		t.Fatal(err)
	}
	if path, ok := pick(); !ok || path != repair {
		t.Fatal(path)
	}
	write(repair, nativeExecutable(), "not the executable")
	if path, ok := pick(); ok || path != base {
		t.Fatal(path)
	}
}
func TestInstallLaunchersPinKimiGeneration(t *testing.T) {
	area := t.TempDir()
	for _, mode := range []string{"--legacy", "--v2", "--work-only", "--offline-only"} {
		if err := writeLaunchers(area, filepath.Join(area, "app", "1.0.0-release", nativeExecutable()), mode); err != nil {
			t.Fatal(err)
		}
		files, e := os.ReadDir(area)
		if e != nil || len(files) != 11 {
			t.Fatal(e, len(files))
		}
		for _, f := range files {
			s := f.Name()[:2]
			if s < "04" || s > "07" {
				continue
			}
			b, e := os.ReadFile(filepath.Join(area, f.Name()))
			if e != nil {
				t.Fatal(e)
			}
			expect := s == "04" || mode == "--legacy" || mode == "--v2"
			if strings.Contains(string(b), mode) != expect {
				t.Errorf("mode %s: %s", mode, b)
			}
		}
	}
}
