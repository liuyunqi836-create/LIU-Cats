import os,sys,time,subprocess,re
from pathlib import Path
home=Path.home()
assert str(home)==os.environ['LIU_TEST_SESSION'] and str(home).startswith('/tmp/tmp.')
pid=Path('/proc')/sys.argv[1]
def snap():
    gpu={}
    for f in (pid/'fdinfo').glob('*'):
        try: t=f.read_text()
        except OSError: continue
        m=re.search(r'drm-engine-render:\s+(\d+)',t)
        if m:gpu[re.search(r'drm-client-id:\s+(\d+)',t)[1]]=int(m[1])
    if os.getenv('LIU_XBENCH')!='1': assert gpu
    cpu=list(map(int,Path('/proc/stat').read_text().splitlines()[0].split()[1:9]))
    return time.monotonic(),sum(map(int,(pid/'stat').read_text().split()[13:15])),sum(cpu),sum(cpu[3:5]),sum(gpu.values())
def measure(label,duration):
    a=snap()
    time.sleep(duration)
    dt,c,total,idle,g=[y-x for x,y in zip(a,snap())]
    m=(pid/'smaps_rollup').read_text()
    def kb(k):return int(m.split(k+':')[1].split()[0])
    ram=Path('/proc/meminfo').read_text()
    used=int(ram.split()[1])-int(ram.split('MemAvailable:')[1].split()[0])
    print(label,*[round(v,2) for v in (a[0],dt,used/1024,kb('Rss')/1024,kb('Pss')/1024,100*c/os.sysconf('SC_CLK_TCK')/dt,100*(1-idle/total),g/1e7/dt if not os.getenv('LIU_XBENCH') else float('nan'))],len(list(Path('/proc').glob('[0-9]*'))))
def cli(*args):
    subprocess.run([sys.executable,'liu.py','--no-timer',*args],check=True,stdout=subprocess.DEVNULL)
def shot(): (home/'capture').touch()
print('name start_s duration_s hostMiB rssMiB pssMiB shellCPU hostCPU render hostProcesses')
def sample(label):
    shot()
    time.sleep(4)
    measure(label,10)
    (home/'redraw').touch()
    measure(label+"-redraw",3)
    (home/'redraw').unlink()
    time.sleep(1)
if os.getenv('LIU_LITE_PAIR')=='1':
    measure('before',6)
    subprocess.run(['gnome-extensions','enable','glass@liu-os.local'],check=True)
    cli('apply','profile=lite','mode=night','wallpaper_mode=static')
    time.sleep(6)
    measure('lite',10)
    subprocess.run(['gnome-extensions','disable','glass@liu-os.local'],check=True)
    time.sleep(3)
    measure('no-extension',5)
    sys.exit(0)
sample('baseline')
def ext(action):
    subprocess.run(['gnome-extensions',action,'glass@liu-os.local'],check=True)
ext('enable')
for p in ('lite','balanced','visual'):
    cli('apply','profile='+p,'mode=night','wallpaper_mode=static')
    sample(p)
cli('add','day','day.png')
cli('apply','profile=balanced','mode=day')
time.sleep(3)
app=subprocess.Popen([sys.executable,'liu.py','--no-timer','gui'])
try:
    time.sleep(4)
    assert app.poll() is None
    shot()
    time.sleep(4)
finally:
    app.terminate()
    app.wait()
cli('apply','mode=auto')
for i in range(10):
    ext('disable')
    time.sleep(1)
    ext('enable')
    time.sleep(1)
    assert 'ACTIVE' in subprocess.check_output(['gnome-extensions','info','glass@liu-os.local'],text=True)
    print('cycle',i+1,'ACTIVE')
subprocess.run(['gnome-extensions','info','glass@liu-os.local'],check=True)
