#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
echo "$tmp"
mkdir "$tmp/Desktop"
unset DISPLAY XDG_CONFIG_HOME XDG_DATA_HOME XDG_STATE_HOME SESSION_MANAGER
export HOME="$tmp" XDG_RUNTIME_DIR="$tmp" LIU_TEST_SESSION="$tmp" XDG_SESSION_TYPE=wayland WAYLAND_DISPLAY=wayland-acceptance GDK_BACKEND=wayland PYTHONPATH=.
dbus-run-session -- bash -eu -c '
gnome-shell --wayland --headless --virtual-monitor 1920x1080 --virtual-monitor 1280x720 --wayland-display wayland-acceptance --sm-disable >"$HOME/shell" 2>&1 &
pid=$!
trap "kill $pid 2>/dev/null || true" EXIT
sleep 5
/usr/bin/python3 tests/display042.py
' 2>"$tmp/errors" || { tail -12 "$tmp/errors"; exit 1; }
