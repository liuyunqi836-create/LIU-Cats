# Third-party notices and upstream reuse

This file records third-party projects evaluated for LIU OS. Evaluation does not mean their source code, artwork, fonts, logos, or other assets have been copied into this repository.

## dot-ui-linux

- Upstream: https://github.com/harshyad24/dot-ui-linux
- Inspected commit: `3c7724c7fb7e2b62decc1f81cd9eea62f62afafb`
- License: GNU General Public License v3.0; upstream `LICENSE` file inspected.
- Use in LIU OS: Nothing-inspired GNOME design and architecture reference only at this stage.
- Compatibility: upstream README targets GNOME Shell 48–50 (Ubuntu 26.04 / GNOME 50 in its development environment); LIU OS targets Ubuntu 24.04 / GNOME 46. Porting requires API-by-API compatibility review.
- Excluded by LIU OS design: Glass UI, blur, notch, widgets, Conky/Eww-style persistent UI, AI assistant, phone integration, LibreOffice extensions, and extra always-on services.
- Selected for integration, but no source files or assets copied yet; vendoring and runtime validation are pending.

## nothingos-gnome-manjaro

- Upstream: https://github.com/HyenaDesign/nothingos-gnome-manjaro
- License: GNU General Public License v3.0; upstream `LICENSE` file inspected.
- Use in LIU OS: visual reference and candidate theme resource source, subject to file-level review.
- No source files or assets copied as of this notice.

## project-essential-gnome-theme

- Upstream: https://github.com/dixon-team-tech/project-essential-gnome-theme
- License: GNU General Public License v3.0; upstream `LICENSE` file inspected.
- Use in LIU OS: visual reference only.
- Excluded by LIU OS design: frosted glass, Eww dashboards, Conky and unnecessary widget dependencies.
- No source files or assets copied as of this notice.


## MacTahoe-gtk-theme

- Upstream: https://github.com/vinceliuice/MacTahoe-gtk-theme
- Inspected branch: \`main\`; inspected tree commit: \`1e45e19f510edb8cde18fa84d6cd5319f60b086b\`.
- License: MIT, from upstream \`COPYING\`; the notice identifies WhiteSur Developers (the project README states MacTahoe is based on WhiteSur GTK Theme).
- Use in LIU OS: owner-selected actual default GTK3/GTK4 widget/application theme, pinned to the inspected commit; retain it as a separate GTK layer alongside LIU's Nothing-inspired Shell/Desktop.
- Relevant option: upstream installer documents a \`solid\` opacity variant; LIU OS must evaluate only opaque/solid styles and must not enable \`--blur\`, Blur My Shell, panel opacity, GDM tweaks or other transparency features.
- Scope: GTK application theme only; it is not a replacement desktop shell or a drop-in NothingOS implementation. GTK4/libadwaita theming is documented by upstream as imperfect and can overwrite per-user GTK4 configuration, so do not run its installer or overwrite \`~/.config/gtk-4.0\` in LIU OS.
- Compatibility: theme sources are SCSS and GTK assets; exact GTK 3/4 rendering must be tested on Ubuntu 24.04 / GNOME 46. Do not assume the theme's current main branch is pixel-perfect or fully supported on this target.
- No source files or assets copied as of this notice.

## License and attribution policy

LIU OS project source is released under GNU GPL version 3, subject to the rights held by the project contributors. Third-party files retain their original copyright and license notices. For every future copied or adapted file, record its upstream repository, immutable commit, original path, copyright holder, license, modification date, and a concise change description here or in a colocated notice.

Do not copy Nothing Technology Limited logos, proprietary fonts, official wallpapers, product artwork, or trademarks without separate permission. A visual design reference does not grant trademark or asset rights.

See the root `LICENSE` for the GNU GPL v3 text.
