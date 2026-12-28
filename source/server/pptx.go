package main

import (
	"context"
	"crypto/sha256"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"io/fs"
	"math"
	"os"
	"path/filepath"
	"runtime"
	"strings"
	"time"
	"unicode"
	"unicode/utf8"
)

// InsertInput edits only an existing presentation supplied by the teacher or
// authoring agent. In particular this endpoint has no slide or theme generator.
type InsertInput struct {
	Package    bool        `json:"package,omitempty" jsonschema:"送往教室或需随课件携带互动 HTML 时设为 true，另创建只含生成的 PPTX 和所链接本批 HTML 的 ZIP。检查返回的 archive，不向老师发送整个备课批次"`
	Batch      string      `json:"batch" jsonschema:"export_materials 返回的 folder 或其末级目录名，限当前工作区备课素材内的一个批次"`
	Template   string      `json:"template" jsonschema:"本批次或教案目录中已完成排版的普通 .pptx 文件名，勿带路径。原件不改动"`
	Output     string      `json:"output,omitempty" jsonschema:"本批次内的新 .pptx 文件名，省略时自动命名。禁止覆盖"`
	Placements []Placement `json:"placements,omitempty" jsonschema:"按数组顺序插入素材。逐项指定位置，或用 shapeName 指定空白矩形。在边界框内按原比例居中完整显示。placements 和 jumps 合计 1 至 120 项"`
	Jumps      []PPTXJump  `json:"jumps,omitempty" jsonschema:"给已有文字按钮、形状或图片加单击跳转，可选文稿内某一页或本批导出的离线 HTML。保留文字和外观。允许只给 jumps"`
}

type Placement struct {
	Filename      string  `json:"filename" jsonschema:"本批 materials.json 内 files、parts 或 steps 的实际文件名。例如 F-B4-P57-1.png、V01-1.glb、V02.mp4、V03.svg 或 V03.html。HTML 是带本地链接的预览图"`
	Slide         int     `json:"slide" jsonschema:"演示文稿中的页序，从 1 起，按幻灯片列表顺序计入隐藏页"`
	Left          float64 `json:"left,omitempty" jsonschema:"区域左边缘距幻灯片左边缘，占全页宽度的千分数。默认 0"`
	Top           float64 `json:"top,omitempty" jsonschema:"区域上边缘距幻灯片上边缘，占全页高度的千分数。默认 0"`
	Width         float64 `json:"width,omitempty" jsonschema:"区域宽度，占全页宽度的千分数。使用坐标时必填，left + width 不超过 1000"`
	Height        float64 `json:"height,omitempty" jsonschema:"区域高度，占全页高度的千分数。使用坐标时必填，top + height 不超过 1000"`
	Alt           string  `json:"alt,omitempty" jsonschema:"给读屏软件的简短替代文字，默认用素材名称"`
	ShapeName     string  `json:"shapeName,omitempty" jsonschema:"可替代坐标，填写 Kimi 预留的空白矩形对象名。仅支持本页未旋转、未组合且有明确位置的唯一空矩形"`
	JumpToSlide   int     `json:"jumpToSlide,omitempty" jsonschema:"仅 PNG 或 SVG 可选。放映时单击该图跳到指定的另一页。填目标页序，从 1 起，计入隐藏页"`
	RevealOnClick bool    `json:"revealOnClick,omitempty" jsonschema:"仅 PNG 或 SVG 可选。在原本无动画的页面，按本页 placements 顺序每次单击出现一个素材。默认直接显示"`
}

type PPTXJump struct {
	Slide       int    `json:"slide" jsonschema:"已有按钮所在页序，从 1 起，计入隐藏页"`
	ShapeName   string `json:"shapeName" jsonschema:"该页上唯一的独立形状、文本框或普通图片对象名。可带文字。保留原样，不能已有动作、链接或分组"`
	JumpToSlide int    `json:"jumpToSlide,omitempty" jsonschema:"放映时单击该按钮跳到的另一页页序，从 1 起，计入隐藏页。与 openHTML 二选一"`
	OpenHTML    string `json:"openHTML,omitempty" jsonschema:"在浏览器打开本批次中已核验的离线演示文件，如 V01.html。仅填文件名，与 jumpToSlide 二选一"`
}

type insertedPlacement struct {
	Slide    int    `json:"slide"`
	Filename string `json:"filename"`
	ShapeID  uint32 `json:"shapeId"`
	// [left,top,width,height] in EMUs, measured on the unchanged slide canvas.
	Frame         [4]int64 `json:"frameEMU"`
	JumpToSlide   int      `json:"jumpToSlide,omitempty"`
	RevealOnClick bool     `json:"revealOnClick,omitempty"`
}
type insertReport struct {
	Archive     string              `json:"archive,omitempty"`
	Attachments []string            `json:"attachments,omitempty"`
	Path        string              `json:"path"`
	Slides      int                 `json:"slides"`
	Size        [2]int64            `json:"slideSizeEMU"`
	Inserted    []insertedPlacement `json:"inserted"`
	Linked      []pptxLinked        `json:"linked,omitempty"`
	Warnings    []string            `json:"warnings,omitempty"`
}

type pptxJob struct {
	Placement
	index int
	asset *pptxMaterial
}

const (
	pptxTemplateLimit = 160 << 20
	pptxTotalLimit    = 320 << 20
)

// Large teacher presentations and embedded movies share a bounded working
// set even when a client sends several tool calls concurrently.
var pptxSlot = make(chan struct{}, 1)

// Check Windows path rules even when preparing a portable batch on Unix.
func pptxLeaf(s string) bool {
	if !utf8.ValidString(s) || len(s) > 240 || !filepath.IsLocal(s) || s != strings.TrimSpace(s) || strings.HasSuffix(s, ".") ||
		strings.ContainsAny(s, `<>:"/\|?*`) || strings.IndexFunc(s, func(r rune) bool { return unicode.IsControl(r) || unicode.Is(unicode.Cf, r) }) >= 0 {
		return false
	}
	head, _, _ := strings.Cut(s, ".")
	switch head = strings.ToUpper(strings.TrimRight(head, " ")); head {
	case "CON", "PRN", "AUX", "NUL", "CONIN$", "CONOUT$", "CLOCK$":
		return false
	}
	for _, prefix := range []string{"COM", "LPT"} {
		if n, ok := strings.CutPrefix(head, prefix); ok && utf8.RuneCountInString(n) == 1 && strings.Contains("0123456789¹²³", n) {
			return false
		}
	}
	return true
}
func pptxFilename(s string) bool {
	return pptxLeaf(s) && len(s) > 5 && strings.EqualFold(filepath.Ext(s), ".pptx") && !strings.HasPrefix(s, "~$")
}
func (l *Library) pptxBatch(s string) (string, error) {
	if filepath.IsAbs(s) {
		parent, e := filepath.Abs(filepath.Join(l.workspace, "备课素材"))
		want := filepath.Join(parent, filepath.Base(s))
		// Do not open the supplied absolute path or resolve symlinks in it.
		got := filepath.FromSlash(s)
		if e != nil || (got != want && !(runtime.GOOS == "windows" && strings.EqualFold(got, want))) {
			return "", errors.New("仅可使用当前工作区备课素材内 export_materials 返回的批次目录")
		}
		s = filepath.Base(s)
	}
	if !pptxLeaf(s) {
		return "", errors.New("batch 请填素材批次目录名或导出结果的完整 folder")
	}
	return s, nil
}

func (l *Library) pptxFolder(batch string) (*os.Root, error) {
	parent, err := l.subfolder("备课素材", false)
	if err != nil {
		return nil, errors.New("当前工作区没有可用的备课素材目录，请先导出素材")
	}
	defer parent.Close()
	fi, err := parent.Lstat(batch)
	if err == nil && fi.IsDir() && fi.Mode()&os.ModeSymlink == 0 {
		root, e := parent.OpenRoot(batch)
		if e == nil {
			if live, e := root.Stat("."); e == nil && os.SameFile(fi, live) {
				return root, nil
			}
			root.Close()
		}
	}
	return nil, errors.New("请选取备课素材内真实存在的普通批次目录，不支持符号链接")
}

// Open only a single regular child of a pinned directory. Check identity after
// opening too: the source may have changed between Lstat and Open.
func pptxRead(root *os.Root, name string, maximum int64) ([]byte, error) {
	if !pptxLeaf(name) {
		return nil, errors.New("只能使用普通文件名")
	}
	fi, e := root.Lstat(name)
	if e != nil {
		return nil, errors.New("文件缺失或无法读取")
	}
	if !fi.Mode().IsRegular() || fi.Size() < 1 || fi.Size() > maximum {
		return nil, fmt.Errorf("只支持非空且不超过 %d MB 的普通文件", maximum>>20)
	}
	f, e := root.Open(name)
	if e != nil {
		return nil, errors.New("无法打开文件，请检查读取权限")
	}
	defer f.Close()
	st, e := f.Stat()
	if e != nil || !st.Mode().IsRegular() || !os.SameFile(fi, st) || fi.Size() != st.Size() {
		return nil, errors.New("文件已改变，请重新选择")
	}
	buf := make([]byte, st.Size())
	if _, e = io.ReadFull(f, buf); e != nil {
		return nil, errors.New("读取不完整，请稍后重试")
	}
	now, e := root.Lstat(name)
	if e != nil || !os.SameFile(st, now) || now.Size() != st.Size() || !now.ModTime().Equal(st.ModTime()) {
		return nil, errors.New("读取期间文件发生变化，请重试")
	}
	return buf, nil
}

func (l *Library) pptxSource(root *os.Root, name string) ([]byte, error) {
	_, e := root.Lstat(name)
	inBatch := e == nil
	if e != nil && !errors.Is(e, fs.ErrNotExist) {
		return nil, errors.New("无法定位批次内的原课件")
	}
	plans, e := l.subfolder("教案", false)
	if e == nil {
		defer plans.Close()
		if _, e = plans.Lstat(name); e == nil {
			if inBatch {
				return nil, errors.New("教案和素材批次里有同名课件，请给本批次里的副本换一个名字")
			}
			return pptxRead(plans, name, pptxTemplateLimit)
		}
	}
	if inBatch {
		return pptxRead(root, name, pptxTemplateLimit)
	}
	return nil, errors.New("在教案目录或本批素材中找不到可读取的 .pptx 原件")
}

func pptxTextOK(s string) bool {
	return utf8.ValidString(s) && strings.IndexFunc(s, func(r rune) bool { return unicode.IsControl(r) || r == '\ufffe' || r == '\uffff' }) < 0
}

func (pos Placement) validate() error {
	if pos.Slide < 1 || pos.Slide > 300 {
		return errors.New("请填写从 1 起的幻灯片页序，最多支持 300 页")
	}
	if !pptxAssetName.MatchString(pos.Filename) {
		return errors.New("filename 请填本批次导出的 PNG、SVG、GLB、MP4 或 HTML 文件名，不带路径")
	}
	if !pptxTextOK(pos.Alt+pos.ShapeName) || len(pos.ShapeName) > 512 || utf8.RuneCountInString(pos.Alt) > 1024 {
		return errors.New("请检查替代文字和对象名，避免控制符和换行，替代文字至多 1024 字")
	}
	if pos.JumpToSlide < 0 || pos.JumpToSlide == pos.Slide {
		return errors.New("单击跳转应指向原稿中的另一页，页序从 1 起")
	}
	if (pos.JumpToSlide > 0 || pos.RevealOnClick) && !strings.HasSuffix(pos.Filename, ".png") && !strings.HasSuffix(pos.Filename, ".svg") {
		return errors.New("只可为 PNG 或 SVG 图设置单击出现或跳页，以免干扰网页、视频或三维模型交互")
	}
	for _, v := range []float64{pos.Left, pos.Top, pos.Width, pos.Height} {
		if v < 0 || v > 1000 || math.IsNaN(v) {
			return errors.New("位置和尺寸须为 0 到 1000 的有限数值")
		}
	}
	if pos.ShapeName != "" {
		if pos.Left+pos.Top+pos.Width+pos.Height != 0 || strings.TrimSpace(pos.ShapeName) == "" {
			return errors.New("请单独指定有效 shapeName，勿与坐标混用")
		}
	} else if pos.Width <= 0 || pos.Height <= 0 || pos.Left+pos.Width > 1000 || pos.Top+pos.Height > 1000 {
		return errors.New("请给出正的 width、height 且使整个区域落在本页内，单位为整页千分比")
	}
	return nil
}

func (l *Library) insertPPTX(ctx context.Context, in InsertInput) (any, error) {
	if err := ctx.Err(); err != nil {
		return nil, err
	}
	if count := len(in.Placements) + len(in.Jumps); count < 1 || count > 120 {
		return nil, errors.New("每次 placements 和 jumps 合计须为 1 至 120 项")
	}
	if !pptxFilename(in.Template) || in.Output != "" && !pptxFilename(in.Output) {
		return nil, errors.New("原课件和输出名称均须为单个 .pptx 普通文件名，不能带路径")
	}
	if strings.EqualFold(in.Template, in.Output) {
		return nil, errors.New("请为输出课件另取新文件名，保留原件")
	}
	for i, p := range in.Placements {
		if e := p.validate(); e != nil {
			return nil, fmt.Errorf("第 %d 项：%w", i+1, e)
		}
	}
	batch, e := l.pptxBatch(in.Batch)
	if e != nil {
		return nil, e
	}
	select {
	case pptxSlot <- struct{}{}:
		defer func() { <-pptxSlot }()
	case <-ctx.Done():
		return nil, ctx.Err()
	}
	folder, e := filepath.Abs(filepath.Join(l.workspace, "备课素材", batch))
	if e != nil {
		return nil, errors.New("无法确认当前工作区的批次位置")
	}
	root, e := l.pptxFolder(batch)
	if e != nil {
		return nil, e
	}
	defer root.Close()
	var manifest struct {
		Materials []*materialRecord `json:"materials"`
	}
	data, e := pptxRead(root, "materials.json", 12<<20)
	if e != nil || json.Unmarshal(data, &manifest) != nil || len(manifest.Materials) == 0 || len(manifest.Materials) > 60 {
		return nil, errors.New("本批 materials.json 不完整，请使用 export_materials 生成的完整批次")
	}
	template, e := l.pptxSource(root, in.Template)
	if e != nil {
		return nil, fmt.Errorf("原课件：%w", e)
	}
	doc, e := pptxOpen(ctx, template)
	if e != nil {
		return nil, e
	}
	jobMap := make(map[int][]pptxJob)
	jumpMap := make(map[int][]pptxJumpJob)
	out := insertReport{Slides: len(doc.slides), Size: doc.size, Inserted: make([]insertedPlacement, len(in.Placements)), Linked: make([]pptxLinked, len(in.Jumps))}
	files := pptxBatchFiles{library: l, root: root, pkg: doc, items: manifest.Materials, loaded: make(map[string]*pptxMaterial)}
	uses := make(map[string]bool)
	// Some Impress versions derive a page ordinal from "slideN.xml" on
	// import, even when the author reordered only presentation/sldIdLst.
	jumpTargets := make(map[int]bool)
	verifiedHTML := map[string]bool{}
	verifyHTML := func(target string) error {
		if verifiedHTML[target] {
			return nil
		}
		if err := ctx.Err(); err != nil {
			return err
		}
		if !pptxHTMLName.MatchString(target) {
			return pptxInvalidMedia
		}
		m, err := files.record(target, "html")
		if err == nil {
			_, err = files.verified(m, "html")
		}
		if err == nil {
			verifiedHTML[target] = true
			uses["html"] = true
		}
		return err
	}
	for i, j := range in.Jumps {
		if j.Slide < 1 || j.Slide > out.Slides || j.JumpToSlide < 0 || j.JumpToSlide > out.Slides || j.Slide == j.JumpToSlide || (j.JumpToSlide == 0) == (j.OpenHTML == "") || strings.TrimSpace(j.ShapeName) == "" || len(j.ShapeName) > 512 || !pptxTextOK(j.ShapeName) {
			return nil, fmt.Errorf("jumps 第 %d 项须指定本页上的唯一对象名，另选目标页或离线演示文件之一。原稿共 %d 页", i+1, out.Slides)
		}
		jumpMap[j.Slide] = append(jumpMap[j.Slide], pptxJumpJob{j, i})
		if j.OpenHTML != "" {
			if err := verifyHTML(j.OpenHTML); err != nil {
				return nil, fmt.Errorf("jumps 第 %d 项的 openHTML 应为本批次未修改的演示文件，如 V01.html", i+1)
			}
		} else {
			jumpTargets[j.JumpToSlide] = true
		}
	}
	// An older deck from this batch can contain our clickable HTML previews.
	// Re-validate the targets before carrying their relative links onward.
	for _, target := range doc.localLinks {
		if err := verifyHTML(target); err != nil {
			return nil, errors.New("原件含无法核验的本地网页链接，请使用原始素材批次或移除失效的链接")
		}
	}
	for i, p := range in.Placements {
		if e = ctx.Err(); e != nil {
			return nil, e
		}
		if p.Slide > len(doc.slides) || p.JumpToSlide > len(doc.slides) {
			return nil, fmt.Errorf("第 %d 项指定的页不存在，原件共 %d 页", i+1, len(doc.slides))
		}
		if p.JumpToSlide != 0 {
			jumpTargets[p.JumpToSlide] = true
		}
		if p.RevealOnClick {
			uses["reveal"] = true
		}
		a, e := files.load(p.Filename)
		if e != nil {
			return nil, fmt.Errorf("第 %d 项：%w", i+1, e)
		}
		uses[a.kind] = true
		if a.kind == "html" {
			verifiedHTML[p.Filename] = true
		}
		jobMap[p.Slide] = append(jobMap[p.Slide], pptxJob{p, i, a})
	}
	for i, name := range doc.slides {
		jobs := jobMap[i+1]
		jumps := jumpMap[i+1]
		if len(jobs)+len(jumps) == 0 {
			continue
		}
		if e = ctx.Err(); e != nil {
			return nil, e
		}
		if e = doc.editSlide(i+1, name, jobs, jumps, &out); e != nil {
			return nil, fmt.Errorf("第 %d 页：%w", i+1, e)
		}
	}
	if uses["glb"] {
		out.Warnings = append(out.Warnings, "已嵌入原生三维模型。请用支持 3D 的桌面版 PowerPoint 在编辑视图选中模型旋转。其他阅读器通常显示 PNG，放映时能否直接旋转取决于软件版本。")
	}
	if uses["mp4"] {
		out.Warnings = append(out.Warnings, "视频与海报已嵌入。请在桌面版 PowerPoint 放映时单击试播。仅显示海报或缺少 H.264 解码支持时，可直接打开同批 MP4 文件。")
	}
	if uses["svg"] {
		out.Warnings = append(out.Warnings, "已嵌入 SVG 和配套 PNG。旧版软件可使用 PNG，显示矢量图时字体随设备而异。")
	}
	if uses["html"] {
		out.Warnings = append(out.Warnings, "网页通过相对链接打开。移动课件时请一并携带同目录下的 HTML 文件。若授课软件拦截链接，可用浏览器直接打开。")
	}
	if len(jumpTargets) > 0 {
		out.Warnings = append(out.Warnings, "跳转按钮已链接到此课件内的其他幻灯片，请在放映模式下核对去向和返回路线。")
		var reordered []string
		for i, part := range doc.slides {
			if jumpTargets[i+1] && part != fmt.Sprintf("ppt/slides/slide%d.xml", i+1) {
				reordered = append(reordered, fmt.Sprint(i+1))
			}
		}
		if len(reordered) > 0 {
			out.Warnings = append(out.Warnings, "本稿的内部页编号与放映顺序不同。已按原件的实际页序链接，部分 LibreOffice 版本导入时可能跳错页，请核对指向第 "+strings.Join(reordered, "、")+" 页的按钮。")
		}
	}
	if uses["reveal"] {
		out.Warnings = append(out.Warnings, "放映时单击空白处或按向右键逐项显示。编辑和打印时各步可能同时可见，重叠的内容请按需另备分开的页面。")
	}
	if doc.webLinks {
		out.Warnings = append(out.Warnings, "原件包含手动点击的网页链接，已保留。插入过程未访问这些网址。")
	}
	digest := sha256.New()
	name, e := doc.save(ctx, root, in.Output, digest)
	if e != nil {
		return nil, e
	}
	out.Path = filepath.Join(folder, name)
	out.Attachments = classroomLinks(verifiedHTML)
	if in.Package {
		bundle, err := files.classroomArchive(ctx, name, digest.Sum(nil), out.Attachments)
		if err != nil {
			out.Warnings = append(out.Warnings, "保存了课件，随堂 ZIP 未成功。请勿只交付含配套网页的 PPTX。"+err.Error())
		} else {
			out.Archive = filepath.Join(folder, bundle)
		}
	}
	return out, nil
}

// O_EXCL works on removable drives too, without assuming hard-link support.
// A failed export removes only the new file that this call created.
func (doc *pptxPackage) save(ctx context.Context, root *os.Root, name string, digest ...io.Writer) (string, error) {
	var f *os.File
	auto := name == ""
	now := time.Now().Format("20060102-150405")
	for i := 1; i <= 200; i++ {
		if auto {
			name = "课件-" + now + ".pptx"
			if i > 1 {
				name = fmt.Sprintf("课件-%s-%d.pptx", now, i)
			}
		}
		var e error
		f, e = root.OpenFile(name, os.O_CREATE|os.O_EXCL|os.O_WRONLY, 0600)
		if e == nil {
			break
		}
		if !errors.Is(e, fs.ErrExist) {
			return "", errors.New("无法在该批次新建课件，请检查权限或缩短路径")
		}
		if !auto {
			return "", errors.New("输出名称已存在，请换新文件名，不覆盖已有课件")
		}
	}
	if f == nil {
		return "", errors.New("请指定未使用的输出名称")
	}
	st, _ := f.Stat()
	done := false
	defer func() {
		if !done {
			f.Close()
			if info, e := root.Lstat(name); e == nil && st != nil && os.SameFile(info, st) {
				_ = root.Remove(name)
			}
		}
	}()
	output := io.Writer(f)
	if len(digest) > 0 {
		output = io.MultiWriter(f, digest[0])
	}
	if e := doc.write(ctx, output); e != nil || f.Sync() != nil || f.Close() != nil {
		if ctx.Err() != nil {
			return "", ctx.Err()
		}
		return "", errors.New("课件写入未完成，请检查文件大小和磁盘剩余空间")
	}
	done = true
	return name, nil
}
