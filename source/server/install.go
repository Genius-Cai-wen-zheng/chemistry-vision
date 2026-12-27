package main

import (
	"archive/zip"
	"bytes"
	"crypto/sha256"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"io/fs"
	"os"
	"path/filepath"
	"runtime"
	"slices"
	"sort"
	"strings"
	"time"
)

const releaseManifest = "distribution.json"

type manifest struct {
	Format   int               `json:"format"`
	Version  string            `json:"version"`
	Files    map[string]string `json:"files"`
	Payload  map[string]string `json:"payload"`
	Binaries map[string]string `json:"binaries"`
}

func releaseInfo(root string) (manifest, []byte, error) {
	var dist manifest
	b, e := os.ReadFile(filepath.Join(root, releaseManifest))
	if e != nil || len(b) > 9<<20 || json.Unmarshal(b, &dist) != nil || dist.Format != 1 || len(dist.Files) < 778 || len(dist.Files) > 50_000 || len(dist.Payload) > 120 {
		return dist, nil, errors.New("未找到完整的化学视界发行清单。请克隆仓库或完整解压安装包")
	}
	if len(dist.Version) > 24 || len(dist.Version) < 1 || strings.Trim(dist.Version, "0123456789.-abcdefghijklmnopqrstuvwxyz") != "" {
		return dist, nil, errors.New("版本号异常")
	}
	for file, hash := range dist.Files {
		if !fs.ValidPath(file) || !filepath.IsLocal(filepath.FromSlash(file)) || strings.ContainsAny(file, "\\:\x00") || len(hash) != 64 {
			return dist, nil, errors.New("发行清单中的路径无效")
		}
	}
	return dist, b, nil
}
func checkedCopy(r io.Reader, w io.Writer, expected string) error {
	h := sha256.New()
	limited := &io.LimitedReader{R: r, N: 120 << 20}
	if _, e := io.Copy(io.MultiWriter(w, h), limited); e != nil {
		return e
	}
	if limited.N == 0 || fmt.Sprintf("%x", h.Sum(nil)) != expected {
		return errors.New("校验失败，请重新下载并完整解压")
	}
	return nil
}
func checkFile(file, expected string) error {
	fi, e := os.Lstat(file)
	if e != nil || !fi.Mode().IsRegular() {
		return fmt.Errorf("文件缺失或路径异常 %s", filepath.Base(file))
	}
	f, e := os.Open(file)
	if e != nil {
		return e
	}
	defer f.Close()
	if e = checkedCopy(f, io.Discard, expected); e != nil {
		return fmt.Errorf("%s %w", filepath.Base(file), e)
	}
	return nil
}
func (d manifest) verifyFiles(root string) error {
	for name, hash := range d.Files {
		if e := checkFile(filepath.Join(root, filepath.FromSlash(name)), hash); e != nil {
			return e
		}
	}
	return nil
}
func writeChecked(root *os.Root, rel string, source io.Reader, hash string, mode fs.FileMode) error {
	key := filepath.FromSlash(rel)
	if e := root.MkdirAll(filepath.Dir(key), 0700); e != nil {
		return e
	}
	out, e := root.OpenFile(key, os.O_WRONLY|os.O_CREATE|os.O_EXCL, mode)
	if e != nil {
		return e
	}
	e = checkedCopy(source, out, hash)
	closeErr := out.Close()
	if e != nil {
		return fmt.Errorf("%s %w", rel, e)
	}
	return closeErr
}
func installResources(base string, d manifest, stage *os.Root) error {
	if len(d.Payload) == 0 {
		for rel, hash := range d.Files {
			src, e := os.Open(filepath.Join(base, filepath.FromSlash(rel)))
			if e != nil {
				return e
			}
			e = writeChecked(stage, rel, src, hash, 0600)
			src.Close()
			if e != nil {
				return e
			}
		}
		return nil
	}
	copied := map[string]bool{}
	var names []string
	for name := range d.Payload {
		names = append(names, name)
	}
	sort.Strings(names)
	var total uint64
	for _, k := range names {
		if !fs.ValidPath(k) || !strings.HasPrefix(k, "payload/") || strings.ContainsAny(k, "\\:\x00") {
			return errors.New("安装分包路径异常")
		}
		path := filepath.Join(base, filepath.FromSlash(k))
		if e := checkFile(path, d.Payload[k]); e != nil {
			return e
		}
		e := func() error {
			z, e := zip.OpenReader(path)
			if e != nil {
				return e
			}
			defer z.Close()
			for _, part := range z.File {
				hash, ok := d.Files[part.Name]
				if !ok || copied[part.Name] || !part.Mode().IsRegular() || part.UncompressedSize64 > 120<<20 {
					return fmt.Errorf("安装分包中含未知或重复的文件 %s", part.Name)
				}
				total += part.UncompressedSize64
				if total > 2<<30 {
					return errors.New("安装分包总大小与发行版本不符")
				}
				reader, e := part.Open()
				if e != nil {
					return e
				}
				e = writeChecked(stage, part.Name, reader, hash, 0600)
				reader.Close()
				if e != nil {
					return e
				}
				copied[part.Name] = true
			}
			return nil
		}()
		if e != nil {
			return e
		}
	}
	if len(copied) != len(d.Files) {
		return errors.New("发行分包缺少部分资源，已停止安装")
	}
	return nil
}

func nativeExecutable() string {
	if runtime.GOOS == "windows" {
		return "chemview.exe"
	}
	return "chemview"
}

type installedApp struct {
	Place    string `json:"app"`
	Binary   string `json:"binary"`
	UserArea string `json:"workspace"`
	Version  string `json:"version"`
	Files    int    `json:"files"`
}

func putDefault(folder, name string, b []byte, mode fs.FileMode) error {
	f, e := os.OpenFile(filepath.Join(folder, name), os.O_CREATE|os.O_EXCL|os.O_WRONLY, mode)
	if os.IsExist(e) {
		return nil
	}
	if e != nil {
		return e
	}
	_, e = f.Write(b)
	closeErr := f.Close()
	if e == nil {
		return closeErr
	}
	return e
}
func writeLaunchers(area string, bin string, options ...string) error {
	key := filepath.Join("app", filepath.Base(filepath.Dir(bin)), nativeExecutable())
	if !filepath.IsLocal(key) {
		return errors.New("快捷入口路径无效")
	}
	mode := ""
	if slices.Contains(options, "--legacy") {
		mode = " --legacy"
	} else if slices.Contains(options, "--v2") {
		mode = " --v2"
	}
	diagnostic := "doctor"
	if slices.Contains(options, "--offline-only") {
		diagnostic += " --offline-only"
	} else if slices.Contains(options, "--work-only") {
		diagnostic += " --work-only"
	} else {
		diagnostic += mode
	}
	args := [][3]string{
		{"01-打开化学视界", "serve --lab", ""},
		{"02-用 Kimi Code 备课", "kimi", ""},
		{"03-打开本机素材导出", "serve", ""},
		{"04-检查安装", diagnostic, "pause"},
		{"05-仅用 Skill 自动识别", "register --skill-only" + mode, "pause"},
		{"06-开启课程检索提示", "register" + mode, "pause"},
		{"07-断开 Kimi Code", "disconnect" + mode, "pause"},
		{"08-浏览个人资料", "serve --personal", ""},
		{"09-静态浏览", "", ""},
		{"10-希沃课堂演练", "serve --rehearsal", ""},
		{"11-分子的空间结构与极性", "serve --example", ""},
	}
	root, e := os.OpenRoot(area)
	if e != nil {
		return e
	}
	defer root.Close()
	for _, k := range args {
		name := k[0] + ".command"
		marker := "#!/bin/sh\n# ChemistryVision launcher\n"
		body := marker + `cd "$(dirname "$0")" || exit 1
`
		if k[1] == "" {
			html := filepath.ToSlash(filepath.Join(filepath.Dir(key), "index.html"))
			body += fmt.Sprintf("if command -v open >/dev/null 2>&1; then open '%s'; else xdg-open '%s'; fi\n", html, html)
		} else {
			args := k[1]
			if strings.HasPrefix(args, "serve") {
				args += " --open"
			}
			body += fmt.Sprintf("'%s' %s\n", filepath.ToSlash(key), args)
		}
		if runtime.GOOS == "windows" {
			marker = "@echo off\r\nrem ChemistryVision launcher\r\n"
			name = k[0] + ".cmd"
			body = marker + "setlocal DisableDelayedExpansion\r\nchcp 65001 >nul\r\npushd \"%~dp0\" || exit /b 1\r\n"
			if k[1] == "" {
				body += "start \"\" \"%~dp0" + filepath.Join(filepath.Dir(key), "index.html") + "\"\r\n"
			} else {
				body += "\"%~dp0" + key + "\" " + k[1] + "\r\n"
			}
			if k[2] != "" {
				body += "pause\r\n"
			} else {
				body += "if errorlevel 1 pause\r\n"
			}
			body += "popd\r\nendlocal\r\n"
		}
		item, e := readConf(root, name)
		if e != nil {
			return e
		}
		if item.exists && !strings.HasPrefix(string(item.before), marker) {
			fmt.Println("保留已有文件", name)
			continue
		}
		item.after = []byte(body)
		item.mode = 0700
		if !bytes.Equal(item.before, item.after) {
			if e := replaceConf(root, item, false); e != nil {
				return e
			}
		}
	}
	return nil
}

func install(base, exe string, args []string) error {
	if _, e := os.Stat(filepath.Join(base, releaseManifest)); e != nil {
		base = filepath.Dir(filepath.Dir(base))
	}
	dist, b, e := releaseInfo(base)
	if e != nil {
		return e
	}
	key := runtime.GOOS + "-" + runtime.GOARCH
	want := dist.Binaries[key]
	if want == "" {
		return fmt.Errorf("发行清单不匹配当前平台 %s", key)
	}
	if e = checkFile(exe, want); e != nil {
		return e
	}
	home, e := os.UserHomeDir()
	if e != nil {
		return e
	}
	area := filepath.Join(home, "ChemistryVision")
	for _, name := range []string{"", "app", "教案", "备课素材", "个人资料", "题库"} {
		dir := filepath.Join(area, name)
		if e = os.MkdirAll(dir, 0700); e != nil {
			return e
		}
		if info, e := os.Lstat(dir); e != nil || !info.IsDir() {
			return fmt.Errorf("目标不是普通目录 %s", dir)
		}
	}
	versions := filepath.Join(area, "app")
	app, installed, e := dist.selectInstallFolder(versions, digest(b), want)
	if e != nil {
		return e
	}
	binary := filepath.Join(app, nativeExecutable())
	if !installed {
		fmt.Printf("正在校验并安装 %d 个资源文件…\n", len(dist.Files))
		tmp, e := os.MkdirTemp(versions, ".install-")
		if e != nil {
			return e
		}
		ready := false
		defer func() {
			if !ready {
				_ = os.RemoveAll(tmp)
			}
		}()
		stage, e := os.OpenRoot(tmp)
		if e != nil {
			return e
		}
		e = func() error {
			defer stage.Close()
			if e := installResources(base, dist, stage); e != nil {
				return e
			}
			if e := stage.WriteFile(installMarker, []byte("chemistry-vision v1\n"), 0600); e != nil {
				return e
			}
			if e := stage.WriteFile(releaseManifest, b, 0600); e != nil {
				return e
			}
			original, e := os.Open(exe)
			if e != nil {
				return e
			}
			defer original.Close()
			return writeChecked(stage, nativeExecutable(), original, want, 0700)
		}()
		if e != nil {
			return e
		}
		l, e := load(tmp)
		if e != nil {
			return e
		}
		if e = l.verify(); e != nil {
			return e
		}
		if e = os.Rename(tmp, app); e != nil {
			return e
		}
		ready = true
	}
	l, e := load(app)
	if e != nil {
		return e
	}
	if l.workspace != area {
		return errors.New("安装目录校验失败")
	}
	if sample, e := os.ReadFile(filepath.Join(app, "examples", "空间结构与极性.docx")); e == nil {
		if e = putDefault(filepath.Join(area, "教案"), "空间结构与极性.docx", sample, 0600); e != nil {
			return e
		}
	}
	for _, d := range []string{"个人资料", "题库"} {
		if help, e := os.ReadFile(filepath.Join(app, "guides", d+".md")); e == nil {
			if e = putDefault(filepath.Join(area, d), "说明.md", help, 0600); e != nil {
				return e
			}
		}
	}
	if help, err := os.ReadFile(filepath.Join(app, "guides", "使用指南.md")); err == nil {
		if e = putDefault(area, "使用指南.txt", append([]byte{0xef, 0xbb, 0xbf}, help...), 0600); e != nil {
			return e
		}
	}
	// Resolve once and pin the target of 04–07. PATH may differ on a desktop launch.
	connect := !slices.Contains(args, "--offline-only") && !slices.Contains(args, "--work-only")
	legacy := false
	if connect {
		legacy = slices.Contains(args, "--legacy") || !slices.Contains(args, "--v2") && detectLegacy()
		if legacy {
			args = append(args, "--legacy")
		} else {
			args = append(args, "--v2")
		}
	}
	if e = writeLaunchers(area, binary, args...); e != nil {
		return e
	}
	fmt.Printf("化学视界 %s 已安装到 %s\n", dist.Version, area)
	if !slices.Contains(args, "--offline-only") {
		folder, err := prepareWorkPlugin(area, app, dist)
		if err != nil {
			return err
		}
		fmt.Println("Kimi Work 个人插件源目录", folder)
		fmt.Println("请让 Work 的 Plugin Builder 从此目录登记个人插件，然后在「插件 → 个人」中安装。")
	}
	if connect {
		pro, e := userProfile(legacy)
		if e != nil {
			return e
		}
		if e = l.register(binary, pro, false, slices.Contains(args, "--skill-only")); e != nil {
			return e
		}
		if e = l.checkRegistration(pro, binary); e != nil {
			return e
		}
		fmt.Println("可从任意目录启动新的 Kimi Code 会话。当前会话尚未刷新时，请重新打开或使用 /mcp 检查。")
	}
	fmt.Println("教案与个人资料保存在", area)
	return json.NewEncoder(os.Stdout).Encode(installedApp{app, binary, area, dist.Version, len(dist.Files)})
}
func (l *Library) checkRegistration(p profile, exe string) error {
	root, e := os.OpenRoot(p.Dir)
	if e != nil {
		return e
	}
	defer root.Close()
	var prev registration
	stamp, e := root.ReadFile(stampName)
	if e != nil || json.Unmarshal(stamp, &prev) != nil || prev.Version != 1 || prev.Command != exe || prev.Host != "" && prev.Host != p.host() {
		return errors.New("此版本尚未连接到当前 Kimi Code 用户，请运行 register")
	}
	cfg, e := root.ReadFile("mcp.json")
	if e != nil {
		return e
	}
	m, e := mapFrom(cfg)
	if e != nil {
		return e
	}
	servers, ok := m["mcpServers"].(map[string]any)
	if !ok || digest(toJSON(servers["chemview"])) != prev.Entry {
		return errors.New("Kimi Code 中的 chemview 配置与登记记录不一致")
	}
	if len(prev.Skill) == 0 {
		return errors.New("未注册用户级 Skill")
	}
	store, e := p.skills(root)
	if e != nil {
		return e
	}
	if store.root != root {
		defer store.root.Close()
		if prev.Host == "" {
			return errors.New("旧版用户 Skill 需要迁移到 ~/.kimi/skills，请运行 register --legacy")
		}
	}
	if p.Legacy && prev.Host == "legacy" {
		owner, err := store.legacyOwner(p, false)
		if err != nil {
			return err
		}
		if !owner.exists {
			return errors.New("旧版用户 Skill 的登记记录缺失，请运行 register --legacy")
		}
	}
	for k, h := range prev.Skill {
		if !filepath.IsLocal(k) || filepath.Ext(k) != ".md" {
			return errors.New("Skill 文件名异常，请检查用户登记记录")
		}
		b, e := store.root.ReadFile(filepath.Join(store.destination(), k))
		if e != nil || digest(b) != h {
			return fmt.Errorf("请检查 Skill 文件 %s", k)
		}
	}
	if prev.Hook != "" {
		b, e := root.ReadFile("config.toml")
		if e != nil {
			return e
		}
		block, e := hookBody(exe, l.root)
		if e != nil {
			return e
		}
		if !validTOML(b) || !bytes.Contains(bytes.ReplaceAll(b, []byte("\r\n"), []byte("\n")), []byte(block)) {
			return errors.New("Kimi Code 的自动检索配置不完整")
		}
	}
	fmt.Println("已核验当前用户的 Skill 和 MCP 配置。")
	return nil
}

// Only consider our own directories with an exact manifest, executable and
// payload. Never overwrite or remove the damaged copy. A previous repair
// remains usable even if the original build is no longer on disk.
func (d manifest) selectInstallFolder(versions, hash, want string) (string, bool, error) {
	name := d.Version + "-" + hash[:10]
	base := filepath.Join(versions, name)
	area := filepath.Dir(versions)
	intact := func(dir string) bool {
		return installedArea(dir) == area &&
			checkFile(filepath.Join(dir, releaseManifest), hash) == nil &&
			checkFile(filepath.Join(dir, nativeExecutable()), want) == nil &&
			d.verifyFiles(dir) == nil
	}
	info, err := os.Lstat(base)
	if err == nil {
		if !info.IsDir() || installedArea(base) != area {
			return "", false, fmt.Errorf("同名目录已存在，保留未动 %s", base)
		}
		if intact(base) {
			return base, true, nil
		}
	} else if !os.IsNotExist(err) {
		return "", false, err
	}
	list, err := os.ReadDir(versions)
	if err != nil {
		return "", false, err
	}
	for i := len(list) - 1; i >= 0; i-- {
		item := list[i]
		suffix, ok := strings.CutPrefix(item.Name(), name+"-repair-")
		if !ok || !item.IsDir() || suffix == "" || strings.Trim(suffix, "0123456789-") != "" {
			continue
		}
		dir := filepath.Join(versions, item.Name())
		if intact(dir) {
			return dir, true, nil
		}
	}
	if info == nil {
		return base, false, nil
	}
	fresh := base + "-repair-" + time.Now().Format("20060102-150405") + "-" + fmt.Sprint(time.Now().Nanosecond())
	if _, err := os.Lstat(fresh); !os.IsNotExist(err) {
		return "", false, errors.New("新修复目录名称冲突或无法创建，请重试")
	}
	return fresh, false, nil
}
