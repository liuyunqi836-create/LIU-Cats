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
        if (this.pending)
            GLib.Source.remove(this.pending);
        this.pending = GLib.timeout_add(GLib.PRIORITY_DEFAULT, 80, () => {
            this.pending = 0;
            this.refresh();
            return GLib.SOURCE_REMOVE;
        });
    }

    clearPalette() {
        for (const name of ['liu-day', 'liu-night'])
            Main.uiGroup.remove_style_class_name(name);
    }

    refresh() {
        this.clearPalette();
        if (this.access.get_boolean('high-contrast') || !this.file.query_exists(null))
            return;
        try {
            // Keep the established settings schema readable for backward compatibility.
            // Blur/radius values from older profiles are intentionally ignored:
            // LIU OS's approved default design is fully opaque and effect-free.
            JSON.parse(new TextDecoder().decode(this.file.load_contents(null)[1]));
            Main.uiGroup.add_style_class_name(
                this.settings.get_string('color-scheme') === 'prefer-dark' ? 'liu-night' : 'liu-day');
        } catch (e) {
            this.clearPalette();
            console.error(e);
        }
    }

    disable() {
        this.monitor.cancel();
        if (this.pending)
            GLib.Source.remove(this.pending);
        this.pending = 0;
        this.brand.destroy();
        this.access.disconnect(this.accessId);
        this.settings.disconnect(this.schemeId);
        this.clearPalette();
    }
}
