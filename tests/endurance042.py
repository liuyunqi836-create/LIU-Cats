"""Optional in the Xvfb harness. Low-rate page churn, then verify disposal."""
import os,time,threading
from pathlib import Path
from center.app import Application, GLib
assert Path.home().parent==Path('/tmp') and os.getenv('GSETTINGS_BACKEND')=='keyfile'
app=Application()
start=time.monotonic()
pages=(0,1,3,4,5,6,0,2,0,1)
samples=[]
def visit():
    w=app.get_active_window()
    i=len(samples)
    if i==120:
        w.close()
        return False
    w.go(pages[i%len(pages)])
    pss=int(Path('/proc/self/smaps_rollup').read_text().split('Pss:')[1].split()[0])
    samples.append(pss)
    if i%10==0 or i==119:
        print('s',round(time.monotonic()-start,1),'page',w.index,'PSS_KiB',pss,
              'threads',threading.active_count(),'cache',len(w.art),flush=True)
    assert len(w.art)<=1
    return True
app.connect('activate',lambda *_:GLib.timeout_add(1000,visit))
app.run([])
assert len(samples)==120 and not any(t.is_alive() for t in app.pool._threads)
print('PASS 120 page visits and worker shutdown')
