package main

import (
	"bytes"
	"encoding/json"
	"os"
	"path/filepath"
	"testing"
)

func legacyWrite(t *testing.T, path string, data []byte) {
	t.Helper()
	if err := os.MkdirAll(filepath.Dir(path), 0700); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(path, data, 0600); err != nil {
		t.Fatal(err)
	}
}

func legacyRead(t *testing.T, path string) []byte {
	t.Helper()
	b, err := os.ReadFile(path)
	if err != nil {
		t.Fatal(err)
	}
	return b
}

func legacyAbsent(t *testing.T, path string) {
	t.Helper()
	if _, err := os.Lstat(path); !os.IsNotExist(err) {
		t.Fatalf("expected no file %s, got %v", path, err)
	}
}

func legacyFixture(t *testing.T, redirected bool) (*Library, profile, string) {
	t.Helper()
	tmp := t.TempDir()
	home := filepath.Join(tmp, "备课 教师")
	if err := os.Mkdir(home, 0700); err != nil {
		t.Fatal(err)
	}
	t.Setenv("HOME", home)
	t.Setenv("USERPROFILE", home)
	t.Setenv("KIMI_CODE_HOME", filepath.Join(home, ".kimi-code"))
	t.Setenv("KIMI_SHARE_DIR", "")
	if redirected {
		t.Setenv("KIMI_SHARE_DIR", filepath.Join(tmp, "旧版 工作区"))
	}
	p, err := userProfile(true)
	if err != nil || p.LegacyHome != home {
		t.Fatalf("isolated profile %v, %v", p, err)
	}
	l := &Library{root: filepath.Join(tmp, "app")}
	legacyWrite(t, filepath.Join(l.root, "skill", "SKILL.md"), []byte("chemistry"))
	legacyWrite(t, filepath.Join(l.root, "skill", "references", "notes.md"), []byte("notes"))
	return l, p, filepath.Join(l.root, nativeExecutable())
}

func TestLegacyProfiles(t *testing.T) {
	for _, name := range []string{"default", "redirected"} {
		t.Run(name, func(t *testing.T) {
			l, p, exe := legacyFixture(t, name == "redirected")
			base := filepath.Join(p.LegacyHome, ".kimi")
			skill := filepath.Join(base, "skills", skillName, "SKILL.md")
			mcp := filepath.Join(p.Dir, "mcp.json")
			state := filepath.Join(p.Dir, stampName)
			other := []byte(`{"mcpServers":{"first":{"command":"local-test"}},"test":12345678901234567899}`)
			legacyWrite(t, mcp, other)
			legacyWrite(t, filepath.Join(p.Dir, "config.toml"), []byte("# keep\r\n"))
			var old []byte
			for range 2 {
				if err := l.register(exe, p, false, false); err != nil {
					t.Fatal(err)
				}
				if err := l.checkRegistration(p, exe); err != nil {
					t.Fatal(err)
				}
				cur := legacyRead(t, state)
				if old != nil && !bytes.Equal(old, cur) {
					t.Fatal("reinstall changed registration")
				}
				old = cur
			}
			if b := legacyRead(t, mcp); !bytes.Contains(b, []byte("chemview")) || bytes.Contains(b, []byte("deferred")) {
				t.Fatal("invalid legacy MCP")
			}
			if string(legacyRead(t, skill)) != "chemistry" {
				t.Fatal("skill not in legacy discovery path")
			}
			if name == "redirected" {
				legacyAbsent(t, filepath.Join(p.Dir, "skills"))
				legacyAbsent(t, filepath.Join(base, "mcp.json"))
			}
			legacyWrite(t, skill, []byte("edited"))
			if err := l.checkRegistration(p, exe); err == nil {
				t.Fatal("check missed edited skill")
			}
			before := legacyRead(t, mcp)
			for _, remove := range []bool{false, true} {
				if err := l.register(exe, p, remove, false); err == nil {
					t.Fatal("accepted edited file")
				}
				if !bytes.Equal(before, legacyRead(t, mcp)) || string(legacyRead(t, skill)) != "edited" {
					t.Fatal("partial change on conflict")
				}
			}
			legacyWrite(t, skill, []byte("chemistry"))
			for range 2 {
				if err := l.register(exe, p, true, false); err != nil {
					t.Fatal(err)
				}
			}
			a, _ := mapFrom(other)
			b, err := mapFrom(legacyRead(t, mcp))
			if err != nil || !bytes.Equal(toJSON(a), toJSON(b)) || string(legacyRead(t, filepath.Join(p.Dir, "config.toml"))) != "# keep\r\n" {
				t.Fatal("unrelated settings changed")
			}
			legacyAbsent(t, state)
			legacyAbsent(t, filepath.Join(base, "skills"))
			legacyAbsent(t, filepath.Join(base, ".chemistry-vision-legacy-profile"))
		})
	}
}

func TestLegacyMigration(t *testing.T) {
	for _, action := range []string{"update", "remove", "edited"} {
		t.Run(action, func(t *testing.T) {
			l, p, exe := legacyFixture(t, true)
			entry := map[string]any{"command": exe, "args": []string{"mcp"}}
			reg := registration{Version: 1, Command: exe, Entry: digest(toJSON(entry)), NewMCP: true, Skill: map[string]string{"SKILL.md": digest([]byte("chemistry"))}}
			mcp := filepath.Join(p.Dir, "mcp.json")
			old := filepath.Join(p.Dir, "skills", skillName, "SKILL.md")
			newFile := filepath.Join(p.LegacyHome, ".kimi", "skills", skillName, "SKILL.md")
			legacyWrite(t, mcp, toJSON(map[string]any{"mcpServers": map[string]any{"chemview": entry}}))
			legacyWrite(t, filepath.Join(p.Dir, stampName), toJSON(reg))
			legacyWrite(t, old, []byte("chemistry"))
			if err := l.checkRegistration(p, exe); err == nil {
				t.Fatal("wrong location was marked valid")
			}
			if action == "edited" {
				legacyWrite(t, old, []byte("keep"))
				if err := l.register(exe, p, false, false); err == nil || string(legacyRead(t, old)) != "keep" {
					t.Fatal("did not preserve old edited skill")
				}
				legacyAbsent(t, newFile)
				return
			}
			if err := l.register(exe, p, action == "remove", false); err != nil {
				t.Fatal(err)
			}
			legacyAbsent(t, old)
			if action == "remove" {
				legacyAbsent(t, newFile)
				legacyAbsent(t, mcp)
			} else if err := l.checkRegistration(p, exe); err != nil {
				t.Fatal(err)
			}
		})
	}
}

func TestLegacySkillOwnership(t *testing.T) {
	l, p, exe := legacyFixture(t, true)
	skills := filepath.Join(p.LegacyHome, ".kimi", "skills")
	if err := os.MkdirAll(skills, 0700); err != nil {
		t.Fatal(err)
	}
	if err := l.register(exe, p, false, false); err != nil {
		t.Fatal(err)
	}
	t.Setenv("KIMI_SHARE_DIR", "")
	other, _ := userProfile(true)
	if err := l.register(exe, other, false, false); err == nil {
		t.Fatal("second profile took ownership")
	}
	legacyAbsent(t, filepath.Join(other.Dir, "mcp.json"))
	v2, _ := userProfile(false)
	if err := l.register(exe, v2, false, false); err != nil {
		t.Fatal(err)
	}
	if err := l.register(exe, p, true, false); err != nil {
		t.Fatal(err)
	}
	if _, err := os.Stat(skills); err != nil {
		t.Fatal("pre-existing directory removed")
	}
	if err := l.checkRegistration(v2, exe); err != nil {
		t.Fatal(err)
	}
	t.Setenv("KIMI_SHARE_DIR", "relative")
	if _, err := userProfile(true); err == nil {
		t.Fatal("relative share path silently accepted")
	}
}

func TestLegacyTwoRootRollback(t *testing.T) {
	_, p, _ := legacyFixture(t, true)
	mcp := filepath.Join(p.Dir, "mcp.json")
	legacyWrite(t, mcp, []byte("{}"))
	root, err := os.OpenRoot(p.Dir)
	if err != nil {
		t.Fatal(err)
	}
	defer root.Close()
	store, err := p.skills(root)
	if err != nil {
		t.Fatal(err)
	}
	defer store.root.Close()
	a, _ := readConf(root, "mcp.json")
	b, _ := readConf(store.root, filepath.Join(store.destination(), "SKILL.md"))
	c, _ := readConf(root, stampName)
	a.after, b.after, c.after = []byte("changed"), []byte("new"), []byte("new")
	legacyWrite(t, filepath.Join(p.Dir, stampName), []byte("concurrent"))
	if err := changeConf(root, []confFile{a, b, c}); err == nil {
		t.Fatal("late conflict not detected")
	}
	if !json.Valid(legacyRead(t, mcp)) || string(legacyRead(t, filepath.Join(p.Dir, stampName))) != "concurrent" {
		t.Fatal("rollback failed")
	}
	legacyAbsent(t, filepath.Join(p.LegacyHome, b.key))
}
