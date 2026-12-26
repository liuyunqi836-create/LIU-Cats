# LIU OS — Nothing-inspired Minimal Desktop Plan

Status: MacTahoe GTK theme selected for actual integration; source vendoring and runtime validation are pending.
Target: Ubuntu 24.04 LTS / GNOME 46.
Base branch: `feature/liu-os-stability-v042`
Base commit: `90e55687823540535bd7c87ad1f31e666a374b08`
Working branch: `feature/liu-os-nothing-minimal`

## 1. Owner-approved visual direction

- Visual reference: NothingOS-inspired monochrome / industrial minimalism.
- Layout: minimal; desktop should remain mostly empty.
- Transparency: none by default; no blur or frosted-glass dependency.
- Accent: restrained red/white dot-matrix details may be used sparingly, but LIU identity remains primary.
- LIU Day remains white-cat + light-blue, with a clean light surface and dark text.
- LIU Night remains black-cat + deep-navy, with a clean dark surface and high-contrast text.
- The two themes share layout, typography scale, spacing, icons and interactions. Only palette and cat wallpaper/identity differ.
- Default performance profile remains Lite; static wallpaper; no desktop widgets, Conky, Eww daemon, dynamic island, AI model, weather API or persistent telemetry.

## 2. Upstream candidates reviewed

### A. harshyad24/dot-ui-linux
- URL: https://github.com/harshyad24/dot-ui-linux
- Latest inspected commit: `3c7724c7fb7e2b62decc1f81cd9eea62f62afafb` (2026-12-25).
- License file: GPL-3.0.
- README says it was made on Ubuntu 26.04 / GNOME Shell 50 and requires GNOME Shell 48–50.
- It is visually the closest current GNOME implementation to the selected Nothing-inspired direction, and provides useful references for monochrome layout, dot-matrix typography, theme coordination and GNOME extension structure.
- It includes many optional/large features (AI assistant, LibreOffice integrations, photo tools, phone integration, widgets, notch, GPU/storage/wellbeing tiles and optional glass UI). These conflict with LIU OS's minimal / no-transparency / low-resource requirement.
- Decision: use as a selective technical reference only. Do not import its full installer, extension bundle, services, AI features, widgets, assets or theme wholesale. GNOME 50 APIs are not assumed compatible with GNOME 46.

### B. HyenaDesign/nothingos-gnome-manjaro
- URL: https://github.com/HyenaDesign/nothingos-gnome-manjaro
- License file: GPL-3.0.
- GNOME-oriented Nothing-inspired GTK/Shell theme and visual reference.
- README's full setup includes Eww, Conky, Alacritty and optional widgets. Eww is described as needing X11 for the documented setup.
- Decision: use screenshots and selectively inspect theme-only resources after compatibility and license review. Do not install Eww/Conky or copy the complete Manjaro configuration.

### C. dixon-team-tech/project-essential-gnome-theme
- URL: https://github.com/dixon-team-tech/project-essential-gnome-theme
- License file: GPL-3.0.
- Forked from HyenaDesign's GNOME Nothing-inspired theme.
- README describes frosted-glass panels, Eww dashboards and Conky; this conflicts with the user's explicit no-transparency and lightweight preferences.
- Decision: visual reference only; not the preferred source for implementation.


### E. vinceliuice/MacTahoe-gtk-theme — selected primary GTK theme
- URL: https://github.com/vinceliuice/MacTahoe-gtk-theme
- Inspected main tree commit: \`1e45e19f510edb8cde18fa84d6cd5319f60b086b\`.
- License: MIT (\`COPYING\`); README says the theme is based on WhiteSur GTK Theme and the notice names WhiteSur Developers. Preserve the exact upstream copyright and MIT permission notice if any source/assets are reused.
- Scope: GTK application widget theme, not a full desktop OS or NothingOS shell.
- Useful areas: GTK widget states, menus, entries, switches, light/dark variants, GTK3/GTK4 assets and palette organization. It may help make LIU Control Center and Nautilus feel more polished.
- Upstream supports a \`solid\` opacity variant, but also offers transparent/blur variants and recommends Blur My Shell. LIU OS must use only solid/opaque styling; do not use \`--blur\`, Blur My Shell, panel opacity, GDM modifications or transparency.
- The upstream README warns that its libadwaita workaround overwrites the user's GTK4 configuration and is imperfect. Do not run its installer or overwrite \`~/.config/gtk-4.0\`; extract and port only reviewed CSS/assets into LIU-owned theme resources.
- Compatibility must be tested on Ubuntu 24.04 / GNOME 46, including GTK4/libadwaita. No source files/assets copied yet.
- Owner decision: use MacTahoe as the actual default GTK application/widget theme, pinned to the inspected commit. Keep the LIU Nothing-inspired Shell/Desktop layer as a separate retained layer and fallback. Use opaque/solid variants only. Do not turn LIU OS into a macOS clone.

### D. Existing LIU OS components
- Keep `engine/`, `desktop/`, `center/` and all existing dual-cat behavior.
- Keep Ubuntu Dock / Nautilus / GNOME native services rather than replacing them.
- Reuse LIU theme engine, settings persistence, backup/restore and installation protections.
- Implement the new visual system by adapting LIU's own CSS/theme tokens and existing Shell extension rather than adding another dock, widget daemon or desktop shell.

## 3. Licensing decision — GPL-3.0

The project owner selected **GNU GPL version 3** for LIU OS. The root `LICENSE` now contains the complete GPL-3.0 text. The upstream reuse register is maintained in `THIRD_PARTY_NOTICES.md`.

When distributing a modified covered work, preserve copyright and license notices, mark modifications and relevant dates, provide the corresponding source under GPL-3.0, and satisfy the applicable notice/source requirements. A separate aggregate of independent programs is not automatically one combined covered work; assess the actual technical integration and distribution. See the GPL text and the GNU guidance; this project note is not legal advice.

- Do not remove upstream copyright or license notices.
- Do not use Nothing company logos, proprietary fonts, official wallpapers or trademark assets without separate permission.
- For each copied/adapted file, record upstream repository, immutable commit, source path, original copyright, license, modification date and summary in `THIRD_PARTY_NOTICES.md`.
- The currently selected dot-ui-linux upstream targets GNOME Shell 48–50; LIU OS targets GNOME 46. Do not transplant GNOME 50 extension code without API compatibility work.
- No upstream code or asset files have been copied yet. The first visual pass changes LIU-owned code only.

## 4. Combined visual system: MacTahoe GTK + retained Nothing-inspired LIU Shell

- GTK applications and controls: use the pinned MacTahoe GTK theme as the actual default GTK theme, with original MIT notices retained. Adapt only the LIU Day/Night accent palette and opaque variants.
- Shell/Desktop: retain LIU's Nothing-inspired minimal panel, compact Dock integration and sparse dot-matrix accent; do not replace it with MacTahoe's macOS shell treatment.
- Typography: system font for UI; optional dot-matrix display face only for small decorative numerals if a separately licensed font is approved. Do not require a large font download.
- Palette:
  - Day: off-white surface, light-blue accent, charcoal text.
  - Night: deep navy surface, white/soft-grey text, restrained light-blue accent.
  - Optional red dot accent only for small status indicators; never use as a broad background.
- Geometry: consistent 8/12/16 px spacing scale; restrained 6–10 px radius; no oversized pill controls.
- Effects: flat surfaces, subtle 1 px separators, no blur, no transparency, no drop-shadow stacks.
- Dock: retain the existing Ubuntu Dock integration; compact icons, no floating glass capsule, no magnification animation by default.
- Top bar: keep only app/workspace entry, clock and essential system indicators. No Dynamic Island or telemetry.
- Desktop: no always-on widgets. Keep the wallpaper and a clean working area.
- Control Center: compact category list, one clear content panel, no dashboard card wall; call native GNOME settings for complex hardware workflows.
- Icons: monochrome/duotone where licensing permits; retain Ubuntu/Yaru fallback.
- Accessibility: readable contrast, keyboard navigation, reduced-motion preference, scalable UI.

## 5. Implementation sequence

1. Audit the existing LIU visual tokens and Shell CSS. Capture baseline screenshots on GNOME 46.
2. Build a minimal Nothing-inspired LIU palette and typography/spacing tokens without copying upstream files.
3. Restyle the existing LIU top bar and Ubuntu Dock integration, preserving all existing behavior.
4. Restyle the existing GTK4/libadwaita Control Center, keeping current backend APIs.
5. Align Nautilus theme and icon presentation through supported GTK/GNOME settings.
6. Keep login/lock-screen branding optional and isolated; no GDM replacement or PAM changes.
7. Verify that no Eww, Conky, blur extension, widget daemon, AI service or extra always-on process was introduced.
8. Test Wayland and X11 on Ubuntu 24.04 / GNOME 46, then update screenshots and reports.

## 6. Acceptance criteria

- LIU Day and LIU Night still switch correctly, including existing scheduled/manual modes.
- All existing V0.4.2 features remain available; no existing setting or backup format is discarded.
- Default desktop is visually minimal, static and opaque.
- No new persistent daemon or high-frequency polling.
- No second dock or duplicate notification/settings implementation.
- No GNOME Shell private API dependency added without a documented fallback.
- No changes to PAM, EFI, GRUB, kernel, GDM authentication or system boot chain.
- Tests include GTK rendering, Shell extension enable/disable, restart of user session, theme rollback, install/uninstall, keyboard navigation and reduced-motion.
- Compare memory/CPU/process count against the current LIU baseline under the same test conditions.
- Any feature not tested on physical hardware is explicitly marked unverified.

## 7. Immediate next task

Perform a read-only file-by-file comparison between LIU-Cats and the upstream repositories. Produce a reuse matrix identifying:
- source file / module,
- exact upstream commit,
- license,
- GNOME version compatibility,
- proposed adaptation,
- expected runtime cost,
- whether it adds a daemon or dependency.

Do not copy code until the licensing gate is resolved and the owner approves the exact files to reuse.
