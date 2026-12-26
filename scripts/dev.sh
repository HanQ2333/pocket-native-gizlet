#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
cd "$root"
: "${PYTHON:=python3}"
export PYTHON
command=${1:-run}
if (($#)); then shift; fi

case "$command" in
  run)
    echo 'This project targets Gizlet OS on aarch64 and has no macOS/Linux desktop window.' >&2
    echo 'Build it with ./scripts/dev.sh build and install the .gzl on the handheld.' >&2
    exit 1
    ;;
  build)
    exec ./scripts/gizlet-build.sh "$@"
    ;;
  test)
    "$PYTHON" scripts/verify.py
    "$PYTHON" tests/test_launch.py
    ;;
  package)
    exec ./scripts/package.sh "$@"
    ;;
  *)
    echo "Unknown command: $command" >&2
    exit 2
    ;;
esac
