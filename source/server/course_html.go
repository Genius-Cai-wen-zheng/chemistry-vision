package main

import (
	"context"
	"crypto/sha256"
	"encoding/base64"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"path/filepath"
	"regexp"
	"strings"
	"unicode/utf8"
)

// Kimi controls the complete markup, slide order and style. The server replaces
// byte slots only. It never renders the shell, executes scripts or opens URLs.
type HTMLInput struct {
	Batch    string `json:"batch" jsonschema:"export_materials 返回的 folder 或目录名，限当前工作区备课素材的批次"`
	Template string `json:"template,omitempty" jsonschema:"当前批次里由 Kimi 设计的 UTF-8 网页课件文件名，与 markup 二选一。保留原稿"`
	Markup   string `json:"markup,omitempty" jsonschema:"或直接传入完整 HTML 原稿。用 {{cv:V01.html}} 这样的占位符内嵌实际文件的 data URL，{{cv64:V01.html}} 仅内嵌原始 Base64，使用本批次中的文件名。不能用路径。支持 HTML、PNG、SVG、MP4、GLB"`
	Output   string `json:"output" jsonschema:"同一批次内的新 .html 文件名，例如 分子极性课堂版.html。不能覆盖已有文件"`
}
type htmlSlot struct {
	File   string `json:"filename"`
	ID     string `json:"id"`
	Source string `json:"source,omitempty"`
	Digest string `json:"sha256"`
	Raw    bool   `json:"base64Only"`
	Bytes  int    `json:"bytes"`
}
type htmlReport struct {
	Path     string     `json:"path"`
	Digest   string     `json:"sha256"`
	Bytes    int        `json:"bytes"`
	Slots    []htmlSlot `json:"inserted"`
	Warnings []string   `json:"warnings"`
}

const shellLimit = 4 << 20
const htmlLimit = 240 << 20

var embedMarker = regexp.MustCompile(`\{\{cv(64)?:([A-Za-z0-9_-]{1,96}\.(?:png|svg|mp4|glb|html))\}\}`)
var danglingMarker = regexp.MustCompile(`(?i)\{\{\s*cv(?:64)?\s*:`)
var courseMime = map[string]string{"html": "text/html;charset=utf-8", "png": "image/png", "svg": "image/svg+xml", "mp4": "video/mp4", "glb": "model/gltf-binary"}

func htmlFilename(name string) bool {
	return pptxLeaf(name) && len(name) > 5 && strings.EqualFold(filepath.Ext(name), ".html") && !strings.HasPrefix(name, "~$") && !pptxHTMLName.MatchString(strings.ToUpper(strings.TrimSuffix(name, filepath.Ext(name)))+".html")
}

func (f *pptxBatchFiles) embedFile(name string) (*materialRecord, []byte, error) {
	ext := strings.TrimPrefix(filepath.Ext(name), ".")
	m, e := f.record(name, ext)
	if e != nil {
		return nil, nil, e
	}
	var blob []byte
	if ext == "png" {
		if m.PNGDigest == "" {
			return nil, nil, errors.New("请重新导出带 PNG 摘要的这一批素材")
		}
		_, blob, e = f.preview(m, "png")
	} else {
		blob, e = f.verified(m, ext)
	}
	return m, blob, e
}

func (l *Library) assembleHTML(ctx context.Context, in HTMLInput) (htmlReport, error) {
	var out htmlReport
	if (in.Template == "") == (in.Markup == "") {
		return out, errors.New("请提供 template 文件名或 markup 网页原稿中的一项")
	}
	if !htmlFilename(in.Output) || in.Template != "" && (!htmlFilename(in.Template) || strings.EqualFold(in.Output, in.Template)) {
		return out, errors.New("原稿和输出均须使用不同的普通 .html 文件名，不含路径或库内演示编号")
	}
	batch, err := l.pptxBatch(in.Batch)
	if err != nil {
		return out, err
	}
	select {
	case pptxSlot <- struct{}{}:
		defer func() { <-pptxSlot }()
	case <-ctx.Done():
		return out, ctx.Err()
	}
	root, err := l.pptxFolder(batch)
	if err != nil {
		return out, err
	}
	defer root.Close()
	shell := in.Markup
	if in.Template != "" {
		data, e := pptxRead(root, in.Template, shellLimit)
		if e != nil {
			return out, e
		}
		shell = string(data)
	}
	if len(shell) > shellLimit || !utf8.ValidString(shell) || strings.ContainsRune(shell, 0) {
		return out, errors.New("网页原稿请使用不含空字符的 UTF-8，总长度不超过 4 MiB")
	}
	markers := embedMarker.FindAllStringSubmatchIndex(shell, 121)
	if len(markers) < 1 || len(markers) > 120 || len(danglingMarker.FindAllStringIndex(shell, 121)) != len(markers) {
		return out, errors.New("请使用 1 至 120 个有效素材标记，例如 {{cv:V01.html}} 或 {{cv64:F-B4-P57-1.png}}。步号或 #model 放在标记之后")
	}
	var manifest struct {
		Materials []*materialRecord `json:"materials"`
	}
	raw, err := pptxRead(root, "materials.json", 12<<20)
	if err != nil || json.Unmarshal(raw, &manifest) != nil || len(manifest.Materials) == 0 || len(manifest.Materials) > 60 {
		return out, errors.New("请使用 export_materials 生成的完整批次")
	}
	files := pptxBatchFiles{library: l, root: root, items: manifest.Materials}
	target, err := filepath.Abs(filepath.Join(l.workspace, "备课素材", batch, in.Output))
	if err != nil {
		return out, errors.New("无法确定输出路径")
	}
	h := sha256.New()
	out.Bytes = len(shell)
	err = newCourseFile(ctx, root, in.Output, func(to io.Writer) error {
		w := io.MultiWriter(to, h)
		pos := 0
		for i, idx := range markers {
			if e := ctx.Err(); e != nil {
				return e
			}
			name := shell[idx[4]:idx[5]]
			m, blob, e := files.embedFile(name)
			if e != nil {
				return fmt.Errorf("第 %d 处素材 %s 未能嵌入，%w", i+1, name, e)
			}
			plain := idx[2] >= 0
			head := ""
			if !plain {
				head = "data:" + courseMime[filepath.Ext(name)[1:]] + ";base64,"
			}
			out.Bytes += len(head) + base64.StdEncoding.EncodedLen(len(blob)) - (idx[1] - idx[0])
			if out.Bytes > htmlLimit {
				return errors.New("网页嵌入后超过 240 MiB，请合并重复资源或拆分课件")
			}
			if _, e = io.WriteString(w, shell[pos:idx[0]]); e != nil {
				return e
			}
			if _, e = io.WriteString(w, head); e != nil {
				return e
			}
			enc := base64.NewEncoder(base64.StdEncoding, w)
			if _, e = enc.Write(blob); e != nil {
				return e
			}
			if e = enc.Close(); e != nil {
				return e
			}
			out.Slots = append(out.Slots, htmlSlot{File: name, ID: m.ID, Source: m.Source, Digest: valueDigest(blob), Raw: plain, Bytes: len(blob)})
			pos = idx[1]
		}
		_, e := io.WriteString(w, shell[pos:])
		return e
	})
	if err != nil {
		return htmlReport{}, err
	}
	out.Path = target
	out.Digest = fmt.Sprintf("%x", h.Sum(nil))
	out.Warnings = []string{"已嵌入清单内的指定文件，原稿中的其他链接、脚本和版式保持原样。工具不会执行课件或检查外部依赖。请实际断网打开成品，核对来源、公式、遮挡、触控和翻页。"}
	return out, nil
}
