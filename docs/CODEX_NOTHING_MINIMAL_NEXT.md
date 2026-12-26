# Codex task — LIU OS Nothing-inspired minimal desktop validation and next pass

Repository: https://github.com/liuyunqi836-create/LIU-Cats
Working branch: feature/liu-os-nothing-minimal
Base branch: feature/liu-os-stability-v042
Base commit: 90e55687823540535bd7c87ad1f31e666a374b08
Current owner decision: use MacTahoe GTK Theme as the actual default GTK application theme; keep the existing NothingOS-inspired LIU Shell/Desktop design as a separate retained layer and fallback. No transparency/blur. Preserve LIU Day/LIU Night.
License: GPL-3.0 (root LICENSE exists).

## 0. Safety and branch discipline
- Start with git status, git branch --show-current, git log -5 --oneline.
- Ensure you are on feature/liu-os-nothing-minimal. If not, stop and report; do not switch away from uncommitted user work.
- Never modify main, never merge, never create a Release, never deploy to the daily-use account.
- Keep all tests in temporary HOME / isolated X11 or Wayland sessions where possible.
- Never change PAM, GDM authentication, EFI, GRUB, kernel, system services, or boot chain.
- Do not delete historical features or settings. Preserve dual-cat scheduler, manual/automatic modes, backup/restore, Dock integration and control-center backend.

## 1. Read project state
Read:
- PROJECT_STATUS.md
- TEST_REPORT.md
- KNOWN_ISSUES.md
- CHANGELOG.md
- docs/LIU_OS_NOTHING_MINIMAL_DESIGN.md
- THIRD_PARTY_NOTICES.md
- docs/LIU_OS_LIGHTWEIGHT_STANDARD.md
- docs/LIU_OS_DESIGN_SYSTEM.md

Inspect the current changes relative to 90e55687823540535bd7c87ad1f31e666a374b08.

## 2. Validate first implementation before adding features
Review:
- engine/design.py
- desktop/glass/shell.css.in
- desktop/glass/stylesheet.css
- desktop/glass/extension.js

Run:
- python3 -m py_compile engine/design.py
- python3 -m engine.design
- git diff -- desktop/glass/stylesheet.css (ensure generated output is stable and no unintended drift)
- bash tests/verify.sh
- bash tests/center.sh
- bash tests/control_grid.sh
- existing timer, backup/restore, install/uninstall and isolation tests.
- GNOME Shell extension syntax validation and enable/disable in an isolated GNOME 46 session.
- GTK4/libadwaita launch and page rendering in an isolated user session.
- theme switch day → night → day, high-contrast handling, settings-file changes, extension disable/enable and rollback.

Do not say a test passed unless its command actually ran and the result was observed. Record command, environment and exit status.

## 3. Fix only verified regressions
- Fix syntax, CSS generation, Shell lifecycle and theme state issues discovered above.
- Do not restore blur or transparency.
- Do not add a background daemon, polling loop, Conky, Eww, widgets, notch, AI assistant, telemetry, weather or phone integration.
- Keep default Lite and static wallpaper.
- Keep hover/pressed feedback subtle but surfaces fully opaque.
- Ensure high-contrast mode is respected.
- Ensure extension cleanup removes all owned signals, sources and UI elements.

## 4. GNOME 46 compatibility and upstream source reuse
The current upstream dot-ui-linux commit inspected was:
3c7724c7fb7e2b62decc1f81cd9eea62f62afafb
Its README targets GNOME Shell 48–50, so do not copy its extension JS into GNOME 46 without a documented API compatibility port.

Inspect only relevant theme files from:
- https://github.com/harshyad24/dot-ui-linux
- https://github.com/HyenaDesign/nothingos-gnome-manjaro
- https://github.com/vinceliuice/MacTahoe-gtk-theme (inspected main tree commit 1e45e19f510edb8cde18fa84d6cd5319f60b086b; MIT license in COPYING; README says based on WhiteSur GTK Theme).

MacTahoe-specific rules:
- Treat it as a GTK application theme reference, not as a complete desktop shell or NothingOS clone.
- Evaluate only opaque/solid variants for GTK3/GTK4 widgets, menus, entries, switches and control-center styling.
- Never run its installer on the LIU OS host; do not overwrite ~/.config/gtk-4.0.
- Do not use --blur, Blur My Shell, transparent panel opacity, GDM tweaks or any blur/transparency dependency.
- Check GTK4/libadwaita compatibility and appearance on Ubuntu 24.04 / GNOME 46 before adapting any file.
- If copying/adapting source/assets, preserve MIT notices and WhiteSur Developers copyright as present in upstream files, mark modifications/date, and record exact upstream commit/path in THIRD_PARTY_NOTICES.md.
- Do not import its macOS logos, wallpaper, trademarked branding or convert LIU OS into a macOS clone.

Create a file-by-file reuse matrix with:
- upstream immutable commit
- original path
- license and copyright
- GNOME/GTK version compatibility
- whether the file is actually suitable for GNOME 46
- proposed adaptation
- runtime/dependency impact
- copied/adapted/not-used status

GPL-3.0 is approved. If copying/adapting a file:
- preserve original copyright and license notices
- mark that LIU OS modified it and include modification date
- record exact upstream commit and original path in THIRD_PARTY_NOTICES.md
- keep bundled fonts, icons, images and wallpapers under their own actual licenses
- do not copy Nothing trademarks, logos or proprietary fonts/assets.

Prefer the smallest compatible GTK CSS or Shell theme-only resource. Avoid whole-project imports, full installers, widget extensions, blur code and GNOME 50-specific extension logic.

## 5. MacTahoe GTK theme integration — primary GTK application theme

The owner explicitly chose MacTahoe GTK Theme for actual use, not merely as a reference.

Upstream:
- https://github.com/vinceliuice/MacTahoe-gtk-theme
- Pin exact inspected commit: 1e45e19f510edb8cde18fa84d6cd5319f60b086b
- License: MIT, upstream COPYING; README says based on WhiteSur GTK Theme.

Implement as the default GTK application theme:
- Integrate upstream as a pinned, traceable source (vendor directory or reproducible fetch/build step); never depend on unpinned latest main.
- Preserve COPYING and all original copyright notices. Keep MIT and WhiteSur Developers attribution in THIRD_PARTY_NOTICES.md.
- Use only opaque/solid variants. Do not expose blur/transparency variants in LIU settings.
- Adapt light/dark palettes minimally to LIU Day (white/light-blue identity) and LIU Night (deep-navy identity), retaining MacTahoe widget styling.
- Connect it to LIU's existing theme engine with reversible fallback to the previous GTK theme.
- Never run upstream install.sh on the host. Do not overwrite ~/.config/gtk-4.0 globally or mutate the live developer session.
- No Blur My Shell, --blur, translucent panel opacity, GDM tweaks, Apple logos or wallpapers.
- Validate GTK3 and GTK4/libadwaita separately on Ubuntu 24.04 / GNOME 46. If libadwaita blocks complete theming, document the limitation and use supported application-level styling, not invasive global overrides.
- Test light/dark switching and rollback to native GTK theme; report vendor size, dependencies and runtime cost.

Keep the Nothing-inspired LIU Shell/Desktop as a separate retained layer: compact opaque panel, minimal desktop and restrained dot-matrix accent. MacTahoe is the GTK widget/application theme; do not turn LIU OS into a macOS clone.

## 6. Second visual pass — control center
After the first pass passes tests, improve center/app.py using existing GTK4/libadwaita APIs:
- minimal monochrome hierarchy
- compact left navigation
- one content column
- restrained separators
- no wall of cards
- no gradients, shadows, glass or transparency
- keep current settings functions and backend behavior unchanged
- preserve narrow-window behavior and keyboard accessibility
- LIU Day: off-white/white, charcoal, restrained light blue
- LIU Night: deep navy, off-white, restrained light blue
- use Nothing-inspired dot-matrix motif only as a small original accent; do not require an external font package.

Do not redesign all pages at once. First create screenshot baseline for each page and apply shared design tokens. Check contrast and scaling.

## 7. Performance requirements
Compare against base branch under same machine/session:
- process count
- memory/PSS of GNOME Shell and control center
- idle CPU
- cold launch and page-switch time
- no new persistent process or frequent timer.
No invented or estimated benchmark values.

## 8. Deliverables
Update:
- PROJECT_STATUS.md
- TEST_REPORT.md
- CHANGELOG.md
- KNOWN_ISSUES.md if any new issue appears
- docs/LIU_OS_NOTHING_MINIMAL_DESIGN.md
- THIRD_PARTY_NOTICES.md
- docs/LIU_OS_PERFORMANCE.md

Commit in small logical commits on feature/liu-os-nothing-minimal only.

Final response must include:
1. current branch and HEAD SHA
2. exact files changed
3. tests actually run and results
4. screenshots for Day and Night plus control-center pages
5. measured resource comparison
6. upstream files reused and their attribution, or clearly state none were copied
7. unresolved issues and next manual tests.

The objective is a genuinely lightweight, polished LIU OS with Nothing-inspired visual restraint, not a feature-rich Nothing clone.
