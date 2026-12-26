# Assets and attribution

## Original for this local test build

- `store/icon.png` and `store/cover.png`: original geometric artwork generated
  for this local phase-A test build. They are not copied from the upstream
  Pocket Native logo or any commercial game art.
- `gizlet/launch.c`, `scripts/dev.sh`, `scripts/gizlet-build.sh`,
  `scripts/package.sh`, `scripts/pack.py`, `scripts/verify.py`,
  `scripts/zig-cc`, and the Gizlet metadata in `gizlet.toml` and `store/`:
  written for this local port. `scripts/zig-cc` is adapted from Gizlet's
  Overeaten repository integration code (MIT); see
  <https://github.com/gizlet/overeaten>.

## Upstream Pocket Native 0.7.5

Pocket Native source, engine, title profiles, `CREDITS.md`, `LICENSE`, the
menu font and its OFL notice are at upstream commit
`2799914381a9d576ce30abf5f305778b53e256cb`. The upstream license contains the
MIT terms, the separate GPL-3.0-or-later terms for multiplayer code, and the
restrictions on the Pocket Native logos.

For this fork's build, the two embedded logo atlases
`assets/logo/colour.rgba` and `assets/logo/mono.alpha` were replaced with
derived versions of the original `store/icon.png` art. The other upstream
logo source files remain as upstream source but are not included in the
`.gzl`; the Store icon in the package is our own `store/icon.png`.

The package includes the machine-generated menu font inside the rebuilt
engine and the upstream license notices in `licenses/`; see
`assets/fonts/OFL.txt`, `CREDITS.md` and `LICENSE` for their source and
terms.
