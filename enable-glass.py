from gi.repository import Gio
s=Gio.Settings.new('org.gnome.shell')
uuid='liu-glass@liu.local'
names=list(s.get_strv('enabled-extensions'))
if uuid not in names:
    if not s.set_strv('enabled-extensions',names+[uuid]): raise RuntimeError('GNOME settings locked')
Gio.Settings.sync()
print(s.get_strv('enabled-extensions'))
