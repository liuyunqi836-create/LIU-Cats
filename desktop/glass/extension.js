import Gio from 'gi://Gio';
import GLib from 'gi://GLib';
import Shell from 'gi://Shell';
import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';

export default class Glass extends Extension {
    enable() {
        this.targets = new Map();
        this.watches = new Map();
        this.file = Gio.File.new_for_path(GLib.build_filenamev(
            [GLib.get_user_config_dir(), 'liu-os', 'settings.json']));
        this.monitor = this.file.monitor_file(Gio.FileMonitorFlags.NONE, null);
        this.monitor.connect('changed', () => this.refresh());
        this.settings = new Gio.Settings({schema_id: 'org.gnome.desktop.interface'});
        this.id = this.settings.connect('changed::color-scheme', () => this.refresh());
        this.refresh();
    }
    watch(actor, root = false) {
        if (this.watches.has(actor)) return;
        const visit = child => {
            if (!root || child.name === 'dashtodockContainer')
                this.watch(child);
        };
        const added = actor.connect('child-added', (_, child) => visit(child));
        const gone = actor.connect('destroy', () => this.watches.delete(actor));
        this.watches.set(actor, [added, gone]);
        if (actor.has_style_class_name?.('dash-background')) this.blur(actor);
        else actor.get_children().forEach(visit);
    }
    blur(actor) {
        if (this.targets.has(actor)) return;
        const effect = new Shell.BlurEffect({mode: Shell.BlurMode.BACKGROUND,
            radius: this.radius, brightness: 0.92});
        actor.add_effect(effect);
        const id = actor.connect('destroy', () => this.targets.delete(actor));
        this.targets.set(actor, [id,effect]);
    }
    clear() {
        for (const [a, ids] of this.watches) ids.forEach(id => a.disconnect(id));
        this.watches.clear();
        for (const [a,[id,effect]] of this.targets) {
            a.disconnect(id);
            a.remove_effect(effect);
        }
        this.targets.clear();
        Main.panel.remove_style_class_name('liu-day');
        Main.panel.remove_style_class_name('liu-night');
    }
    refresh() {
        this.clear();
        if (!this.file.query_exists(null)) return;
        try {
            const c = JSON.parse(new TextDecoder().decode(this.file.load_contents(null)[1]));
            const p = c.profiles[c.profile];
            Main.panel.add_style_class_name(this.settings.get_string('color-scheme') === 'prefer-dark' ? 'liu-night' : 'liu-day');
            if (!p.blur || !p.radius || c.profile === 'lite') return;
            this.radius = Math.min(48, Math.max(1,p.radius));
            this.blur(Main.panel);
            this.watch(Main.uiGroup,true);
        } catch (e) {
            this.clear();
            console.error(e);
        }
    }
    disable() {
        this.monitor.cancel();
        this.settings.disconnect(this.id);
        this.clear();
    }
}
