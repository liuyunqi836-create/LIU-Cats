"""User-only regression checks. Never touch the caller's settings."""
import os,tempfile,copy
from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree as ET
with tempfile.TemporaryDirectory() as td:
    os.environ.update(HOME=td,XDG_DATA_HOME=td+'/data',XDG_CONFIG_HOME=td+'/cfg',
                      XDG_STATE_HOME=td+'/state',GSETTINGS_BACKEND='memory')
    from engine.profiles import DEFAULT, plan, validate, transaction, init, current, protect, put, I, D, B, L
    from engine import design, icons, dock
    lock=init()
    assert design.CSS.read_text()==design.render()
    old=copy.deepcopy(DEFAULT)
    del old['dock']
    assert validate(old)==DEFAULT and 'dock' not in old
    icons.install()
    icons.install()
    for mode in design.COLORS:
        home_svg = dict(icons.files(mode))["scalable/places/user-home.svg"]
        assert home_svg == (Path(icons.__file__).parent/f"home-{mode}.svg").read_text()
        for name,data in icons.files(mode):
            if name.endswith('.svg'): ET.fromstring(data)
        for pos in ('LEFT','RIGHT','TOP','BOTTOM'):
            config=dict(DEFAULT,mode=mode,dock=dict(position=pos,multi=True,hide=False))
            out=plan(config)
            assert out[I+'/icon-theme']==icons.name(mode)
            assert out[L+'/picture-uri']==out[B+'/picture-uri']
            assert out[D+'/multi-monitor'] and out[D+'/dock-position']==pos and out[D+'/dock-fixed']
    put(dock.FAVORITES,[])
    assert plan(DEFAULT)[dock.FAVORITES]==[]
    transaction(DEFAULT,plan(DEFAULT))
    put(dock.FAVORITES,['personal.desktop'])
    assert dock.FAVORITES not in protect(plan(DEFAULT))
    file=icons.BASE_ICONS/icons.name('day')/'index.theme'
    file.write_text('external')
    try: icons.install()
    except FileExistsError: pass
    else: raise AssertionError('overwrote external theme')
    assert file.read_text()=='external'
    print('PASS palette, icons, migration, 4 positions, 2 modes, native lock URI, pin conflicts')
