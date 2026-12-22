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
    durations=[]
    for mode in ('day','night'):
        for profile in ('lite','balanced','visual'):
            api.theme('apply','mode='+mode,'profile='+profile,'--no-timer')
            assert api.config()['profile']==profile and api.config()['mode']==mode
        api.theme('apply','profile=lite','--no-timer')
        w.load()
        yield 450
        subprocess.run(['scrot','-o',str(out/(mode+'.png'))],check=True)
        for i in range(1,7):
            t=time.monotonic()
            w.go(i)
            durations.append(round((time.monotonic()-t)*1000,1))
            yield 450
            assert w.index==i and w.box.get_first_child()
            if i==1:
                subprocess.run(['scrot','-o',str(out/(mode+'-appearance.png'))],check=True)
        w.go(0)
    print('page construction ms',durations)
    w.set_default_size(380,640)
    yield 500
    print('narrow',w.get_width(),w.get_height(),w.split.get_collapsed())
    assert w.split.get_collapsed() and w.get_width()<=400
    for i in (0,1,2,3,4,5,6):
        w.go(i)
        yield 300
        if i in (0,1,5):
            subprocess.run(['scrot','-o','-a','0,0,380,640',str(out/f'narrow-{i}.png')],check=True)
    for i in [2,3,4,2,5,6,0]:
        w.go(i)
    yield 1200
    assert not w.pending and w.index==0 and len(w.art)==1
    print('stale reads drained')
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
assert not any(t.is_alive() for t in app.pool._threads)
