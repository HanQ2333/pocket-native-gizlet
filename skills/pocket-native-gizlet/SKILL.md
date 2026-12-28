---
name: pocket-native-gizlet
description: Rebuild, verify, or update the Pocket Native Local Gizlet OS package from this repository.
---

# Pocket Native Local for Gizlet OS

Use this file when asked to rebuild this repository's `.gzl`, verify a change,
or merge a newer upstream Pocket Native release. It is a small entry point;
do not re-derive the port or read the vendor files first.

## Read only what the task needs

1. `README.md` — build commands, scope and current facts.
2. `AGENTS.md` — the hard project rules.
3. For an upstream update, read `docs/upstream-update.md` before touching code.
4. Leave `target/`, `dist/app/`, `vendor/pocket-native-0.7.5/tools/include/`
   and the generated screenshots unread unless the task requires them.

## Quick rebuild on a fresh machine

Need: Rust (with `aarch64-unknown-linux-gnu`), Zig 0.17.1 and Python 3.11+.
Pillow is only needed when regenerating fonts or Store art.

```sh
rustup target add aarch64-unknown-linux-gnu
export ZIG=/path/to/zig
export PYTHON=/path/to/python3
./scripts/dev.sh test
./scripts/dev.sh build
./scripts/dev.sh package
```

Output: `dist/dev.local.pocket-native-<version>-aarch64-unknown-linux-gnu-lite.gzl`.
The checked-in version is `0.7.5.3`: upstream 0.7.5 plus a packaging revision.
`SKIP_RUST_BUILD=1 ./scripts/dev.sh package` only repacks when the Rust binary
has not changed. `scripts/verify.py` checks the package, source version and
Chinese font glyph coverage.

To install on the owner's handheld, use the mDNS name `hanq.local` (not an
IP), run `gizlet install FILE.gzl`, then `gizlet start dev.local.pocket-native`.
Read `README.md` for logs. Do not put SSH passwords or tokens in the repo.

## Port-specific facts to preserve

- Upstream is pin `2799914381a9d576ce30abf5f305778b53e256cb` (0.7.5).
  `Cargo.toml` owns the version; `gizlet.toml` must match it.
- Gizlet's DSI display is `/dev/dri/card1`; `engine/gpu/.../display.rs`
  scans card0..2 for a usable KMS/GBM device. Do not hard-code card0.
- The raw H700 input node is root-only. `frontend/src/input.rs` prefers the
  Gizlet `gizlet-vpad/` path and accepts `Microsoft X-Box 360 pad`.
- For this app only, `gizlet/launch.c` requests `GIZLET_GPU_DRIVER=mesa`.
  Gizlet's experimental G31 driver rejected a Pocket Native shader.
  `docs/performance-and-gpu-driver.md` records why (the G31 compiler is a
  subset and unqualified); do not remove the Mesa override without new
  evidence.
- `gizlet/launch.c` is a forked loop, not a one-shot `exec`: manager status
  `4` reads `engine/next`, selects the game (or Download Play child), sets
  per-game `ZAKURO_*` paths and launches it; status `3` restarts a game; a
  game exit returns to the manager. It refreshes links to the per-launch
  `GIZLET_APP_DIR` and links `tools`, `titles` and `pocket-native` into the
  writable library.
- Do not build paths with overlapping source/destination `snprintf` calls;
  `join()` in `launch.c` formats into a temporary buffer. A glibc-only bug
  here used to make Play exit with "could not prepare this game's data folder".
- `installed::default_roms` prefers a saved `rom_folder`, then
  `/media/tf2/roms`, then `/media/tf2`, then the library-adjacent fallback.
  TF2 is read-only to the app; Add games reads the source and copies to the
  library. TF1 remains the system card.
- Do not change `/var/lib/gizlet/device/settings/gpu-driver.ini` for a fix.
  The launcher override is scoped to this process.

## Chinese UI and Store art

- `frontend/src/i18n.rs` is the key-path Simplified Chinese lookup, enabled
  by `GIZLET_LANG=zh-CN`. `font.rs` localizes in both `measure` and `text`.
  Leave rare/deep settings and diagnostics in English.
- `frontend/src/rom_storage.rs` is the Storage → ROM storage switch. It
  makes `library/roms` a symlink to `GIZLET_SHARED_DIR/roms` on the TF1
  user partition and leaves `games/title.so`, saves and settings on p3.
  Do not use `std::fs::copy` there: exFAT chmod is EPERM. Copy only the
  bytes, write a `.part` and rename. TF1 is noexec, so never move
  `title.so` there. The 1.2GB move runs in a worker thread; do not do it
  on the UI thread or the screen freezes while copying.
- `font.rs` `picture` ids are content-hashed. The overlay keeps picture
  textures by id and skips re-uploading a reused size, so an id based on the
  list row made the Games icon leak into the Add games icon.
- After changing `i18n.rs`, rebuild the atlas:

  ```sh
  python tools/bake_font.py assets/fonts/NotoSansSC.ttf assets/fonts/menu.font frontend/src/i18n.rs
  ```

  The font is a variable Noto Sans SC set to Medium (the default is Thin).
  `scripts/verify.py` fails if a non-ASCII lookup character is missing.
- `tools/make_store_art.py` regenerates the app icon, the colored/mono logo
  atlases and the cover from
  `assets/logo/source/gizlet-handheld-icon.jpg` (project-owner supplied).
  The manager header reads `assets/logo/colour.rgba`; the progress screen
  uses `assets/logo/mono.alpha`. Do not run it unless changing the art.
- Store screenshots are 1024x768. 01 and 03 were captured with the offscreen
  path (`ZAKURO_PANEL_SHOT`, `ZAKURO_PANEL_SIZE=1024x768`,
  `POCKET_NATIVE_START_PAGE=games|settings`) while running as the app UID.
  `02-gameplay.png` is a 640x480 DRM/KMS scanout capture of the running NSMB2
  game (upscaled to 1024x768); use a libdrm helper reading the active CRTC
  framebuffer rather than `/dev/fb0`. See `docs/gizlet-smoke.md`.

## Git and Store route

- GitHub-linked only: `github.com/HanQ2333/pocket-native-gizlet`; never add
  `hosted = ...` or run `gizlet-publish.py create`.
- `.github/workflows/store-ci.yml`: a push to `main` makes a dev release and
  a tag `v<version>` on main makes stable. Need `contents: write` and
  `id-token: write` (already in the workflow). No API key or long-lived token
  goes into the repository.
- Verify releases with the Store API using `channel=dev` or `stable` and
  `split=2`; check `status == "ready"`; do not change visibility or stable
  pointers without the owner's instruction.
- The owner's GitHub CLI authentication is persistent at `~/.config/gh` and
  `~/.local/bin/gh`. A new task in this same workspace should simply use it.

## Reusing this method for a similar program

The transferable pattern is the small Gizlet integration layer, not the
Pocket Native engine: a tiny AArch64 launcher that maps a read-only package
to writable save state; a display path that discovers the correct DRM card;
preference for Gizlet's virtual gamepad; a manager → build → launch loop
with explicit exit-code handoff; asset links refreshed per mount; a bundled
toolchain; Store CI; and a real frame/screenshot check. Read the current
Gizlet skill before starting a different port, and do not blindly reuse this
repository's exact paths or environment assumptions.
