// Package main forwards only Kimi Work's native stdio session or prompt
// classification to the verified installation owned by the current user.
// In particular no shell, absolute paths, lesson files or token live in the plugin.
package main

import (
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"os"
	"os/exec"
	"path/filepath"
	"runtime"
	"strings"
)

type active struct {
	Format   string `json:"format"`
	Build    string `json:"build"`
	Checksum string `json:"sha256"`
}

func run() error {
	op := "mcp"
	if len(os.Args) == 2 {
		op = os.Args[1]
	}
	if len(os.Args) > 2 || (op != "mcp" && op != "context" && op != "verify") {
		return errors.New("可用命令为 mcp、context、verify")
	}
	user, e := os.UserHomeDir()
	if e != nil {
		return e
	}
	area := filepath.Join(user, "ChemistryVision")
	start := errors.New("未找到完整的化学视界安装。请先按私有仓库 AGENTS.md 为当前用户运行安装器，再重新连接插件")
	p, e := os.OpenRoot(area)
	if e != nil {
		return start
	}
	defer p.Close()
	b, e := p.ReadFile("current.json")
	var entry active
	if e != nil || len(b) > 2048 || json.Unmarshal(b, &entry) != nil || entry.Format != "chemistry-vision/installed/v1" || len(entry.Build) > 80 || entry.Build == "" || entry.Build[0] == '.' || strings.Trim(entry.Build, "0123456789.-abcdefghijklmnopqrstuvwxyz") != "" {
		return start
	}
	build := filepath.Join("app", entry.Build)
	marker, e := p.ReadFile(filepath.Join(build, ".chemview-managed"))
	if e != nil || string(marker) != "chemistry-vision v1\n" {
		return start
	}
	name := "chemview"
	if runtime.GOOS == "windows" {
		name += ".exe"
	}
	file := filepath.Join(build, name)
	for _, rel := range []string{"app", build, file} {
		if info, e := p.Lstat(rel); e != nil || info.Mode()&os.ModeSymlink != 0 || (rel == file && !info.Mode().IsRegular()) {
			return start
		}
	}
	f, e := p.Open(file)
	if e != nil {
		return start
	}
	h := sha256.New()
	_, e = io.Copy(h, f)
	f.Close()
	if e != nil || hex.EncodeToString(h.Sum(nil)) != entry.Checksum {
		return errors.New("化学视界程序已变更，需先用原安装器修复")
	}
	cmd := exec.Command(filepath.Join(area, file), op)
	cmd.Stdin = os.Stdin
	cmd.Stdout = os.Stdout
	cmd.Stderr = os.Stderr
	cmd.Dir = filepath.Join(area, build)
	return cmd.Run()
}
func main() {
	if err := run(); err != nil {
		fmt.Fprintln(os.Stderr, err)
		if len(os.Args) > 1 && os.Args[1] == "context" {
			return
		}
		os.Exit(1)
	}
}
