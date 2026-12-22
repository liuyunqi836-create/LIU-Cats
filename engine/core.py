"""User-only settings transactions. None represents an unset user value."""
import copy, fcntl, json, os, tempfile, time
from pathlib import Path
from gi.repository import Gio, GLib

ROOT = Path(__file__).resolve().parents[1]
HOME = Path.home()
BASE = Path(os.getenv('XDG_CONFIG_HOME', HOME/'.config'))/'liu-os'
STATE = Path(os.getenv('XDG_STATE_HOME', HOME/'.local/state'))/'liu-os'
CONFIG = BASE/'settings.json'
DEFAULT = dict(version=1, dock=dict(position='BOTTOM',hide=True,multi=False), mode='auto', day='07:00', night='19:00', profile='lite',
               wallpapers={'day':'','night':''}, wallpaper_mode='static',
               wallpaper_day='', wallpaper_night='', profiles={
                   k:dict(blur=b, animations=False, radius=r, opacity=o)
                   for k,b,r,o in [('lite',False,0,95),('balanced',True,12,72),('visual',True,30,52)]})
I='org.gnome.desktop.interface'
B='org.gnome.desktop.background'
D='org.gnome.shell.extensions.dash-to-dock'
L='org.gnome.desktop.screensaver'
ALLOWED={'org.gnome.desktop.session':'idle-delay', 'org.gnome.shell':'favorite-apps', I:'gtk-theme color-scheme icon-theme cursor-theme enable-animations',
         B:'picture-uri picture-uri-dark picture-options', L:'picture-uri',
         D:'animate-show-apps background-color background-opacity custom-background-color transparency-mode dock-position extend-height dash-max-icon-size show-running show-favorites running-indicator-style dock-fixed autohide intellihide multi-monitor show-trash show-mounts'}

def init():
    if os.geteuid()==0: raise PermissionError('拒绝 root')
    os.umask(0o077)
    for d in (BASE,STATE):
        d.mkdir(parents=True,exist_ok=True)
        if d.is_symlink() or d.stat().st_uid!=os.getuid() or d.stat().st_mode & 0o022:
            raise PermissionError(d)
    lock=open(STATE/'lock','a')
    fcntl.flock(lock,fcntl.LOCK_EX)
    return lock

def read(p, default=None):
    if p.is_symlink(): raise PermissionError(p)
    return json.loads(p.read_text()) if p.exists() else copy.deepcopy(default)

def durable(directory):
    fd=os.open(directory,os.O_DIRECTORY)
    try: os.fsync(fd)
    finally: os.close(fd)

def write(p,data,exclusive=False):
    if p.is_symlink(): raise PermissionError(p)
    with tempfile.NamedTemporaryFile(dir=p.parent,mode='w',delete=False) as f:
        json.dump(data,f,indent=2,ensure_ascii=False,allow_nan=False)
        f.flush()
        os.fsync(f.fileno())
    tmp=Path(f.name)
    try:
        if exclusive: os.link(tmp,p)
        else: tmp.replace(p)
        durable(p.parent)
    finally: tmp.unlink(missing_ok=True)

def setting(name):
    schema,key=name.split('/')
    if key not in ALLOWED[schema].split(): raise ValueError(name)
    source=Gio.SettingsSchemaSource.get_default().lookup(schema,True)
    if not source or not source.has_key(key): raise ValueError(name)
    return Gio.Settings.new(schema),key

def current(keys):
    values={}
    for name in keys:
        s,k=setting(name)
        v=s.get_user_value(k)
        values[name]=None if v is None else v.unpack()
    return values

def put(name,value):
    s,k=setting(name)
    if not s.is_writable(k): raise PermissionError(name)
    if value is None: s.reset(k)
    else:
        v=GLib.Variant(s.get_value(k).get_type_string(),value)
        if not s.set_value(k,v): raise ValueError(name)
    Gio.Settings.sync()
    if current([name])[name]!=value: raise RuntimeError(name)

def recover():
    """Undo only values still equal to this operation's intended writes."""
    journal=STATE/'pending.json'
    record=read(journal)
    if record is None:
        return []
    before,after=record['before'],record['after']
    conflicts=[]
    for key,value in reversed(list(before['values'].items())):
        live=current([key])[key]
        if live==value:
            continue
        if live!=after['values'][key]:
            conflicts.append(key)
            continue
        put(key,value)
    old=before['config']
    live=read(CONFIG)
    if live!=old:
        if live!=after['config']:
            conflicts.append('settings.json')
        elif old is None:
            CONFIG.unlink()
        else:
            write(CONFIG,old)
    if conflicts:
        print('保留外部修改',conflicts)
    journal.rename(STATE/f'failed-{time.time_ns()}.json')
    return conflicts


def transaction(cfg,target,hook=lambda:None):
    before=current(target)
    old=read(CONFIG)
    snap=dict(config=old,values=before)
    original=STATE/'original.json'
    journal=STATE/'pending.json'
    if read(journal) is not None:
        raise RuntimeError('存在未完成事务，请运行 liu.py recover')
    if not original.exists():
        write(original,snap,True)
    record=dict(tx=time.time_ns(),before=snap,after=dict(config=cfg,values=target))
    write(journal,record,True)
    try:
        for key,value in target.items():
            if before[key]!=value:
                if current([key])[key]!=before[key]:
                    raise RuntimeError('外部修改 '+key)
                put(key,value)
        if read(CONFIG)!=old:
            raise RuntimeError('配置已被外部修改')
        if cfg!=old:
            write(CONFIG,cfg)
        hook()
    except Exception:
        recover()
        raise
    journal.replace(STATE/'last.json')
    durable(STATE)
    intent=STATE/'units.pending.json'
    if read(intent,{}).get('tx')==record['tx']:
        intent.unlink()
        durable(STATE)
