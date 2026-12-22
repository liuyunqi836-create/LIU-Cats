"""Sanitized boot evidence. No raw journal messages, network addresses or user paths."""
import os,pwd,json,re,subprocess
from pathlib import Path
from datetime import datetime
from gi.repository import Gio
from engine.profiles import CONFIG,read,validate,periods
from engine.schedule import MANIFEST,check_units

def command(*args):
    return subprocess.check_output(args,text=True).strip()

patterns={
 'shell-start':'GNOME Shell started at','xwayland-exit':'Xwayland exited unexpectedly',
 'session-open':'gdm-password:session.*session opened','session-close':'gdm-password:session.*session closed',
 'display-fault':'GPU HANG|GPU reset|i915.*(fail|error)|drm.*(fail|error)',
 'lid-sleep':'PM: suspend entry','lid-resume':'PM: suspend exit',
 'liu-sync':'sync (lite|balanced|visual) (day|night) (day|night)',
 'liu-extension-error':'JS ERROR.*glass@liu-os.local','backlight-restore':'Finished systemd-backlight@backlight',
 'shutdown':'Reached target (System Reboot|System Power Off)|Rebooting system|Powering off',
 'session-ready':'Reached target GNOME.*Session|Reached target graphical-session.target',
}
print('machine',Path('/sys/class/dmi/id/product_name').read_text().strip(),os.uname().release,
      command('gnome-shell','--version'),os.environ.get('XDG_SESSION_TYPE'))
print(command('systemd-analyze','time'))
for line in command('journalctl','--list-boots','--no-pager').splitlines()[-6:]:
    idx,boot=line.split()[:2]
    print('boot',idx,boot[:8])
    data=command('journalctl','--no-pager','-b',boot,'-o','json','-g','|'.join(patterns.values()))
    counts={}
    for item in data.splitlines():
        r=json.loads(item)
        msg=r.get('MESSAGE','')
        if not isinstance(msg,str): continue
        for label,pat in patterns.items():
            if not re.search(pat,msg,re.I):continue
            role={str(os.getuid()):'user',str(pwd.getpwnam('gdm').pw_uid):'gdm'}.get(r.get('_UID'),'system')
            counts[label]=counts.get(label,0)+1
            if counts[label]<=4:
                print(datetime.fromtimestamp(int(r['__REALTIME_TIMESTAMP'])/1e6).isoformat(timespec='seconds'),
                      '+%.3f'%(int(r['__MONOTONIC_TIMESTAMP'])/1e6),role,r.get('_PID','-'),label)
            break
    print('counts',counts)
for path in Path('/sys/class/drm').glob('card*-*/status'):
    print(path.parent.name,path.read_text().strip())
for path in Path('/sys/class/backlight').glob('*'):
    print(path.name,{k:(path/k).read_text().strip() for k in ('actual_brightness','max_brightness','bl_power') if (path/k).is_file()})
print('extensions enabled (not activation order)',command('gnome-extensions','list','--enabled').splitlines())
cfg=validate(read(CONFIG))
print(cfg['mode'],periods(cfg),cfg['profile'],cfg['wallpaper_mode'])
units=read(MANIFEST)
check_units(units,units)
print('matching units',list(units),'OnStartupSec' in units['liu-os.timer'])
print('active timer',command('systemctl','--user','is-active','liu-os.timer'))
print('timer count',len(command('systemctl','--user','list-units','--type=timer','--no-legend','--plain','--no-pager').splitlines()))
for schema,keys in [('org.gnome.desktop.interface',['enable-animations','color-scheme','icon-theme']),
 ('org.gnome.shell.extensions.dash-to-dock',['dock-position','autohide','animation-time','animate-show-apps','dance-urgent-applications']),
 ('org.gnome.shell.extensions.tiling-assistant',['enable-tile-animations','enable-untile-animations'])]:
    if Gio.SettingsSchemaSource.get_default().lookup(schema,True):
        settings=Gio.Settings.new(schema)
        print({key:settings.get_value(key).unpack() for key in keys})
attr='metadata::custom-icon'
uri=Gio.File.new_for_path(str(Path.home())).query_info(attr,0,None).get_attribute_string(attr)
if uri:
    f=Path(Gio.File.new_for_uri(uri).get_path())
    print('home matches day/night',[(p,f.read_bytes()==Path('engine/home-'+p+'.svg').read_bytes()) for p in ('day','night')])
