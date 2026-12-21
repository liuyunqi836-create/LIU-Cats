set -eu
test "$HOME" = "$LIU_TEST_SESSION"
[[ $HOME == /tmp/tmp.* ]]
gnome-extensions enable glass@liu-os.local
/usr/bin/python3 tests/switch.py &
app=$!
for profile in lite balanced visual; do
    /usr/bin/python3 liu.py --no-timer apply mode=night profile="$profile"
    sleep 3
    previous=$(grep -c "LIU-SWITCH " "$HOME/log" || true)
    touch "$HOME/switch"
    sleep 5
    test "$(grep -c 'LIU-SWITCH ' "$HOME/log")" -eq "$((previous+12))"
    test "$(grep 'LIU-SWITCH ' "$HOME/log" | tail -12 | grep -c 'true$')" -eq 12
    grep 'LIU-SWITCH '  "$HOME/log" |tail -12 |sed "s/^.*LIU-SWITCH /$profile /"
done
kill "$app"
gnome-extensions disable glass@liu-os.local
sleep 1
