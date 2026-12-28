//go:build linux || darwin

package main

import (
	"os"
	"syscall"
)

// The descriptor is held until the review record is complete. A crash
// releases the OS lock, leaving no stale lock to remove on the next run.
func lockChoices(f *os.File) error {
	return syscall.Flock(int(f.Fd()), syscall.LOCK_EX|syscall.LOCK_NB)
}
