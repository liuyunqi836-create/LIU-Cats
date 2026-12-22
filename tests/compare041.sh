#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
umask 077
export TEST_SCRIPT="$PWD/tests/sample041.py"
if ! (($#)); then set -- native 03 041; fi
for version in "$@"; do
 case "$version" in native|03|041) ;; *) exit 2;; esac
 t=$(mktemp -d)
 echo "$version $t"
 mkdir -p "$t/Desktop" "$t/.local/share/gnome-shell/extensions"
 src=$PWD
 if [[ $version == 03 ]]; then
   mkdir "$t/v03"
   git archive 5360c22 | tar -x -C "$t/v03"
   src=$t/v03
 fi
 if [[ $version != native ]]; then
   cp -r "$src/desktop/glass" "$t/.local/share/gnome-shell/extensions/glass@liu-os.local"
 fi
 env -u DRI_PRIME -u LIBGL_ALWAYS_SOFTWARE -u DISPLAY -u SESSION_MANAGER -u XDG_CONFIG_HOME -u XDG_DATA_HOME -u XDG_STATE_HOME HOME="$t" XDG_RUNTIME_DIR="$t" XDG_SESSION_TYPE=wayland WAYLAND_DISPLAY=wayland-test GDK_BACKEND=wayland PYTHONPATH="$src" VERSION="$version" dbus-run-session -- bash -eu -c '
 cd "$PYTHONPATH"
 gsettings set org.gnome.shell welcome-dialog-last-shown-version 99.0
 gsettings set org.gnome.desktop.interface enable-animations false
 gsettings set org.gnome.shell disable-user-extensions false
 if [[ $VERSION != native ]]; then
  gsettings set org.gnome.shell enabled-extensions "[\"ubuntu-dock@ubuntu.com\",\"glass@liu-os.local\"]"
  /usr/bin/python3 liu.py --no-timer apply mode=day profile=lite
 else
  gsettings set org.gnome.shell enabled-extensions "[\"ubuntu-dock@ubuntu.com\"]"
 fi
 gnome-shell --wayland --headless --virtual-monitor 1280x720 --virtual-monitor 1024x768 --wayland-display wayland-test --sm-disable >"$HOME/shell" 2>&1 &
 pid=$!
 trap "kill $pid 2>/dev/null || true" EXIT
 sleep 5
 gnome-extensions list --enabled > "$HOME/extensions"
 if [[ $VERSION != native ]]; then
   gnome-extensions info glass@liu-os.local | grep -Ei "ACTIVE|活动|激活" || exit 2
   for pass in 1 2 3; do
     /usr/bin/python3 "$TEST_SCRIPT" "$pid" >>"$HOME/sample"
   done
 else
   sleep 4
 fi
 kill -TERM "$pid"
 wait "$pid" || true
 trap - EXIT
 ' >"$t/trace" 2>&1 || { tail -10 "$t/trace"; tail -5 "$t/shell"; exit 1; }
 if test -f "$t/sample"; then cat "$t/sample"; fi
 echo "GC $(grep -ic 'sweeping phase' "$t/shell" || :) Clutter $(grep -Eic 'Clutter.*(child|parent)|already.*parent' "$t/shell" || :)"
done
