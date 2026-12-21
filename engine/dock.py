"""Ubuntu Dock owns launch, drag, running indicators and monitor hotplug."""
from .core import D, Gio
from .design import ICON, COLORS

FAVORITES='org.gnome.shell/favorite-apps'
APPS=(('org.gnome.Nautilus',), ('firefox_firefox','firefox','google-chrome','chromium_chromium'),
      ('org.gnome.Terminal','org.gnome.Console','org.gnome.Ptyxis','xfce4-terminal','debian-xterm'),
      ('org.gnome.Settings',))

def defaults():
    names=[]
    for group in APPS:
        for stem in group:
            name=stem+'.desktop'
            try:
                app=Gio.DesktopAppInfo.new(name)
            except TypeError:
                continue
            if app:
                names.append(name)
                break
    return names

def dock(period, cfg):
    schema=Gio.SettingsSchemaSource.get_default().lookup(D,True)
    if not schema:
        return {}
    values={'background-color':COLORS[period]['dock'],'custom-background-color':True,
            'transparency-mode':'FIXED','extend-height':False,'dash-max-icon-size':ICON,
            'show-mounts':False,'show-trash':False,'show-running':True,'show-favorites':True,'running-indicator-style':'DOTS',
            'dock-fixed':not cfg['hide'],'autohide':cfg['hide'],'intellihide':cfg['hide'],
            'multi-monitor':cfg['multi'],'dock-position':cfg['position']}
    out={D+'/'+k:v for k,v in values.items() if schema.has_key(k)}
    # Explicit user lists (including intentionally empty ones) take precedence.
    settings=Gio.Settings.new('org.gnome.shell')
    pins=settings.get_user_value('favorite-apps')
    if pins is None:
        names=defaults()
        if names: out[FAVORITES]=names
    else:
        out[FAVORITES]=pins.unpack()
    return out
