package main

import (
	"context"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
	"syscall"
)

func kimiCommand(ctx context.Context, path string, args ...string) *exec.Cmd {
	switch strings.ToLower(filepath.Ext(path)) {
	case ".cmd", ".bat":
		// Batch launchers need cmd.exe. Arguments here are internal constants only.
		cmd := exec.CommandContext(ctx, filepath.Join(os.Getenv("SystemRoot"), "System32", "cmd.exe"))
		cmd.Env = append(os.Environ(), "CHEMVIEW_KIMI_CMD="+path)
		cmd.SysProcAttr = &syscall.SysProcAttr{CmdLine: `cmd.exe /d /v:off /s /c ""%CHEMVIEW_KIMI_CMD%" ` + strings.Join(args, " ") + `"`}
		return cmd
	}
	return exec.CommandContext(ctx, path, args...)
}
