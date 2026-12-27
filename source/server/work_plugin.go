package main

import (
	"encoding/json"
	"errors"
	"fmt"
	"os"
	"path/filepath"
	"runtime"
	"strings"
)

type workPointer struct {
	Format   string `json:"format"`
	Build    string `json:"build"`
	Checksum string `json:"sha256"`
}

const pointerFormat = "chemistry-vision/installed/v1"

// Kimi Work imports this small, host-specific plugin through its Plugin Builder.
// The plugin never contains a textbook or anything from the teacher's workspace.
// Per-build copies are immutable. Reinstalling the library just moves the pointer.
func pluginFiles(dist manifest) map[string]string {
	key := runtime.GOOS + "-" + runtime.GOARCH
	exe := "cv-link"
	desc := "unix.json"
	if runtime.GOOS == "windows" {
		exe += ".exe"
		desc = "win.json"
	}
	sources := map[string]string{"workplugin/" + key: exe, "workplugin/" + desc: "kimi.plugin.json"}
	for name := range dist.Files {
		if suffix, ok := strings.CutPrefix(name, "skill/"); ok {
			sources[name] = filepath.Join("skills", skillName, filepath.FromSlash(suffix))
		}
	}
	return sources
}
func prepareWorkPlugin(area, app string, dist manifest) (string, error) {
	key := runtime.GOOS + "-" + runtime.GOARCH
	rel := filepath.Join("Kimi-Work", filepath.Base(app))
	p, e := os.OpenRoot(area)
	if e != nil {
		return "", e
	}
	defer p.Close()
	sources := pluginFiles(dist)
	exe := sources["workplugin/"+key]
	if _, ok := sources["skill/SKILL.md"]; !ok {
		return "", errors.New("缺少插件 Skill")
	}
	changes := []confFile{}
	for from, to := range sources {
		if dist.Files[from] == "" {
			return "", fmt.Errorf("发行包缺少 Work 组件 %s", from)
		}
		k := filepath.Join(rel, to)
		if e = p.MkdirAll(filepath.Dir(k), 0700); e != nil {
			return "", e
		}
		target, e := readConf(p, k)
		if e != nil {
			return "", e
		}
		if target.exists && digest(target.before) != dist.Files[from] {
			return "", fmt.Errorf("Work 插件文件被修改，已保留。请先另存 %s", k)
		}
		b, e := os.ReadFile(filepath.Join(app, filepath.FromSlash(from)))
		if e != nil || digest(b) != dist.Files[from] {
			return "", errors.New("插件来源核验失败")
		}
		target.after = b
		if to == exe {
			target.mode = 0700
		}
		changes = append(changes, target)
	}
	pointer, e := readConf(p, "current.json")
	if e != nil {
		return "", e
	}
	if pointer.exists {
		var old workPointer
		if json.Unmarshal(pointer.before, &old) != nil || old.Format != pointerFormat {
			return "", errors.New("已有其他 current.json，已保留原文件")
		}
	}
	pointer.after = toJSON(workPointer{pointerFormat, filepath.Base(app), dist.Binaries[key]})
	if e = changeConf(p, append(changes, pointer)); e != nil {
		return "", e
	}
	return filepath.Join(area, rel), nil
}

// This verifies the local handoff folder. Kimi Work itself owns plugin
// registration and consent, which cannot be inferred from files on disk.
func (l *Library) checkWorkPlugin() error {
	if l.workspace == l.root {
		return errors.New("请先为当前用户安装本机资料和 Work 插件源文件")
	}
	dist, _, e := releaseInfo(l.root)
	if e != nil {
		return e
	}
	area, e := os.OpenRoot(l.workspace)
	if e != nil {
		return e
	}
	defer area.Close()
	b, e := area.ReadFile("current.json")
	if e != nil {
		return errors.New("未找到 Work 的当前资料版本。请用 --work-only 安装")
	}
	var link workPointer
	if json.Unmarshal(b, &link) != nil || link.Format != pointerFormat || link.Build != filepath.Base(l.root) || link.Checksum != dist.Binaries[runtime.GOOS+"-"+runtime.GOARCH] {
		return errors.New("Work 当前版本与所检查的应用不一致。请从最新安装目录打开")
	}
	dir := filepath.Join("Kimi-Work", link.Build)
	for from, to := range pluginFiles(dist) {
		p := filepath.Join(dir, to)
		f, e := readConf(area, p)
		if e != nil || !f.exists || digest(f.before) != dist.Files[from] {
			return fmt.Errorf("插件文件缺失或被修改，请核对 %s", p)
		}
	}
	fmt.Println("已核对本机 Kimi Work 插件源文件", filepath.Join(l.workspace, dir))
	fmt.Println("请在 Kimi Work 的个人插件页确认是否已安装，并在会话中调用 library_overview 检查连接。")
	return nil
}
