"""Optional Ubuntu 24.04 GDM logo. No changes to authentication or Shell code."""
from pathlib import Path
import os, shutil, subprocess, sys, tempfile

DIR=Path('/usr/share/gdm/dconf')
DB=Path('/var/lib/gdm3/greeter-dconf-defaults')
LOGO=Path('/usr/share/pixmaps/liu-os-03.svg')
CONF=DIR/'zz-liu-os-03-logo'
SVG="""<svg xmlns="http://www.w3.org/2000/svg" width="156" height="44" viewBox="0 0 156 44">
<rect x="1" y="1" width="154" height="42" rx="16" fill="#e9f4ff" fill-opacity=".95"/>
<g stroke="#456584" stroke-width="1.5" stroke-linejoin="round">
<path d="M34 25L36 10L43 15H50L57 10L59 25C59 37 34 37 34 25Z" fill="#213c58"/>
<path d="M12 25L14 10L21 15H28L35 10L37 25C37 37 12 37 12 25Z" fill="#fff"/>
<path d="M18 25Q20 20 22 25M27 25Q29 20 31 25" fill="none"/>
<path d="M41 23L45 22M49 22L53 23" stroke="#b7dafa"/></g>
<text x="69" y="29" fill="#173451" font-family="sans-serif" font-size="19" font-weight="bold">LIU OS</text></svg>"""
DATA={LOGO:SVG.encode(),CONF:f"[org/gnome/login-screen]\nlogo='{LOGO}'\n".encode()}

def check():
    with tempfile.TemporaryDirectory() as t:
        root=Path(t)
        shutil.copytree(DIR,root/'conf')
        (root/'conf'/CONF.name).write_bytes(DATA[CONF])
        (root/'brand.svg').write_bytes(DATA[LOGO])
        subprocess.run(['gdk-pixbuf-thumbnailer','-s','156',root/'brand.svg',root/'brand.png'],check=True)
        subprocess.run(['dconf','compile',root/'db',root/'conf'],check=True)
        profile=root/'profile'
        profile.write_text(f'file-db:{root}/db\n')
        out=subprocess.check_output(['gsettings','get','org.gnome.login-screen','logo'],
                                    env=dict(os.environ,DCONF_PROFILE=str(profile),GSETTINGS_BACKEND='dconf'),text=True)
        if out.strip()!=repr(str(LOGO)): raise RuntimeError('GDM logo conflict')
        print('SVG and dconf OK')

def state():
    exists=[]
    for path,data in DATA.items():
        if path.is_symlink() or (path.exists() and
             (not path.is_file() or path.stat().st_uid!=0 or path.read_bytes()!=data)):
            raise RuntimeError(f'保留冲突文件 {path}')
        if path.exists(): exists.append(path)
    return exists

def apply(enable):
    if os.geteuid()!=0: raise PermissionError('需要管理员权限')
    os.environ.clear()
    os.environ['PATH']='/usr/sbin:/usr/bin:/sbin:/bin'
    os.umask(0o077)
    old=state()
    if enable and len(old)==2 or not enable and not old: return
    backup=Path(tempfile.mkdtemp(prefix='liu-gdm-',dir='/var/backups'))
    print('备份',backup)
    if not DB.is_file() or DB.is_symlink(): raise RuntimeError(DB)
    shutil.copy2(DB,backup/'database')
    for path in old: shutil.copy2(path,backup/path.name)
    (backup/'action').write_text('apply' if enable else 'restore')
    def change(path,create):
        if create:
            with tempfile.NamedTemporaryFile(dir=path.parent) as f:
                f.write(DATA[path])
                f.flush()
                os.fsync(f.fileno())
                os.fchmod(f.fileno(),0o644)
                os.link(f.name,path)
        elif path in state():
            path.unlink()
    try:
        for path in (list(DATA) if enable else reversed(DATA)):
            if (path in old)!=enable: change(path,enable)
        subprocess.run(['/usr/share/gdm/generate-config'],check=True)
        if enable:
            value=subprocess.check_output(['runuser','-u','gdm','--','env','DCONF_PROFILE=gdm',
                'gsettings','get','org.gnome.login-screen','logo'],text=True)
            if value.strip()!=repr(str(LOGO)): raise RuntimeError('GDM logo override')
    except BaseException:
        for path in DATA:
            if (path in state())!=(path in old): change(path,path in old)
        subprocess.run(['/usr/share/gdm/generate-config'],check=True)
        raise
    print('已完成，下次启动登录界面生效')

if __name__=='__main__':
    action=sys.argv[1:] or ['check']
    if action==['check']: check()
    elif action in (['apply'],['restore']): apply(action==['apply'])
    else: raise SystemExit('check | apply | restore')
