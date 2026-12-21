import os
if os.getenv("LIU_TEST_SESSION") != os.path.expanduser("~") or not os.path.expanduser("~").startswith("/tmp/tmp."):
    raise SystemExit("run via isolated session harness")
"""Short, isolated Shell sample. PID metrics are not desktop-wide measurements."""
import os,sys,time,subprocess,json
from pathlib import Path
pid=Path('/proc')/sys.argv[1]
def ticks():
    return sum(map(int,(pid/'stat').read_text().split()[13:15]))
def measure(name):
    time.sleep(3)
    start=time.monotonic()
    cpu=ticks()
    time.sleep(8)
    fraction=(ticks()-cpu)/os.sysconf('SC_CLK_TCK')/(time.monotonic()-start)
    rss=int((pid/'status').read_text().split('VmRSS:')[1].split()[0])
    print(name,'RSS KiB',rss,'CPU %',round(100*fraction,2),flush=True)
if __name__=="__main__":
    if len(sys.argv)>2:
        measure("baseline")
        sys.exit()
    for p,mode in [('lite','static'),('balanced','static'),('visual','static'),('visual','dynamic'),('lite','static')]:
        start=time.monotonic()
        subprocess.run([sys.executable,'liu.py','--no-timer','apply','profile='+p,'wallpaper_mode='+mode,'mode=night'],check=True)
        print('apply ms',round(1000*(time.monotonic()-start)))
        measure(p+' '+mode)
