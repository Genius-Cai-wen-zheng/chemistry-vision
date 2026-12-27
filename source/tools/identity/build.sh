#!/bin/bash
# Run in the project root with the official InChI 1.07.5 source and WASI SDK 35.
set -eu
INCHI_ROOT="$(realpath "${INCHI_ROOT:-work/inchi/InChI-1.07.5}")"
WASI_SDK="$(realpath "${WASI_SDK:-work/inchi/wasm/opt/wasi-sdk}")"
out="$PWD/server/identity/inchi.wasm"
bridge="$PWD/tools/identity/bridge.c"
base="$INCHI_ROOT/INCHI-1-SRC/INCHI_BASE/src"
lib="$INCHI_ROOT/INCHI-1-SRC/INCHI_API/libinchi/src"
mkdir -p server/identity
cp "$INCHI_ROOT/LICENSE" pack/licenses/InChI.txt
cd "$lib"
mapfile -t files < <(sed -n -e '/^[[:space:]]*[^ ]*\.c[[:space:]]*$/p' CMakeLists.txt | sed -e 's/^[[:space:]]*//' -e "s|\\\${P_BASE}|$base|" -e "s|\\\${P_IXA}|ixa|")
test "${#files[@]}" -gt 45
"$WASI_SDK/bin/clang" -O2 -fno-strict-aliasing -ffp-contract=off -DCOMPILE_ANSI_ONLY -DTARGET_API_LIB -D_WASI_EMULATED_PROCESS_CLOCKS \
   -I"$base" -I. -Iixa -mexec-model=reactor -Wl,--strip-all -Wl,-z,stack-size=4194304 \
   -Wl,--export=append_atom -Wl,--export=append_bond -Wl,--export=compute_key \
   -Wl,--max-memory=134217728 -o "$out" "$bridge" "${files[@]}" -lm -lwasi-emulated-process-clocks

