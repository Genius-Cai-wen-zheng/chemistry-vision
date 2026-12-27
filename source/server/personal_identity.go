package main

import (
	"context"
	_ "embed"
	"errors"
	"math"
	"sync"
	"time"

	"github.com/tetratelabs/wazero"
	"github.com/tetratelabs/wazero/imports/wasi_snapshot_preview1"
)

// The neutral, connected, explicit-H structures accepted by compoundMetrics are
// reconstructed from element, coordinates and undirected bonds ONLY. Never pass
// through SDF parity/stereo flags: the *displayed geometry* must give the key.
//
//go:embed identity/inchi.wasm
var identityReactor []byte

type inchiRuntime struct {
	runtime wazero.Runtime
	binary  wazero.CompiledModule
	mu      sync.Mutex
	cache   map[string]string
}

var startInchi = sync.OnceValues(func() (*inchiRuntime, error) {
	c := context.Background()
	r := wazero.NewRuntimeWithConfig(c, wazero.NewRuntimeConfig().WithCloseOnContextDone(true).WithMemoryLimitPages(2048))
	if _, e := wasi_snapshot_preview1.Instantiate(c, r); e != nil {
		r.Close(c)
		return nil, e
	}
	compiled, e := r.CompileModule(c, identityReactor)
	if e != nil {
		r.Close(c)
		return nil, e
	}
	return &inchiRuntime{runtime: r, binary: compiled, cache: map[string]string{}}, nil
})

func coordinateKey(v *CompoundRecord) (string, error) {
	fail := errors.New("无法从本次三维坐标复原标准 InChIKey，需独立复核")
	engine, e := startInchi()
	if e != nil {
		return "", fail
	}
	fingerprint := valueDigest(toJSON([]any{v.Atoms, v.Bonds}))
	engine.mu.Lock()
	defer engine.mu.Unlock()
	if val, ok := engine.cache[fingerprint]; ok {
		return val, nil
	}
	c, cancel := context.WithTimeout(context.Background(), 5*time.Second)
	defer cancel()
	module, e := engine.runtime.InstantiateModule(c, engine.binary, wazero.NewModuleConfig().WithName("").WithStartFunctions("_initialize"))
	if e != nil {
		return "", fail
	}
	defer module.Close(context.Background())
	atom := module.ExportedFunction("append_atom")
	bond := module.ExportedFunction("append_bond")
	key := module.ExportedFunction("compute_key")
	if atom == nil || bond == nil || key == nil {
		return "", fail
	}
	for _, a := range v.Atoms {
		if len(a.Element) == 0 || len(a.Element) > 2 {
			return "", fail
		}
		var second uint64
		if len(a.Element) > 1 {
			second = uint64(a.Element[1])
		}
		ok, err := atom.Call(c, uint64(a.Element[0]), second, math.Float64bits(a.XYZ[0]), math.Float64bits(a.XYZ[1]), math.Float64bits(a.XYZ[2]))
		if err != nil || len(ok) != 1 || ok[0] != 1 {
			return "", fail
		}
	}
	for _, b := range v.Bonds {
		ok, err := bond.Call(c, uint64(b[0]-1), uint64(b[1]-1), uint64(b[2]))
		if err != nil || len(ok) != 1 || ok[0] != 1 {
			return "", fail
		}
	}
	p, err := key.Call(c)
	if err != nil || len(p) != 1 || p[0] == 0 {
		return "", fail
	}
	data, ok := module.Memory().Read(uint32(p[0]), 28)
	if !ok || data[27] != 0 {
		return "", fail
	}
	result := string(data[:27])
	if len(engine.cache) >= 2048 {
		clear(engine.cache)
	}
	engine.cache[fingerprint] = result
	return result, nil
}

func verifyCoordinateIdentity(v *CompoundRecord) error {
	actual, err := coordinateKey(v)
	if err != nil {
		return err
	}
	if actual != v.InChIKey {
		return errors.New("由坐标和键表复原的 InChIKey 与登记身份不符。请复核顺反异构、手性、键序或构象来源，未保存此模型")
	}
	return nil
}
