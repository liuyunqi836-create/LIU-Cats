#!/bin/bash
set -eu
test "$(id -un)" = liu-test
export GSETTINGS_BACKEND=keyfile GDK_BACKEND=x11 GSK_RENDERER=cairo GTK_A11Y=none GIO_USE_VFS=local
./install-control-center.py
export PYTHONPATH="$HOME/.local/share/liu-os-v04"
xvfb-run -a -s '-screen 0 920x660x24' /usr/bin/python3 "${1:-tests/control_window.py}" /results
