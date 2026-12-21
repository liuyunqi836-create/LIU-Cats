import gi,hashlib,random,shutil
gi.require_version('GdkPixbuf','2.0')
from gi.repository import GdkPixbuf
from .core import *
from .dynamic import slideshow

def size(path):
    info,w,h=GdkPixbuf.Pixbuf.get_file_info(str(path))
    if not info or info.get_name() not in ('png','jpeg') or not 0<w*h<=40000000:
        raise ValueError('仅支持有效 PNG/JPEG，最多四千万像素')
    return w,h

def library(period):
    if period not in ('day','night'): raise ValueError(period)
    return [ROOT/(period+'.png')]+sorted(p for p in (STATE/period).glob('*') if p.is_file() and not p.is_symlink())

def add(period,src):
    library(period)
    if not src.is_file() or src.stat().st_size>32000000: raise ValueError(src)
    size(src)
    data=src.read_bytes()
    dest=STATE/period
    dest.mkdir(exist_ok=True)
    if dest.is_symlink(): raise PermissionError(dest)
    p=dest/(hashlib.sha256(data).hexdigest()+('.png' if data.startswith(b'\x89PNG') else '.jpg'))
    if not p.exists():
        with p.open('xb') as f: f.write(data)
    if p.is_symlink() or p.read_bytes()!=data: raise ValueError(p)
    return p.name

def choose(cfg,period,screen=None):
    items=library(period)
    selected=cfg['wallpapers'][period]
    chosen=next((p for p in items if p.name==selected),None)
    if selected and not chosen: raise ValueError('找不到壁纸 '+selected)
    mode=cfg['wallpaper_mode']
    if cfg['profile']=='visual' and mode=='dynamic':
        return slideshow(items if len(items)>1 else items+[library('night' if period=='day' else 'day')[0]])
    if mode=='random' and cfg['profile']!='lite': return random.choice(items)
    if chosen or not screen: return chosen or items[0]
    def cost(p):
        w,h=size(p)
        x,y=screen
        return abs(w/h-x/y)+abs(1-min(w/x,h/y))
    return min(items,key=cost)
