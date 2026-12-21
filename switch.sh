#!/bin/bash
set -eu
hour=$((10#$(date +%H)))
if ((hour>=7 && hour<19)); then
 scheme=default
 theme=Yaru-blue
else
 scheme=prefer-dark
 theme=Yaru-blue-dark
fi
gsettings set org.gnome.desktop.interface gtk-theme "$theme"
gsettings set org.gnome.desktop.interface color-scheme "$scheme"
color='#152640'
if [[ $scheme == default ]]; then color='#a3cdec'; fi
gsettings set org.gnome.shell.extensions.dash-to-dock background-color "$color"
