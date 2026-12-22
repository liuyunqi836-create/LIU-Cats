"""LIU OS control center. Construct only the selected page."""
import datetime
import shutil
import sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import gi
gi.require_version('Gtk','4.0')
gi.require_version('Adw','1')
from gi.repository import Adw, Gtk, Gdk, Gio, GLib, GdkPixbuf
from engine.design import COLORS, RADIUS, SPACE
from . import backend as api

PAGES = [('概览','go-home'),('外观','applications-graphics'),('网络','network-wireless'),
         ('显示','video-display'),('声音','audio-volume-high'),('电源','battery-good'),
         ('系统','preferences-system')]


def button(text, fn):
    b = Gtk.Button(label=text, valign=Gtk.Align.CENTER)
    b.connect('clicked', lambda *_: fn())
    return b


def row(group, label, detail='', control=None, icon=None):
    r = Adw.ActionRow(title=str(label), subtitle=str(detail), use_markup=False)
    if icon:
        r.add_prefix(Gtk.Image(icon_name=icon+'-symbolic'))
    if control:
        control.set_valign(Gtk.Align.CENTER)
        r.add_suffix(control)
        r.set_activatable_widget(control)
    group.add(r)
    return r


def link(group, title, action, detail='', icon=None):
    r = row(group,title,detail,icon=icon)
    r.add_suffix(Gtk.Image(icon_name='go-next-symbolic'))
    r.set_activatable(True)
    r.connect('activated',lambda *_: action())
    return r


def combo(group,title,options,index):
    widget = Adw.ComboRow(title=title,model=Gtk.StringList.new(options),
                          selected=index,use_markup=False)
    group.add(widget)
    return widget


class Application(Adw.Application):
    def __init__(self):
        super().__init__(application_id='local.liuos.ControlCenter')
        self.pool = ThreadPoolExecutor(max_workers=3)
        self.set_accels_for_action('window.close',['<Control>w'])

    def do_activate(self):
        win = self.get_active_window() or Window(self)
        win.present()

    def do_shutdown(self):
        self.pool.shutdown(wait=True,cancel_futures=True)
        Adw.Application.do_shutdown(self)


class Window(Adw.ApplicationWindow):
    def __init__(self,app):
        super().__init__(application=app,title='LIU 控制中心',default_width=920,default_height=660)
        Gtk.Settings.get_default().set_property('gtk-enable-animations',False)
        self.app = app
        self.serial = 0
        self.busy = False
        self.art = {}
        self.pending = set()
        self.palette = None
        self.css = Gtk.CssProvider()
        Gtk.StyleContext.add_provider_for_display(self.get_display(),self.css,600)
        self.toast = Adw.ToastOverlay()
        self.set_content(self.toast)
        self.split = Adw.OverlaySplitView(min_sidebar_width=205,max_sidebar_width=220)
        self.toast.set_child(self.split)
        bp = Adw.Breakpoint.new(Adw.BreakpointCondition.parse('max-width: 720px'))
        bp.add_setter(self.split,'collapsed',True)
        self.add_breakpoint(bp)
        self.set_size_request(360,420)
        left = Adw.ToolbarView()
        self.split.set_sidebar(left)
        head = Adw.HeaderBar(title_widget=Adw.WindowTitle(title='LIU OS'))
        left.add_top_bar(head)
        self.nav = Gtk.ListBox(css_classes=['navigation-sidebar'])
        left.set_content(Gtk.ScrolledWindow(child=self.nav,hscrollbar_policy=Gtk.PolicyType.NEVER))
        for i,(title,icon) in enumerate(PAGES):
            item = Adw.ActionRow(title=title)
            item.add_prefix(Gtk.Image(icon_name=icon+'-symbolic'))
            self.nav.append(item)
        self.nav.connect('row-selected',self.selected)
        self.nav.connect('row-activated',self.dismiss_sidebar)
        self.view = Adw.ToolbarView()
        self.split.set_content(self.view)
        self.split.connect('notify::collapsed',self.resize_hero)
        bar = Adw.HeaderBar()
        self.title_widget = Adw.WindowTitle()
        bar.set_title_widget(self.title_widget)
        menu = Gtk.Button(icon_name='sidebar-show-symbolic',tooltip_text='分类')
        menu.connect('clicked',lambda *_: self.split.set_show_sidebar(True))
        self.split.bind_property('collapsed',menu,'visible',2)
        bar.pack_start(menu)
        refresh = Gtk.Button(icon_name='view-refresh-symbolic',tooltip_text='刷新当前页')
        refresh.connect('clicked',lambda *_: self.load())
        bar.pack_end(refresh)
        self.view.add_top_bar(bar)
        self.connect('close-request',self.closing)
        self.go(0)

    def closing(self,*_):
        if self.busy:
            self.note('正在保存，请稍候')
            return True
        self.cancel_reads()
        self.art.clear()
        Gtk.StyleContext.remove_provider_for_display(self.get_display(),self.css)
        return False

    def cancel_reads(self):
        self.serial += 1
        for future in self.pending:
            future.cancel()
        self.pending.clear()

    def go(self,index):
        self.nav.select_row(self.nav.get_row_at_index(index))

    def dismiss_sidebar(self,*_):
        if self.split.get_collapsed():
            self.split.set_show_sidebar(False)

    def selected(self,nav,item):
        if item:
            self.index = item.get_index()
            self.dismiss_sidebar()
            self.load()

    def note(self,text):
        self.toast.add_toast(Adw.Toast(title=GLib.markup_escape_text(str(text)[:230]),timeout=6))

    def task(self,work,done,group=None):
        token = self.serial
        def finish(f):
            self.pending.discard(f)
            if token != self.serial:
                return
            try:
                done(f.result())
            except Exception as exc:
                if group:
                    row(group,'读取失败',str(exc)[:200])
                else:
                    self.note(exc)
        future = self.app.pool.submit(work)
        self.pending.add(future)
        future.add_done_callback(lambda f: GLib.idle_add(finish,f))

    def change(self,work):
        if self.busy:
            return
        self.cancel_reads()
        self.busy = True
        self.split.set_sensitive(False)
        def finish(f):
            self.busy = False
            self.split.set_sensitive(True)
            try:
                result = f.result()
                if result and ('保留' in str(result) or '备份' in str(result)):
                    self.note(result)
            except Exception as e:
                self.note(e)
            self.load()
        self.app.pool.submit(work).add_done_callback(lambda f: GLib.idle_add(finish,f))

    def launch(self,*cmd):
        try:
            # Native panels own their permission prompts and session lifetime.
            proc = Gio.Subprocess.new(cmd,Gio.SubprocessFlags.NONE)
            def exited(p,res):
                try:
                    p.wait_check_finish(res)
                except GLib.Error as exc:
                    self.note(exc.message)
            proc.wait_check_async(None,exited)
        except Exception as e:
            self.note(e)

    def native(self,group,title,panel,detail=''):
        link(group,title,lambda:self.launch('gnome-control-center',panel),detail)

    def group(self,title=''):
        group = Adw.PreferencesGroup(title=title)
        self.box.append(group)
        return group

    def resize_hero(self,*_):
        if getattr(self,'hero_box',None) is not None:
            self.hero_layout(self.hero_box)

    def load(self):
        self.hero_box = self.hero_layout = None
        self.cancel_reads()
        self.title_widget.set_title(PAGES[self.index][0])
        self.box = Gtk.Box(orientation=1,spacing=SPACE*3,margin_top=18,margin_bottom=32,
                           margin_start=24,margin_end=24)
        clamp = Adw.Clamp(maximum_size=720,child=self.box)
        self.view.set_content(Gtk.ScrolledWindow(child=clamp,hscrollbar_policy=Gtk.PolicyType.NEVER))
        try:
            self.cfg = api.config()
        except Exception as e:
            self.cfg = None
            row(self.group(),'主题配置不可用',str(e))
        self.period = api.periods(self.cfg)[0] if self.cfg else 'day'
        if self.index != 0:
            self.art.clear()
        if self.palette != self.period:
            self.apply_palette()
        try:
            (self.home,self.appearance,self.network,self.display,self.audio,self.power,self.system)[self.index]()
        except Exception as e:
            row(self.group(),'无法加载',str(e))

    def apply_palette(self):
        self.art.clear()
        self.palette = self.period
        c = COLORS[self.period]
        Adw.StyleManager.get_default().set_color_scheme(
            Adw.ColorScheme.FORCE_DARK if self.period=='night' else Adw.ColorScheme.FORCE_LIGHT)
        self.css.load_from_data(('''
          @define-color window_bg_color %(surface)s;
          @define-color window_fg_color %(ink)s;
          @define-color accent_color %(accent)s;
          @define-color accent_bg_color %(folder)s;
          @define-color sidebar_bg_color %(paper)s;
          @define-color card_bg_color %(paper)s;
          .navigation-sidebar row:selected {background:alpha(%(folder)s,0.20);color:%(accent)s;}
          .navigation-sidebar row {margin-bottom:4px;}
          .hero {border-radius:%(radius)dpx;background:%(paper)s;}
          .hero .title-1 {color:%(ink)s;}
          .hero label {color:%(accent)s;}
        ''' % dict(c,radius=RADIUS)).encode())

    def hero(self):
        if not self.cfg:
            return
        hero = Gtk.Box(css_classes=['hero'],overflow=Gtk.Overflow.HIDDEN,homogeneous=True)
        text = Gtk.Box(orientation=1,spacing=8,valign=Gtk.Align.CENTER,margin_start=SPACE*2,margin_end=SPACE,margin_top=SPACE*2,margin_bottom=SPACE*2)
        text.append(Gtk.Label(label='白猫日间' if self.period=='day' else '黑猫夜间',
                              xalign=0,css_classes=['title-1']))
        text.append(Gtk.Label(label='LIU '+self.cfg['profile'].title()+'   ·   '+
            ('自动切换' if self.cfg['mode']=='auto' else '手动模式'),xalign=0,wrap=True))
        hero.append(text)
        if self.period not in self.art:
            self.art[self.period] = GdkPixbuf.Pixbuf.new_from_file_at_scale(
                str(api.ROOT/(self.period+'.png')),640,360,True)
        image = self.art[self.period]
        art = Gtk.Picture.new_for_pixbuf(image)
        art.set_content_fit(Gtk.ContentFit.COVER)
        # Reflow an existing hero on resize, without retaining obsolete pages.
        hero.append(art)
        def layout(box, *_):
            narrow = self.split.get_collapsed()
            box.set_orientation(Gtk.Orientation.VERTICAL if narrow else Gtk.Orientation.HORIZONTAL)
            box.set_homogeneous(not narrow)
            art.set_size_request(-1,150 if narrow else 148)
        layout(hero)
        self.hero_layout = layout
        self.hero_box = hero
        self.box.append(hero)

    def home(self):
        self.hero()
        g = self.group('常用设置')
        for i in (1,2,4,5):
            title,icon = PAGES[i]
            link(g,title,lambda i=i:self.go(i),icon=icon)

    def appearance(self):
        if not self.cfg:
            return
        g = self.group()
        modes = ['auto','day','night']
        profiles = ['lite','balanced','visual']
        mode = combo(g,'主题',['自动','白猫','黑猫'],modes.index(self.cfg['mode']))
        perf = combo(g,'性能',['Lite','Balanced','Visual'],profiles.index(self.cfg['profile']))
        def apply():
            previous = self.cfg
            m,p = modes[mode.get_selected()],profiles[perf.get_selected()]
            self.change(lambda:api.apply(m,p,previous))
        b = button('应用主题',apply)
        b.add_css_class('suggested-action')
        row(g,'主题与性能','应用前自动备份',b)
        g = self.group('桌面')
        schema, key = api.GRID.split('/')
        source = Gio.SettingsSchemaSource.get_default().lookup(schema,True)
        if source and source.has_key(key) and not Gio.Settings.new(schema).get_boolean(key):
            link(g,'修复九宫格点击无响应',lambda:self.preference(api.GRID,True),
                 '使用 Ubuntu Dock 原生路径，保留全局动画设置')
        def advanced():
            try:
                self.launch(sys.executable,api.engine_path(),'gui')
            except Exception as e:
                self.note(e)
        link(g,'壁纸、日夜时间与 Dock',advanced)
        settings = Gio.Settings.new(api.I)
        active = settings.get_string('icon-theme')
        names = sorted({active} | {p.parent.name for base in [GLib.get_user_data_dir(),*GLib.get_system_data_dirs()]
                       for p in (Path(base)/'icons').glob('*/index.theme')
                       if (p.parent/'scalable').exists() or (p.parent/'48x48').exists()})
        icons = combo(g,'图标主题',names,names.index(active))
        icons.connect('notify::selected',lambda w,_: self.preference(api.ICON,names[w.get_selected()]))

    def preference(self,key,value):
        self.change(lambda:api.setting(key,value))
        return True

    def network(self):
        g = self.group('连接')
        self.task(api.network,lambda data:[row(g,*r) for r in data],g)
        self.native(g,'有线连接与 VPN','network')
        w = self.group('无线网络')
        self.native(w,'连接或断开 Wi-Fi','wifi','在系统面板选择网络并完成认证')
        def networks(data):
            for name,signal in data:
                row(w,name,signal)
            if not data:
                row(w,'没有发现无线网络')
        self.task(api.wifi,networks,w)
        bt = self.group('蓝牙')
        self.native(bt,'配对与连接设备','bluetooth')
        def devices(data):
            for name,value in data:
                if isinstance(value,bool):
                    toggle = Gtk.Switch(active=value)
                    toggle.connect('state-set',self.toggle_bt,name)
                    row(bt,'蓝牙适配器',name.split('/')[-1],toggle)
                else:
                    row(bt,name,value)
            if not data:
                row(bt,'未找到蓝牙适配器')
        self.task(api.bluetooth,devices,bt)
        self.box.reorder_child_after(bt,g)

    def toggle_bt(self,w,v,path):
        self.change(lambda:api.set_bluetooth(path,v))
        return True

    def display(self):
        group = self.group('显示器')
        self.native(group,'分辨率、缩放与排列','display','在系统设置中选择主屏并确认更改')
        self.task(api.display,lambda data:[row(group,*r) for r in data] if data else
                  row(group,'没有显示器'),group)

    def audio(self):
        for k,label in [('sink','输出'),('source','输入')]:
            g = self.group(label)
            self.task(lambda k=k:api.audio(k),lambda data,k=k,g=g:self.channel(g,k,*data),g)
        self.native(self.group(),'更多声音设置','sound')

    def channel(self,g,kind,default,items):
        if not items:
            row(g,'未发现音频设备')
            return
        names = [i['name'] for i in items]
        index = names.index(default) if default in names else Gtk.INVALID_LIST_POSITION
        dev = combo(g,'默认设备',[i['description'] for i in items],index)
        def select(w,_):
            if w.get_selected() >= len(names):
                return
            name = names[w.get_selected()]
            self.change(lambda:api.sound(kind,name,'default',None))
        dev.connect('notify::selected',select)
        if default not in names:
            return
        data = items[index]
        def set_value(op,value):
            self.change(lambda:api.sound(kind,default,op,value))
            return True
        level = Gtk.Scale.new_with_range(0,100,1)
        level.set_hexpand(True)
        level.set_size_request(80,-1)
        level.set_value(api.volume(data))
        def update():
            set_value('volume',round(level.get_value()))
        apply = button('设置',update)
        controls = Gtk.Box(spacing=6)
        controls.append(level)
        controls.append(apply)
        title = row(g,'音量',str(api.volume(data))+'%')
        controls.set_margin_start(SPACE*2)
        controls.set_margin_end(SPACE*2)
        controls.set_margin_bottom(SPACE)
        g.add(Adw.PreferencesRow(child=controls,activatable=False))
        level.connect('value-changed',lambda w:title.set_subtitle(f'{w.get_value():.0f}%'))
        mute = Gtk.Switch(active=data['mute'])
        row(g,'静音','',mute)
        mute.connect('state-set',lambda w,v:set_value('mute',v))

    def power(self):
        group = self.group()
        r = row(group,'电池','暂不可用')
        self.task(api.battery,r.set_subtitle,group)
        s = Gio.Settings.new('org.gnome.desktop.session')
        active = s.get_uint('idle-delay')
        values = sorted({0,60,120,300,600,900,1800,active})
        idle = combo(group,'空闲后息屏',['从不' if v==0 else f'{v/60:g} 分钟' for v in values],values.index(active))
        idle.set_sensitive(s.is_writable('idle-delay'))
        idle.connect('notify::selected',lambda w,_: self.preference(api.IDLE,values[w.get_selected()]))
        self.native(group,'节能模式与自动挂起','power','可用选项取决于硬件和系统电源服务')
        source = Gio.SettingsSchemaSource.get_default()
        schema = 'org.gnome.settings-daemon.plugins.power'
        if source.lookup(schema, True):
            power = Gio.Settings.new(schema)
            for suffix,title in [('ac','接通电源'),('battery','使用电池')]:
                prefix = 'sleep-inactive-'+suffix
                seconds = power.get_int(prefix+'-timeout')
                action = power.get_string(prefix+'-type')
                if action=='suspend' and seconds>0:
                    detail = f'空闲 {seconds/60:g} 分钟后挂起'
                else:
                    detail = '未启用自动挂起'
                row(group,title,detail)

    def system(self):
        g = self.group('系统信息')
        self.task(api.system,lambda data:[row(g,*r) for r in data],g)
        tools = self.group('维护')
        link(tools,'软件更新',lambda:self.launch('update-manager'))
        link(tools,'备份 LIU 主题',lambda:self.change(lambda:api.snapshot() and '主题已备份'))
        if api.SAVE.is_symlink():
            raise PermissionError(api.SAVE)
        def history(pattern):
            return sorted((p for p in api.SAVE.glob(pattern) if not p.is_symlink() and p.is_file()),
                          reverse=True)
        prefs = history('preference-*.json')
        key = None
        if prefs:
            try:
                key, = api.read(prefs[0])['before']
            except (KeyError,TypeError,ValueError,OSError):
                row(tools,'偏好记录不可用','请检查最近的设置备份')
        if key:
            label = {api.ICON:'图标主题',api.IDLE:'空闲后息屏',api.MOTION:'桌面动画',
                     api.GRID:'九宫格兼容设置'}.get(key,key)
            link(tools,'撤销上次偏好设置',lambda:self.change(lambda:api.undo_preference(prefs[0])),label)
        paths = history('theme-*.json')
        if paths:
            names = [datetime.datetime.fromtimestamp(p.stat().st_mtime).strftime('%Y-%m-%d %H:%M:%S')
                     for p in paths if p.is_file()]
            picker = combo(tools,'主题恢复点',names,0)
            def confirm():
                path = paths[picker.get_selected()]
                dialog = Adw.MessageDialog(transient_for=self,heading='恢复 LIU 主题？',
                    body='先保存当前主题，再恢复所选配置。外部改动将保留。此操作不恢复系统文件。')
                dialog.add_response('cancel','取消')
                dialog.add_response('restore','恢复')
                dialog.set_default_response('cancel')
                dialog.connect('response',lambda _,answer:self.change(lambda:api.restore(path)) if answer=='restore' else None)
                dialog.present()
            link(tools,'恢复所选主题',confirm)
        if shutil.which('timeshift-gtk'):
            link(tools,'系统快照与恢复',lambda:self.launch('timeshift-gtk'))
        else:
            row(tools,'系统快照恢复','未检测到 Timeshift，LIU 恢复点仅包含主题')
        if shutil.which('deja-dup'):
            link(tools,'恢复个人文件',lambda:self.launch('deja-dup','--restore'))
        else:
            row(tools,'文件恢复','未安装 Déjà Dup')
