"""Isolated Wayland comparison. No test probe is installed on the host."""
import os, sys, time, subprocess
from pathlib import Path
from sample041 import sample, gpu, total, pid
home=Path.home()
assert str(home)==os.environ['LIU_TEST_SESSION'] and home.parent==Path('/tmp')
def measure(label,app=None):
    ids=[pid]+([app.pid] if app else [])
    a=total()
    before=gpu()
    ticks=[sample(i)[1] for i in ids]
    start=time.monotonic()
    time.sleep(5)
    elapsed=time.monotonic()-start
    after=gpu()
    result=[sample(i) for i in ids]
    b=total()
    render=None
    if before and before.keys()==after.keys():
        render=round((sum(after.values())-sum(before.values()))/1e7/elapsed,3)
    print(label,b[0],round(100*(1-(b[3]-a[3])/(b[2]-a[2])),2),b[1],render,
          *[(pss,round(100*(cpu-old)/os.sysconf('SC_CLK_TCK')/elapsed,2))
            for (pss,cpu),old in zip(result,ticks)],flush=True)
print('stage hostMiB hostBusy% sessionProcesses shellRender% (shellPSSKiB,CPU%) (appPSSKiB,CPU%)')
measure('desktop')
cmd=['gnome-control-center','display'] if os.environ['VERSION']=='native' else [sys.executable,'control-center.py']
for i in range(3):
    start=time.monotonic_ns()//1000
    app=subprocess.Popen(cmd)
    try:
        marker=home/f'map-{app.pid}'
        for _ in range(80):
            if marker.exists() or app.poll() is not None: break
            time.sleep(.1)
        assert app.poll() is None and marker.exists(), 'no mapped window'
        print('map_ms',round((int(marker.read_text())-start)/1000,1),flush=True)
        time.sleep(2)
        measure('open'+str(i),app)
    finally:
        if app.poll() is None:
            app.terminate()
            app.wait(timeout=5)
    time.sleep(1)
measure('after')
