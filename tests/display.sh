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
