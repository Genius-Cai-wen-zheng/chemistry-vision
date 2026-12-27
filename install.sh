#!/bin/sh
set -eu
cd "$(dirname "$0")"
case "$(uname -s)" in
    Linux) system=linux ;;
    Darwin) system=darwin ;;
    *) echo 'Use install.cmd on Windows.' >&2; exit 1 ;;
esac
case "$(uname -m)" in
    x86_64|amd64) arch=amd64 ;;
    aarch64|arm64) arch=arm64 ;;
    *) echo 'Only x64 and ARM64 are supported.' >&2; exit 1 ;;
esac
bin=runtime/$system-$arch/chemview
if command -v sha256sum >/dev/null 2>&1; then
   hash=$(sha256sum "$bin" | cut -d' ' -f1)
else
   hash=$(shasum -a 256 "$bin" | cut -d' ' -f1)
fi
if [ -z "$hash" ] || ! grep -F -x "$hash  $bin" SHA256SUMS >/dev/null; then
    echo 'Cannot verify Chemistry Vision. Please check that the repository is complete.' >&2
    exit 1
fi
[ -x "$bin" ] || chmod u+x "$bin"
exec "$bin" install "$@"
