import Gio from 'gi://Gio';
import GLib from 'gi://GLib';
import Shell from 'gi://Shell';
import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';
export default class Probe extends Extension {
    enable() {
        const dir=GLib.get_home_dir();
        if (!dir.startsWith('/tmp/tmp.') || GLib.getenv('LIU_TEST_SESSION')!==dir) return;
        this.frames=[];
        this.tick=GLib.timeout_add(0,16,()=>{if(this.active) global.stage.queue_redraw();return GLib.SOURCE_CONTINUE;});
        const redraw=Gio.File.new_for_path(dir+"/redraw");
        this.watch=redraw.monitor_file(0,null);
        this.watch.connect("changed",()=>{this.active=redraw.query_exists(null);global.stage.queue_redraw();});
        this.id=global.stage.connect("after-paint",()=>{if(this.active){this.frames.push(GLib.get_monotonic_time());}});
        this.timer=GLib.timeout_add_seconds(0,2,()=>{
            if (this.frames.length) {
                console.log('LIUFRAMES '+this.frames.splice(0).join(','));
            }
            if (Main.overview.visible) Main.overview.hide();
            const request=Gio.File.new_for_path(dir+'/capture');
            if(request.query_exists(null)){
                request.delete(null);
                const stream=Gio.File.new_for_path(dir+'/shot-'+GLib.get_real_time()+'.png').create(0,null);
                new Shell.Screenshot().screenshot(false,stream).then(()=>stream.close(null)).catch(logError);
            }
            return GLib.SOURCE_CONTINUE;
        });
    }
    disable(){if(this.tick)GLib.Source.remove(this.tick);this.watch?.cancel();if(this.id)global.stage.disconnect(this.id);if(this.timer)GLib.Source.remove(this.timer);}
}
