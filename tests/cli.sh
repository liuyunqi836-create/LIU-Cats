#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
export HOME=$(mktemp -d)
export GSETTINGS_BACKEND=keyfile XDG_CONFIG_HOME=$HOME/config XDG_STATE_HOME=$HOME/state
run(){ /usr/bin/python3 liu.py --no-timer "$@"; }
run apply mode=day
run backup "$HOME/save"
run export "$HOME/out"
run apply mode=night profile=visual
run restore "$HOME/save"
test "$(gsettings get org.gnome.desktop.interface color-scheme)" = "'default'"
run import "$HOME/out"
run reset
run original
run original
test ! -e "$XDG_CONFIG_HOME/liu-os/settings.json"
run apply mode=night
gsettings set org.gnome.desktop.interface color-scheme default
run apply profile=balanced
test "$(gsettings get org.gnome.desktop.interface color-scheme)" = "'default'"
if run apply day=99:00; then exit 1; fi
run original
run original
test "$(gsettings get org.gnome.desktop.interface color-scheme)" = "'default'"
run apply mode=day
cfg=$HOME/config/liu-os/settings.json
sed -i 's/07:00/08:30/g' "$cfg"
before=$(sha256sum "$cfg")
if run original; then exit 1; fi
if run restore "$HOME/save"; then exit 1; fi
test "$before" = "$(sha256sum "$cfg")"
echo "External settings.json preserved: $before" |cut -c1-98
