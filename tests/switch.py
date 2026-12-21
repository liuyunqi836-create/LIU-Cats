"""Two real GTK4 windows for the isolated compositor focus test."""
import os, gi
from pathlib import Path
assert str(Path.home())==os.environ['LIU_TEST_SESSION'] and str(Path.home()).startswith('/tmp/tmp.')
gi.require_version('Gtk','4.0')
from gi.repository import Gtk, GLib
windows=[]
for title in ('LIU probe A','LIU probe B'):
    window=Gtk.Window(title=title,default_width=520,default_height=320)
    window.set_child(Gtk.Label(label=title))
    windows.append(window)
    window.present()
GLib.MainLoop().run()
