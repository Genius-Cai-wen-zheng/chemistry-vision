//go:build !windows

package main

import (
	"context"
	"os/exec"
)

func kimiCommand(ctx context.Context, path string, args ...string) *exec.Cmd {
	return exec.CommandContext(ctx, path, args...)
}
