"""Run with a disposable keyfile profile and no user bus."""
import os
assert os.environ['HOME'].startswith('/tmp/') and os.environ['GSETTINGS_BACKEND']=='keyfile'
from center import backend as api
from engine.core import current, put
from engine.profiles import plan
from engine.core import DEFAULT
assert api.GRID not in plan(DEFAULT)
for key,value in [(api.GRID,True),(api.MOTION,False),(api.IDLE,300),(api.ICON,'LIU-03-Night')]:
    before=current([key])
    api.setting(key,value)
    path=max(api.SAVE.glob('preference-*.json'))
    assert current([key])[key]==value
    api.undo_preference(path)
    assert current([key])==before
api.setting(api.IDLE,300)
put(api.IDLE,600)
try:
    api.undo_preference(max(api.SAVE.glob('preference-*.json')))
except RuntimeError:
    assert current([api.IDLE])[api.IDLE]==600
else:
    raise AssertionError('external edit lost')
api.theme('icons')
api.theme('apply','mode=day','profile=lite','--no-timer')
backup=api.snapshot()
api.theme('apply','mode=night','profile=visual','--no-timer')
api.theme('restore',str(backup),'--no-timer')
assert api.config()['mode']=='day' and api.config()['profile']=='lite'
assert api.run('gsettings','get',api.I,'icon-theme')=="'LIU-03-Day'"
print('PASS settings undo, conflict, engine backup and restore')
from unittest.mock import patch
from engine.core import CONFIG
def isolated(*args):
    return api.run('/usr/bin/python3',str(api.ROOT/'liu.py'),'--no-timer',*args)
with patch.object(api,'theme',isolated):
    initial=api.config()
    point=api.snapshot()
    api.apply('night','balanced',initial)
    try: api.apply('day','lite',initial)
    except RuntimeError: pass
    else: raise AssertionError('stale config accepted')
    api.restore(point)
    assert api.config()==initial
    point.write_text('{}')
    try: api.restore(point)
    except ValueError: pass
    else: raise AssertionError('changed backup accepted')
    assert api.config()==initial
print('PASS control API stale form, readback and tamper detection')
