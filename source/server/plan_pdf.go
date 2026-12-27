package main

import (
	"bytes"
	"context"
	"errors"
	"fmt"
	"image/jpeg"
	"io"
	"strings"
	"sync"
	"time"

	"github.com/klippa-app/go-pdfium/requests"
	"github.com/klippa-app/go-pdfium/webassembly"
	"github.com/tetratelabs/wazero"
	"github.com/tetratelabs/wazero/api"
	"github.com/tetratelabs/wazero/experimental"
)

// Compile the embedded PDF reader lazily. Only compiled code is shared between
// calls. Every request receives a fresh memory, no mounts, and a time limit.
var pdfCompiler = sync.OnceValue(wazero.NewCompilationCache)
var pdfSlot = make(chan struct{}, 1)

func readPlanPDF(parent context.Context, b []byte, in PlanInput) (out planText, err error) {
	defer func() {
		if recover() != nil {
			out = planText{}
			err = errors.New("无法解析这份 PDF，请用原稿重新导出")
		}
	}()
	select {
	case pdfSlot <- struct{}{}:
		defer func() { <-pdfSlot }()
	case <-parent.Done():
		return out, parent.Err()
	}
	ctx, cancel := context.WithTimeout(parent, 30*time.Second)
	defer cancel()
	runtime := wazero.NewRuntimeConfig().WithCoreFeatures(api.CoreFeaturesV2 | experimental.CoreFeaturesExceptionHandling).
		WithMemoryLimitPages(4096).WithCloseOnContextDone(true).WithCompilationCache(pdfCompiler())
	pool, e := webassembly.Init(webassembly.Config{Context: ctx, MinIdle: 0, MaxIdle: 1, MaxTotal: 1, FSConfig: wazero.NewFSConfig(), RuntimeConfig: runtime, Stdout: io.Discard, Stderr: io.Discard})
	if e != nil {
		return out, fmt.Errorf("无法启动本地 PDF 阅读器 %w", e)
	}
	defer pool.Close()
	instance, e := pool.GetInstanceWithContext(ctx)
	if e != nil {
		return out, e
	}
	defer instance.Close()
	doc, e := instance.OpenDocument(&requests.OpenDocument{File: &b})
	if e != nil {
		return out, errors.New("无法打开 PDF，请检查是否已加密或损坏")
	}
	defer instance.FPDF_CloseDocument(&requests.FPDF_CloseDocument{Document: doc.Document})
	n, e := instance.FPDF_GetPageCount(&requests.FPDF_GetPageCount{Document: doc.Document})
	if e != nil || n.PageCount < 1 {
		return out, errors.New("无法获取 PDF 页数")
	}
	if n.PageCount > 160 {
		return out, errors.New("PDF 教案限 160 页，请导出本课所需页")
	}
	out.Pages = n.PageCount
	out.Notice = "按 PDF 顺序页标号。提取文字可能错位，含图表、公式、扫描内容的页请指定 page 与 image:true 另取页面图。请按教案分段使用 prepare_lesson。"
	first, last := 1, n.PageCount
	if in.Image && in.Page == 0 {
		in.Page = 1
	}
	if in.Page > 0 {
		if in.Page > last {
			return out, fmt.Errorf("教案只有 %d 页", last)
		}
		first, last = in.Page, in.Page
	}
	var text strings.Builder
	for i := first; i <= last; i++ {
		if e := ctx.Err(); e != nil {
			return out, e
		}
		page := requests.Page{ByIndex: &requests.PageByIndex{Document: doc.Document, Index: i - 1}}
		r, e := instance.GetPageText(&requests.GetPageText{Page: page})
		s := ""
		if e == nil {
			s = strings.TrimSpace(strings.ReplaceAll(r.Text, "\x00", ""))
		}
		if s == "" {
			s = "未提取到正文，可用 image:true 查看页图"
			out.ImagePages = append(out.ImagePages, i)
		}
		fmt.Fprintf(&text, "【教案第 %d 页】\n%s\n\n", i, s)
		if text.Len() > 4<<20 {
			return out, errors.New("教案文本过长，请只保留本节所需页面")
		}
		if in.Image {
			image, e := instance.RenderPageInPixels(&requests.RenderPageInPixels{Page: page, Width: 1550, Height: 1550})
			if e != nil {
				return out, fmt.Errorf("第 %d 页渲染失败", i)
			}
			defer image.Cleanup()
			var buf bytes.Buffer
			if e := jpeg.Encode(&buf, image.Result.RenderedImage, &jpeg.Options{Quality: 92}); e != nil {
				return out, e
			}
			out.JPEG = buf.Bytes()
		}
	}
	out.Text = text.String()
	return out, nil
}
