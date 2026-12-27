package main

import (
	"encoding/binary"
	"encoding/json"
	"fmt"
	"math"
	"strings"
)

type pptxCamera struct {
	meters int64    // numerator, per 1,000,000
	center [3]int64 // first translation, in EMUs
}

// This is deliberately specific to the already verified ChemView GLBs.
// tools/modeldata.js stores atoms under one quaternion; tools/paint3d.js
// uses an orthographic camera and 4.6% padding on each side. Match that
// projection, without changing the original GLB, coordinates or materials.
func pptxFraming(b []byte, w, h int) (*pptxCamera, error) {
	u32 := binary.LittleEndian.Uint32
	if len(b) < 28 || string(b[:4]) != "glTF" || u32(b[4:]) != 2 || int(u32(b[8:])) != len(b) || string(b[16:20]) != "JSON" {
		return nil, pptxInvalidMedia
	}
	n := int(u32(b[12:]))
	if n < 2 || n > len(b)-28 || string(b[24+n:28+n]) != "BIN\x00" || int(u32(b[20+n:])) != len(b)-28-n {
		return nil, pptxInvalidMedia
	}
	var scene struct {
		Nodes []struct {
			Translation [3]float64
			Rotation    [4]float64
			Scale       [3]float64
			Mesh        int
		}
		Meshes  []struct{ Name string }
		Buffers []struct{ URI string }
	}
	if json.Unmarshal(b[20:20+n], &scene) != nil || len(scene.Nodes) < 2 || len(scene.Buffers) != 1 || scene.Buffers[0].URI != "" {
		return nil, pptxInvalidMedia
	}
	q := scene.Nodes[0].Rotation
	if math.Abs(q[0]*q[0]+q[1]*q[1]+q[2]*q[2]+q[3]*q[3]-1) > 1e-6 {
		return nil, pptxInvalidMedia
	}
	lo, hi := [3]float64{1e6, 1e6, 1e6}, [3]float64{-1e6, -1e6, -1e6}
	for _, node := range scene.Nodes[1:] {
		if node.Mesh < 0 || node.Mesh >= len(scene.Meshes) {
			return nil, pptxInvalidMedia
		}
		if !strings.HasPrefix(scene.Meshes[node.Mesh].Name, "sphere") {
			continue
		}
		v, r := node.Translation, node.Scale[0]
		if r <= 0 || r != node.Scale[1] || r != node.Scale[2] {
			return nil, pptxInvalidMedia
		}
		t := [3]float64{}
		for i := range t {
			j, k := (i+1)%3, (i+2)%3
			t[i] = 2 * (q[j]*v[k] - q[k]*v[j])
		}
		for i := range v {
			j, k := (i+1)%3, (i+2)%3
			p := v[i] + q[3]*t[i] + q[j]*t[k] - q[k]*t[j]
			if math.IsNaN(p) || math.Abs(p) > 1e4 {
				return nil, pptxInvalidMedia
			}
			lo[i], hi[i] = min(lo[i], p-r), max(hi[i], p+r)
		}
	}
	dx, dy, dz := hi[0]-lo[0], hi[1]-lo[1], hi[2]-lo[2]
	pad := .046 * max(dx, dy)
	size := max(dx, dy) + 2*pad
	if min(dx, dy, dz) <= 0 || size < .01 || size > 1e3 || dz > 3.5*size || math.Abs(float64(w)*(dy+2*pad)-float64(h)*(dx+2*pad)) > 2*size {
		return nil, pptxInvalidMedia
	}
	// MS-ODRAWXML 2.31.3.6-.8: center the scene before rotation, use
	// one metre per square viewing field and 36,000,000 EMUs per metre.
	c := &pptxCamera{meters: int64(math.Round(1e6 / size))}
	for i := range c.center {
		c.center[i] = int64(math.Round(-(lo[i] + hi[i]) * .5 * float64(c.meters) * 36))
	}
	return c, nil
}

// MS-ODRAWXML 2.31; the two MC branches represent one selectable shape.
// The renderer cache and the compatibility picture share one PNG relation.
func (c *pptxCamera) objectXML(rect [4]int64, nonVisual, poster, model, picture string) string {
	var b strings.Builder
	fmt.Fprintf(&b, `<mc:AlternateContent xmlns:mc="%s" %s><mc:Choice xmlns:am3d="%s" Requires="am3d">`, nsMC, pptxNamespaces, ns3D)
	b.WriteString(`<p:graphicFrame><p:nvGraphicFramePr>` + nonVisual + `<p:cNvGraphicFramePr><a:graphicFrameLocks noChangeAspect="1"/></p:cNvGraphicFramePr><p:nvPr/></p:nvGraphicFramePr>`)
	fmt.Fprintf(&b, `<p:xfrm>%s</p:xfrm><a:graphic><a:graphicData uri="%s"><am3d:model3d r:embed="%s">`, pptxTransform(rect), ns3D, model)
	fmt.Fprintf(&b, `<am3d:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="%d" cy="%d"/></a:xfrm>%s</am3d:spPr>`, rect[2], rect[3], pptxRect)
	b.WriteString(`<am3d:camera><am3d:pos x="0" y="0" z="72000000"/><am3d:up dx="0" dy="36000000" dz="0"/><am3d:lookAt x="0" y="0" z="0"/><am3d:orthographic><am3d:sz n="1" d="1"/></am3d:orthographic></am3d:camera>`)
	fmt.Fprintf(&b, `<am3d:trans><am3d:meterPerModelUnit n="%d" d="1000000"/><am3d:preTrans dx="%d" dy="%d" dz="%d"/>`, c.meters, c.center[0], c.center[1], c.center[2])
	b.WriteString(`<am3d:scale><am3d:sx n="1" d="1"/><am3d:sy n="1" d="1"/><am3d:sz n="1" d="1"/></am3d:scale><am3d:rot/><am3d:postTrans dx="0" dy="0" dz="0"/></am3d:trans>`)
	fmt.Fprintf(&b, `<am3d:raster rName="ChemView" rVer="1.0"><am3d:blip r:embed="%s"/></am3d:raster><am3d:objViewport viewportSz="%d"/>`, poster, max(rect[2], rect[3]))
	// Neutral fill and three soft warm/cool lights, following the lighting
	// setup in the Microsoft Open XML SDK AnimatedModel3DExample.
	b.WriteString(`<am3d:ambientLight><am3d:clr><a:scrgbClr r="50000" g="50000" b="50000"/></am3d:clr><am3d:illuminance n="1" d="2"/></am3d:ambientLight>`)
	for _, p := range [][7]int{
		{100000, 75000, 50000, 9765625, 21959998, 70920001, 16344003},
		{40000, 60000, 95000, 12250000, -37964106, 51130435, 57631972},
		{86837, 72700, 100000, 3125000, -37739122, 58056624, -34769649},
	} {
		fmt.Fprintf(&b, `<am3d:ptLight rad="0"><am3d:clr><a:scrgbClr r="%d" g="%d" b="%d"/></am3d:clr><am3d:intensity n="%d" d="1000000"/><am3d:pos x="%d" y="%d" z="%d"/></am3d:ptLight>`, p[0], p[1], p[2], p[3], p[4], p[5], p[6])
	}
	b.WriteString(`</am3d:model3d></a:graphicData></a:graphic></p:graphicFrame></mc:Choice><mc:Fallback>` + picture + `</mc:Fallback></mc:AlternateContent>`)
	return b.String()
}
