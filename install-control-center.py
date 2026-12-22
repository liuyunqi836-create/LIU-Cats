#!/usr/bin/python3
"""Install only the user application. Never replace a foreign launcher or timer."""
import argparse, fcntl, hashlib, json, os
from pathlib import Path
import shutil
import subprocess
import tempfile

from engine.icons import files

ROOT = Path(__file__).resolve().parent
DATA = Path(os.getenv('XDG_DATA_HOME') or Path.home()/'.local/share')
APP = DATA/'liu-os-v04'
LAUNCHER = DATA/'applications/local.liuos.ControlCenter.desktop'



def inventory(root):
    result = {}
    for item in sorted(root.rglob('*')):
        rel = item.relative_to(root)
        if item.is_symlink():
            raise SystemExit('保留符号链接 '+str(item))
        if item.is_dir() or ('__pycache__' in rel.parts and item.suffix=='.pyc'):
            continue
        if not item.is_file():
            raise SystemExit('保留特殊文件 '+str(item))
        result[str(rel)] = hashlib.sha256(item.read_bytes()).hexdigest()
    return hashlib.sha256(json.dumps(result,sort_keys=True).encode()).hexdigest()


def referenced():
    from engine.core import B, L, Gio
    from engine.schedule import MANIFEST, UNITDIR
    for path in [MANIFEST, UNITDIR/'liu-os.service', UNITDIR/'liu-os.timer']:
        if path.is_symlink() or (path.exists() and str(APP) in path.read_text()):
            return True
    for schema, keys in [(B,['picture-uri','picture-uri-dark']),(L,['picture-uri'])]:
        settings = Gio.Settings.new(schema)
        for key in keys:
            if settings.get_string(key).startswith(APP.as_uri()+'/'):
                return True
    return False


def publish(stage,desktop,action):
    exists = os.path.lexists(APP)
    entry = os.path.lexists(LAUNCHER)
    if entry and (LAUNCHER.is_symlink() or not LAUNCHER.is_file() or
                  LAUNCHER.read_bytes()!=desktop.read_bytes()):
        raise SystemExit('保留现有启动器 '+str(LAUNCHER))
    if exists and (APP.is_symlink() or not APP.is_dir()):
        raise SystemExit('安装目录冲突')
    same = False
    if exists:
        digest = inventory(APP)
        same = digest == inventory(stage)
        if not same and (action=='install' or digest not in PREVIOUS):
            raise SystemExit('保留现有文件，请核对版本和本地修改')
    if action=='uninstall' and not exists and not entry:
        return
    if action=='uninstall' and exists and referenced():
        raise SystemExit('当前定时器或壁纸仍依赖该目录，保留安装。请先迁移主题。')
    archive = None
    if action=='uninstall' or (exists and not same):
        archive = Path(tempfile.mkdtemp(prefix='liu-control-backup-',dir=DATA))
        print('已预留备份目录',archive)
    moved = False
    try:
        if exists and (action=='uninstall' or not same):
            APP.rename(archive/'app')
            moved = True
        if action=='uninstall':
            if entry:
                LAUNCHER.rename(archive/LAUNCHER.name)
            return
        if not same:
            stage.rename(APP)
        if not entry:
            os.link(desktop,LAUNCHER)
    except BaseException:
        if not stage.exists() and not same:
            APP.rename(stage)
        if moved:
            (archive/'app').rename(APP)
        raise
    print(LAUNCHER)


def install(action):

    if not os.getuid() or not DATA.is_absolute():
        raise SystemExit('请用普通用户和绝对 XDG_DATA_HOME 路径安装')
    if any(ch in str(DATA) for ch in '\n\r"\\`$%'):
        raise SystemExit('此路径含有启动器无法安全处理的特殊字符')
    os.umask(0o077)
    LAUNCHER.parent.mkdir(parents=True, exist_ok=True)
    if LAUNCHER.parent.is_symlink():
        raise SystemExit('保留应用目录链接')
    with tempfile.TemporaryDirectory(dir=DATA) as tmp:
        stage = Path(tmp)/'app'
        stage.mkdir()
        for name in ['control-center.py','liu.py','day.png','night.png']:
            shutil.copy2(ROOT/name,stage/name)
        for folder in ('center','engine','desktop/glass'):
            shutil.copytree(ROOT/folder,stage/folder,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
        icon = dict(files('day'))['scalable/apps/org.gnome.Settings.svg']
        (stage/'settings.svg').write_text(icon)
        desktop = Path(tmp)/LAUNCHER.name
        desktop.write_text(f"""[Desktop Entry]
Type=Application
Name=LIU 控制中心
Name[en]=LIU Control Center
Comment=外观、网络、显示、声音、电源和系统
Exec=/usr/bin/python3 "{APP}/control-center.py"
Icon={APP}/settings.svg
Categories=Settings;DesktopSettings;
Keywords=LIU;Control Center;设置;控制中心;双猫;
Terminal=false
""")
        subprocess.run(['desktop-file-validate',desktop],check=True)
        fd = os.open(DATA, os.O_DIRECTORY | os.O_RDONLY)
        try:
            fcntl.flock(fd,fcntl.LOCK_EX)
            publish(stage,desktop,action)
        finally:
            os.close(fd)


# Byte-for-byte V0.4 packages before and after the panel entry patch.
PREVIOUS = {
    '234d7c9acef22cdc94c1df8ff9e5cbe84381f4e0898c0990f1b204f69c27716b',
    'a0d30ecc25ec4d36debe5788384d07ae580e1caa8ee16c76b118619f544d3289',
}

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('action',choices=['install','upgrade','uninstall'],nargs='?',default='install')
    install(parser.parse_args().action)
