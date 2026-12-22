import Gio from 'gi://Gio';
import GLib from 'gi://GLib';
import St from 'gi://St';
import Clutter from 'gi://Clutter';
import * as PanelMenu from 'resource:///org/gnome/shell/ui/panelMenu.js';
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
        this.monitor.connect('changed', () => this.queue());
        this.access = new Gio.Settings({schema_id: 'org.gnome.desktop.a11y.interface'});
        this.accessId = this.access.connect('changed::high-contrast', () => this.queue());
        this.settings = new Gio.Settings({schema_id: 'org.gnome.desktop.interface'});
        this.schemeId = this.settings.connect('changed::color-scheme', () => this.queue());
        this.brand = new PanelMenu.Button(0, 'LIU OS');
        this.brand.add_child(new St.Label({text: 'LIU OS', style_class: 'liu-brand',
            y_align: Clutter.ActorAlign.CENTER}));
        const center = 'local.liuos.ControlCenter.desktop';
        const ubuntu = 'org.gnome.Settings.desktop';
        if (Shell.AppSystem.get_default().lookup_app(center)) {
            this.brand.menu.addSettingsAction('系统设置', center);
            this.brand.menu.addSettingsAction('Ubuntu 设置', ubuntu);
        } else {
            this.brand.menu.addSettingsAction('系统设置', ubuntu);
        }
        this.brand.menu.addAction('文件', () =>
            Shell.AppSystem.get_default().lookup_app('org.gnome.Nautilus.desktop')?.activate());
        Main.panel.addToStatusArea('liu-os-brand', this.brand, 0, 'left');
        this.refresh();
    }
    queue() {
        if (this.pending) GLib.Source.remove(this.pending);
        this.pending = GLib.timeout_add(GLib.PRIORITY_DEFAULT, 80, () => {
            this.pending = 0;
            this.refresh();
            return GLib.SOURCE_REMOVE;
        });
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
        for (const name of ['liu-day', 'liu-night'])
            Main.uiGroup.remove_style_class_name(name);
    }
    refresh() {
        this.clear();
        if (this.access.get_boolean('high-contrast') || !this.file.query_exists(null)) return;
        try {
            const c = JSON.parse(new TextDecoder().decode(this.file.load_contents(null)[1]));
            const p = c.profiles[c.profile];
            Main.uiGroup.add_style_class_name(this.settings.get_string('color-scheme') === 'prefer-dark' ? 'liu-night' : 'liu-day');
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
        if (this.pending) GLib.Source.remove(this.pending);
        this.pending = 0;
        this.brand.destroy();
        this.access.disconnect(this.accessId);
        this.settings.disconnect(this.schemeId);
        this.clear();
    }
}
