set -eu
[[ ${LIU_TEST_SESSION:-} == "$HOME" && $HOME == /tmp/tmp.* ]] || exit 2
/usr/bin/python3 liu.py apply mode=day profile=lite --no-timer
/usr/bin/python3 liu.py gui >"$HOME/gui.log" 2>&1 &
app=$!
sleep 3
cat "$HOME/gui.log"
kill -0 "$app"
/usr/bin/python3 - <<'PY'
import gi,os
gi.require_version("Gdk","3.0")
from gi.repository import Gdk
w=Gdk.get_default_root_window()
Gdk.pixbuf_get_from_window(w,0,0,w.get_width(),w.get_height()).savev(os.environ['HOME']+'/day.png','png',[],[])
PY
kill "$app"
/usr/bin/python3 liu.py apply mode=night profile=balanced --no-timer
/usr/bin/python3 liu.py gui >>"$HOME/gui.log" 2>&1 &
app=$!
sleep 3
/usr/bin/python3 - <<'PY'
import gi,os
gi.require_version("Gdk","3.0")
from gi.repository import Gdk
w=Gdk.get_default_root_window()
Gdk.pixbuf_get_from_window(w,0,0,w.get_width(),w.get_height()).savev(os.environ['HOME']+'/night.png','png',[],[])
PY
kill "$app"
/usr/bin/python3 liu.py --no-timer add day day.png
/usr/bin/python3 liu.py --no-timer apply mode=auto profile=visual wallpaper_mode=static
gnome-extensions disable glass@liu-os.local
sleep 1
gnome-extensions enable glass@liu-os.local
sleep 2
gnome-extensions info glass@liu-os.local |grep ACTIVE
capture(){
/usr/bin/python3 - "$1" <<'PY'
import gi,os,sys
gi.require_version("Gdk","3.0")
from gi.repository import Gdk
w=Gdk.get_default_root_window()
Gdk.pixbuf_get_from_window(w,0,0,w.get_width(),w.get_height()).savev(os.environ['HOME']+'/'+sys.argv[1]+'.png','png',[],[])
PY
}
notify-send -t 6000 'LIU OS' '通知样式检查'
sleep 1
capture notification
xdotool mousemove 1565 15 click 1
sleep 1
capture menu
xdotool key Escape
/usr/bin/python3 liu.py --no-timer apply mode=day profile=lite
sleep 2
capture desktop
xdotool mousemove 40 15 click 1
sleep 1
capture brand
xdotool key Escape
# Fixed geometry only inside tests/session.sh Xvfb (1600x900).
test "$XDG_SESSION_TYPE" = x11
test "$(xdotool getdisplaygeometry)" = "1600 900"
start=$(date +%s%3N)
xdotool mousemove 680 867 click 1
for i in {1..60}; do
  title=$(xdotool getactivewindow getwindowname 2>/dev/null || true)
  if [[ $title == Home* || $title == 主目录* ]]; then
    echo "Dock to Nautilus focus ms $(( $(date +%s%3N)-start ))"
    break
  fi
  sleep .05
done
sleep 1
capture launch
echo "Dock active $title"
if [[ $title == Home* || $title == 主目录* ]]; then
    xdotool key alt+F4
    sleep 1
else
    echo "未检测到文件窗口" >&2
    exit 1
fi
mkdir -p "$HOME/Documents/LIU" "$HOME/Documents/Archive"
cd "$HOME/Documents"
printf 'LIU OS\n' > LIU/receipt.txt
gio copy LIU/receipt.txt LIU/copy.txt
gio move LIU/copy.txt Archive/moved.txt
cmp LIU/receipt.txt Archive/moved.txt
gio list Archive |grep moved.txt
gio remove Archive/moved.txt
test ! -e Archive/moved.txt
echo 'GIO copy move list delete PASS'
nautilus --new-window "$HOME/Documents" >"$HOME/files.log" 2>&1 &
sleep 3
xdotool getactivewindow getwindowname | grep -E "Documents|文档"
capture files
xdotool key Ctrl+f
xdotool type receipt
sleep 3
capture search
xdotool key Escape
# Exercise switching to the running Files window from a second GTK app.
cd - >/dev/null
/usr/bin/python3 liu.py --no-timer gui >"$HOME/second-gui.log" 2>&1 &
gui=$!
sleep 3
xdotool getactivewindow getwindowname | grep 'LIU OS'
xdotool mousemove 650 865 click 1
sleep 1
xdotool getactivewindow getwindowname | grep -E "Documents|文档"
capture switched
kill "$gui"
