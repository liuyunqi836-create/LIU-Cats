"""Fault injection, no device writes."""
from unittest.mock import patch
from center import backend as b
target=dict(name='new',mute=False)
old=dict(name='old',mute=True)
before=('old',[old,target])
with patch.object(b,'audio',side_effect=[before,before,('new',[target])]), patch.object(b,'run') as cmd:
    b.sound('sink','new','default',None)
    cmd.assert_called_once_with('pactl','set-default-sink','new')
with patch.object(b,'audio',side_effect=[before,('old',[old])]), patch.object(b,'run') as cmd:
    try: b.sound('source','new','default',None)
    except RuntimeError as e: assert '断开' in str(e)
    else: raise AssertionError('unplugged device accepted')
    assert cmd.call_count==1
with patch.object(b,'audio',return_value=before),patch.object(b,'run') as cmd:
    try: b.sound('sink','new','volume',30)
    except RuntimeError: pass
    else: raise AssertionError('stale sink')
    cmd.assert_not_called()
print('PASS delayed readback, removed device, stale default')
