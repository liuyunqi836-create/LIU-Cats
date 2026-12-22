import tempfile,os
from unittest.mock import patch
with tempfile.TemporaryDirectory() as t:
    os.environ.update(XDG_CONFIG_HOME=t+'/config',XDG_STATE_HOME=t+'/state',GSETTINGS_BACKEND='memory')
    from engine.schedule import *
    lock=init()
    with patch('engine.schedule.ctl') as ctl:
        schedule(DEFAULT)
        ctl.reset_mock()
        schedule(DEFAULT)
        assert not ctl.called
        f=UNITDIR/'liu-os.timer'
        original=f.read_bytes()
        assert b'OnStartupSec' not in original and b'Persistent=yes' in original
        assert 'WantedBy=graphical-session.target' in (UNITDIR/'liu-os.service').read_text()
        ctl.side_effect=[None,None,RuntimeError('restart'),None,None,None]
        try: schedule(dict(DEFAULT,day='08:00'))
        except RuntimeError: pass
        else: raise AssertionError
        assert original==f.read_bytes()
        ctl.side_effect=None
        schedule(dict(DEFAULT,day='08:00',wallpaper_day='09:10',wallpaper_night='17:50'))
        assert f.read_text().count('OnCalendar')==4
        f.write_text('external change')
        try: schedule(DEFAULT,True)
        except RuntimeError: pass
        else: raise AssertionError
        assert f.read_text()=='external change'
