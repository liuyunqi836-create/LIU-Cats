#!/usr/bin/python3
"""Install only the user application. Never replace a foreign launcher or timer."""
import argparse, ctypes, fcntl, hashlib, json, os
from pathlib import Path
import shutil
import subprocess
import tempfile

from engine.icons import files
from engine.core import durable

ROOT = Path(__file__).resolve().parent
DATA = Path(os.getenv('XDG_DATA_HOME') or Path.home()/'.local/share')
APP = DATA/'liu-os-v04'
LAUNCHER = DATA/'applications/local.liuos.ControlCenter.desktop'



def private_path(path):
    if path.is_symlink() or path.stat().st_uid != os.getuid() or path.stat().st_mode & 0o022:
        raise SystemExit(f'保留非本人所有、可被他人写入或链接的路径 {path}')


def move(src,dest,exchange=False):
    # Linux renameat2: NOREPLACE for publication, EXCHANGE for upgrades.
    # Never move an old package into a TemporaryDirectory that cleans itself up.
    rename = ctypes.CDLL(None,use_errno=True).renameat2
    rename.argtypes = [ctypes.c_int,ctypes.c_char_p,ctypes.c_int,ctypes.c_char_p,ctypes.c_uint]
    if rename(-100,os.fsencode(src),-100,os.fsencode(dest),2 if exchange else 1):
        raise OSError(ctypes.get_errno(), '无法安全移动文件，保留原件', str(src))
    durable(dest.parent)
    durable(src.parent)


def inventory(root):
    private_path(root)
    result = {}
    for item in sorted(root.rglob('*')):
        rel = item.relative_to(root)
        # V0.4 copied the checkout modes, including 0775 directories.
        # Accept these only below an owner-only package root.
        if root.stat().st_mode & 0o077:
            private_path(item)
        elif item.is_symlink() or item.stat().st_uid!=os.getuid() or item.stat().st_mode & 0o002:
            raise SystemExit(f'保留不安全的路径 {item}')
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
        if not same and digest not in PREVIOUS:
            raise SystemExit('保留现有文件，请核对版本和本地修改')
    if entry:
        private_path(LAUNCHER)
    if action=='uninstall' and not exists:
        if entry:
            raise SystemExit('只发现孤立启动器，保留文件，请先核对安装目录')
        return
    if exists and not same and action=='install':
        raise SystemExit('检测到旧版，请使用 upgrade')
    if action=='uninstall' and exists and referenced():
        raise SystemExit('当前定时器或壁纸仍依赖该目录，保留安装。请先迁移主题。')
    if action!='uninstall' and same and entry:
        print(LAUNCHER)
        return
    archive = None
    if action=='uninstall' or (exists and not same):
        archive = Path(tempfile.mkdtemp(prefix='liu-control-backup-',dir=DATA))
        print('已预留备份目录',archive)
    if action=='uninstall':
        # A missing launcher can be repaired by a repeated install. Keep
        # the app usable until its launcher has been safely archived.
        saved = archive/LAUNCHER.name
        try:
            if entry:
                move(LAUNCHER,saved)
            move(APP,archive/'app')
        except BaseException:
            if saved.exists() and APP.is_dir():
                move(saved,LAUNCHER)
            raise
        return
    if not same:
        if exists:
            parked = archive/'app'
            move(stage,parked)
            if inventory(APP)!=digest:
                raise SystemExit('检测到外部修改，停止升级')
            move(parked,APP,exchange=True)
        else:
            move(stage,APP)
    if not entry:
        # Failure here leaves a complete, repairable package, never a broken link.
        os.link(desktop,LAUNCHER)
        durable(LAUNCHER.parent)
    print(LAUNCHER)


def install(action):

    if not os.getuid() or not DATA.is_absolute():
        raise SystemExit('请用普通用户和绝对 XDG_DATA_HOME 路径安装')
    if any(ch in str(DATA) for ch in '\n\r"\\`$%'):
        raise SystemExit('此路径含有启动器无法安全处理的特殊字符')
    os.umask(0o077)
    DATA.mkdir(parents=True,exist_ok=True)
    private_path(DATA)
    LAUNCHER.parent.mkdir(exist_ok=True)
    private_path(LAUNCHER.parent)
    with tempfile.TemporaryDirectory(dir=DATA) as tmp:
        stage = Path(tmp)/'app'
        stage.mkdir()
        for name in ['control-center.py','liu.py','day.png','night.png']:
            shutil.copy2(ROOT/name,stage/name)
        for folder in ('center','engine','desktop/glass'):
            shutil.copytree(ROOT/folder,stage/folder,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
        icon = dict(files('day'))['scalable/apps/org.gnome.Settings.svg']
        (stage/'settings.svg').write_text(icon)
        for item in stage.rglob('*'):
            item.chmod(0o700 if item.is_dir() or item==stage/'control-center.py' else 0o600)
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
    'c51e893c03420995eae7b438236cab769f8e159cabfad2586a796e0121c5cc9c',  # f19f221
    '234d7c9acef22cdc94c1df8ff9e5cbe84381f4e0898c0990f1b204f69c27716b',
    'a0d30ecc25ec4d36debe5788384d07ae580e1caa8ee16c76b118619f544d3289',
}

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('action',choices=['install','upgrade','uninstall'],nargs='?',default='install')
    install(parser.parse_args().action)
