#!/bin/bash
set -eu
umask 077
cd "$(dirname "$0")/.."
t=$(mktemp -d)
echo "$t"
mkdir -p "$t/Desktop" "$t/.local/share/gnome-shell/extensions" "$t/.config/liu-os"
cp -r desktop/glass "$t/.local/share/gnome-shell/extensions/glass@liu-os.local"
env -u DISPLAY -u SESSION_MANAGER -u XDG_CONFIG_HOME -u XDG_DATA_HOME -u XDG_STATE_HOME HOME="$t" XDG_RUNTIME_DIR="$t" XDG_SESSION_TYPE=wayland WAYLAND_DISPLAY=wayland-liu GDK_BACKEND=wayland LIBGL_ALWAYS_SOFTWARE=1 dbus-run-session -- bash -eu -c '
test ! -f engine/icons.py || /usr/bin/python3 liu.py icons
gsettings set org.gnome.shell enabled-extensions "[\"ubuntu-dock@ubuntu.com\",\"glass@liu-os.local\"]"
gsettings set org.gnome.shell welcome-dialog-last-shown-version 99.0
gnome-shell --wayland --headless --virtual-monitor 1280x720 --virtual-monitor 1024x768 --wayland-display wayland-liu --sm-disable >"$HOME/log" 2>&1 &
pid=$!
trap "kill $pid 2>/dev/null || true" EXIT
sleep 5
gnome-extensions info glass@liu-os.local
/usr/bin/python3 liu.py apply mode=night profile=visual --no-timer
GDK_SCALE=2 /usr/bin/python3 liu.py gui >"$HOME/gui.log" 2>&1 &
app=$!
sleep 3
kill -0 "$app"
kill "$app"
export LIU_TEST_SESSION="$HOME"
PYTHONPATH=. /usr/bin/python3 tests/gtk.py
gnome-extensions info glass@liu-os.local
' >"$t/result" 2>&1 || { tail "$t/result"; tail "$t/log"; exit 1; }
tail "$t/result"
cat "$t/gui.log"
grep -Ei 'liu-os|JS ERROR' "$t/log" || true
