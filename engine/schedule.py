import re, subprocess
from datetime import datetime
from .core import *

def times(cfg):
    def check(day,night):
        if day==night or not all(re.fullmatch(r'(?:[01]\d|2[0-3]):[0-5]\d',x) for x in (day,night)):
            raise ValueError('时间须为不同的 HH:MM')
        return day,night
    theme=check(cfg['day'],cfg['night'])
    wall=check(cfg['wallpaper_day'],cfg['wallpaper_night']) if cfg['wallpaper_day'] or cfg['wallpaper_night'] else theme
    return theme,wall

def periods(cfg,now=None):
    theme,wall=times(cfg)
    now=now or datetime.now().strftime('%H:%M')
    def period(start,end):
        if cfg['mode']!='auto': return cfg['mode']
        return 'day' if ((start<=now<end) if start<end else (now>=start or now<end)) else 'night'
    return period(*theme),period(*wall)

def units(cfg):
    boundaries=sorted(set(sum(times(cfg),())))
    lines=''.join(f'OnCalendar=*-*-* {t}:00\n' for t in boundaries)
    script=str(ROOT/'liu.py').replace('%','%%')
    if any(x in script for x in '"\n\\$'): raise ValueError(script)
    return {'liu-os.service':f'''[Unit]
Description=LIU OS session theme
[Service]
Type=oneshot
ExecStart=/usr/bin/python3 "{script}" sync
[Install]
WantedBy=graphical-session.target
''','liu-os.timer':f'''[Unit]
Description=LIU OS local schedule
[Timer]
{lines}OnClockChange=yes
OnTimezoneChange=yes
OnStartupSec=5
Persistent=yes
AccuracySec=1s
[Install]
WantedBy=timers.target
'''}

UNITDIR=BASE.parent/'systemd/user'
def ctl(*args):
    return subprocess.run(['systemctl','--user',*args],check=True,timeout=20)

def schedule(cfg,stop=False):
    if not stop and not (ROOT/"liu.py").is_file(): raise RuntimeError("主题引擎路径不可用")
    UNITDIR.mkdir(parents=True,exist_ok=True)
    if UNITDIR.is_symlink(): raise PermissionError(UNITDIR)
    manifest=STATE/'units.json'
    old=read(manifest,{})
    if old and set(old)!=set(units(DEFAULT)): raise RuntimeError("单元清单无效")
    new={} if stop else units(cfg)
    for name in units(DEFAULT):
        f=UNITDIR/name
        if f.is_symlink() or (f.read_text() if f.exists() else None)!=old.get(name):
            raise RuntimeError('单元冲突 '+name)
    if new==old: return
    def replace(data):
        for name in units(DEFAULT):
            f=UNITDIR/name
            if name in data:
                with tempfile.NamedTemporaryFile(dir=UNITDIR,mode='w',delete=False) as t:
                    t.write(data[name])
                Path(t.name).replace(f)
            elif f.exists(): f.unlink()
        ctl('daemon-reload')
        if data:
            ctl('enable',*data)
            ctl('restart','liu-os.timer')
        write(manifest,data)
    try:
        if stop: ctl('disable','--now',*old)
        replace(new)
    except Exception:
        if not old: subprocess.run(['systemctl','--user','disable','--now',*new])
        replace(old)
        raise
