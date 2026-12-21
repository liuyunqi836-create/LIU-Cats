import os,tempfile
with tempfile.TemporaryDirectory() as t:
    os.environ.update(XDG_CONFIG_HOME=t+'/c',XDG_STATE_HOME=t+'/s',GSETTINGS_BACKEND='memory')
    from engine.core import *
    lock=init()
    k=I+'/color-scheme'
    orig=current([k])
    try: transaction(DEFAULT,{k:'prefer-dark'},lambda:1/0)
    except ZeroDivisionError: pass
    assert current([k])==orig and not CONFIG.exists()
    transaction(DEFAULT,{k:'prefer-dark'})
    assert read(CONFIG)==DEFAULT and current([k])[k]=='prefer-dark'
    transaction(DEFAULT,orig)
    assert current([k])==orig
    from engine.theme import palette
    for p in ('day','night'):
        values=palette(p,(ROOT/(p+'.png')).as_uri())
        transaction(DEFAULT,values)
        assert current(values)==values
