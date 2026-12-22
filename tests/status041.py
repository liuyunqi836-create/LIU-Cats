"""Read-only desktop probes. No credentials, addresses or SSIDs in output."""
import gi
gi.require_version('GdkPixbuf','2.0')
from gi.repository import Gio,GdkPixbuf
from center import backend as api

def check(label,probe):
    try:
        print(label,probe())
    except Exception as exc:
        print(label,'UNAVAILABLE',type(exc).__name__)


def audio(kind):
    default,devices=api.audio(kind)
    return len(devices),any(item['name']==default for item in devices)


def lock():
    settings=Gio.Settings.new('org.gnome.desktop.screensaver')
    uri=settings.get_string('picture-uri')
    path=Gio.File.new_for_uri(uri).get_path()
    return dict(enabled=settings.get_boolean('lock-enabled'),
                dimensions=GdkPixbuf.Pixbuf.get_file_info(path)[1:],
                twin_cat=any(api.Path(path).read_bytes()==(api.ROOT/(p+'.png')).read_bytes()
                             for p in ('day','night')))


def gdm():
    resource=Gio.Resource.load('/usr/share/gnome-shell/gdm-theme.gresource')
    prefix='/org/gnome/shell/theme/'
    def read(name):
        return resource.lookup_data(prefix+name,0).get_data()
    css=read('gdm.css')
    result={}
    for name in ['liu-card.svg','liu-cats.png']:
        data=read(name)
        loader=GdkPixbuf.PixbufLoader()
        loader.set_size(160,90)
        loader.write(data)
        loader.close()
        result[name]=(name.encode() in css,loader.get_pixbuf() is not None)
    return result


check('network',api.network)
check('wifi networks',lambda:len(api.wifi()))
check('BlueZ',lambda:[value for key,value in api.bluetooth()])
check('display',lambda:[detail for _,detail in api.display()])
check('sinks/default present',lambda:audio('sink'))
check('sources/default present',lambda:audio('source'))
check('UPower',api.battery)
check('lock',lock)
check('GDM css/decoded',gdm)
