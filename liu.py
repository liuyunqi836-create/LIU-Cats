#!/usr/bin/python3
import argparse,sys,shutil
from engine.profiles import *
from engine.wall import add,library

def backup(path,c):
    write(path,dict(config=c,values=current(plan(c))),True)
    import hashlib
    (STATE/("backup-"+hashlib.sha256(path.read_bytes()).hexdigest())).touch()

def setup_glass():
    path=Path(os.getenv('XDG_DATA_HOME',HOME/'.local/share'))/'gnome-shell/extensions/glass@liu-os.local'
    shutil.copytree(ROOT/'desktop/glass',path)
    print('重新登录后运行 gnome-extensions enable glass@liu-os.local；请勿同时启用旧版毛玻璃')

def legacy():
    for name in ('liu-cats.timer','liu-cats.service'):
        if any(os.path.lexists(UNITDIR/x/name) for x in ('timers.target.wants','default.target.wants','graphical-session.target.wants')):
            raise RuntimeError('旧版定时器仍启用。请先按 README 暂停旧版。')

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('action',choices='gui recover sync apply reset export import backup restore add list icons pin-home unpin-home glass stop original'.split(),default='gui',nargs='?')
    ap.add_argument('args',nargs='*')
    ap.add_argument('--no-timer',action='store_true')
    a=ap.parse_args()
    if os.geteuid()==0: raise PermissionError('拒绝 root')
    if a.action=='gui':
        from engine.ui import run
        return run(a.no_timer)
    lock=init()
    if a.action=='recover':
        recover_units()
        return recover()
    if a.action=='original' and not (STATE/'original.json').exists(): return
    c=validate(read(CONFIG,DEFAULT))
    args=a.args
    cmd=a.action
    if cmd=="original" and a.no_timer and read(STATE/"units.json",{}): raise ValueError("恢复前需停止托管定时器")
    if cmd=='export': return write(Path(args[0]),c,True)
    if cmd=='backup': return backup(Path(args[0]),c)
    if cmd=='icons':
        from engine.icons import install
        return install()
    if cmd in ('pin-home', 'unpin-home'):
        from engine.icons import sync_home
        return sync_home(periods(c)[0] if cmd=='pin-home' else None, pin=cmd=='pin-home')
    if cmd=='glass': return setup_glass()
    if cmd=='list': return print(*library(args[0]),sep='\n')
    if cmd=='add': return print(add(args[0],Path(args[1])))
    if read(STATE/"pending.json") or read(STATE/"units.pending.json"): raise RuntimeError("先执行 recover")
    if cmd=='stop': return schedule(c,True)
    if cmd=='sync' and not CONFIG.exists(): return
    if cmd=="sync" and not read(STATE/"units.json",{}): return
    legacy()
    if cmd=='reset': c=copy.deepcopy(DEFAULT)
    if cmd=='import': c=validate(read(Path(args[0])))
    if cmd=='apply':
        for arg in args:
            k,v=arg.split('=',1)
            if k not in c or type(c[k])!=str: raise ValueError(k)
            c[k]=v
    if cmd in ('restore','original'):
        last=read(STATE/"last.json")
        if last and validate(last["after"]["config"])!=c: raise RuntimeError("保留外部修改的 settings.json，停止恢复")
        snapshot=read(STATE/'original.json' if cmd=='original' else Path(args[0]))
        c=validate(snapshot['config'] or DEFAULT)
        target=snapshot['values']
        if not set(target)<=set(plan(c)): raise ValueError('非托管键')
        if cmd=="restore":
            import hashlib
            digest=hashlib.sha256(Path(args[0]).read_bytes()).hexdigest()
            if not (STATE/("backup-"+digest)).exists(): raise ValueError("备份未登记或已改变")
    else: target=plan(c)
    hook=lambda:None
    if cmd!='sync' and not a.no_timer:
        hook=lambda:schedule(c,cmd=='original')
    transaction(c,protect(target),hook)
    if cmd=='original' and read(STATE/'last.json')['after']['config']==c:
        if read(CONFIG)!=c: raise RuntimeError('保留外部修改的 settings.json')
        if snapshot['config'] is None:
            CONFIG.unlink(missing_ok=True)
        elif c!=snapshot['config']:
            write(CONFIG,snapshot['config'])
        for name in ('original','last'):
            (STATE/(name+'.json')).rename(STATE/f'{name}-{time.time_ns()}.json')
    from engine.icons import sync_home
    try:
        sync_home(None if cmd=="original" else periods(c)[0])
    except (GLib.Error, OSError, ValueError) as error:
        print("主题已应用，主目录图标未同步", error, file=sys.stderr)
    print(cmd,c['profile'],*periods(c))

if __name__=='__main__':
    try: main()
    except Exception as e:
        print(str(e),file=sys.stderr)
        sys.exit(1)
