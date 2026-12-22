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
    from engine.schedule import periods,units
    for t,x in zip(('06:59','07:00','18:59','19:00'),('night','day','day','night')):
        assert periods(DEFAULT,t)==(x,x)
    assert periods(dict(DEFAULT,day='22:00',night='06:00'),'01:00')==('day','day')
    assert periods(dict(DEFAULT,mode='day'),'22:00')==('day','day')
    assert units(DEFAULT)['liu-os.timer'].count('OnCalendar')==2
    from engine.wall import choose,add,size
    name=add('day',ROOT/'day.png')
    assert name==add('day',ROOT/'day.png')
    assert size(choose(DEFAULT,'day',(1920,1080)))==(1672,941)
    for old_mode in ('dynamic','random'):
        for period in ('day','night'):
            old = dict(DEFAULT,profile='visual',wallpaper_mode=old_mode)
            assert choose(old,period)==ROOT/(period+'.png')
    assert not list(STATE.glob('*.xml'))
    from engine.profiles import plan
    for mode in DEFAULT['profiles']:
        c=dict(DEFAULT,profile=mode)
        target=plan(c)
        transaction(c,target)
        assert current(target)==target
        assert target[I+'/enable-animations'] is False
        legacy=copy.deepcopy(c)
        legacy['profiles'][mode]['animations']=True
        assert plan(legacy)[I+'/enable-animations'] is False
