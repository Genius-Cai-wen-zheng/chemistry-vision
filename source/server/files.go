package main

import (
	"errors"
	"fmt"
	"io"
	"path/filepath"
	"regexp"
	"strings"
)

func quoteNorm(t string) string {
	return strings.Map(func(r rune) rune {
		if strings.ContainsRune(" \t\r\n\uFEFF\u200B\u00a0\u3000", r) {
			return -1
		}
		return r
	}, t)
}

var safeFile = regexp.MustCompile(`[^\p{Han}\p{L}0-9（）()_ -]+`)

func (l *Library) readFile(sub, name string, limit int64) ([]byte, error) {
	if !filepath.IsLocal(name) || strings.ContainsAny(name, "/\\:\r\n") || strings.TrimSpace(name) == "" {
		return nil, errors.New("请只给出文件名，勿带路径")
	}
	root, err := l.subfolder(sub, false)
	if err != nil {
		return nil, err
	}
	defer root.Close()
	inf, err := root.Lstat(name)
	if err != nil {
		return nil, err
	}
	if !inf.Mode().IsRegular() || inf.Size() > limit {
		return nil, fmt.Errorf("仅支持 %d MB 以内的普通文件", limit/(1<<20))
	}
	f, err := root.Open(name)
	if err != nil {
		return nil, err
	}
	defer f.Close()
	return io.ReadAll(io.LimitReader(f, limit))
}
