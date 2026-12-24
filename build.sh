#!/usr/bin/env bash
set -euo pipefail
cache=${XDG_CACHE_HOME:-$HOME/.cache}/area51-tsblood
export PATH="$cache/blood:$cache/llvm/usr/lib/llvm-21/bin:$PATH"
export LD_LIBRARY_PATH="$cache/llvm/usr/lib/x86_64-linux-gnu:${LD_LIBRARY_PATH:-}"
dir=$(mktemp -d)
trap 'rm -rf -- "${dir:?}"' EXIT
cp "${1:-src}"/*.blood "$dir/"
(cd "$dir" && blood check && blood test --release && blood build -o bloodtoken)
cp "$dir/bloodtoken" .
