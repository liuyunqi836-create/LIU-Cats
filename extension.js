import Gio from "gi://Gio";
import Shell from 'gi://Shell';
import GLib from 'gi://GLib';
import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';
export default class Glass extends Extension {
    enable() {
        this.targets = new Set();
        this.sync = () => { Main.panel.remove_style_class_name("liu-day"); if (this.settings.get_string("color-scheme") !== "prefer-dark") Main.panel.add_style_class_name("liu-day"); };
        this.settings = new Gio.Settings({schema_id:"org.gnome.desktop.interface"});
        this.signal = this.settings.connect("changed::color-scheme", this.sync);
        this.sync();
        this.apply(Main.panel);
        this.scan();
        this.timer = GLib.timeout_add_seconds(GLib.PRIORITY_LOW, 4, () => {
            this.scan();
            return GLib.SOURCE_CONTINUE;
        });
    }
    scan() {
        const walk = a => {
            if (a.has_style_class_name?.('dash-background'))
                this.apply(a);
            else
                a.get_children().forEach(walk);
        };
        Main.uiGroup.get_children().filter(a => a.name === 'dashtodockContainer').forEach(walk);
    }
    apply(a) {
        if (this.targets.has(a)) return;
        a.add_effect_with_name('liu-blur', new Shell.BlurEffect({
            mode: Shell.BlurMode.BACKGROUND, radius: 30, brightness: 0.9
        }));
        a.connectObject('destroy', () => this.targets.delete(a), this);
        this.targets.add(a);
    }
    disable() {
        GLib.Source.remove(this.timer);
        this.settings.disconnect(this.signal);
        Main.panel.remove_style_class_name("liu-day");
        for (const a of this.targets) {
            a.disconnectObject(this);
            a.remove_effect_by_name('liu-blur');
        }
        this.targets.clear();
    }
}
