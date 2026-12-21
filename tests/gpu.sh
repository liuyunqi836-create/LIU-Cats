#!/bin/bash
set -eu
umask 077
cd "$(dirname "$0")/.."
t=$(mktemp -d)
echo "$t"
mkdir -p "$t/Desktop" "$t/.local/share/gnome-shell/extensions" "$t/.config/liu-os"
cp -r desktop/glass "$t/.local/share/gnome-shell/extensions/glass@liu-os.local"
cp -r tests/probe "$t/.local/share/gnome-shell/extensions/probe@liu.local"
export LIU_TEST_SESSION="$t"
env -u DISPLAY -u SESSION_MANAGER -u XDG_CONFIG_HOME -u XDG_DATA_HOME -u XDG_STATE_HOME HOME="$t" XDG_RUNTIME_DIR="$t" XDG_SESSION_TYPE=wayland WAYLAND_DISPLAY=wayland-liu GDK_BACKEND=wayland DRI_PRIME=0 dbus-run-session -- bash -eu -c '
test ! -f engine/icons.py || /usr/bin/python3 liu.py icons
gsettings set org.gnome.shell enabled-extensions "[\"ubuntu-dock@ubuntu.com\",\"probe@liu.local\"]"
gsettings set org.gnome.shell welcome-dialog-last-shown-version 99.0
start=$(cut -d" " -f1 /proc/uptime)
gnome-shell --wayland --headless --virtual-monitor 1280x720 --virtual-monitor 1024x768 --wayland-display wayland-liu --sm-disable >"$HOME/log" 2>&1 &
pid=$!
trap "kill $pid 2>/dev/null || true" EXIT
for i in {1..100}; do if gnome-extensions info probe@liu.local 2>/dev/null |grep -q ACTIVE; then break; fi; sleep 0.1; done
echo "startup $start $(cut -d" " -f1 /proc/uptime)" >"$HOME/startup"
sleep 3
gnome-extensions info probe@liu.local
if [[ ${SWITCH_TEST:-0} == 1 ]]; then
 bash tests/switch.sh >"$HOME/bench"
else
 /usr/bin/python3 -u tests/bench.py "$pid" >"$HOME/bench"
fi
' >"$t/result" 2>&1 || { tail "$t/result"; tail "$t/log"; exit 1; }
cat "$t/bench"
