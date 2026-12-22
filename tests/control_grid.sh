#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
echo "$tmp"
unset WAYLAND_DISPLAY SESSION_MANAGER XDG_CONFIG_HOME XDG_DATA_HOME XDG_STATE_HOME
export HOME="$tmp" XDG_RUNTIME_DIR="$tmp" XDG_SESSION_TYPE=x11 GDK_BACKEND=x11 LIBGL_ALWAYS_SOFTWARE=1
xvfb-run -a -s '-screen 0 1280x720x24' dbus-run-session -- bash -eu -c '
gsettings set org.gnome.shell enabled-extensions "[\"ubuntu-dock@ubuntu.com\"]"
gsettings set org.gnome.shell welcome-dialog-last-shown-version 99.0
gsettings set org.gnome.shell favorite-apps "[]"
gsettings set org.gnome.desktop.interface enable-animations false
d=org.gnome.shell.extensions.dash-to-dock
for item in "extend-height false" "dock-fixed true" "dock-position BOTTOM" "show-trash false" "show-mounts false" "animate-show-apps true"; do
 gsettings set "$d" $item
done
gnome-shell --x11 --sm-disable >"$HOME/log" 2>&1 &
pid=$!
trap "kill $pid 2>/dev/null || true" EXIT
sleep 5
xdotool key Escape
sleep 1
for stage in before open closed; do
 if test "$stage" != before; then xdotool mousemove 640 680 click 1; sleep 1; fi
 scrot "$HOME/$stage.png"
 echo "$stage $(gdbus call --session --dest org.gnome.Shell --object-path /org/gnome/Shell --method org.freedesktop.DBus.Properties.Get org.gnome.Shell OverviewActive)"
done
' >"$tmp/trace" 2>&1
tail -5 "$tmp/trace"
grep -q 'open (<true>,)' "$tmp/trace"
grep -q 'closed (<false>,)' "$tmp/trace"
! grep -q 'ANIMATION_TIME.*read-only' "$tmp/log"
