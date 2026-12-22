"""Short, on-demand probes. No passwords, shell strings or resident agents."""
import json
import os
import platform
import shutil
import subprocess
import sys
import time
from pathlib import Path
from gi.repository import Gio, GLib
from engine.core import CONFIG, DEFAULT, HOME, I, ROOT, STATE, init, read, write, put, current
from engine.profiles import validate
from engine.schedule import MANIFEST, periods

ICON = I + '/icon-theme'
MOTION = I + '/enable-animations'
GRID = 'org.gnome.shell.extensions.dash-to-dock/animate-show-apps'
IDLE = 'org.gnome.desktop.session/idle-delay'
SAVE = STATE/'control-center'


def run(*cmd, timeout=6):
    try:
        result = subprocess.run(cmd, text=True, capture_output=True, timeout=timeout,
                                env=dict(os.environ, LC_ALL='C.UTF-8'))
    except FileNotFoundError as exc:
        raise RuntimeError(f'找不到 {cmd[0]}，请检查系统组件') from exc
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError(f'{Path(cmd[0]).name} 超时，请刷新核对实际状态') from exc
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or result.stdout.strip() or cmd[0]+' 执行失败')
    return result.stdout.strip()


def engine_path():
    # Do not redirect an existing timer to the development checkout.
    service = read(MANIFEST, {}).get('liu-os.service', '')
    installed = Path(os.getenv('XDG_DATA_HOME', HOME/'.local/share'))/'liu-os-v03/liu.py'
    for path in (ROOT/'liu.py', installed):
        if not service or f'ExecStart=/usr/bin/python3 "{path}" sync' in service.splitlines():
            if path.is_file() and not path.is_symlink():
                return str(path)
    raise RuntimeError('无法匹配已托管的 LIU 定时器，请先检查安装路径')


def config():
    return validate(read(CONFIG, DEFAULT))


def theme(*args):
    return run(sys.executable, engine_path(), *args, timeout=120)


def save_dir():
    with init():
        SAVE.mkdir(mode=0o700, exist_ok=True)
        if SAVE.is_symlink() or SAVE.stat().st_uid != os.getuid() or SAVE.stat().st_mode & 0o077:
            raise PermissionError(SAVE)


def snapshot():
    save_dir()
    path = SAVE/f'theme-{time.time_ns()}.json'
    theme('backup', str(path))
    return path


def apply(mode, profile, previous=None):
    if previous is not None and config()!=previous:
        raise RuntimeError('主题已在其他窗口更改，请刷新后重试')
    snapshot()
    result = theme('apply', 'mode='+mode, 'profile='+profile)
    saved = config()
    if (saved['mode'],saved['profile']) != (mode,profile):
        raise RuntimeError('主题配置回读不一致，请刷新')
    return result


def restore(path):
    if path.parent != SAVE or path.is_symlink() or not path.name.startswith('theme-'):
        raise ValueError('无效的备份')
    import hashlib
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if not (STATE/('backup-'+digest)).is_file():
        raise ValueError('恢复点未登记或已损坏')
    expected = validate(read(path)['config'])
    snapshot()
    result = theme('restore', str(path))
    if config()!=expected:
        raise RuntimeError('恢复后配置不一致，请检查备份')
    return result


def setting(key, value):
    if key not in (ICON, MOTION, IDLE, GRID):
        raise ValueError(key)
    save_dir()
    with init():
        before = current([key])
        if before[key] == value:
            return
        path = SAVE/f'preference-{time.time_ns()}.json'
        write(path, dict(before=before, after={key:value}), True)
        try:
            if current([key]) != before:
                raise RuntimeError('设置已变化，请刷新')
            put(key, value)
        except Exception:
            if current([key])[key] != value:
                path.rename(SAVE/('failed-'+path.name))
            raise


def props(bus, dest, path, interface):
    conn = Gio.bus_get_sync(bus, None)
    return conn.call_sync(dest, path, 'org.freedesktop.DBus.Properties', 'GetAll',
                          GLib.Variant('(s)', (interface,)), None, 0, 2500, None).unpack()[0]


def display():
    dest = 'org.gnome.Mutter.DisplayConfig'
    conn = Gio.bus_get_sync(Gio.BusType.SESSION, None)
    _, monitors, logical, _ = conn.call_sync(dest, '/org/gnome/Mutter/DisplayConfig',
        dest, 'GetCurrentState', None, None, 0, 2500, None).unpack()
    rows = []
    for spec, modes, data in monitors:
        name = data.get('display-name', spec[2])+' · '+spec[0]
        for x, y, scale, transform, primary, members, _ in logical:
            if spec in members:
                mode = next((f'{m[1]} × {m[2]} · {m[3]:.1f} Hz' for m in modes
                             if m[-1].get('is-current')), '分辨率未知')
                rows.append((name+('  ·  主屏' if primary else ''),
                             f'{mode}  ·  {scale:.0%}  ·  位置 ({x}, {y})'))
                break
        else:
            rows.append((name, '未启用'))
    return rows


def network():
    devices = run('nmcli','-t','-f','TYPE,STATE','device','status').splitlines()
    states = {'connected':'已连接','disconnected':'未连接','unavailable':'不可用',
              'unmanaged':'未托管','connecting':'连接中'}
    rows = []
    for kind, title in [('wifi','Wi-Fi'),('ethernet','有线网络')]:
        values = [d.split(':',1)[1] for d in devices if d.startswith(kind+':')]
        rows.append((title, ' / '.join(states.get(v,v) for v in values) or '未检测到设备'))
    return rows


def wifi():
    lines = run('nmcli','-t','--escape','no','-f','IN-USE,SIGNAL,SSID','device',
                'wifi','list','--rescan','auto').splitlines()
    networks = {}
    for line in lines:
        flag, signal, ssid = line.split(':', 2)
        if ssid and (ssid not in networks or flag == '*'):
            networks[ssid] = ('已连接  ·  ' if flag == '*' else '')+signal+'%'
    return list(networks.items())


def bluetooth():
    conn = Gio.bus_get_sync(Gio.BusType.SYSTEM, None)
    objects = conn.call_sync('org.bluez','/','org.freedesktop.DBus.ObjectManager',
        'GetManagedObjects',None,None,0,3000,None).unpack()[0]
    rows = []
    for path, interfaces in objects.items():
        if 'org.bluez.Adapter1' in interfaces:
            rows.append((path,
                         interfaces['org.bluez.Adapter1']['Powered']))
        if 'org.bluez.Device1' in interfaces:
            dev = interfaces['org.bluez.Device1']
            if dev.get('Paired') or dev.get('Connected'):
                rows.append((dev.get('Alias','蓝牙设备'), '已连接' if dev.get('Connected') else '已配对'))
    return rows


def audio(kind):
    default = run('pactl','get-default-'+kind)
    devices = json.loads(run('pactl','-f','json','list',kind+'s'))
    return default, [d for d in devices if d['name']==default or not d['name'].endswith('.monitor')]


def sound(kind, name, op, value):
    if kind not in ('sink','source') or op not in ('volume','mute','default'):
        raise ValueError('未知声音操作')
    default, devices = audio(kind)
    dev = next((d for d in devices if d['name']==name), None)
    if not dev or (op != 'default' and default != name):
        raise RuntimeError('设备已变化，请刷新')
    if op=='default':
        run('pactl','set-default-'+kind,name)
    elif op=='mute':
        run('pactl','set-'+kind+'-mute',name,str(int(value)))
    elif 0 <= value <= 100:
        run('pactl','set-'+kind+'-volume',name,f'{value}%')
    else:
        raise ValueError('音量越界')
    # WirePlumber may publish the new default after pactl returns. Retry
    # only a stale snapshot, never resend a write after device removal.
    for delay in (0, .25):
        if delay:
            time.sleep(delay)
        new, devices = audio(kind)
        dev = next((d for d in devices if d['name']==name), None)
        if dev is None:
            raise RuntimeError('设备已断开，已停止操作。请刷新或打开系统声音设置')
        if new==name and (op=='default' or (op=='mute' and dev['mute']==value)
                         or (op=='volume' and volume(dev)==value)):
            return
    raise RuntimeError('声音设置回读不一致，请刷新并检查系统声音设置')


def volume(dev):
    return round(max(c['value'] for c in dev['volume'].values())*100/65536)


def battery():
    data = props(Gio.BusType.SYSTEM,'org.freedesktop.UPower',
                 '/org/freedesktop/UPower/devices/DisplayDevice','org.freedesktop.UPower.Device')
    if not data['IsPresent']:
        return '未检测到电池'
    state = ['未知','充电中','使用电池','电量耗尽','已充满','等待充电','等待放电'][data['State']]
    return f"{data['Percentage']:.0f}%  ·  {state}"


def system():
    mem = {line.split(':')[0]:int(line.split()[1]) for line in
           Path('/proc/meminfo').read_text().splitlines() if line.startswith(('MemTotal:', 'MemAvailable:'))}
    cpu = next((s.split(':',1)[1].strip() for s in Path('/proc/cpuinfo').read_text().splitlines()
                if s.startswith('model name')),platform.machine())
    total, used, free = shutil.disk_usage(HOME)
    return [('操作系统',platform.freedesktop_os_release()['PRETTY_NAME']),
            ('桌面',run('gnome-shell','--version')+' · '+os.getenv('XDG_SESSION_TYPE','未知会话')),
            ('内核',platform.release()),('处理器',cpu),
            ('已用内存',f"{(mem['MemTotal']-mem['MemAvailable'])/2**20:.1f} / {mem['MemTotal']/2**20:.1f} GiB"),
            ('主目录分区',f'可用 {free/2**30:.1f} / {total/2**30:.1f} GiB'),
            ('LIU 性能模式',config()['profile'].title())]


def set_bluetooth(path, enabled):
    conn = Gio.bus_get_sync(Gio.BusType.SYSTEM, None)
    conn.call_sync('org.bluez',path,'org.freedesktop.DBus.Properties','Set',
        GLib.Variant('(ssv)',('org.bluez.Adapter1','Powered',GLib.Variant('b',enabled))),
        None,0,5000,None)
    if props(Gio.BusType.SYSTEM,'org.bluez',path,'org.bluez.Adapter1')['Powered'] != enabled:
        raise RuntimeError('蓝牙状态尚未改变')


def undo_preference(path):
    save_dir()
    with init():
        if path.parent != SAVE or not path.name.startswith('preference-'):
            raise ValueError('无效的设置记录')
        record = read(path)
        key, = record['before']
        if key not in (ICON, MOTION, IDLE, GRID) or current([key])!=record['after']:
            raise RuntimeError('保留后续修改，未撤销')
        put(key,record['before'][key])
        path.rename(SAVE/('undone-'+path.name))
