#!/usr/bin/env bash
set -euo pipefail

root=$(cd "$(dirname "$0")/.." && pwd)
target=aarch64-unknown-linux-gnu
cd "$root"

command -v cargo >/dev/null || { echo 'cargo is required; see README.md for the toolchain setup' >&2; exit 1; }
[ -n "${ZIG:-}" ] || ZIG=$(command -v zig) || { echo 'zig is required; see README.md for the toolchain setup' >&2; exit 1; }
export ZIG

export CARGO_TARGET_AARCH64_UNKNOWN_LINUX_GNU_LINKER="$root/scripts/zig-cc"
export CC_aarch64_unknown_linux_gnu="$root/scripts/zig-cc"
export CXX_aarch64_unknown_linux_gnu="$root/scripts/zig-cc"
export CARGO_PROFILE_RELEASE_STRIP=symbols

cargo build --release --locked --target "$target" -p pocket-native
