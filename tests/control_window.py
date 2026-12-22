"""Run under an isolated X server only. Screenshots contain no device names."""
import os, sys, subprocess, time
from pathlib import Path
from center.app import Application, GLib, Gtk
from center import backend as api

assert os.environ['HOME'].startswith('/tmp/') and os.environ['GSETTINGS_BACKEND']=='keyfile'
out = Path(sys.argv[1])
api.theme("icons")
app = Application()
start = time.monotonic()
errors = []
def fail(*args):
    errors.append(args)
    sys.__excepthook__(*args)
    app.quit()
sys.excepthook = fail

def visit():
    w = app.get_active_window()
    assert not Gtk.Settings.get_default().get_property('gtk-enable-animations')
    print('mapped', w.get_mapped(), round((time.monotonic()-start)*1000),'ms')
    for mode in ('day','night'):
        for profile in ('lite','balanced','visual'):
            api.theme('apply','mode='+mode,'profile='+profile,'--no-timer')
            assert api.config()['profile']==profile and api.config()['mode']==mode
        api.theme('apply','profile=lite','--no-timer')
        w.load()
        yield 450
        subprocess.run(['scrot','-o',str(out/(mode+'.png'))],check=True)
        for i in range(1,7):
            w.go(i)
            yield 450
            assert w.index==i and w.box.get_first_child()
            if i==1:
                subprocess.run(['scrot','-o',str(out/(mode+'-appearance.png'))],check=True)
        w.go(0)
    yield 1200
    print('\n'.join(x for x in Path('/proc/self/smaps_rollup').read_text().splitlines()
                    if x.startswith(('Rss:','Pss:'))))
    t,cpu = time.monotonic(),time.process_time()
    yield 3000
    print('idle CPU %',round(100*(time.process_time()-cpu)/(time.monotonic()-t),2))
    w.close()

steps=visit()
def advance():
    delay=next(steps,None)
    if delay:
        GLib.timeout_add(delay,advance)
app.connect('activate',lambda *_:GLib.timeout_add(250,advance))
app.run([])
assert not errors
