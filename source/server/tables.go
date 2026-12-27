package main

import (
	"bytes"
	"encoding/csv"
	"errors"
	"fmt"
	"os"
	"regexp"
	"strings"
)

type TableData struct {
	Mode    string     `json:"mode"`
	Columns []string   `json:"columns"`
	Rows    [][]string `json:"rows"`
	Notes   []string   `json:"notes"`
}

func (l *Library) linkTables() error {
	if len(l.Tables) != 56 {
		return errors.New("表格数据或续表缺失")
	}
	seen := 0
	for _, p := range l.Pages {
		for i := range p.Figures {
			f := &p.Figures[i]
			if f.Kind != "表格" && f.Kind != "续表" {
				continue
			}
			t := l.Tables[f.Code]
			if t == nil || len(t.Columns) == 0 || len(t.Rows) == 0 || t.Mode != "图文对照" && t.Mode != "完整" && t.Mode != "待填" {
				return fmt.Errorf("表格 %s 与教材图表不匹配", f.Code)
			}
			seen++
			f.Tabular = t.Mode
			buf := strings.Join(t.Columns, "|")
			for _, row := range t.Rows {
				if len(row) != len(t.Columns) {
					return fmt.Errorf("表格 %s 的列数不一致", f.Code)
				}
				buf += "|" + strings.Join(row, "|")
			}
			f.index += "|" + join(buf) + formulaIndex(buf)
			p.fig += "|" + join(buf) + formulaIndex(buf)
		}
	}
	if seen != len(l.Tables) {
		return errors.New("存在未关联的表格")
	}
	return nil
}

var numberSign = regexp.MustCompile(`^[+\-]([0-9]+(\.[0-9]*)?|\.[0-9]+)$`)

func protectCell(v string) string {
	v = strings.NewReplacer("\n", " ", "\r", " ", "\t", " ").Replace(v)
	t := strings.TrimSpace(strings.TrimPrefix(v, "\ufeff"))
	if t != "" && strings.ContainsAny(t[:1], "=+-@") && !numberSign.MatchString(t) {
		return "'" + v
	}
	return v
}
func exportTable(root *os.Root, record *materialRecord, t *TableData) error {
	base := strings.TrimSuffix(record.Files["png"], ".png")
	b := new(bytes.Buffer)
	b.WriteString("\ufeff")
	w := csv.NewWriter(b)
	w.Comma = '\t'
	w.UseCRLF = true
	for _, row := range append([][]string{t.Columns}, t.Rows...) {
		cells := make([]string, len(row))
		for i, v := range row {
			cells[i] = protectCell(v)
		}
		if e := w.Write(cells); e != nil {
			return e
		}
	}
	w.Flush()
	if e := w.Error(); e != nil {
		return e
	}
	record.Files["tsv"] = base + ".tsv"
	record.Files["json"] = base + ".json"
	if e := writeExport(root, record.Files["tsv"], b.Bytes()); e != nil {
		return e
	}
	return writeExport(root, record.Files["json"], toJSON(map[string]any{"code": record.ID, "citation": record.Citation, "location": record.Location, "data": t, "original": record.Files["png"], "companion": record.Companion, "note": "按原表转写。行列可能经整理，保留各自原值。用电子表格软件导入 TSV 时选择 UTF-8 和文本列，核对正负号、角标、单位、精度和图文说明。"}))
}
