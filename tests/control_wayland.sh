#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
echo "$tmp"
unset DISPLAY SESSION_MANAGER XDG_CONFIG_HOME XDG_DATA_HOME XDG_STATE_HOME
export HOME="$tmp" XDG_RUNTIME_DIR="$tmp" XDG_SESSION_TYPE=wayland GDK_BACKEND=wayland WAYLAND_DISPLAY=wayland-liu04 LIBGL_ALWAYS_SOFTWARE=1
dbus-run-session -- bash -eu -c '
gnome-shell --wayland --headless --virtual-monitor 1280x720 --virtual-monitor 1024x768 --wayland-display wayland-liu04 --sm-disable >"$HOME/log" 2>&1 &
pid=$!
trap "kill $pid 2>/dev/null || true" EXIT
sleep 5
/usr/bin/python3 - <<"PY"
from center.backend import display
data=display()
print(data)
assert len(data)==2 and any("1280 × 720" in desc for _,desc in data)
from center.app import Application, GLib
app=Application()
seen=[]
def check():
    w=app.get_active_window()
    w.go(3)
    seen.append(w.get_mapped())
    GLib.timeout_add(1000,lambda: w.close())
app.connect("activate",lambda *_:GLib.timeout_add(700,check))
app.run([])
assert seen==[True]
print("PASS Wayland")
PY
' >"$tmp/result" 2>&1 || { tail "$tmp/result"; exit 1; }
grep -E 'PASS|主屏' "$tmp/result"
