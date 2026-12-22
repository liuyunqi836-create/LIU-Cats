import os,sys,time,re
from pathlib import Path
assert os.environ['HOME'].startswith('/tmp/tmp.')
pid=int(sys.argv[1])
def sample(p):
    proc=Path('/proc')/str(p)
    stat=(proc/'stat').read_text().split()
    pss=next(int(s.split()[1]) for s in (proc/'smaps_rollup').read_text().splitlines() if s.startswith('Pss:'))
    return pss,int(stat[13])+int(stat[14])
def gpu():
    clients={}
    for f in (Path('/proc')/str(pid)/'fdinfo').glob('*'):
        try:
            text=f.read_text()
        except OSError:
            continue
        client=re.search(r'drm-client-id:\s+(\d+)',text)
        ns=re.search(r'drm-engine-render:\s+(\d+) ns',text)
        if client and ns:
            clients[client[1]]=int(ns[1])
    return clients


def total():
    mem={s.split(':')[0]:int(s.split()[1]) for s in Path('/proc/meminfo').read_text().splitlines() if s.startswith(('MemTotal:','MemAvailable:'))}
    procs=0
    for p in Path('/proc').glob('[0-9]*/environ'):
        try:
            procs+=int(b'HOME='+os.fsencode(os.environ['HOME']) in p.read_bytes().split(b'\0'))
        except OSError:
            continue
    ticks=list(map(int,Path('/proc/stat').read_text().splitlines()[0].split()[1:9]))
    return (mem['MemTotal']-mem['MemAvailable'])//1024,procs,sum(ticks),ticks[3]+ticks[4]
def measure(label):
    a=total()
    gpu_before=gpu()
    start=time.monotonic()
    ids=[pid,os.getpid()]
    c=[sample(p)[1] for p in ids]
    if label=="desktop": time.sleep(3)
    else:
        loop=GLib.MainLoop()
        GLib.timeout_add(3000,loop.quit)
        loop.run()
    stats=[sample(p) for p in ids]
    elapsed=time.monotonic()-start
    gpu_after=gpu()
    render='N/A'
    if gpu_before and gpu_before.keys()==gpu_after.keys():
        render=round((sum(gpu_after.values())-sum(gpu_before.values()))/1e7/elapsed,3)
    b=total()
    print(label,'memMiB',b[0],'processes',b[1],'ShellRender%',render,'hostBusy%',round(100*(1-(b[3]-a[3])/(b[2]-a[2])),2),
          'shell+probe/app (PSS KiB, CPU %)',[(pss,round(100*(ticks-old)/os.sysconf('SC_CLK_TCK')/elapsed,2)) for (pss,ticks),old in zip(stats,c)])
if __name__ == '__main__':
    measure('desktop')
    start=time.monotonic()
    if os.environ['VERSION']=='03':
        from engine.ui import Window,Adw
        from gi.repository import GLib
        app=Adw.Application(application_id='local.liuos.Theme')
        app.no_timer=True
    else:
        from center.app import Application,Window,GLib
        app=Application()
    def activate(app):
        win=Window(app)
        win.connect('map',lambda *_:print('map_ms',round((time.monotonic()-start)*1000)))
        win.present()
        def idle():
            measure('window')
            win.close()
        GLib.timeout_add(1500,idle)
    app.connect('activate',activate)
    app.run([])
