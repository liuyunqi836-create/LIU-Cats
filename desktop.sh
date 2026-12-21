set -eu
[[ $EUID != 0 ]] || exit 1
cd "$(dirname "$0")"
d=$HOME/.local/share/liu-cats
e=$HOME/.local/share/gnome-shell/extensions/liu-glass@liu.local
mkdir -p "$(dirname "$e")"
mkdir "$e"
cp extension.js metadata.json stylesheet.css "$e/"
cp "$d/switch.sh" "$d/previous.sh"
r=$d/undo-glass.sh
echo 'set -e
gnome-extensions disable liu-glass@liu.local || true
cp ~/.local/share/liu-cats/previous.sh ~/.local/share/liu-cats/switch.sh' > "$r"
for key in dock-position extend-height dash-max-icon-size transparency-mode background-opacity custom-background-color background-color animation-time; do
 p=/org/gnome/shell/extensions/dash-to-dock/$key
 old=$(dconf read "$p")
 if [[ -n $old ]]; then printf 'dconf write %q %q\n' "$p" "$old"; else echo "dconf reset $p"; fi >> "$r"
done
cp switch.sh "$d/"
dock(){ gsettings set org.gnome.shell.extensions.dash-to-dock "$@"; }
dock dock-position BOTTOM
dock extend-height false
dock dash-max-icon-size 46
dock transparency-mode FIXED
dock background-opacity 0.52
dock custom-background-color true
dock animation-time 0.22
systemctl --user start liu-cats.service
/usr/bin/python3 enable-glass.py
