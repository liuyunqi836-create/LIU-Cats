"""Crash after real rename operations, only in a temporary namespace."""
import os, runpy, signal, subprocess, sys
from pathlib import Path
if os.getuid()!=1041 or Path.home()!=Path('/tmp/tmp.liu-test') or not Path('/results/old').is_dir():
    sys.exit('use bash tests/isolate041.sh --baseline041 /usr/bin/python3 tests/interrupt042.py')
os.environ['GSETTINGS_BACKEND']='keyfile'
sys.path.insert(0,'/project')
module=runpy.run_path('install-control-center.py')
move=module['move']
install=module['install']
app=module['APP']
entry=module['LAUNCHER']
counter=0
def crash(action,step):
    child=os.fork()
    if child==0:
        def interrupted(*args,**kwargs):
            global counter
            move(*args,**kwargs)
            counter+=1
            if counter==step:
                os.kill(os.getpid(),signal.SIGKILL)
        install.__globals__['move']=interrupted
        install(action)
        os._exit(5)
    assert os.waitpid(child,0)[1]==signal.SIGKILL
    print('SIGKILL',action,step,flush=True)

def refuse(action):
    try: install(action)
    except SystemExit as exc: print('refused',exc)
    else: raise AssertionError('conflict undetected')
crash('install',1)
assert app.is_dir() and not entry.exists()
install('install')
assert entry.exists() and entry.stat().st_mode & 0o077==0
entry.chmod(0o666)
refuse('uninstall')
entry.chmod(0o600)
crash('uninstall',1)
assert app.is_dir() and not entry.exists()
install('install')
crash('uninstall',2)
assert not app.exists() and not entry.exists()
install('uninstall')
app.symlink_to('/results/old')
refuse('install')
app.unlink()
app.write_text('personal')
refuse('install')
assert app.read_text()=='personal'
app.rename(app.with_name('personal'))
entry.symlink_to('/results/passwd')
refuse('install')
entry.unlink()
subprocess.run([sys.executable,'/results/old/install-control-center.py'],check=True)
old=module['inventory'](app)
assert old in module['PREVIOUS']
crash('upgrade',1)
assert module['inventory'](app)==old
crash('upgrade',2)
assert module['inventory'](app)!=old and entry.exists()
assert any(module['inventory'](p)==old for p in app.parent.glob('liu-control-backup-*/app'))
install('upgrade')
install('install')
print('PASS actual crash recovery, archived baseline, conflicts and permissions')
