package main

import (
	"encoding/binary"
	"encoding/json"
	"fmt"
	"golang.org/x/image/draw"
	"image"
	"image/color"
	"math"
	"slices"
)

type point3 [3]float64
type quat [4]float64

func (a point3) plus(b point3) point3   { return point3{a[0] + b[0], a[1] + b[1], a[2] + b[2]} }
func (a point3) minus(b point3) point3  { return point3{a[0] - b[0], a[1] - b[1], a[2] - b[2]} }
func (a point3) scale(k float64) point3 { return point3{a[0] * k, a[1] * k, a[2] * k} }
func (a point3) dot(b point3) float64   { return a[0]*b[0] + a[1]*b[1] + a[2]*b[2] }
func (a point3) length() float64        { return math.Sqrt(a.dot(a)) }
func (a point3) normalized() point3     { return a.scale(1 / math.Max(1e-12, a.length())) }
func (a point3) cross(b point3) point3 {
	return point3{a[1]*b[2] - a[2]*b[1], a[2]*b[0] - a[0]*b[2], a[0]*b[1] - a[1]*b[0]}
}
func (a point3) spin(q quat) point3 {
	u := point3{q[0], q[1], q[2]}
	t := u.cross(a).scale(2)
	return a.plus(t.scale(q[3])).plus(u.cross(t))
}
func (q quat) unit() quat {
	k := math.Sqrt(q[0]*q[0] + q[1]*q[1] + q[2]*q[2] + q[3]*q[3])
	if k < 1e-12 {
		return quat{0, 0, 0, 1}
	}
	for i := range q {
		q[i] /= k
	}
	return q
}
func rotateView(x, y, z float64) quat {
	sx, cx := math.Sincos(x / 2)
	sy, cy := math.Sincos(y / 2)
	sz, cz := math.Sincos(z / 2)
	return quat{sx*cy*cz - cx*sy*sz, cx*sy*cz + sx*cy*sz, cx*cy*sz - sx*sy*cz, cx*cy*cz + sx*sy*sz}.unit()
}

type bead struct {
	pos    point3
	radius float64
	tint   string
	name   string
}
type strut struct {
	start, end point3
	radius     float64
}
type molecularScene struct {
	centers  []bead
	rods     []strut
	rotation quat
}

var sphereSizes = map[string]float64{"H": .294, "C": .467, "O": .426, "N": .446, "B": .443, "F": .393, "Cl": .52, "P": .54, "S": .54, "Br": .572, "I": .645, "Si": .554}
var sphereColors = map[string]string{"H": "#f1f6fc", "C": "#3a4658", "O": "#f14343", "N": "#3977ec", "B": "#ef9f82", "F": "#47d3a2", "Cl": "#51b960", "P": "#fa9029", "S": "#ffc72b", "Br": "#a53c27", "I": "#8142b8", "Si": "#d99d62"}

func (s *molecularScene) fitRotation(q quat) (point3, point3) {
	lo, hi := point3{1e4, 1e4, 1e4}, point3{-1e4, -1e4, -1e4}
	for _, b := range s.centers {
		p := b.pos.spin(q)
		for j := range p {
			lo[j] = min(lo[j], p[j]-b.radius)
			hi[j] = max(hi[j], p[j]+b.radius)
		}
	}
	return lo, hi
}

// Select only rigid, proper rotations. The score penalizes projected overlap
// between nuclei and severe foreshortening of directly bonded atoms.
func (s *molecularScene) clearView(g *CompoundRecord) quat {
	best := quat{0, 0, 0, 1}
	opt := math.Inf(1)
	projected := make([]point3, len(s.centers))
	for i := -1; i < 240; i++ {
		q := quat{0, 0, 0, 1}
		if i >= 0 {
			q = rotateView(float64(i)*2.39996322972865, math.Asin((float64(i)+.5)/120-1), float64(i)*.157)
		}
		lo, hi := s.fitRotation(q)
		extent := hi.minus(lo)
		score := math.Abs(math.Log(extent[0]/extent[1]/1.38)) * .24
		for j, b := range s.centers {
			p := b.pos.spin(q)
			p[2] = 0
			projected[j] = p
			for k := 0; k < j; k++ {
				r := p.minus(projected[k]).length() / (b.radius + s.centers[k].radius)
				if r < 1.10 {
					score += (1.10 - r) * (1.10 - r) * 3
				}
			}
		}
		for _, b := range g.Bonds {
			p, k := b[0]-1, b[1]-1
			ratio := projected[p].minus(projected[k]).length() / s.centers[p].pos.minus(s.centers[k].pos).length()
			score += math.Pow(1-ratio, 3)
		}
		if score < opt {
			opt = score
			best = q
		}
	}
	return best
}
func composeScene(g *CompoundRecord, style Appearance) molecularScene {
	var s molecularScene
	lower, upper := point3(g.Atoms[0].XYZ), point3(g.Atoms[0].XYZ)
	for _, b := range g.Atoms {
		for j, x := range b.XYZ {
			lower[j] = min(lower[j], x)
			upper[j] = max(upper[j], x)
		}
	}
	pivot := upper.plus(lower).scale(.5)
	for j, a := range g.Atoms {
		s.centers = append(s.centers, bead{point3(a.XYZ).minus(pivot), sphereSizes[a.Element], sphereColors[a.Element], fmt.Sprintf("%s %d", a.Element, j+1)})
	}
	if a := style.Orientation; len(a) == 3 {
		s.rotation = rotateView(a[0]*math.Pi/180, a[1]*math.Pi/180, a[2]*math.Pi/180)
	} else {
		s.rotation = s.clearView(g)
	}
	q := s.rotation
	towards := point3{0, 0, 1}.spin(quat{-q[0], -q[1], -q[2], q[3]})
	for _, b := range g.Bonds {
		a, c := s.centers[b[0]-1].pos, s.centers[b[1]-1].pos
		axis := a.minus(c).normalized()
		perp := axis.cross(towards)
		if perp.length() < 1e-7 {
			perp = axis.cross(point3{0, 1, 0})
			if perp.length() < 1e-7 {
				perp = axis.cross(point3{1, 0, 0})
			}
		}
		perp = perp.normalized()
		rad := []float64{0, .104, .066, .055}[b[2]]
		for i := 0; i < b[2]; i++ {
			d := perp.scale((float64(i) - float64(b[2]-1)/2) * rad * 2.68)
			s.rods = append(s.rods, strut{a.plus(d), c.plus(d), rad})
		}
	}
	return s
}
func linearChannel(c float64) float64 {
	if c <= .04045 {
		return c / 12.92
	}
	return math.Pow((c+.055)/1.055, 2.4)
}

// Reuse the sphere and cylinder buffers from the bundled GLB. All transforms,
// surfaces, scale and labels are created afresh from this checked structure.
func (l *Library) nativeModel(v *PersonalRevision, s molecularScene) ([]byte, error) {
	a := l.asset["lab/mol/H2O"]
	if a == nil {
		return nil, fmt.Errorf("缺少标准几何体")
	}
	raw, e := l.materialFile(a, "glb")
	if e != nil {
		return nil, e
	}
	if len(raw) < 28 || string(raw[:4]) != "glTF" {
		return nil, pptxInvalidMedia
	}
	size := int(binary.LittleEndian.Uint32(raw[12:16]))
	if size < 2 || size > len(raw)-28 {
		return nil, pptxInvalidMedia
	}
	scene := map[string]any{}
	if e = json.Unmarshal(raw[20:20+size], &scene); e != nil {
		return nil, e
	}
	type obj = map[string]any
	scene["asset"] = obj{"generator": "Chemistry Vision · personal materials", "version": "2.0", "extras": obj{"CID": v.Geometry.CID, "url": v.Geometry.SDFURL, "inchiKey": v.Geometry.InChIKey, "units": "angstrom, x100 pm", "source": "PubChem computed 3D conformer"}}
	root := obj{"name": v.Input.Content.Molecule.Name, "rotation": s.rotation}
	nodes := []obj{root}
	var children []int
	var meshes, materials []obj
	colors := map[string]int{}
	mesh := func(name, col string) int {
		label := name + col
		if id, ok := colors[label]; ok {
			return id
		}
		idx := len(meshes)
		colors[label] = idx
		c := colorComponents(col)
		materials = append(materials, obj{"name": col, "pbrMetallicRoughness": obj{"baseColorFactor": []float64{linearChannel(c[0]), linearChannel(c[1]), linearChannel(c[2]), 1}, "metallicFactor": .025, "roughnessFactor": .35}})
		start := 0
		if name == "rod" {
			start = 3
		}
		meshes = append(meshes, obj{"name": label, "primitives": []obj{{"attributes": obj{"POSITION": start, "NORMAL": start + 1}, "indices": start + 2, "material": idx}}})
		return idx
	}
	add := func(n obj) { children = append(children, len(nodes)); nodes = append(nodes, n) }
	for _, a := range s.centers {
		r := a.radius
		add(obj{"name": a.name, "translation": a.pos, "scale": point3{r, r, r}, "mesh": mesh("sphere", a.tint)})
	}
	for i, c := range s.rods {
		offset := c.end.minus(c.start)
		t := offset.normalized()
		q := quat{t[2], 0, -t[0], 1 + t[1]}.unit()
		if t[1] < -0.999999999999 {
			q = quat{1, 0, 0, 0}
		}
		add(obj{"name": fmt.Sprintf("segment %d", i+1), "mesh": mesh("rod", "#abb9c9"), "translation": c.end.plus(c.start).scale(.5), "scale": point3{c.radius, offset.length(), c.radius}, "rotation": q})
	}
	root["children"] = children
	scene["nodes"], scene["materials"], scene["meshes"] = nodes, materials, meshes
	doc, e := json.Marshal(scene)
	if e != nil {
		return nil, e
	}
	for len(doc)%4 != 0 {
		doc = append(doc, ' ')
	}
	result := append(slices.Clone(raw[:20]), doc...)
	result = append(result, raw[20+size:]...)
	binary.LittleEndian.PutUint32(result[8:12], uint32(len(result)))
	binary.LittleEndian.PutUint32(result[12:16], uint32(len(doc)))
	return result, nil
}

// Orthographic, depth-tested sphere and round-ended rod rasterization. The GLB
// camera and its transparent bitmap fallback share the very same rotation.
func (s molecularScene) render(limit int) image.Image {
	lo, hi := s.fitRotation(s.rotation)
	dx, dy := hi[0]-lo[0], hi[1]-lo[1]
	pad := .046 * max(dx, dy)
	scale := float64(limit) / (max(dx, dy) + 2*pad)
	width, height := int(math.Ceil(scale*(dx+2*pad))), int(math.Ceil(scale*(dy+2*pad)))
	const aa = 2
	w, h := width*aa, height*aa
	img := image.NewRGBA(image.Rect(0, 0, w, h))
	depth := make([]float32, w*h)
	for i := range depth {
		depth[i] = -1e6
	}
	project := func(p point3) point3 {
		v := p.spin(s.rotation)
		return point3{v[0] - lo[0] + pad, hi[1] - v[1] + pad, v[2]}.scale(scale * aa)
	}
	light := point3{-.47, -.78, .65}.normalized()
	spec := light.plus(point3{0, 0, 1}).normalized()
	cast := func(a, b point3, r float64, col string) {
		a, b = project(a), project(b)
		r *= scale * aa
		d := b.minus(a)
		tint := colorComponents(col)
		xmin, xmax := max(0, int(min(a[0], b[0])-r)), min(w-1, int(max(a[0], b[0])+r))
		ymin, ymax := max(0, int(min(a[1], b[1])-r)), min(h-1, int(max(a[1], b[1])+r))
		len2 := d[0]*d[0] + d[1]*d[1]
		full := d.dot(d)
		for y := ymin; y <= ymax; y++ {
			for x := xmin; x <= xmax; x++ {
				rx, ry := float64(x)+.5-a[0], float64(y)+.5-a[1]
				t := 0.0
				if len2 > 1e-8 {
					foot := (rx*d[0] + ry*d[1]) / len2
					perp := (rx*d[1] - ry*d[0])
					rem := r*r - perp*perp/len2
					if rem < 0 {
						continue
					}
					t = max(0, min(1, foot+d[2]*math.Sqrt(rem/(len2*full))))
				} else if d[2] > 0 {
					t = 1
				}
				nx, ny := (rx-t*d[0])/r, (ry-t*d[1])/r
				zz := 1 - nx*nx - ny*ny
				if zz < 0 {
					continue
				}
				nz := math.Sqrt(zz)
				z := float32(a[2] + d[2]*t + r*nz)
				k := y*w + x
				if z <= depth[k] {
					continue
				}
				depth[k] = z
				normal := point3{nx, ny, nz}
				brightness := .57 + .46*max(0, normal.dot(light)) + .06*nz
				specular := .55*math.Pow(max(0, normal.dot(spec)), 38) + .12*math.Pow(1-nz, 2)
				colorByte := func(n int) uint8 { return uint8(255 * min(1, tint[n]*brightness+specular)) }
				img.SetRGBA(x, y, color.RGBA{colorByte(0), colorByte(1), colorByte(2), 255})
			}
		}
	}
	for _, b := range s.rods {
		cast(b.start, b.end, b.radius, "#abb9c9")
	}
	for _, b := range s.centers {
		cast(b.pos, b.pos, b.radius, b.tint)
	}
	out := image.NewRGBA(image.Rect(0, 0, width, height))
	draw.BiLinear.Scale(out, out.Bounds(), img, img.Bounds(), draw.Src, nil)
	return out
}
