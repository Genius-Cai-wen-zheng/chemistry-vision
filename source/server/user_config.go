package main

import (
	"bytes"
	"context"
	"crypto/sha256"
	"encoding/json"
	"errors"
	"fmt"
	"io/fs"
	"os"
	"os/exec"
	"path/filepath"
	"runtime"
	"slices"
	"strings"
	"time"

	"github.com/pelletier/go-toml/v2"
)

const skillName = "high-school-chemistry"
const hookBegin = "# >>> chemistry-vision managed context v1 >>>"
const hookEnd = "# <<< chemistry-vision managed context v1 <<<"
const stampName = ".chemistry-vision-registration.json"

type profile struct {
	Dir        string
	Legacy     bool
	LegacyHome string
}
type registration struct {
	Version      int               `json:"version"`
	Command      string            `json:"command"`
	Skill        map[string]string `json:"skill"`
	Entry        string            `json:"entry"`
	Hook         string            `json:"hook,omitempty"`
	NewMCP       bool              `json:"newMcp,omitempty"`
	NewTOML      bool              `json:"newToml,omitempty"`
	Host         string            `json:"host,omitempty"`
	NewSkillDirs []string          `json:"newSkillDirs,omitempty"`
}

func digest(b []byte) string { return fmt.Sprintf("%x", sha256.Sum256(b)) }
func userProfile(legacy bool) (profile, error) {
	home, e := os.UserHomeDir()
	if e != nil {
		return profile{}, e
	}
	if legacy {
		p := profile{Dir: filepath.Join(home, ".kimi"), Legacy: true, LegacyHome: home}
		if v := os.Getenv("KIMI_SHARE_DIR"); v != "" {
			if !filepath.IsAbs(v) {
				return profile{}, errors.New("KIMI_SHARE_DIR 必须为绝对路径，才能在不同目录使用同一份 Kimi CLI 配置")
			}
			p.Dir = filepath.Clean(v)
		}
		return p, nil
	}
	dest := os.Getenv("KIMI_CODE_HOME")
	if dest == "" {
		dest = filepath.Join(home, ".kimi-code")
	}
	if !filepath.IsAbs(dest) {
		return profile{}, errors.New("KIMI_CODE_HOME 必须为绝对路径")
	}
	return profile{Dir: filepath.Clean(dest)}, nil
}
func detectLegacy() bool {
	if os.Getenv("KIMI_CODE_HOME") != "" {
		return false
	}
	bin, e := exec.LookPath("kimi")
	if e != nil || !filepath.IsAbs(bin) {
		return false
	}
	ctx, cancel := context.WithTimeout(context.Background(), 7*time.Second)
	defer cancel()
	b, e := kimiCommand(ctx, bin, "--version").CombinedOutput()
	if e != nil {
		return false
	}
	args, e := cliArgs(string(b))
	return e == nil && len(args) > 0
}

type confFile struct {
	root          *os.Root
	key           string
	before, after []byte
	exists        bool
	remove        bool
	mode          fs.FileMode
}

func readConf(root *os.Root, file string) (confFile, error) {
	val := confFile{root: root, key: file, mode: 0600}
	if !filepath.IsLocal(file) {
		return val, errors.New("配置路径必须在 Kimi Code 的用户目录内")
	}
	p, e := root.Lstat(file)
	if os.IsNotExist(e) {
		return val, nil
	}
	if e != nil {
		return val, e
	}
	if !p.Mode().IsRegular() || p.Size() > 6<<20 {
		return val, fmt.Errorf("已跳过非普通文件或过大的 %s", file)
	}
	val.exists = true
	val.mode = p.Mode().Perm()
	val.before, e = root.ReadFile(file)
	return val, e
}
func replaceConf(root *os.Root, item confFile, previous bool) error {
	raw, drop := item.after, item.remove
	if previous {
		raw = item.before
		drop = !item.exists
	}
	if drop {
		if e := root.Remove(item.key); e != nil && !os.IsNotExist(e) {
			return e
		}
		return nil
	}
	dir := filepath.Dir(item.key)
	if e := root.MkdirAll(dir, 0700); e != nil {
		return e
	}
	// Stage beside the destination and commit by rename. The previous contents
	// including unrelated user settings remain in memory only for rollback.
	tmp := filepath.Join(dir, fmt.Sprintf(".chemview-%d-%d.tmp", os.Getpid(), time.Now().UnixNano()))
	f, e := root.OpenFile(tmp, os.O_WRONLY|os.O_CREATE|os.O_EXCL, item.mode)
	if e != nil {
		return e
	}
	defer root.Remove(tmp)
	_, e = f.Write(raw)
	if e == nil {
		e = f.Sync()
	}
	closeError := f.Close()
	if e == nil {
		e = closeError
	}
	if e != nil {
		return e
	}
	return root.Rename(tmp, item.key)
}
func changeConf(root *os.Root, files []confFile) error {
	var changes []confFile
	for _, f := range files {
		// Legacy CLI can put its MCP and user skills in different directories.
		// Keep both in a single transaction, including rollback on late errors.
		if f.root == nil {
			f.root = root
		}
		if f.remove && !f.exists || !f.remove && bytes.Equal(f.before, f.after) {
			continue
		}
		state, e := readConf(f.root, f.key)
		if e == nil && (state.exists != f.exists || !bytes.Equal(f.before, state.before)) {
			e = fmt.Errorf("%s 已被其他程序修改，请重试", f.key)
		}
		if e == nil {
			e = replaceConf(f.root, f, false)
		}
		if e != nil {
			for i := len(changes) - 1; i >= 0; i-- {
				if u := replaceConf(changes[i].root, changes[i], true); u != nil {
					e = errors.Join(e, u)
				}
			}
			return e
		}
		changes = append(changes, f)
	}
	return nil
}
func hookBody(exe, root string) (string, error) {
	quote := func(v string) (string, error) {
		if !filepath.IsAbs(v) || strings.ContainsAny(v, "\r\n") {
			return "", errors.New("自动识别需要绝对路径")
		}
		if runtime.GOOS == "windows" {
			if strings.ContainsAny(v, "%!\"") {
				return "", errors.New("安装路径包含特殊符号，请换用普通目录或关闭自动识别")
			}
			return "\"" + v + "\"", nil
		}
		return "'" + strings.ReplaceAll(v, "'", "'\\''") + "'", nil
	}
	cmd, e := quote(exe)
	if e != nil {
		return "", e
	}
	if root != filepath.Dir(exe) {
		q, e := quote(root)
		if e != nil {
			return "", e
		}
		cmd += " --root " + q
	}
	cmd += " context"
	// JSON double-quoted strings are also valid TOML basic strings. Disable HTML
	// escaping to keep the command and the matcher legible in a text editor.
	quoteText := func(s string) string {
		var b bytes.Buffer
		c := json.NewEncoder(&b)
		c.SetEscapeHTML(false)
		_ = c.Encode(s)
		return strings.TrimSpace(b.String())
	}
	return fmt.Sprintf("%s\n[[hooks]]\nevent = \"UserPromptSubmit\"\nmatcher = %s\ncommand = %s\ntimeout = 8\n%s\n", hookBegin, quoteText(hookPrefilter), quoteText(cmd), hookEnd), nil
}
func managedHook(raw []byte, prev registration, block string) ([]byte, error) {
	if len(raw) > 0 && !validTOML(raw) {
		return nil, errors.New("现有 Kimi Code config.toml 无法解析，原文件未改动")
	}
	a, b := bytes.Index(raw, []byte(hookBegin)), bytes.Index(raw, []byte(hookEnd))
	if a >= 0 || b >= 0 {
		if prev.Hook == "" || a < 0 || b < a || bytes.Count(raw, []byte(hookBegin)) != 1 || bytes.Count(raw, []byte(hookEnd)) != 1 {
			return nil, errors.New("自动识别配置已被编辑，请查看现有 config.toml 中的 chemistry-vision 段")
		}
		end := b + len(hookEnd)
		if end < len(raw) && raw[end] == '\r' {
			end++
		}
		if end < len(raw) && raw[end] == '\n' {
			end++
		}
		found := bytes.ReplaceAll(raw[a:end], []byte("\r\n"), []byte("\n"))
		if digest(found) != prev.Hook {
			return nil, errors.New("自动识别段有手动修改，已保留原文件")
		}
		if string(found) == block {
			return raw, nil
		}
		raw = bytes.Join([][]byte{raw[:a], raw[end:]}, nil)
	}
	if block != "" {
		if bytes.Contains(raw, []byte("\r\n")) {
			block = strings.ReplaceAll(block, "\n", "\r\n")
		}
		if len(raw) > 0 && raw[len(raw)-1] != '\n' {
			raw = append(raw, '\n')
		}
		raw = append(raw, block...)
	}
	if !validTOML(raw) {
		return nil, errors.New("现有 hooks 格式不支持追加，请使用 --skill-only 保留原设置")
	}
	return raw, nil
}
func validTOML(raw []byte) bool {
	var doc map[string]any
	return toml.Unmarshal(raw, &doc) == nil
}

// Check duplicate object keys before merging. Silently dropping a pre-existing
// provider or a nested option would be worse than leaving a file unchanged.
func readUnique(d *json.Decoder) (any, error) {
	t, e := d.Token()
	if e != nil {
		return nil, e
	}
	switch t {
	case json.Delim('{'):
		m := map[string]any{}
		for d.More() {
			k, e := d.Token()
			if e != nil {
				return nil, e
			}
			s, ok := k.(string)
			if !ok {
				return nil, errors.New("非字符串字段")
			}
			if _, ok := m[s]; ok {
				return nil, errors.New("重复的配置字段")
			}
			m[s], e = readUnique(d)
			if e != nil {
				return nil, e
			}
		}
		_, e = d.Token()
		return m, e
	case json.Delim('['):
		a := []any{}
		for d.More() {
			v, e := readUnique(d)
			if e != nil {
				return nil, e
			}
			a = append(a, v)
		}
		_, e = d.Token()
		return a, e
	}
	return t, nil
}
func mapFrom(b []byte) (map[string]any, error) {
	if len(bytes.TrimSpace(b)) == 0 {
		return map[string]any{}, nil
	}
	b = bytes.TrimPrefix(b, []byte{239, 187, 191})
	if !json.Valid(b) {
		return nil, errors.New("现有 mcp.json 不符合 JSON 格式，未修改")
	}
	d := json.NewDecoder(bytes.NewReader(b))
	d.UseNumber()
	raw, e := readUnique(d)
	m, ok := raw.(map[string]any)
	if e != nil || !ok {
		return nil, errors.New("现有 mcp.json 结构异常或字段重复，未修改")
	}
	return m, nil
}

func (l *Library) register(exe string, pro profile, remove, disableHook bool) error {
	if !remove {
		if e := os.MkdirAll(pro.Dir, 0700); e != nil {
			return e
		}
	}
	root, e := os.OpenRoot(pro.Dir)
	if remove && os.IsNotExist(e) {
		fmt.Println("当前用户配置中没有本工具的安装记录。")
		return nil
	}
	if e != nil {
		return e
	}
	defer root.Close()
	state, e := readConf(root, stampName)
	if e != nil {
		return e
	}
	prev := registration{Skill: map[string]string{}}
	if state.exists {
		if e = json.Unmarshal(state.before, &prev); e != nil || prev.Version != 1 || prev.Skill == nil {
			return errors.New("本机安装记录不完整，现有配置未修改")
		}
	} else if remove {
		fmt.Println("当前用户配置中没有本工具的安装记录。")
		return nil
	}
	if prev.Host != "" && prev.Host != pro.host() {
		return errors.New("此目录已用于另一代 Kimi 客户端，请分开设置 KIMI_SHARE_DIR 与 KIMI_CODE_HOME")
	}
	next := registration{Version: 1, Host: pro.host(), Command: exe, Skill: map[string]string{}}
	files := []confFile{}
	mcpFile, e := readConf(root, "mcp.json")
	if e != nil {
		return e
	}
	top, e := mapFrom(mcpFile.before)
	if e != nil {
		return e
	}
	if _, ok := top["mcpServers"]; !ok {
		top["mcpServers"] = map[string]any{}
	}
	servers, ok := top["mcpServers"].(map[string]any)
	if !ok {
		return errors.New("mcpServers 必须为对象，已保留原配置")
	}
	if state.exists && prev.Host == "" {
		entry, _ := servers["chemview"].(map[string]any)
		if pro.Legacy && (prev.Hook != "" || prev.NewTOML || entry["deferred"] != nil) ||
			!pro.Legacy && entry != nil && entry["deferred"] == nil {
			return errors.New("此目录已有另一代 Kimi 的登记记录，已保留原配置")
		}
	}
	args := []string{"mcp"}
	if filepath.Dir(exe) != l.root {
		args = []string{"--root", l.root, "mcp"}
	}
	entry := map[string]any{"command": exe, "args": args}
	// Keep current providers' tool lists small. Kimi Code 2 discovers tools
	// on demand. Older CLI versions handle the two common keys only.
	if !pro.Legacy {
		entry["deferred"] = true
		entry["toolTimeoutMs"] = 230000
	}
	next.Entry = digest(toJSON(entry))
	if existing, ok := servers["chemview"]; ok {
		got := digest(toJSON(existing))
		if got != prev.Entry && got != next.Entry {
			return errors.New("已有其他名为 chemview 的 MCP 配置。未覆盖任何设置")
		}
	}
	if remove {
		delete(servers, "chemview")
	} else {
		servers["chemview"] = entry
	}
	mcpFile.after = append(toJSON(top), '\n')
	next.NewMCP = prev.NewMCP || !mcpFile.exists
	mcpFile.remove = remove && prev.NewMCP && len(servers) == 0 && len(top) == 1
	files = append(files, mcpFile)
	if !pro.Legacy {
		cfg, e := readConf(root, "config.toml")
		if e != nil {
			return e
		}
		block := ""
		if !remove && !disableHook {
			block, e = hookBody(exe, l.root)
			if e != nil {
				return e
			}
			next.Hook = digest([]byte(block))
		}
		next.NewTOML = prev.NewTOML || !cfg.exists
		if block != "" || prev.Hook != "" {
			cfg.after, e = managedHook(cfg.before, prev, block)
			if e != nil {
				return e
			}
			cfg.remove = prev.NewTOML && len(cfg.after) == 0
			files = append(files, cfg)
		}
	}
	store, e := pro.skills(root)
	if e != nil {
		return e
	}
	if store.root != root {
		defer store.root.Close()
	}
	migrate := state.exists && prev.Host == "" && store.base != ""
	if migrate {
		old, e := removeOldLegacySkill(root, prev)
		if e != nil {
			return e
		}
		files = append(files, old...)
		prev.Skill = nil // The old hashes prove ownership only in KIMI_SHARE_DIR.
		prev.NewSkillDirs = nil
	}
	if pro.Legacy && !(remove && migrate) {
		owner, e := store.legacyOwner(pro, remove)
		if e != nil {
			return e
		}
		files = append(files, owner)
	}
	destination := store.destination()
	skillBase := filepath.Join(l.root, "skill")
	known := map[string][]byte{}
	if !remove {
		e = filepath.WalkDir(skillBase, func(p string, f fs.DirEntry, e error) error {
			if e != nil {
				return e
			}
			if f.IsDir() {
				return nil
			}
			if !f.Type().IsRegular() || filepath.Ext(p) != ".md" {
				return fmt.Errorf("Skill 中存在非说明文件 %s", f.Name())
			}
			rel, e := filepath.Rel(skillBase, p)
			if e != nil {
				return e
			}
			b, e := os.ReadFile(p)
			if e != nil {
				return e
			}
			known[rel] = b
			next.Skill[rel] = digest(b)
			return nil
		})
		if e != nil || len(known["SKILL.md"]) == 0 {
			return errors.New("Skill 文件不完整，请先完整解压安装包")
		}
	}
	for k := range prev.Skill {
		if !filepath.IsLocal(k) || filepath.Ext(k) != ".md" {
			return errors.New("旧版 Skill 文件名异常，未更改设置")
		}
		if _, ok := known[k]; !ok {
			known[k] = nil
		}
	}
	for name, content := range known {
		f, e := readConf(store.root, filepath.Join(destination, name))
		if e != nil {
			return e
		}
		if f.exists && digest(f.before) != prev.Skill[name] && (pro.Legacy || !bytes.Equal(f.before, content)) {
			return fmt.Errorf("Skill 文件 %s 已存在并有手动修改，已保留原状。请先将该文件另存", name)
		}
		f.remove = content == nil
		f.after = content
		files = append(files, f)
	}
	created := store.missingFolders()
	for _, dir := range store.folders() {
		if slices.Contains(created, dir) || slices.Contains(prev.NewSkillDirs, dir) {
			next.NewSkillDirs = append(next.NewSkillDirs, dir)
		}
	}
	state.after = toJSON(next)
	state.remove = remove
	files = append(files, state)
	if e = changeConf(root, files); e != nil {
		store.cleanFolders(created)
		return e
	}
	if remove {
		store.cleanFolders(prev.NewSkillDirs)
		fmt.Println("已移除当前用户的化学视界 Skill、MCP 与自动识别。已保留教案、个人资料和导出文件。")
		return nil
	}
	fmt.Println("已连接 Kimi Code 用户配置", pro.Dir)
	fmt.Println("MCP    chemview")
	fmt.Println("Skill  " + skillName)
	if next.Hook != "" {
		fmt.Println("已启用高中化学课程本地识别。识别程序不保存或上传对话。")
	} else {
		fmt.Println("由 Skill 描述判断是否适用。未启用额外的本地识别。")
	}
	return nil
}
