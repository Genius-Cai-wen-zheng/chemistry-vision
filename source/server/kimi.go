package main

import (
	"context"
	"errors"
	"fmt"
	"os"
	"os/exec"
	"path/filepath"
	"regexp"
	"strconv"
	"strings"
	"time"
)

var kimiVersion = regexp.MustCompile(`(?im)^(?:kimi(?: code| cli)?(?:,? version)?\s+)?v?([0-9]+)\.([0-9]+)(?:\.\d+)?(?:[-+].*)?\s*$`)

func cliArgs(version string) ([]string, error) {
	m := kimiVersion.FindStringSubmatch(strings.TrimSpace(version))
	if m == nil {
		return nil, errors.New("未识别 Kimi Code 版本。请先打开终端确认 kimi --version，并参照使用说明手动连接。")
	}
	major, _ := strconv.Atoi(m[1])
	minor, _ := strconv.Atoi(m[2])
	if major >= 2 {
		return nil, nil
	}
	if major == 1 && minor >= 52 {
		return nil, errors.New("检测到旧版 Kimi CLI 迁移程序。请先按 Kimi Code 官方说明完成升级，再重新启动。")
	}
	if major == 1 {
		return []string{"--mcp-config-file", filepath.Join(".kimi-code", "mcp.json")}, nil
	}
	return nil, errors.New("请先升级 Kimi Code 再打开本项目。")
}
func (l *Library) startKimi(exe string) error {
	fmt.Println("化学视界  ·  Kimi Code 备课")
	fmt.Println("直接在 Kimi 里说教学思路或提供教案和模板。已有教案保存在「教案」目录时，说文件名即可。")
	fmt.Println("请先移除个人信息。交给模型的内容可能随会话发往服务提供方。")
	path, err := exec.LookPath("kimi")
	if err != nil || !filepath.IsAbs(path) {
		return errors.New("未能从系统 PATH 找到 kimi。请安装并登录官方 Kimi Code，确认终端中可以执行 kimi 后再打开 02。")
	}
	ctx, stop := context.WithTimeout(context.Background(), 20*time.Second)
	defer stop()
	cmd := kimiCommand(ctx, path, "--version")
	cmd.Dir = l.workspace
	v, err := cmd.CombinedOutput()
	if err != nil {
		return errors.New("无法执行 kimi --version。请查阅使用说明中的手动连接步骤。")
	}
	args, err := cliArgs(string(v))
	if err != nil {
		return err
	}
	pro, err := userProfile(len(args) > 0)
	if err != nil {
		return err
	}
	if reg := l.checkRegistration(pro, exe); reg == nil {
		args = nil
	} else if l.workspace == l.root {
		if err = l.config(exe); err != nil {
			return err
		}
		fmt.Println("本次使用便携版的项目配置。若需跨目录使用，请执行安装。")
	} else {
		return fmt.Errorf("%w。若您先前已断开，请用 05 或 06 重新连接", reg)
	}
	fmt.Println("在 Kimi Code 中可输入 /mcp 查看 chemview。")
	cmd = kimiCommand(context.Background(), path, args...)
	cmd.Dir = l.workspace
	cmd.Stdin = os.Stdin
	cmd.Stdout = os.Stdout
	cmd.Stderr = os.Stderr
	return cmd.Run()
}
