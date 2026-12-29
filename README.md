[English](README.md) | [简体中文](README.zh-CN.md)

**Upstream source:** [github.com/whovian64/pocket-native](https://github.com/whovian64/pocket-native)

Many thanks to the Pocket Native authors and contributors for open-sourcing their work. This Gizlet OS port is based on version 0.7.5.

> **Not yet listed in the handheld Store.** For now, install it from this link. Likes and comments help Gizlet choose gizlets for the handheld Store.

# Pocket Native Local (3DS Emulator) for Gizlet OS

This is an unofficial community Gizlet OS adaptation of
[Pocket Native 0.7.5](https://github.com/whovian64/pocket-native), pinned to the
upstream commit named in the release's `engine/SOURCE.txt`:
`2799914381a9d576ce30abf5f305778b53e256cb`.

**Current build: 0.7.5.4 — Simplified Chinese key-path UI, on-card game build,
game launch, and optional ROM storage on the TF1 user partition.** The
launcher starts the upstream game manager, follows
Pocket Native's `next` marker into a built game, and returns to the manager
after the game ends. The manager, add games, common settings and launch
messages use Simplified Chinese when `GIZLET_LANG` is `zh-CN`; deep and rare
settings fall back to English. Game data such as ROMs, built `title.so`
files and saves stays local and outside the package. Its public Gizlet page
(not yet listed in the handheld Store) is at
[gizlet.io/github.com/HanQ2333/pocket-native-gizlet](https://gizlet.io/github.com/HanQ2333/pocket-native-gizlet).

The Gizlet integration is informed by [gizlet/skill](https://github.com/gizlet/skill)
at commit `662b75076cebcbc89ce2a69692c6822e8fbb6a76` and
[gizlet/gizlet](https://github.com/gizlet/gizlet) at
`2aa028d433e6081083e9be1050f9df8d71a5d348`. Upstream's own instructions remain
in [UPSTREAM_README.md](UPSTREAM_README.md).

## What this fork adds

- `gizlet/launch.c` is the AArch64 ELF entry. It creates Pocket Native's
  writable library directories under `GIZLET_SAVE_DIR`, links the package's
  tools/titles/engine into that library, and runs the manager and its selected
  game through `$GIZLET_RUNTIME_1/bin/gizlet-run`. After a game ends it returns
  to the manager; the top-level B Quit exits the app to the Gizlet Launcher.
- `scripts/` builds and packages the Gizlet app. It keeps the upstream
  development tools and their original names untouched.
- `vendor/pocket-native-0.7.5/tools/` is the upstream release's compiled
  on-card recompiler bundle (`3dsrecomp`, `llvm.zst`, headers, font and
  licenses). It is bundled so **Add games** works on the handheld.
- `frontend/src/i18n.rs` holds the small Simplified Chinese lookup and its
  dynamic count/progress forms. `assets/fonts/menu.font` is built from
  Noto Sans SC and includes the glyphs used by that file.
- `store/` uses the project owner's supplied 3DS-style handheld icon for the
  app and for the cover, plus captures of the 0.7.5 Chinese UI. The same
  icon is embedded as the manager header logo. The upstream Pocket Native
  logo is **not** included in the `.gzl`; the upstream license restricts use
  of those logos to approved releases.

## Current local scope

- **Audience:** RG35XX Plus running Gizlet OS (public Gizlet page by link; handheld Store approval pending).
- **Device:** aarch64 Gizlet OS, 640x480 built-in panel.
- **Entry:** one native AArch64 launcher, one launcher icon, no Android and no
  browser/web package.
- **Flow to verify:** install the local `.gzl`, open Pocket Native from the
  Gizlet Launcher, see the Chinese `游戏` / `添加游戏` / `设置` manager screen,
  add a `.cia`/`.3ds` from the ROM folder, start the game, and after the game
  ends return to the manager. Pressing B at the top-level manager exits to
  the Gizlet Launcher.
- **Translation scope:** manager tabs and lists, add-games, top-level
  settings, launch/build status, common confirmation and exit text. Rare
  settings details, help sentences and diagnostics stay in English.
- **ROM folder:** a saved folder in Settings wins. Otherwise the Add games
  view prefers `/media/tf2/roms`, then `/media/tf2`, and only then the old
  library-adjacent fallback. `POCKET_NATIVE_ROM_FOLDER` can override the
  default for a test run.
- **ROM storage:** Settings → Storage → ROM storage switches the `roms`
  folder between the normal library on the system data partition and this
  app's `GIZLET_SHARED_DIR/roms` on the TF1 user partition. Switching moves
  the existing ROM copies and links the folder without rebuilding a game.
  Built `title.so`, saves, mods and settings stay on the system data
  partition: TF1 user space is noexec, so the dynamically loaded
  `title.so` must not move there.
- **Out of scope for now:** handheld Store approval, custom power scripts,
  Download Play, and any changes to game/ROM data.
- **Data:** the empty library and settings go under
  `$GIZLET_SAVE_DIR/library`; the read-only app directory is never used for
  state. The package contains no ROM, no `title.so`, no save, and no user
  data.

## Why there is no web package

Pocket Native needs its 3DS recompiler, a KMS/EGL display path and a direct
handheld gamepad. Those do not run in the Gizlet browser player, so this is
an aarch64 Gizlet OS package only; there is no wasm32 build.

## Gizlet page

The app has a public gizlet.io page through the GitHub-linked route, with the
repository at `github.com/HanQ2333/pocket-native-gizlet` and the latest stable
tag `v0.7.5.4`. It is not yet listed in the handheld Store; the Gizlet API
reports `visibility: published` and `visibility_reason: awaiting editorial
approval`. [Gizlet's listing documentation](https://github.com/gizlet/gizlet/blob/main/docs/gizlet-toml.md#listing)
describes listing as an editorial decision informed by likes and comments,
with no documented threshold or application form.
`.github/workflows/store-ci.yml` builds the package and hands `dist/*.gzl`
to the shared Store workflows: a push to `main` makes a dev release and
pushing `v<version>` makes the stable release. There is no `hosted` field
and no hosted gizlet to create.

## Rebuilding and upstream updates

For a fresh AI context or another machine, use the short
[Pocket Native Gizlet skill](skills/pocket-native-gizlet/SKILL.md): it lists
the four build commands, the local fixes that must survive a merge, and the
minimum facts needed to verify a package. For the next Pocket Native
release, follow [the upstream update playbook](docs/upstream-update.md)
instead of re-porting; it describes the merge path and the files that carry
this fork's changes.

## Build on macOS arm64

Tested on macOS 26.6.2 (Apple silicon) with Rust 1.101.0, Zig 0.17.1 and
Python 3.12. The upstream Rust workspace is pinned by `Cargo.lock`.

Prerequisites:

1. A Rust toolchain with the `aarch64-unknown-linux-gnu` target
   (`rustup target add aarch64-unknown-linux-gnu`).
2. Zig 0.17.1 on `PATH` (set `ZIG=/path/to/zig` to override).
3. Python 3.11 or newer (set `PYTHON=/path/to/python3` to override; macOS's
   built-in `python3` is older).

From the repository root:

```bash
./scripts/dev.sh build
./scripts/dev.sh test
./scripts/dev.sh package
```

The package is written to
`dist/dev.local.pocket-native-0.7.5.4-aarch64-unknown-linux-gnu-lite.gzl`.
`./scripts/dev.sh run` deliberately explains that this device-only app has no
desktop window to run on the Mac.

`SKIP_RUST_BUILD=1 ./scripts/dev.sh package` uses the existing release engine
binary when only `gizlet/launch.c` or package files changed. A normal package
build still recompiles the upstream source with Cargo.

The cross-linker wrapper is adapted from Gizlet's Overeaten repository (MIT).
It targets glibc 2.36 through Zig, and the resulting engine needs only
`libc.so.6` and `libm.so.6` as DT_NEEDED libraries; Gizlet Runtime 1 supplies
the EGL/GLES, GBM and SDL2 libraries it loads at run time.

The Chinese menu font is Noto Sans SC (SIL OFL, from Google Fonts). After
editing `frontend/src/i18n.rs`, regenerate the atlas with:

```bash
python tools/bake_font.py assets/fonts/NotoSansSC.ttf assets/fonts/menu.font frontend/src/i18n.rs
```

That step needs Pillow. `tools/make_store_art.py` recreates the Store icon,
cover and embedded logo atlases from
`assets/logo/source/gizlet-handheld-icon.jpg`; neither script runs during a
normal build.

## Install and smoke test

1. Copy the `.gzl` into TF1's `GIZLETDATA/apps/`, or from a terminal run
   `gizlet install /path/to/the-file.gzl`.
2. Open **Pocket Native Local** from the Gizlet Launcher.
3. The expected screen is the Chinese manager: a row of `游戏`, `添加游戏`,
   `设置`; the game list; and `A 打开   X 开始   B 退出`.
4. Press **B**. It should exit to the Gizlet Launcher without errors.
5. If it fails, the launcher and upstream engine write
   `launch-error.txt` and `library/config/manage/log.txt` under the app's
   `GIZLET_SAVE_DIR` (Gizlet keeps that path internal; capture those files for
   diagnosis).

## Verification completed

- The pinned 0.7.5 source rebuilt as an AArch64 ELF and the packaged `.gzl`
  passed the host-side structure, checksum and ELF checks.
- The 0.1.0 packaged app was extracted and launched in a temporary Ubuntu 24.04
  arm64 VM. It reached the upstream manager screen at 640x480, switched
  through `Games`, `Add games` and `Settings` using a virtual gamepad, and
  exited with status 0 when B was sent. Its screenshots were later replaced
  by the 0.7.5/0.7.5.1 on-device captures. Details and the exact test setup
  are in [docs/gizlet-smoke.md](docs/gizlet-smoke.md).
- This VM test used Xvfb, Mesa llvmpipe and a small wrapper that omitted the
  handheld-only KMS path.
- On the actual RG35XX Plus running Gizlet OS, **0.1.3** selected
  `/dev/dri/card1`, initialized a 640x480 panel at 60 Hz, rendered with Mesa
  Panfrost, selected the `Microsoft X-Box 360 pad` exposed by Gizlet, and
  drew frames continuously (52 panel refreshes in each five-second window).
- The user then confirmed the manager and installed NSMB2 through the
  upstream `3dsrecomp add` path. In 0.1.3, pressing Play exited to the
  Launcher because the manager returned status 4 after writing
  `library/engine/next` and the old launcher had no loop to follow it.
  Version **0.1.4** added that manager → game → manager loop and bundled the
  recompiler tools, but glibc exposed an overlapping-snprintf bug in the
  in-place path builder. Version **0.1.5** fixes the per-game data path.
  The user then confirmed that NSMB2 starts and is playable on the RG35XX
  Plus.
- Version 0.7.5 renders the key-path Chinese UI. Offscreen frames captured
  from the real handheld at both 640x480 and 1024x768 show all Chinese
  glyphs, the game list and settings. With a fresh settings file the
  add-games path displays `/media/tf2/roms`. The app user (UID 20001) can
  list and read `/media/tf2/roms` and the CIA; it cannot write there, which
  is fine because Add games copies into the app's library.
- Build 0.7.5.1 replaces the second Store screenshot with a direct 640x480
  DRM/KMS capture of the currently running NSMB2 game (upscaled to
  1024x768), renames the listing to `3DS 模拟器`, and adds the handheld
  Store notice. The capture read the active scanout framebuffer through a
  small libdrm helper.
- Build 0.7.5.2 adds Settings → Storage → ROM storage. On the RG35XX Plus
  this moved the 1.2GB `roms` folder into the app's
  `GIZLET_SHARED_DIR/roms` on the TF1 user partition through a symlink,
  raising free space on the 4GB system data partition from 2.1GB to
  3.3GB. Both installed games remained listed, Yokai Watch launched from
  the moved ROM, and a forced NSMB2 recompile completed with its ROM still
  on TF1. `title.so`, saves and settings stayed on the system partition.
  The cross-compiled `rom_storage` unit test also passed on the handheld.
  The move runs in a background thread: a progress screen with a percentage
  bar stays responsive, then Storage returns with a success note. Picture
  texture ids now follow pixel content, so switching tabs cannot leave the
  previous row's icon on a game.
- Build 0.7.5.3 fixes adding a game that carries an update while the ROM
  folder is on TF1: copying the update with `std::fs::copy` hit chmod's
  EPERM on exFAT. It now copies bytes only and renames the update into
  place. Re-adding Yokai Watch from its CIA succeeded with the rebuilt
  `3dsrecomp`, restoring both game builds from the intact TF1 ROMs.

- Build 0.7.5.4 shows percentage text in the counted build steps (for
  example `Compiling 25% (3 of 12)`), matching the Storage migration
  screen. The per-console `aes_keys.txt` is never bundled: each user must
  put their own copy in the ROM folder to turn an encrypted CIA into a
  buildable game.

For Gizlet OS, the engine's KMS init tries `/dev/dri/card0`, `card1` and
`card2` and keeps the first with a usable GBM device and KMS resources.
Gizlet's RG35XX split puts the GPU at `card0` and the DSI display controller
at `card1`, so the scan is required. This app also requests the stable
Mesa/Panfrost stack (`GIZLET_GPU_DRIVER=mesa`) for its engine launch: the
experimental G31 stack rejected one of the engine's GLES shaders. The app
prefers Gizlet's `gizlet-vpad/` gamepad, because the raw H700 input node is
root-only inside the Gizlet sandbox.

## Directory layout at run time

```text
$GIZLET_APP_DIR/             read-only package
  bin/launch                 our AArch64 C launcher
  engine/pocket-native       rebuilt upstream 0.7.5 engine
  engine/titles/             upstream title profiles
  icon.png                   local test icon
  licenses/                  upstream license notices
$GIZLET_SAVE_DIR/library/    writable state (created on first launch)
  config/manage/             engine manager settings and log
  games/ roms/ saves/ mods/ cheats/ textures/ amiibo/ filters/
```

## Controls

The manager uses Pocket Native's existing controls: D-pad to move, A to
open/confirm, B to go back or quit, X to play, and START to add selected
games. A/B swapping and full controller remapping remain upstream settings.

## License and credits

The upstream code and its license notices are unchanged; see [LICENSE](LICENSE),
[CREDITS.md](CREDITS.md) and [UPSTREAM_README.md](UPSTREAM_README.md). The
engine contains upstream multiplayer code under
GPL-3.0-or-later, so the combined packaged binary is distributed under
`GPL-3.0-or-later`. The new Gizlet launcher, build files and Chinese metadata
were written for this port. The app/cover art is based on an image supplied
by the project owner. The upstream Pocket Native logo is not used.
