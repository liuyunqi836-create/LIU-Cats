from . import icons
from .dock import dock
from .core import *

def palette(period,uri,options=None):
    day=period=='day'
    out={I+'/color-scheme':'default' if day else 'prefer-dark',
         I+'/gtk-theme':'Yaru-blue' if day else 'Yaru-blue-dark',
         I+'/icon-theme':'Humanity' if day else 'Humanity-Dark',
         I+'/cursor-theme':'DMZ-White' if day else 'DMZ-Black',
         B+'/picture-uri':uri,B+'/picture-uri-dark':uri,B+'/picture-options':'zoom'}
    if (icons.BASE_ICONS/icons.name(period)/'index.theme').is_file():
        out[I+'/icon-theme']=icons.name(period)
    if Gio.SettingsSchemaSource.get_default().lookup(L,True).has_key('picture-uri'):
        out[L+'/picture-uri']=uri
    out.update(dock(period,options or DEFAULT['dock']))
    return out
