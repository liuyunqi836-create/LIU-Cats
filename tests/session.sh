#!/bin/bash
set -eu
umask 077
cd "$(dirname "$0")/.."
t=$(mktemp -d)
echo "$t"
mkdir -p "$t/Desktop" "$t/.local/share/gnome-shell/extensions" "$t/.config/liu-os"
cp -r desktop/glass "$t/.local/share/gnome-shell/extensions/glass@liu-os.local"
if [[ ${LIU_XBENCH:-0} == 1 ]]; then
 export BASELINE=1
 cp -r tests/probe "$t/.local/share/gnome-shell/extensions/probe@liu.local"
fi
env -u WAYLAND_DISPLAY -u SESSION_MANAGER -u XDG_CONFIG_HOME -u XDG_DATA_HOME -u XDG_STATE_HOME HOME="$t" XDG_RUNTIME_DIR="$t" XDG_SESSION_TYPE=x11 GDK_BACKEND=x11 LIBGL_ALWAYS_SOFTWARE=1 xvfb-run -a -s '-screen 0 1600x900x24' dbus-run-session -- bash -eu -c '
test ! -f engine/icons.py || /usr/bin/python3 liu.py icons
if [[ ${BASELINE:-0} != 1 ]]; then
PYTHONPATH=. /usr/bin/python3 -c "from engine.profiles import *; lock=init(); c=dict(DEFAULT,profile=\"balanced\"); transaction(c,plan(c))"
gsettings set org.gnome.shell enabled-extensions "[\"ubuntu-dock@ubuntu.com\",\"glass@liu-os.local\"]"
else
 gsettings set org.gnome.shell enabled-extensions "[\"ubuntu-dock@ubuntu.com\"]"
fi
gsettings set org.gnome.shell welcome-dialog-last-shown-version 99.0
if [[ ${LIU_XBENCH:-0} == 1 ]]; then
 gsettings set org.gnome.shell enabled-extensions "[\"ubuntu-dock@ubuntu.com\",\"probe@liu.local\"]"
fi
export LIU_TEST_SESSION="$HOME"
gnome-shell --x11 --sm-disable >"$HOME/log" 2>&1 &
export pid=$!
trap "kill $pid 2>/dev/null || true" EXIT
sleep 5
if [[ ${LIU_XBENCH:-0} == 1 ]]; then
 /usr/bin/python3 -u tests/bench.py "$pid" >"$HOME/bench"
 cat "$HOME/bench"
 exit
fi
if [[ ${BASELINE:-0} == 1 ]]; then
 /usr/bin/python3 tests/perf.py "$pid" baseline
 exit 0
fi
gnome-extensions info glass@liu-os.local
if [[ ${PAIRS:-0} == 1 ]]; then PYTHONPATH=. /usr/bin/python3 tests/pairs.py "$pid"; exit 0; fi
if test -f tests/display.sh; then bash tests/display.sh; fi
' >"$t/result" 2>&1 || { tail "$t/result"; tail "$t/log"; exit 1; }
tail "$t/result"
grep -iE 'liu-os|JS ERROR' "$t/log" || true
