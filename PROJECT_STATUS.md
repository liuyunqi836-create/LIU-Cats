# LIU OS · MacTahoe GTK primary + Nothing-inspired Shell retained

Branch: `feature/liu-os-nothing-minimal`
Base: `feature/liu-os-stability-v042` at `90e55687823540535bd7c87ad1f31e666a374b08`

**Owner's latest decision:** use vinceliuice/MacTahoe-gtk-theme as the actual default GTK application/widget theme, pinned to upstream commit `1e45e19f510edb8cde18fa84d6cd5319f60b086b`. Retain the existing LIU Nothing-inspired minimal Shell/Desktop layer as a separate layer and fallback. MacTahoe is no longer merely a visual reference.

Integration rules:
- GTK applications/widgets: MacTahoe theme, opaque/solid variant only.
- LIU Shell/Desktop: keep the Nothing-inspired compact, opaque, minimalist panel and restrained dot-matrix details.
- LIU Day/Night: preserve white-cat/light-blue and black-cat/deep-navy identities; adapt MacTahoe light/dark palette minimally.
- Keep LIU GPL-3.0; preserve MacTahoe MIT COPYING and WhiteSur Developers attribution.
- Do not run upstream installer on the host; do not overwrite user GTK4 config; no blur, Blur My Shell, transparency, GDM tweaks, Apple logos or wallpapers.
- Provide reversible theme selection and rollback.

**Implementation status:** decision and Codex task updated; MacTahoe source has not yet been vendored or enabled. GTK3/GTK4/libadwaita compatibility and Ubuntu 24.04/GNOME 46 runtime validation remain pending. Do not claim it is installed or tested.

[Codex integration task](docs/CODEX_NOTHING_MINIMAL_NEXT.md) · [Design specification](docs/LIU_OS_NOTHING_MINIMAL_DESIGN.md) · [Third-party notices](THIRD_PARTY_NOTICES.md) · [Test report](TEST_REPORT.md)

---

