#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
echo "$tmp"
export HOME="$tmp" XDG_RUNTIME_DIR="$tmp" PYTHONPATH=. GSETTINGS_BACKEND=keyfile GDK_BACKEND=x11 GSK_RENDERER=cairo
unset XDG_CONFIG_HOME XDG_DATA_HOME XDG_STATE_HOME WAYLAND_DISPLAY SESSION_MANAGER
/usr/bin/python3 tests/control_settings.py
xvfb-run -a -s '-screen 0 920x660x24' dbus-run-session -- /usr/bin/python3 tests/control_window.py "$tmp"
