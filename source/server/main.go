package main

import (
	"bytes"
	"encoding/json"
	"errors"
	"flag"
	"fmt"
	"os"
	"path/filepath"
	"runtime"
	"slices"
	"strings"
)

func fileRoot() (string, string, error) {
	exe, err := os.Executable()
	if err != nil {
		return "", "", err
	}
	root := filepath.Dir(exe)
	configured := flag.String("root", "", "resource directory")
	flag.Parse()
	if *configured != "" {
		root, err = filepath.Abs(*configured)
	}
	return root, exe, err
}

// Setup creates a single project-level entry. It never edits user-level settings.
func (l *Library) config(exe string) error {
	dir := filepath.Join(l.root, ".kimi-code")
	if err := os.MkdirAll(dir, 0700); err != nil {
		return err
	}
	path := filepath.Join(dir, "mcp.json")
	args := []string{"mcp"}
	if filepath.Dir(exe) != l.root {
		args = []string{"--root", l.root, "mcp"}
	}
	type entry struct {
		Command  string   `json:"command"`
		Args     []string `json:"args"`
		Deferred bool     `json:"deferred"`
	}
	type file struct {
		Servers map[string]entry `json:"mcpServers"`
	}
	config := file{map[string]entry{"chemview": {exe, args, false}}}
	value, err := json.MarshalIndent(config, "", "  ")
	if err != nil {
		return err
	}
	if info, e := os.Lstat(path); e == nil {
		if !info.Mode().IsRegular() {
			return errors.New("配置位置已有非普通文件，已保留原样")
		}
		old, err := os.ReadFile(path)
		if err != nil {
			return err
		}
		if bytes.Equal(old, value) {
			return nil
		}
		var prev file
		decoder := json.NewDecoder(bytes.NewReader(old))
		decoder.DisallowUnknownFields()
		if err = decoder.Decode(&prev); err != nil || len(prev.Servers) != 1 || prev.Servers["chemview"].Command == "" || !strings.EqualFold(filepath.Base(prev.Servers["chemview"].Command), filepath.Base(exe)) {
			return fmt.Errorf("已有其他项目配置，已保留原文件。请用 /mcp-config 手动添加本地命令 %s mcp", exe)
		}
		canonical, _ := json.MarshalIndent(prev, "", "  ")
		if !bytes.Equal(old, canonical) {
			return errors.New("项目配置已被编辑，保留原文件。请手动更新 MCP 配置")
		}
	} else if !os.IsNotExist(e) {
		return e
	}
	f, err := os.CreateTemp(dir, "chemview-*.tmp")
	if err != nil {
		return err
	}
	defer os.Remove(f.Name())
	_, err = f.Write(value)
	if e := f.Close(); e != nil {
		return e
	}
	if err != nil {
		return err
	}
	return os.Rename(f.Name(), path)
}
func run() error {
	root, exe, err := fileRoot()
	if err != nil {
		return err
	}
	if flag.Arg(0) == "install" {
		return install(root, exe, flag.Args())
	}
	if flag.Arg(0) == "context" {
		runHook(root, os.Stdin, os.Stdout)
		return nil
	}
	if flag.Arg(0) == "scope" {
		d, e := scopeFile(root)
		if e != nil {
			return e
		}
		return json.NewEncoder(os.Stdout).Encode(decide(strings.Join(flag.Args()[1:], " "), d))
	}
	l, err := load(root)
	if err != nil {
		return err
	}
	switch flag.Arg(0) {
	case "register", "disconnect":
		legacy := slices.Contains(flag.Args(), "--legacy") || !slices.Contains(flag.Args(), "--v2") && detectLegacy()
		pro, e := userProfile(legacy)
		if e != nil {
			return e
		}
		return l.register(exe, pro, flag.Arg(0) == "disconnect", slices.Contains(flag.Args(), "--skill-only"))
	case "doctor":
		if e := l.verify(); e != nil {
			return e
		}
		if _, err := os.Stat(filepath.Join(l.root, releaseManifest)); err == nil {
			d, _, e := releaseInfo(l.root)
			if e != nil {
				return e
			}
			if e = d.verifyFiles(l.root); e != nil {
				return e
			}
			if e = checkFile(exe, d.Binaries[runtime.GOOS+"-"+runtime.GOARCH]); e != nil {
				return e
			}
		}
		if slices.Contains(flag.Args(), "--offline-only") {
			fmt.Println("离线资料检查完成。未检测 Kimi 配置。")
			return nil
		}
		if slices.Contains(flag.Args(), "--work-only") {
			return l.checkWorkPlugin()
		}
		legacy := slices.Contains(flag.Args(), "--legacy") || !slices.Contains(flag.Args(), "--v2") && detectLegacy()
		pro, e := userProfile(legacy)
		if e != nil {
			return e
		}
		return l.checkRegistration(pro, exe)
	case "mcp":
		return l.serveMCP()
	case "kimi":
		return l.startKimi(exe)
	case "setup":
		if e := l.config(exe); e != nil {
			return e
		}
		fmt.Println(filepath.Join(root, ".kimi-code", "mcp.json"))
		return nil
	case "verify":
		return l.verify()
	case "", "serve":
		route := "prep"
		if slices.Contains(flag.Args(), "--lab") {
			route = "lab"
		}
		if slices.Contains(flag.Args(), "--personal") {
			route = "personal"
		}
		if slices.Contains(flag.Args(), "--rehearsal") {
			route = "rehearsal"
		}
		if slices.Contains(flag.Args(), "--example") {
			route = "example"
		}
		return l.serveWeb(!slices.Contains(flag.Args(), "--no-open") && (runtime.GOOS == "windows" || slices.Contains(flag.Args(), "--open")), route)
	default:
		return errors.New("使用 chemview [install|doctor|register|disconnect|mcp|setup|kimi|verify|serve|scope]")
	}
}
func (l *Library) verify() error {
	f := 0
	q := 0
	covered := map[string]bool{}
	for i, t := range l.Threads {
		if t.Question == "" || t.Summary == "" || len(t.IDs) != len(t.Visuals) {
			return fmt.Errorf("主题串讲 %d 内容不全", i+1)
		}
		if _, e := l.trace(TraceInput{Route: i + 1}); e != nil {
			return e
		}
		for _, id := range t.IDs {
			covered[id] = true
		}
	}
	if len(covered) != len(l.Lessons) {
		return errors.New("主题串讲没有覆盖全部课目")
	}
	for _, k := range l.Lessons {
		for _, t := range k.Topics {
			if p := l.page[t.Source]; p == nil || p.Lesson != k.ID {
				return fmt.Errorf("主题页码异常 %s %s", k.ID, t.Text)
			}
			for _, id := range t.Visuals {
				if l.asset[id] == nil {
					return fmt.Errorf("主题演示异常 %s %s %s", k.ID, t.Text, id)
				}
			}
		}
		for _, s := range k.Steps {
			if l.page[s.Source] == nil || !strings.Contains(quoteNorm(l.page[s.Source].Text), quoteNorm(s.Evidence)) {
				return fmt.Errorf("请查验 %s 的引文 %s", k.ID, s.Evidence)
			}
			q++
		}
	}
	for _, p := range l.Pages {
		f += len(p.Figures)
		for j, img := range p.Figures {
			if !validCrop(img.Crop) || l.figure[img.Code] == nil || img.Kind == "续表" && l.companion(&img) == "" {
				return fmt.Errorf("图表不完整 %s", img.Code)
			}
			name := fmt.Sprintf("%d_%d_%d.webp", p.Book, p.PDF, j+1)
			if info, e := os.Stat(filepath.Join(l.root, "previews", name)); e != nil || info.Size() < 90 {
				return fmt.Errorf("缺少图表预览 %s", name)
			}
		}
		if _, e := l.pageData(p); e != nil {
			return e
		}
	}
	for _, a := range l.Assets {
		for _, id := range a.Additional {
			if l.page[id] == nil {
				return fmt.Errorf("关联引用不存在 %s %s", a.ID, id)
			}
		}
		if l.page[a.Source] == nil {
			return fmt.Errorf("活动页码缺失 %s", a.ID)
		}
	}
	for _, f := range []string{"index.html", "app.js", "app.css", "data/stage.html", "data/models.json"} {
		if _, e := os.Stat(filepath.Join(l.root, f)); e != nil {
			return e
		}
	}
	fmt.Printf("%d 册 · %d 页 · %d 课 · %d 引文 · %d 图表索引 · %d 演示入口 · %d 条主题串讲\n", len(l.Books), len(l.Pages), len(l.Lessons), q, f, len(l.Assets), len(l.Threads))
	return nil
}
func main() {
	if err := run(); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}
