set -eu
[[ $EUID != 0 ]] || exit 1
cd "$(dirname "$0")"
for file in "$HOME"/.config/systemd/user/liu-cats.{timer,service}; do [[ ! -e $file && ! -L $file ]] || exit 1; done
dir=$HOME/.local/share/liu-cats
units=$HOME/.config/systemd/user
mkdir -p "$units" "$HOME/.local/share"
mkdir "$dir"
cp day.png night.png switch.sh "$dir/"
for name in liu-cats.timer liu-cats.service; do (set -C; cat "$name" > "$units/$name"); done
restore=$dir/restore.sh
echo 'set -e
systemctl --user disable --now liu-cats.timer liu-cats.service' > "$restore"
for key in desktop/background/picture-uri desktop/background/picture-uri-dark desktop/background/picture-options desktop/interface/gtk-theme desktop/interface/color-scheme shell/extensions/dash-to-dock/background-color; do
 path=/org/gnome/$key
 old=$(dconf read "$path")
 if [[ -n $old ]]; then printf 'dconf write %q %q\n' "$path" "$old"; else echo "dconf reset $path"; fi >> "$restore"
done
gsettings set org.gnome.desktop.background picture-uri "file://$dir/day.png"
gsettings set org.gnome.desktop.background picture-uri-dark "file://$dir/night.png"
gsettings set org.gnome.desktop.background picture-options zoom
systemctl --user daemon-reload
systemctl --user enable --now liu-cats.service liu-cats.timer
systemctl --user list-timers liu-cats.timer
systemctl --user show liu-cats.service -p Result
gsettings get org.gnome.desktop.interface color-scheme
gsettings get org.gnome.desktop.interface gtk-theme
gsettings list-recursively org.gnome.desktop.background | grep picture
cat "$restore"
