#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
git archive 9a54ddc | tar -x -C "$tmp"
cp -r tests/{bench.py,probe,gpu.sh} "$tmp/tests/"
export LIU_LITE_PAIR=1
for src in "$tmp" "$PWD"; do (cd "$src" && bash tests/gpu.sh); done
