package main

import (
	"archive/zip"
	"bytes"
	"context"
	"crypto/sha256"
	"errors"
	"fmt"
	"io"
	"os"
	"path/filepath"
	"sort"
	"strings"
	"time"
)

var courseZipTime = time.Date(2000, 1, 1, 0, 0, 0, 0, time.UTC)

// Agent-designed documents are written to the same private export batch.
// Neither an existing teacher file nor a file swapped in concurrently is removed.
func newCourseFile(ctx context.Context, root *os.Root, name string, write func(io.Writer) error) error {
	if err := ctx.Err(); err != nil {
		return err
	}
	if !pptxLeaf(name) {
		return errors.New("请选择不含路径的普通文件名")
	}
	f, err := root.OpenFile(name, os.O_CREATE|os.O_EXCL|os.O_WRONLY, 0600)
	if err != nil {
		if os.IsExist(err) {
			return fmt.Errorf("请另取一个输出名，保留已有课件 %s", name)
		}
		return errors.New("无法新建课件，请检查磁盘空间、路径长度与写入权限")
	}
	info, err := f.Stat()
	done := false
	defer func() {
		if !done {
			_ = f.Close()
			if now, e := root.Lstat(name); e == nil && info != nil && os.SameFile(info, now) {
				_ = root.Remove(name)
			}
		}
	}()
	if err != nil {
		return errors.New("无法检查新建文件")
	}
	if err = write(f); err != nil {
		return err
	}
	if err = ctx.Err(); err != nil {
		return err
	}
	if f.Sync() != nil || f.Close() != nil {
		return errors.New("课件写入未完成，请检查磁盘空间")
	}
	now, err := root.Lstat(name)
	if err != nil || !os.SameFile(info, now) {
		return errors.New("输出文件在保存期间发生了变化")
	}
	done = true
	return nil
}

func classroomLinks(links map[string]bool) []string {
	var out []string
	for name := range links {
		out = append(out, name)
	}
	sort.Strings(out)
	return out
}

// Include the exact saved presentation and only its vetted local links. Do not
// enumerate the batch: it can contain private plans, originals and unused media.
func (b *pptxBatchFiles) classroomArchive(ctx context.Context, pptx string, digest []byte, html []string) (string, error) {
	name := strings.TrimSuffix(pptx, filepath.Ext(pptx)) + ".zip"
	err := newCourseFile(ctx, b.root, name, func(out io.Writer) error {
		z := zip.NewWriter(out)
		var size int64
		add := func(name string, raw []byte, method uint16) error {
			size += int64(len(raw))
			if size > 512<<20 {
				return errors.New("随堂包原始文件合计超过 512 MiB，请减少演示数量或分成两份课件")
			}
			h := &zip.FileHeader{Name: name, Method: method}
			h.SetMode(0600)
			h.SetModTime(courseZipTime)
			f, err := z.CreateHeader(h)
			if err != nil {
				return err
			}
			if _, err = f.Write(raw); err != nil {
				return errors.New("未能写入随堂包")
			}
			return ctx.Err()
		}
		deck, err := pptxRead(b.root, pptx, pptxTotalLimit+(32<<20))
		if err != nil {
			return err
		}
		sum := sha256.Sum256(deck)
		if !bytes.Equal(sum[:], digest) {
			return errors.New("保存后课件已变化，请检查后重新生成")
		}
		if err = add(pptx, deck, zip.Store); err != nil {
			return err
		}
		for _, file := range html {
			if !pptxHTMLName.MatchString(file) {
				return pptxInvalidMedia
			}
			record, err := b.record(file, "html")
			if err != nil {
				return err
			}
			data, err := b.verified(record, "html")
			if err != nil {
				return err
			}
			if err = add(file, data, zip.Deflate); err != nil {
				return err
			}
		}
		return z.Close()
	})
	if err != nil {
		return "", err
	}
	return name, nil
}
