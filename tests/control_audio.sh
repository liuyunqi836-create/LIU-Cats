#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
echo "$tmp"
unset PIPEWIRE_REMOTE XDG_CONFIG_HOME XDG_DATA_HOME XDG_STATE_HOME
export HOME="$tmp" XDG_RUNTIME_DIR="$tmp" PIPEWIRE_RUNTIME_DIR="$tmp" PULSE_SERVER="unix:$tmp/pulse/native"
dbus-run-session -- bash -eu -c '
pipewire >"$HOME/pw" 2>&1 & pw=$!
wireplumber >"$HOME/wp" 2>&1 & wp=$!
pipewire-pulse >"$HOME/pulse-log" 2>&1 & pulse=$!
trap "kill $pulse $wp $pw 2>/dev/null || true" EXIT
sleep 2
for name in liuOne liuTwo; do
 pactl load-module module-null-sink sink_name="$name"
done
sleep 1
for name in liuOne liuTwo; do
 pactl load-module module-remap-source master="$name.monitor" source_name="${name}Mic"
done
sleep 1
pactl list short sources | grep liu
/usr/bin/python3 - <<"PY"
from center.backend import audio,sound
for kind,suffix in [("sink",""),("source","Mic")]:
    for name in ("liuOne","liuTwo"):
        device=name+suffix
        sound(kind,device,"default",None)
        sound(kind,device,"volume",35)
        sound(kind,device,"mute",True)
        sound(kind,device,"mute",False)
        print("PASS",kind,device,"35% mute/unmute")
PY
'
