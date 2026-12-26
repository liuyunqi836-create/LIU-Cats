# LIU OS Upstream Reuse Plan

Date: 2026-12-26

Base: `feature/liu-os-stability-v042` at `90e55687823540535bd7c87ad1f31e666a374b08`

Working branch: `feature/liu-os-upstream-reuse`

## Goal

Reuse mature upstream Linux desktop work selectively. Do not replace LIU OS wholesale, do not copy an entire distribution, and do not add features that conflict with the project's lightweight/minimal design.

## Reviewed candidates

### 1. granafilo/GnomeThemeManager
- URL: https://github.com/granafilo/GnomeThemeManager
- License: GPL-3.0-or-later (verified from upstream LICENSE).
- Relevance: GTK4/libadwaita theme manager; global presets; GSettings synchronization; light/dark integration; theme backup/rollback.
- Ubuntu 24.04 / GNOME 46 is explicitly listed as a verified target in its README.
- Reuse candidates: narrowly scoped preset model, theme state detection, safe apply/rollback patterns, and relevant tests.
- Exclude: online theme store, broad theme editor/mixer, terminal palette integrations, Snap/Flatpak theme store features, and other nonessential subsystems unless separately justified.

### 2. JayDoubleu/tweaks-lite
- URL: https://github.com/JayDoubleu/tweaks-lite
- License: GPL-3.0 (README points to COPYING).
- Relevance: GTK4/libadwaita, minimal dependencies, focused GNOME settings UI.
- Reuse candidates: compact navigation/layout patterns, minimal settings organization, dependency discipline, and relevant test patterns.
- Exclude: duplicating settings already provided by GNOME Control Center or existing LIU modules.

### 3. Shift OS
- URL: https://sourceforge.net/projects/shift-os/
- Relevance: Ubuntu 24.04 + GNOME 46, lightweight distribution positioning, Wayland-first, Live ISO and installer direction.
- Current discovery found a SourceForge project page, but not a verified source repository suitable for code porting.
- Use as an architectural and product-direction reference only until a source repository and license are verified.
- Treat its stated idle-memory figure as an upstream claim, not a LIU OS benchmark.

### 4. Ste74/penguins-eggs
- URL: https://github.com/Ste74/penguins-eggs
- License: GPL-2.0.
- Relevance: later-stage Linux remastering and Live ISO creation.
- Do not introduce it into current desktop/control-center runtime. Re-evaluate only for the ISO milestone after packaging and boot requirements are defined.

### 5. mengo1234/material-gnome
- URL: https://github.com/mengo1234/material-gnome
- README advertises MIT, but a standalone LICENSE file was not found during this review.
- Its 19-component theme bundle and extension set conflict with LIU OS's minimal-by-default policy.
- Do not import code or assets until license provenance is verified; use screenshots/design concepts only as inspiration.

## Important licensing gate

The LIU-Cats repository currently has no root LICENSE file on the inspected branch. Do not copy or adapt GPL-covered source into the LIU OS codebase until the project owner explicitly chooses a compatible licensing approach.

If GPL code is approved for reuse:
- Preserve upstream copyright notices and license texts.
- Record the exact upstream repository, commit/tag, files copied, and modifications.
- Keep third-party code in a clearly separated component where practical.
- Mark modified files and retain corresponding source and notices.
- Do not remove attribution.
- Review bundled assets and dependencies independently; repository license does not automatically cover every asset.

## Recommended technical direction

Do not select one upstream repository as the entire LIU OS base.

Use a selective, component-level approach:
1. Keep Ubuntu 24.04 + GNOME 46 as the system base.
2. Keep LIU's existing theme engine and control center as the integration point.
3. Study GnomeThemeManager for theme presets, GSettings state synchronization, and backup/rollback.
4. Study Tweaks Lite for minimal GTK4/libadwaita UI and dependency discipline.
5. Keep existing NetworkManager, BlueZ, Mutter, PipeWire, UPower and APT integrations; do not reimplement them.
6. Evaluate penguins-eggs only for a future ISO build.
7. Preserve LIU Day (white cat/light blue) and LIU Night (black cat/deep blue), with Lite as default.

## Required next steps

1. Confirm the project's licensing approach before copying GPL code.
2. Inspect the exact current LIU implementation and compare it with upstream modules.
3. Prepare a file-by-file reuse matrix with upstream commit hashes and license notes.
4. Port only the smallest useful pieces into LIU modules.
5. Add tests and attribution.
6. Keep all work on this branch; do not merge to main without owner approval.

No upstream source code has been copied by this planning commit.
