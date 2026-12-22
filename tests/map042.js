import GLib from 'gi://GLib';
import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';

export default class MapProbe extends Extension {
    enable() {
        const home = GLib.get_home_dir();
        if (!home.startsWith('/tmp/tmp.') || GLib.getenv('LIU_TEST_SESSION') !== home)
            return;
        this.signal = global.window_manager.connect('map', (_, actor) => {
            const pid = actor.meta_window?.get_pid();
            if (pid > 0)
                GLib.file_set_contents(home + '/map-' + pid, String(GLib.get_monotonic_time()));
        });
    }
    disable() {
        if (this.signal)
            global.window_manager.disconnect(this.signal);
    }
}
