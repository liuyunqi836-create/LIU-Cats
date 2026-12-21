#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
echo "compare $tmp"
git archive 9a54ddc | tar -x -C "$tmp"
cp -r tests/{bench.py,probe,gpu.sh,frames.py,session.sh,switch.py,switch.sh} "$tmp/tests/"
for src in "$tmp" "$PWD"; do
  (cd "$src"
   SWITCH_TEST=1 bash tests/gpu.sh
   for display in gpu session; do
     if [[ $display == session ]]; then export LIU_XBENCH=1; fi
     bash tests/$display.sh
   done)
done
