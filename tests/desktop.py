"""User-only regression checks. Never touch the caller's settings."""
import os,tempfile,copy
from pathlib import Path
from hashlib import sha256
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
    # Pin the owner's originals independently of the generator and its input.
    originals = {
        'day': '260ea4a251227858f19737f8cde06d4765743a707b68593959d4947477892244',
        'night': '643667fab8686e78933e44b12b508d8bd259d36c8baeb22fbdcec4dbeaee0d76',
    }
    assert originals.keys() == design.COLORS.keys()
    for mode, digest in originals.items():
        installed = icons.BASE_ICONS / icons.name(mode) / 'scalable/places/user-home.svg'
        assert sha256(installed.read_bytes()).hexdigest() == digest, f'{mode} 双猫主目录图标已改变'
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
    from unittest.mock import Mock
    home = Mock()
    get = home.query_info.return_value.get_attribute_string
    get.return_value = None
    icons.sync_home('day', home=home)
    home.set_attribute_string.assert_not_called()
    icons.sync_home('day', home=home, pin=True)
    get.return_value = home.set_attribute_string.call_args.args[1]
    assert 'LIU-03-Day/' in get.return_value
    put(I+'/icon-theme', 'Yaru-blue')
    assert I+'/icon-theme' not in protect(plan(DEFAULT))
    icons.sync_home('night', home=home)
    assert 'LIU-03-Night/' in home.set_attribute_string.call_args.args[1]
    icons.sync_home(None, home=home)
    home.set_attributes_from_info.assert_called_once()
    get.return_value = 'file:///personal.svg'
    home.reset_mock()
    icons.sync_home('night', home=home)
    icons.sync_home(None, home=home)
    try: icons.sync_home('day', pin=True, home=home)
    except ValueError: pass
    else: raise AssertionError('replaced personal icon')
    home.set_attribute_string.assert_not_called()
    home.set_attributes_from_info.assert_not_called()
    print('PASS independent home pin, Yaru fallback, personal icon protection')
