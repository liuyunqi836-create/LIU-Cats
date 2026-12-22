"""Temporary Mutter display changes in the test compositor only."""
import os,time
from pathlib import Path
from gi.repository import Gio,GLib
from center.backend import display

home=Path.home()
if not (home.parent==Path('/tmp') and os.getenv('LIU_TEST_SESSION')==str(home) and
        os.getenv('WAYLAND_DISPLAY')=='wayland-acceptance'):
    raise SystemExit('Requires isolated session')
bus=Gio.bus_get_sync(Gio.BusType.SESSION,None)
dest='org.gnome.Mutter.DisplayConfig'
def call(method,params=None):
    return bus.call_sync(dest,'/org/gnome/Mutter/DisplayConfig',dest,method,params,None,0,4000,None).unpack()

def state():
    serial,monitors,logical,_=call('GetCurrentState')
    assert len(monitors)==2 and all(m[0][0].startswith('Meta-') for m in monitors)
    return serial,monitors,logical

serial,monitors,logical=state()
assert len(logical)==2
modes={m[0][0]:next(mode for mode in m[1] if mode[-1].get('is-current')) for m in monitors}
start=[(x,y,scale,rot,primary,[(s[0],modes[s[0]][0],{}) for s in specs])
       for x,y,scale,rot,primary,specs,_ in logical]
print('initial', display(),flush=True)
print('mode counts/scales',[(len(m[1]),modes[m[0][0]][5]) for m in monitors])
def apply(layout):
    serial=state()[0]
    call('ApplyMonitorsConfig',GLib.Variant('(uua(iiduba(ssa{sv}))a{sv})',(serial,1,layout,{})))
    time.sleep(.6)
    actual=state()[2]
    assert sorted((x,y,round(scale,2),primary,specs[0][0]) for x,y,scale,_,primary,specs,_ in actual)==sorted(
        (x,y,round(scale,2),primary,specs[0][0]) for x,y,scale,_,primary,specs in layout)
    print('readback',display(),flush=True)

try:
    apply([(x,y,s,r,not p,m) for x,y,s,r,p,m in start])
    apply([(0,0,start[0][2],0,True,start[0][5])])
    apply(start)
    options=[s for s in modes[start[0][5][0][0]][5] if s!=start[0][2]]
    if options:
        apply([(0,0,options[0],0,True,start[0][5])])
    else: print('no alternate scale')
finally:
    apply(start)
