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
test ! -e "$XDG_CONFIG_HOME/liu-os/settings.json"
