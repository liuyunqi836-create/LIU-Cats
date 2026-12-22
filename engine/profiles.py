import re
from .theme import palette
from .schedule import *
from .wall import choose

def validate(c):
    if not isinstance(c,dict): raise ValueError("配置必须是对象")
    def shape(value,model):
        if type(value)!=type(model): raise ValueError('配置类型错误')
        if isinstance(model,dict):
            if value.keys()!=model.keys(): raise ValueError('配置字段错误')
            for k in model: shape(value[k],model[k])
    if 'dock' not in c:
        c=dict(c,dock=DEFAULT['dock'].copy())
    shape(c,DEFAULT)
    if c['dock']['position'] not in ('LEFT','RIGHT','BOTTOM','TOP'):
        raise ValueError('Dock 位置无效')
    if c['version']!=1 or c['mode'] not in ('day','night','auto') or c['profile'] not in DEFAULT['profiles'] or c['wallpaper_mode'] not in ('static','random','dynamic'):
        raise ValueError('配置选项错误')
    for p in c['profiles'].values():
        if not 0<=p['radius']<=48 or not 25<=p['opacity']<=100: raise ValueError('模糊或透明度越界')
    for name in c["wallpapers"].values():
        if name and not re.fullmatch(r"(day|night|[0-9a-f]{64})\.(png|jpg)",name): raise ValueError("壁纸名称无效")
    times(c)
    return c

def plan(c):
    c=validate(c)
    period,wall=periods(c)
    screen=read(STATE/'screen.json')
    image=choose(c,wall,screen)
    out=palette(period,image.as_uri(),c['dock'])
    profile=c['profiles'][c['profile']]
    out[I+'/enable-animations']=False  # Accept legacy flags without re-enabling motion.
    if D+'/background-color' in out: out[D+'/background-opacity']=profile['opacity']/100
    return out

def protect(values):
    last=read(STATE/'last.json')
    if not last: return values
    after=last['after']['values']
    live=current(values)
    skip={k for k in values if k not in after or live[k]!=after[k]}
    if skip: print('保留外部修改',sorted(skip))
    return {k:v for k,v in values.items() if k not in skip}
