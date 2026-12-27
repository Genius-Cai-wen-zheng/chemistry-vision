package main

import (
	"context"
	"crypto/sha256"
	"errors"
	"fmt"
	"github.com/klippa-app/go-pdfium/requests"
	"github.com/klippa-app/go-pdfium/webassembly"
	"github.com/tetratelabs/wazero"
	"github.com/tetratelabs/wazero/api"
	"github.com/tetratelabs/wazero/experimental"
	"image"
	"image/color"
	"image/draw"
	"io"
	"os"
	"path/filepath"
	"time"
)

func rotatePage(src image.Image) image.Image {
	b := src.Bounds()
	dst := image.NewRGBA(image.Rect(0, 0, b.Dy(), b.Dx()))
	rgb, ok := src.(*image.RGBA)
	for y := 0; y < b.Dy(); y++ {
		for x := 0; x < b.Dx(); x++ {
			if ok {
				dst.SetRGBA(b.Dy()-1-y, x, rgb.RGBAAt(b.Min.X+x, b.Min.Y+y))
			} else {
				dst.Set(b.Dy()-1-y, x, src.At(b.Min.X+x, b.Min.Y+y))
			}
		}
	}
	return dst
}

type pageJob struct {
	p    *Page
	item *materialRecord
}

func (l *Library) original(i int) ([]byte, error) {
	book := l.Books[i-1]
	file := filepath.Join(l.root, "books", book.Asset)
	info, err := os.Lstat(file)
	if err != nil || !info.Mode().IsRegular() || info.Size() > 80<<20 {
		return nil, fmt.Errorf("找不到完整的《%s》原始文件，检查 books 目录", book.Title)
	}
	data, e := os.ReadFile(file)
	if e != nil {
		return nil, e
	}
	if fmt.Sprintf("%x", sha256.Sum256(data)) != book.SHA256 {
		return nil, fmt.Errorf("《%s》与索引版本不同，已停止裁图以免页码错位", book.Title)
	}
	return data, nil
}

// Render from the verified PDF at the requested resolution, never from a thumbnail.
// Open the document only once per book and batch. No file system or imports in WASM.
func (l *Library) renderBook(parent context.Context, group []pageJob, size int, root *os.Root) (err error) {
	if len(group) == 0 {
		return nil
	}
	defer func() {
		if recover() != nil {
			err = errors.New("教材图片渲染失败，请按课目拆分素材重试")
		}
	}()
	select {
	case pdfSlot <- struct{}{}:
		defer func() { <-pdfSlot }()
	case <-parent.Done():
		return parent.Err()
	}
	idx := group[0].p.Book
	b, e := l.original(idx)
	if e != nil {
		return e
	}
	ctx, cancel := context.WithTimeout(parent, 160*time.Second)
	defer cancel()
	config := wazero.NewRuntimeConfig().WithCoreFeatures(api.CoreFeaturesV2 | experimental.CoreFeaturesExceptionHandling).WithMemoryLimitPages(8192).WithCloseOnContextDone(true).WithCompilationCache(pdfCompiler())
	pool, e := webassembly.Init(webassembly.Config{Context: ctx, MinIdle: 0, MaxIdle: 1, MaxTotal: 1, FSConfig: wazero.NewFSConfig(), RuntimeConfig: config, Stdout: io.Discard, Stderr: io.Discard})
	if e != nil {
		return fmt.Errorf("本机教材渲染器启动失败 %w", e)
	}
	defer pool.Close()
	instance, e := pool.GetInstanceWithContext(ctx)
	if e != nil {
		return e
	}
	defer instance.Close()
	doc, e := instance.OpenDocument(&requests.OpenDocument{File: &b})
	if e != nil {
		return fmt.Errorf("原书打开失败 %w", e)
	}
	defer instance.FPDF_CloseDocument(&requests.FPDF_CloseDocument{Document: doc.Document})
	for _, j := range group {
		if e = ctx.Err(); e != nil {
			return e
		}
		p, v := j.p, j.item
		page := requests.Page{ByIndex: &requests.PageByIndex{Document: doc.Document, Index: p.PDF - 1}}
		action := requests.RenderPageInPixels{Page: page, Width: size, Height: size}
		if c := v.Crop; len(c) == 4 {
			dim, err := instance.FPDF_GetPageSizeByIndex(&requests.FPDF_GetPageSizeByIndex{Document: doc.Document, Index: p.PDF - 1})
			if err != nil || dim.Width <= 0 || dim.Height <= 0 {
				return fmt.Errorf("无法读取 %s 的原页尺寸", p.ID)
			}
			x, y := dim.Width/1000, dim.Height/1000
			action.Crop = &requests.RenderPageCrop{X: x * float64(c[0]), Y: y * float64(c[1]), Width: x * float64(c[2]), Height: y * float64(c[3])}
		}
		pic, e := instance.RenderPageInPixels(&action)
		if e != nil {
			return fmt.Errorf("请检查 %s 选区或原书 %w", p.ID, e)
		}
		e = func() error {
			defer pic.Cleanup()
			im := pic.Result.RenderedImage
			area := im.Bounds()
			if area.Dx() < 1 || area.Dy() < 1 || area.Dx() > size+2 || area.Dy() > size+2 {
				return fmt.Errorf("%s 超出预期尺寸", p.ID)
			}
			// Preserve paper white behind any transparent graphic.
			white := image.NewRGBA(image.Rect(0, 0, area.Dx(), area.Dy()))
			draw.Draw(white, white.Bounds(), image.NewUniform(color.White), image.Point{}, draw.Src)
			draw.Draw(white, white.Bounds(), im, area.Min, draw.Over)
			var out image.Image = white
			if l.Books[p.Book-1].Periodic == p.PDF {
				out = rotatePage(white)
				v.Rotation = 90
			}
			return savePNG(root, v, out)
		}()
		if e != nil {
			return e
		}
	}
	return nil
}
