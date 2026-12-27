#!/usr/bin/env bash
set -euo pipefail

root=$(cd "$(dirname "$0")/.." && pwd)
cd "$root"
: "${PYTHON:=python3}"
: "${ZIG:=$(command -v zig || true)}"
: "${SKIP_RUST_BUILD:=0}"
[ -n "$ZIG" ] || { echo 'ZIG is required to build the aarch64 launcher' >&2; exit 1; }
export PYTHON ZIG

"$PYTHON" -c 'import sys; assert sys.version_info >= (3, 11), "Python 3.11+ is required (set PYTHON=...)"'

if [ "$SKIP_RUST_BUILD" != 1 ]; then
    ./scripts/gizlet-build.sh
fi
[ -x target/aarch64-unknown-linux-gnu/release/pocket-native ] || {
    echo 'the release engine is missing; run without SKIP_RUST_BUILD=1' >&2
    exit 1
}

app=dist/app
rm -rf "$app"
mkdir -p "$app/bin" "$app/engine/titles" "$app/licenses" "$app/store"

cp target/aarch64-unknown-linux-gnu/release/pocket-native "$app/engine/pocket-native"
chmod 0755 "$app/engine/pocket-native"

# Keep the original title profiles and on-card recompiler tools, but not the
# built-in GPU drivers: use the Mesa/Panfrost stack supplied by Gizlet OS.
cp -R titles/. "$app/engine/titles/"
cp -R vendor/pocket-native-0.7.5/tools/. "$app/engine/tools/"
chmod -R u+rwX,go+rX "$app/engine/tools"
cp LICENSE CREDITS.md assets/fonts/OFL.txt assets/fonts/NotoSansSC-OFL.txt "$app/licenses/"
"$ZIG" cc -target aarch64-linux-gnu.2.36 -std=c11 -Os -Wall -Wextra -Werror \
    gizlet/launch.c -o "$app/bin/launch"
chmod 0755 "$app/bin/launch"

cp store/icon.png "$app/icon.png"

"$PYTHON" scripts/pack.py "$root"
