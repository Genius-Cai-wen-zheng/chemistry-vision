package main

import (
	"bytes"
	"crypto/rand"
	"encoding/base64"
	"encoding/json"
	"fmt"
	"net"
	"net/http"
	"os"
	"os/exec"
	"path/filepath"
	"regexp"
	"runtime"
	"strings"
	"time"
)

func writeJSON(w http.ResponseWriter, status int, value any) {
	w.Header().Set("Content-Type", "application/json; charset=utf-8")
	w.Header().Set("Cache-Control", "no-store")
	w.WriteHeader(status)
	_ = json.NewEncoder(w).Encode(value)
}

var assetPath = regexp.MustCompile(`^/(app\.(js|css)|pages/[1-5]/([1-9][0-9]{0,2}\.js|cover\.webp)|previews/[1-5]_[1-9][0-9]{0,2}_[1-9][0-9]?\.webp|books/(26|27|28|29|30)-Chemistry-0[1-5]\.pdf|data/media/[0-9a-f]{18}(\.(s[0-9]{2}|thumb))?\.(webp|mp4|glb|svg)|examples/(polarity\.html|preview\.pdf|powerpoint\.zip|plan\.docx)|index\.html)$`)

func (l *Library) handler(host, nonce string) http.Handler {
	origin := "http://" + host
	readings := newReadingLog()
	slots := make(chan struct{}, 1)
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("X-Content-Type-Options", "nosniff")
		w.Header().Set("Referrer-Policy", "no-referrer")
		w.Header().Set("Cross-Origin-Resource-Policy", "same-origin")
		w.Header().Set("X-Frame-Options", "SAMEORIGIN")
		bad := func(n int, msg string) { writeJSON(w, n, map[string]string{"message": msg}) }
		if r.Host != host || r.Header.Get("Origin") != "" && r.Header.Get("Origin") != origin || r.Header.Get("Sec-Fetch-Site") == "cross-site" {
			bad(403, "仅允许从本机应用访问")
			return
		}
		if r.URL.Path == "/api/materials" || strings.HasPrefix(r.URL.Path, "/api/personal/") {
			if r.Method != "POST" || r.Header.Get("Origin") != origin || r.Header.Get("X-Chemview-Session") != nonce || r.Header.Get("Content-Type") != "application/json" {
				bad(403, "请从本机导出工具打开应用")
				return
			}
			if strings.HasPrefix(r.URL.Path, "/api/personal/") {
				select {
				case slots <- struct{}{}:
					defer func() { <-slots }()
				case <-r.Context().Done():
					return
				}
				l.personalWeb(w, r, readings)
				return
			}
			var in MaterialsInput
			if err := json.NewDecoder(http.MaxBytesReader(w, r.Body, 32<<10)).Decode(&in); err != nil {
				bad(400, "无法读取选材清单")
				return
			}
			select {
			case slots <- struct{}{}:
				defer func() { <-slots }()
			default:
				bad(429, "已有素材在导出，请等待完成")
				return
			}
			d, e := l.exportMaterials(r.Context(), in)
			if e != nil {
				bad(422, e.Error())
				return
			}
			writeJSON(w, 200, d)
			return
		}
		if r.Method != "GET" && r.Method != "HEAD" {
			bad(405, "不支持的请求")
			return
		}
		if r.URL.Path == "/api/status" {
			writeJSON(w, 200, map[string]string{"name": "chemview", "nonce": nonce})
			return
		}
		q := r.URL.Path
		if q == "/" {
			q = "/index.html"
		}
		if !assetPath.MatchString(q) {
			http.NotFound(w, r)
			return
		}
		file := filepath.Join(l.root, filepath.FromSlash(q[1:]))
		if q == "/index.html" {
			data, e := os.ReadFile(file)
			if e != nil {
				bad(500, "请完整解压应用")
				return
			}
			w.Header().Set("Content-Type", "text/html; charset=utf-8")
			w.Header().Set("Cache-Control", "no-store")
			w.Write(bytes.Replace(data, []byte("<body>"), []byte(`<body data-local="chemview">`), 1))
			return
		}
		switch filepath.Ext(file) {
		case ".html":
			w.Header().Set("Content-Type", "text/html; charset=utf-8")
		case ".zip":
			w.Header().Set("Content-Type", "application/zip")
			w.Header().Set("Content-Disposition", "attachment")
		case ".docx":
			w.Header().Set("Content-Type", "application/vnd.openxmlformats-officedocument.wordprocessingml.document")
			w.Header().Set("Content-Disposition", "attachment")
		case ".js":
			w.Header().Set("Content-Type", "application/javascript; charset=utf-8")
		case ".css":
			w.Header().Set("Content-Type", "text/css; charset=utf-8")
		case ".pdf":
			w.Header().Set("Content-Type", "application/pdf")
		case ".glb":
			w.Header().Set("Content-Type", "model/gltf-binary")
			w.Header().Set("Content-Disposition", "attachment")
		case ".svg":
			w.Header().Set("Content-Type", "image/svg+xml")
			w.Header().Set("Content-Disposition", "attachment")
			w.Header().Set("Content-Security-Policy", "sandbox; default-src 'none'")
		case ".mp4":
			w.Header().Set("Content-Type", "video/mp4")
		case ".webp":
			w.Header().Set("Content-Type", "image/webp")
		}
		http.ServeFile(w, r, file)
	})
}
func (l *Library) serveWeb(open bool, route string) error {
	// A stable loopback port keeps browser-local drafts available between launches.
	var ln net.Listener
	var e error
	for _, addr := range []string{"127.0.0.1:50761", "127.0.0.1:0"} {
		ln, e = net.Listen("tcp4", addr)
		if e == nil {
			break
		}
	}
	if e != nil {
		return e
	}
	var raw [32]byte
	if _, e = rand.Read(raw[:]); e != nil {
		return e
	}
	host := ln.Addr().String()
	url := "http://" + host + "/#" + route
	if route == "example" {
		url = "http://" + host + "/examples/polarity.html"
	}
	srv := http.Server{Handler: l.handler(host, base64.RawURLEncoding.EncodeToString(raw[:])), ReadHeaderTimeout: 6 * time.Second, ReadTimeout: 15 * time.Second, WriteTimeout: 260 * time.Second, IdleTimeout: 30 * time.Second, MaxHeaderBytes: 16 << 10}
	fmt.Printf("化学视界 1.0\n%s\n仅供本机使用。使用期间请保留此窗口，结束后按 Ctrl+C 关闭。\n", url)
	if open {
		switch runtime.GOOS {
		case "windows":
			_ = exec.Command("rundll32.exe", "url.dll,FileProtocolHandler", url).Start()
		case "darwin":
			_ = exec.Command("open", url).Start()
		default:
			_ = exec.Command("xdg-open", url).Start()
		}
	}
	return srv.Serve(ln)
}
