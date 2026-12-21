from perf import *
from engine.profiles import *
for blur,mode in [(False,'static'),(True,'static'),(True,'dynamic'),(True,'static'),(False,'static')]:
    c=dict(copy.deepcopy(DEFAULT),profile='visual',mode='night',wallpaper_mode=mode)
    c['profiles']['visual']['blur']=blur
    with init(): transaction(c,plan(c))
    measure(str(blur)+' '+mode)
