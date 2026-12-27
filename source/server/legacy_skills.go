package main

import (
	"bytes"
	"errors"
	"fmt"
	"os"
	"path/filepath"
	"runtime"
	"slices"
	"strings"
)

func (p profile) host() string {
	if p.Legacy {
		return "legacy"
	}
	return "v2"
}

// Kimi CLI 1.x reads mcp.json from KIMI_SHARE_DIR, but discovers user
// skills under ~/.kimi/skills even when its share directory is elsewhere.
// Open the existing home as a root so preflight never creates skill folders.
type skillStore struct {
	root *os.Root
	base string
}

func (p profile) skills(config *os.Root) (skillStore, error) {
	defaultStore := skillStore{root: config}
	if !p.Legacy || p.LegacyHome == "" {
		return defaultStore, nil
	}
	dir := filepath.Join(p.LegacyHome, ".kimi")
	if dir == p.Dir {
		return defaultStore, nil
	}
	// A path alias (including different casing on Windows) is still one root.
	if a, err := os.Stat(dir); err == nil {
		if b, err := config.Stat("."); err == nil && os.SameFile(a, b) {
			return defaultStore, nil
		}
	}
	home, err := os.OpenRoot(p.LegacyHome)
	if err != nil {
		return skillStore{}, err
	}
	return skillStore{home, ".kimi"}, nil
}

func (s skillStore) destination() string {
	return filepath.Join(s.base, "skills", skillName)
}

// Only these specific empty directories may be cleaned up. An empty
// ~/.kimi/skills directory can affect 1.x first-match discovery on its own.
func (s skillStore) folders() []string {
	dst := s.destination()
	dirs := []string{filepath.Join(dst, "references"), dst, filepath.Dir(dst)}
	if s.base != "" {
		dirs = append(dirs, s.base)
	}
	return dirs
}

func (s skillStore) missingFolders() []string {
	var dirs []string
	for _, dir := range s.folders() {
		if _, err := s.root.Lstat(dir); os.IsNotExist(err) {
			dirs = append(dirs, dir)
		}
	}
	return dirs
}

func (s skillStore) cleanFolders(created []string) {
	for _, dir := range s.folders() {
		if slices.Contains(created, dir) {
			if info, err := s.root.Lstat(dir); err == nil && info.IsDir() {
				_ = s.root.Remove(dir) // Never remove a nonempty directory.
			}
		}
	}
}

// A single legacy user skill must not be taken over or deleted by another
// KIMI_SHARE_DIR profile. Keep only a fingerprint, not a second config copy.
func (s skillStore) legacyOwner(p profile, remove bool) (confFile, error) {
	file, err := readConf(s.root, filepath.Join(s.base, ".chemistry-vision-legacy-profile"))
	if err != nil {
		return file, err
	}
	dir, err := filepath.EvalSymlinks(p.Dir)
	if err != nil {
		return file, err
	}
	if runtime.GOOS == "windows" {
		dir = strings.ToLower(dir)
	}
	file.after = []byte(digest([]byte(dir)) + "\n")
	file.remove = remove
	if file.exists && !bytes.Equal(file.before, file.after) {
		return file, errors.New("旧版 Kimi CLI 共用 ~/.kimi/skills，已有另一份用户配置连接化学视界。请先在原 KIMI_SHARE_DIR 中断开")
	}
	return file, nil
}

// Earlier builds mistakenly placed the 1.x skill inside KIMI_SHARE_DIR.
// Migrate only recorded, unmodified members. Leave all other files intact.
func removeOldLegacySkill(config *os.Root, prev registration) ([]confFile, error) {
	var files []confFile
	for name, hash := range prev.Skill {
		if !filepath.IsLocal(name) || filepath.Ext(name) != ".md" {
			return nil, errors.New("旧版 Skill 文件名异常，未更改设置")
		}
		file, err := readConf(config, filepath.Join("skills", skillName, name))
		if err != nil {
			return nil, err
		}
		if file.exists && digest(file.before) != hash {
			return nil, fmt.Errorf("旧版 Skill 文件 %s 有手动修改，已保留原状。请先另存", name)
		}
		file.remove = true
		files = append(files, file)
	}
	return files, nil
}
