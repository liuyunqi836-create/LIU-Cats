import gi, sys, tempfile
gi.require_version('Gtk','4.0')
gi.require_version('Adw','1')
from gi.repository import Gtk, Adw, Gdk
from .profiles import *
from .wall import library,add,choose

def run(no_timer=False):
    app=Adw.Application(application_id='local.liuos.Theme')
    app.no_timer=no_timer
    app.connect('activate',lambda a: Window(a).present())
    app.run([])

class Window(Adw.ApplicationWindow):
    def __init__(self,app):
        super().__init__(application=app,title='LIU OS · 双猫主题',default_width=880,default_height=730)
        self.c=validate(read(CONFIG,DEFAULT))
        self.loading=True
        toolbar=Adw.ToolbarView()
        self.set_content(toolbar)
        toolbar.add_top_bar(Adw.HeaderBar())
        scroll=Gtk.ScrolledWindow()
        toolbar.set_content(scroll)
        box=Gtk.Box(spacing=24,margin_top=16,margin_bottom=16,margin_start=24,margin_end=24)
        scroll.set_child(box)
        left=Gtk.Box(orientation=1,spacing=12,width_request=350,hexpand=True)
        right=Gtk.Box(orientation=1,spacing=12,width_request=380,hexpand=True)
        box.append(left)
        box.append(right)
        self.picture=Gtk.Picture(height_request=205,content_fit=Gtk.ContentFit.COVER)
        frame=Adw.Bin(child=self.picture,overflow=Gtk.Overflow.HIDDEN)
        frame.add_css_class('card')
        left.append(frame)
        self.title_label=Gtk.Label(xalign=0,css_classes=['title-1'])
        left.append(self.title_label)
        self.mode=Gtk.DropDown.new_from_strings(['自动 · 按本地时间','白猫 · 手动锁定','黑猫 · 手动锁定'])
        self.mode.set_selected(['auto','day','night'].index(self.c['mode']))
        left.append(self.mode)
        self.mode.connect('notify::selected',self.preview)
        self.times={}
        for title,prefix in [('主题时间',''),('壁纸时间 · 空白跟随主题','wallpaper_')]:
            left.append(Gtk.Label(label=title,xalign=0,css_classes=['heading']))
            row=Gtk.Box(spacing=8)
            left.append(row)
            for k,label in [('day','日间'),('night','夜间')]:
                row.append(Gtk.Label(label=label))
                e=Gtk.Entry(text=self.c[prefix+k],width_chars=6,hexpand=True,placeholder_text='HH:MM')
                self.times[prefix+k]=e
                row.append(e)
        self.msg=Gtk.Label(wrap=True,xalign=0,max_width_chars=35,label='选择后点应用。手动锁定持续到重新选择自动。')
        left.append(self.msg)
        group=Adw.PreferencesGroup(title='桌面效果')
        right.append(group)
        def combo(title,labels,index,parent):
            row=Adw.ComboRow(title=title,model=Gtk.StringList.new(labels),selected=index)
            parent.add(row)
            return row
        self.names=list(self.c['profiles'])
        self.profile=combo('性能模式',[s.title() for s in self.names],self.names.index(self.c['profile']),group)
        self.blur=Adw.SwitchRow(title='合成毛玻璃',subtitle='需启用 LIU OS Glass 扩展')
        self.anim=Adw.SwitchRow(title='系统动画')
        group.add(self.blur)
        group.add(self.anim)
        def slider(title,start,end):
            row=Adw.ActionRow(title=title)
            scale=Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL,start,end,1)
            scale.set_size_request(150,-1)
            scale.set_draw_value(True)
            row.add_suffix(scale)
            group.add(row)
            return scale
        self.radius=slider('模糊半径',0,48)
        self.opacity=slider('Dock 不透明度 %',25,100)
        self.profile.connect('notify::selected',self.change)
        self.change()
        walls=Adw.PreferencesGroup(title='壁纸库')
        right.append(walls)
        self.wallmode=combo('播放方式',['静态','随机 · 非 Lite','动态 · 仅 Visual'],['static','random','dynamic'].index(self.c['wallpaper_mode']),walls)
        self.pickers={}
        for k,label in [('day','日间'),('night','夜间')]:
            names=['']+[p.name for p in library(k)]
            row=combo(label,['按分辨率','内置'+label]+['图片 '+n[:8] for n in names[2:]],names.index(self.c['wallpapers'][k]),walls)
            self.pickers[k]=(row,names)
            row.connect('notify::selected',self.preview,k)
            button=Gtk.Button(icon_name='list-add-symbolic',valign=Gtk.Align.CENTER,tooltip_text='导入'+label+'壁纸')
            button.connect('clicked',self.pick,k)
            row.add_suffix(button)
        if Gio.SettingsSchemaSource.get_default().lookup(D,True):
            group=Adw.PreferencesGroup(title='Ubuntu Dock')
            left.append(group)
            self.positions=['BOTTOM','LEFT','RIGHT','TOP']
            d=self.c['dock']
            self.position=combo('位置',['底部','左侧','右侧','顶部'],self.positions.index(d['position']),group)
            self.hide=Adw.SwitchRow(title='智能隐藏',active=d['hide'])
            self.multi=Adw.SwitchRow(title='在所有显示器显示',active=d['multi'])
            group.add(self.hide)
            group.add(self.multi)
        buttons=Gtk.Box(spacing=8)
        toolbar.add_bottom_bar(buttons)
        buttons.set_margin_bottom(12)
        buttons.set_margin_start(24)
        buttons.set_margin_end(24)
        for name,reset in [('恢复默认',True),('应用设置',False)]:
            b=Gtk.Button(label=name,hexpand=True)
            if not reset: b.add_css_class('suggested-action')
            b.connect('clicked',self.apply,reset)
            buttons.append(b)
        self.loading=False
        self.preview()

    def change(self,*args):
        if not self.loading: self.store()
        key=self.names[self.profile.get_selected()]
        self.c['profile']=key
        p=self.c['profiles'][key]
        self.blur.set_sensitive(key!='lite')
        self.radius.set_sensitive(key!='lite')
        self.blur.set_active(p['blur'])
        self.anim.set_active(p['animations'])
        self.radius.set_value(p['radius'])
        self.opacity.set_value(p['opacity'])

    def store(self):
        self.c['profiles'][self.c['profile']].update(blur=self.blur.get_active(),
            animations=self.anim.get_active(),radius=int(self.radius.get_value()),opacity=int(self.opacity.get_value()))

    def preview(self,widget=None,param=None,k=None):
        if self.loading:return
        self.c['mode']=['auto','day','night'][self.mode.get_selected()]
        p=k or periods(self.c)[1]
        row,names=self.pickers[p]
        if row.get_selected()>=len(names):return
        self.c['wallpapers'][p]=names[row.get_selected()]
        image=choose(dict(self.c,wallpaper_mode='static'),p,read(STATE/'screen.json'))
        self.picture.set_filename(str(image))
        self.title_label.set_label('LIU Day  ·  白猫' if p=='day' else 'LIU Night  ·  黑猫')

    def pick(self,button,k):
        dialog=Gtk.FileDialog(title='选择 PNG 或 JPEG')
        def done(d,r):
            try:
                path=d.open_finish(r).get_path()
                lock=init()
                name=add(k,Path(path))
                row,names=self.pickers[k]
                if name not in names:
                    names.append(name)
                    row.get_model().append('图片 '+name[:8])
                row.set_selected(names.index(name))
            except Exception as e: self.msg.set_text(str(e))
        dialog.open(self,None,done)

    def apply(self,b,reset):
        try:
            self.store()
            c=copy.deepcopy(DEFAULT if reset else self.c)
            if not reset:
                if hasattr(self,'position'):
                    c['dock']=dict(position=self.positions[self.position.get_selected()],
                                   hide=self.hide.get_active(),multi=self.multi.get_active())
                c.update({k:e.get_text().strip() for k,e in self.times.items()})
                c['wallpaper_mode']=['static','random','dynamic'][self.wallmode.get_selected()]
            validate(c)
            with init():
                monitors=self.get_display().get_monitors()
                sizes=[(m.get_geometry().width*m.get_scale_factor(),m.get_geometry().height*m.get_scale_factor()) for m in monitors]
                if sizes: write(STATE/'screen.json',max(sizes,key=lambda s:s[0]*s[1]))
            with tempfile.TemporaryDirectory() as td:
                path=Path(td)/'apply.json'
                write(path,c)
                r=subprocess.run([sys.executable,str(ROOT/'liu.py'),*(['--no-timer'] if self.get_application().no_timer else []),'import',str(path)],capture_output=True,text=True)
            if r.returncode: raise ValueError(r.stderr.strip())
            if reset:
                Window(self.get_application()).present()
                self.close()
            else:
                self.c=c
                self.preview()
                self.msg.set_text('已应用。'+(r.stdout if '保留' in r.stdout else ''))
        except Exception as e: self.msg.set_text(str(e))
