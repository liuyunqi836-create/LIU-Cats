#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
export PYTHONPATH=.
for f in audit core timer faults desktop; do
    echo "== $f =="
    /usr/bin/python3 "tests/$f.py"
    echo PASS
done
bash tests/cli.sh
echo CLI-PASS
for f in boot.sh install.sh desktop.sh; do
    git show "9a54ddc:$f" | cmp - "legacy/$f.archive"
    sha256sum "legacy/$f.archive"
done
