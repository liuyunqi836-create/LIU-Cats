#!/usr/bin/python3
"""Install only the user application. Never replace a foreign launcher or timer."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from engine.icons import files

ROOT = Path(__file__).resolve().parent
DATA = Path(os.getenv('XDG_DATA_HOME') or Path.home()/'.local/share')
APP = DATA/'liu-os-v04'
LAUNCHER = DATA/'applications/local.liuos.ControlCenter.desktop'


def install():
    if not os.getuid() or not DATA.is_absolute():
        raise SystemExit('请用普通用户和绝对 XDG_DATA_HOME 路径安装')
    if any(ch in str(DATA) for ch in '\n\r"\\`$%'):
        raise SystemExit('此路径含有启动器无法安全处理的特殊字符')
    os.umask(0o077)
    LAUNCHER.parent.mkdir(parents=True, exist_ok=True)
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
        if os.path.lexists(LAUNCHER) and (LAUNCHER.is_symlink() or
                                           LAUNCHER.read_bytes()!=desktop.read_bytes()):
            raise SystemExit('保留现有启动器 '+str(LAUNCHER))
        if os.path.lexists(APP):
            if APP.is_symlink() or not APP.is_dir():
                raise SystemExit('安装目录冲突')
            for source in stage.rglob('*'):
                target = APP/source.relative_to(stage)
                if target.is_symlink() or (source.is_file() and
                        (not target.is_file() or source.read_bytes()!=target.read_bytes())):
                    raise SystemExit('保留现有文件 '+str(target))
        else:
            stage.rename(APP)
        if not LAUNCHER.exists():
            os.link(desktop,LAUNCHER)
    print(LAUNCHER)


if __name__=='__main__':
    install()
