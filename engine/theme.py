from .design import COLORS
from .core import *

def palette(period,uri):
    day=period=='day'
    out={I+'/color-scheme':'default' if day else 'prefer-dark',
         I+'/gtk-theme':'Yaru-blue' if day else 'Yaru-blue-dark',
         I+'/icon-theme':'Humanity' if day else 'Humanity-Dark',
         I+'/cursor-theme':'DMZ-White' if day else 'DMZ-Black',
         B+'/picture-uri':uri,B+'/picture-uri-dark':uri,B+'/picture-options':'zoom'}
    if Gio.SettingsSchemaSource.get_default().lookup(L,True).has_key('picture-uri'):
        out[L+'/picture-uri']=uri
    if Gio.SettingsSchemaSource.get_default().lookup(D,True):
        out.update({D+'/background-color':COLORS[period]['dock'],
                    D+'/custom-background-color':True,D+'/transparency-mode':'FIXED',
                    D+'/dock-position':'BOTTOM',D+'/extend-height':False})
    return out
