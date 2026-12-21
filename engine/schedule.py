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

MANIFEST=STATE/'units.json'
INTENT=STATE/'units.pending.json'

def check_units(old,new):
    names=set(units(DEFAULT))
    for data in (old,new):
        if data and set(data)!=names:
            raise RuntimeError('单元清单无效')
    for name in names:
        f=UNITDIR/name
        if f.is_symlink() or (f.exists() and not f.is_file()):
            raise RuntimeError('链接或非常规文件 '+name)
        live=f.read_text() if f.exists() else None
        if live not in (old.get(name),new.get(name)):
            raise RuntimeError('单元冲突 '+name)

def transition(old,new):
    check_units(old,new)
    if not new:
        existing=[name for name in old if (UNITDIR/name).exists()]
        if existing: ctl("disable","--now",*existing)
    for name in units(DEFAULT):
        f=UNITDIR/name
        check_units(old,new)
        if name not in new:
            f.unlink(missing_ok=True)
        elif f.exists() and f.read_text()==new[name]:
            continue
        else:
            with tempfile.NamedTemporaryFile(dir=UNITDIR,mode='w',delete=False) as t:
                t.write(new[name])
                t.flush()
                os.fsync(t.fileno())
            tmp=Path(t.name)
            try:
                check_units(old,new)
                if name not in old and not f.exists():
                    os.link(tmp,f)
                else:
                    tmp.replace(f)
            finally:
                tmp.unlink(missing_ok=True)
    ctl('daemon-reload')
    if new:
        ctl('enable',*new)
        ctl('restart','liu-os.timer')
    write(MANIFEST,new)

def recover_units():
    pending=read(INTENT)
    if UNITDIR.is_symlink() or UNITDIR.parent.is_symlink(): raise PermissionError(UNITDIR)
    if pending:
        tx=pending.get('tx')
        if tx and read(STATE/'last.json',{}).get('tx')==tx:
            check_units(pending['new'],pending['new'])
            INTENT.unlink()
            return
        transition(pending['new'],pending['old'])
        INTENT.unlink()

def schedule(cfg,stop=False):
    if not stop and not (ROOT/'liu.py').is_file(): raise RuntimeError('主题引擎路径不可用')
    if UNITDIR.parent.is_symlink() or UNITDIR.is_symlink(): raise PermissionError(UNITDIR)
    UNITDIR.mkdir(parents=True,exist_ok=True)
    if INTENT.exists(): raise RuntimeError('先执行 recover')
    old=read(MANIFEST,{})
    new={} if stop else units(cfg)
    check_units(old,old)
    if new==old: return
    tx=read(STATE/'pending.json',{}).get('tx')
    write(INTENT,dict(old=old,new=new,tx=tx),True)
    try:
        transition(old,new)
    except Exception:
        recover_units()
        raise
    if not tx: INTENT.unlink()
