#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
test "$HOME" = /tmp/tmp.liu-test
test "$(id -un)" = liu-test
export GSETTINGS_BACKEND=keyfile PYTHONPATH=.
dest="$HOME/.local/share/liu-os-v04"
entry="$HOME/.local/share/applications/local.liuos.ControlCenter.desktop"
run_install() { ./install-control-center.py "$@"; }
refuse() { if run_install "$@"; then echo "unexpected success"; exit 1; fi; }
test ! -e "$dest"
run_install
run_install
desktop-file-validate "$entry"
echo keep > "$dest/user-data"
refuse upgrade
refuse uninstall
grep -qx keep "$dest/user-data"
mv "$dest/user-data" "$HOME/keep"
ln -s "$HOME/keep" "$dest/extra"
refuse uninstall
mv "$dest/extra" "$HOME/extra"
mkdir -p ~/.config/systemd/user
echo "$dest/liu.py" > ~/.config/systemd/user/liu-os.service
refuse uninstall
mv ~/.config/systemd/user/liu-os.service "$HOME/unit"
run_install uninstall
run_install uninstall
test ! -e "$dest" && test ! -e "$entry" || exit 1
run_install
/usr/bin/python3 tests/control_settings.py
/usr/bin/python3 system/gdm/brand.py check
echo PASS-isolated
