"""Original LIU SVGs. Never write into a pre-existing theme directory."""
from .core import HOME, Path, os, tempfile
from .design import COLORS

BASE_ICONS=Path(os.getenv('XDG_DATA_HOME', HOME/'.local/share'))/'icons'
DRAWINGS={
 'places':{
    'folder folder-documents folder-download folder-pictures folder-music folder-videos folder-templates folder-publicshare':
        '<path fill="{accent}" d="M5 20Q5 12 13 12H25L32 19H51Q59 19 59 27V45Q59 53 51 53H13Q5 53 5 45Z"/><rect x="5" y="23" width="54" height="31" rx="8" fill="{folder}"/><path d="M24 42V33L28 36Q32 34 36 36L40 33V42Q32 49 24 42" fill="{paper}"/>',
 },
 'apps':{
    'org.gnome.Nautilus system-file-manager':'<rect x="6" y="9" width="52" height="46" rx="12" fill="{folder}"/><path d="M16 39V23L23 28Q32 25 41 28L48 23V39Q32 53 16 39" fill="{paper}"/><path d="M24 36h2m12 0h2" stroke="#173451" stroke-width="4" stroke-linecap="round"/>',
    'org.gnome.Settings preferences-system':'<rect x="6" y="6" width="52" height="52" rx="13" fill="{folder}"/><path stroke="{paper}" stroke-width="4" d="M16 23H48M16 41H48"/><circle cx="25" cy="23" r="6" fill="{paper}"/><circle cx="39" cy="41" r="6" fill="{paper}"/>',
    'utilities-terminal org.gnome.Terminal org.gnome.Console xfce4-terminal org.xfce.terminal':'<rect x="5" y="9" width="54" height="46" rx="10" fill="#213c58"/><path d="M17 23L27 32L17 41M33 41H46" stroke="#b7dafa" stroke-width="4" stroke-linecap="round" fill="none"/>',
    'web-browser':'<circle cx="32" cy="32" r="26" fill="{folder}"/><path d="M19 45L27 27L45 19L37 37Z" fill="{paper}"/><circle cx="32" cy="32" r="4" fill="{folder}"/>',
 },
 'mimetypes':{
    'text-x-generic text-plain':'<path fill="{paper}" stroke="{folder}" stroke-width="3" d="M13 6H39L52 19V58H13Z"/><path d="M22 28H43M22 36H43M22 44H35" stroke="{folder}" stroke-width="3"/>',
    'image-x-generic':'<rect x="6" y="10" width="52" height="44" rx="7" fill="{folder}"/><path fill="{paper}" d="M12 46L26 28L36 39L42 33L52 46Z"/><circle cx="41" cy="22" r="5" fill="{paper}"/>'
 }
}

def name(period):
    return 'LIU-03-'+period.title()

def files(period):
    base='Humanity' if period=='day' else 'Humanity-Dark'
    paths=','.join('scalable/'+k for k in DRAWINGS)
    index=f'[Icon Theme]\nName={name(period)}\nInherits={base},Adwaita,hicolor\nDirectories={paths}\n'
    for group,icons in DRAWINGS.items():
        directory='scalable/'+group
        index+=f'\n[{directory}]\nSize=48\nType=Scalable\nMinSize=16\nMaxSize=512\n'
        for names,art in icons.items():
            svg='<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">'+art.format(**COLORS[period])+'</svg>'
            for alias in names.split():
                yield directory+'/'+alias+'.svg',svg
    yield 'scalable/places/user-home.svg',Path(__file__).with_name(f'home-{period}.svg').read_text()
    yield 'index.theme',index

def install():
    BASE_ICONS.mkdir(parents=True,exist_ok=True)
    if BASE_ICONS.is_symlink(): raise PermissionError(BASE_ICONS)
    pending=[]
    for period in COLORS:
        dest=BASE_ICONS/name(period)
        if dest.is_symlink(): raise FileExistsError(dest)
        if dest.exists():
            for path,data in files(period):
                item=dest/path
                if item.is_symlink() or item.read_text()!=data: raise FileExistsError(item)
        else: pending.append((period,dest))
    for period,dest in pending:
        with tempfile.TemporaryDirectory(dir=BASE_ICONS) as td:
            root=Path(td)/'theme'
            for path,data in files(period):
                (root/path).parent.mkdir(exist_ok=True,parents=True)
                (root/path).write_text(data)
            if os.path.lexists(dest): raise FileExistsError(dest)
            root.rename(dest)


def sync_home(period, *, pin=False, home=None):
    """Only follow day/night for an explicitly pinned LIU home icon."""
    from gi.repository import Gio
    attr = 'metadata::custom-icon'
    if home is None:
        home = Gio.File.new_for_path(str(HOME))
    paths = {p: BASE_ICONS/name(p)/'scalable/places/user-home.svg' for p in COLORS}
    existing = home.query_info(attr, 0, None).get_attribute_string(attr)
    if existing not in {path.as_uri() for path in paths.values()}:
        if not pin:
            return
        if existing:
            raise ValueError('保留已有的主目录自定义图标')
    if period is None:
        info = Gio.FileInfo()
        info.set_attribute(attr, Gio.FileAttributeType.INVALID, 0)
        home.set_attributes_from_info(info, 0, None)
        return
    path = paths[period]
    if existing == path.as_uri():
        return
    if path.is_symlink() or path.read_bytes() != Path(__file__).with_name(f'home-{period}.svg').read_bytes():
        raise ValueError('双猫原图校验失败')
    home.set_attribute_string(attr, path.as_uri(), 0, None)
