# Gizlet OS smoke and localization test

Date: 2026-12-27

## Scope

This file records the phased bring-up of the Gizlet OS build: the initial
manager smoke test, the on-device display/input and game-launch fixes, and
the 0.7.5 Simplified Chinese key-path UI. The early smoke test only checked
that the manager started, drew and exited; later sections record the
on-device game build/play check.

## Host build

- Host: macOS 26.6.2, Apple silicon
- Rust: 1.101.0, target `aarch64-unknown-linux-gnu`
- Zig: 0.17.1
- Source: Pocket Native commit `2799914381a9d576ce30abf5f305778b53e256cb`
- Package: `dev.local.pocket-native-0.7.5.5-aarch64-unknown-linux-gnu-lite.gzl`

The rebuilt engine was stripped by Cargo and has `libc.so.6` and
`libm.so.6` as its only DT_NEEDED libraries. It loads EGL/GLES, GBM and SDL2
at run time; Gizlet Runtime 1 supplies those.

## Linux VM smoke

This offscreen VM check was run against 0.1.0, before the Gizlet-device-only
display and virtual-gamepad fixes in 0.1.2 and 0.1.3.

The package was copied to a temporary Ubuntu 24.04 arm64 Lima VM, extracted
with Python's zipfile (the ZIP records 0755 modes for both ELF files), and
started through its real `bin/launch` entry with:

```text
GIZLET_APP_DIR=/tmp/pn-app
GIZLET_SAVE_DIR=/tmp/pn-save
GIZLET_RUNTIME_1=/tmp/fake-rt
```

`/tmp/fake-rt/bin/gizlet-run` only ran `unset ZAKURO_KMS; exec "$@"`, because
the VM has no handheld DRM panel. The VM used Xvfb, Mesa llvmpipe and
`ZAKURO_PANEL_SHOT` for the offscreen frames. This is an emulation of the
Gizlet launch environment, not Gizlet OS itself.

The process logged the upstream manager line `0 games, 0 to update, 7.5 GB
free`. A `python3-evdev` uinput device named `Virtual Gamepad` was used to
press L1, R1 and B. The log reported:

```text
INFO pocket_native::input: buttons from Virtual Gamepad, numbered the usual way
INFO pocket_native::manage: 0 games, 0 to update, 7.5 GB free
```

The runs exited with status 0 after sending B. The captured 640x480 frames
showed the empty library as expected and the unmodified English UI. Those
early VM captures have since been replaced by the 0.7.5/0.7.5.1 on-device
captures under `store/screenshots/`.

## RG35XX Plus Gizlet OS check

On 2026-12-27, 0.1.3 was installed with `gizlet install` and started with
`gizlet start dev.local.pocket-native` on the actual RG35XX Plus (Gizlet OS,
Anbernic RG35XX 2024 board). Its log showed:

```text
display on /dev/dri/card1
panel 640x480 at 60.000 Hz
drawing with OpenGL ES on Mali-G31 MC1 (Panfrost) (OpenGL ES 3.1 Mesa 26.3.2)
buttons from Microsoft X-Box 360 pad, numbered the usual way
0 games, 0 to update, 3.6 GB free
```

It kept presenting frames (`pictures up ... 52` every five seconds) without
the earlier G31 shader error. Before 0.1.3, the failures were: only
`/dev/dri/card0` tried (Gizlet's DSI controller is `card1`), the raw H700
input node unreadable inside the sandbox, and the experimental G31 GLES stack
rejecting an engine shader.

The user confirmed the manager displayed and controls worked, then added
`New Super Mario Bros. 2 Gold Edition (CN).cia` using the on-card recompiler:
the built title is `0004000000137E00` with a 9.2 MB `title.so` and a 343 MB
`roms/0004000000137E00.3ds`; the log showed `1 games, 0 to update`.
Pressing Play in 0.1.3 exited to the Launcher because the manager returns
status 4 after writing `library/engine/next` and the old launcher simply
exited. Version 0.1.4:

- forks Pocket Native and waits for it, so the manager can return 4;
- reads and removes `engine/next`, launches the selected game with the
  per-game `ZAKURO_DATA`/`ZAKURO_RECOMPILED`/shader/vertex settings;
- returns to the manager after the game exits and restarts a game when it
  returns status 3 (Reset);
- bundles `3dsrecomp` and `llvm.zst` and links them from the current
  read-only app mount into the writable `library/engine/`.

The first 0.1.4 install on the device passed the host test but failed its
first Play because `join()` built in-place paths with overlapping
`snprintf()`. glibc produced a bad save path; its `make_dirs()` failed and
`launch-error.txt` said `could not prepare this game's data folder`.
Version 0.1.5 formats into a temporary buffer before copying back, so the
per-game data path `saves/0004000000137E00` is valid. This was found from the
real-device launch-error file and manager log.

The user then confirmed that NSMB2 starts and is playable on 0.1.5.

## 0.7.5: Simplified Chinese key-path UI

- `frontend/src/i18n.rs` holds the offline English → Simplified Chinese
  lookup and small dynamic forms (counts, sizes, progress). It is selected
  by `GIZLET_LANG=zh-CN`; other languages use the upstream English text.
- `assets/fonts/menu.font` was rebuilt with Noto Sans SC Medium (OFL) and
  contains every non-ASCII character in the lookup. The font stays in the
  packaged engine, not a runtime download.
- The Chinese coverage is the manager tabs/list, Add games, top-level
  Settings, launch/build labels and the frequent pause-menu labels. Deep
  settings, help paragraphs and diagnostics remain English.
- Chinese UI frames were rendered from the real handheld with the offscreen
  `ZAKURO_PANEL_SHOT` path at 640x480 and 1024x768. The 1024x768 captures
  show `游戏`, `设置`, `开始游戏` and common settings.
- At the owner's request the Store icon, cover and the embedded manager
  header/loading logos use the 3DS-style handheld image supplied as
  `assets/logo/source/gizlet-handheld-icon.jpg`. The three screenshots were
  recaptured after that change and show the new icon at the top left.
- With `rom_folder` removed from a fresh settings file, the Add games view
  showed `/media/tf2/roms`, proving the new default selection. A saved
  folder still wins. The order is `POCKET_NATIVE_ROM_FOLDER` override,
  `/media/tf2/roms`, `/media/tf2`, then the old library-adjacent fallback.
- As UID 20001 the handheld can list `/media/tf2`, list `/media/tf2/roms`,
  and read `nsmb2_gold_cn.cia` (header read succeeded). Creating a file in
  `/media/tf2/roms` is denied by the Gizlet mount. Add games only reads the
  source and copies it into the library; `keep_rom` defaults to On.
- Build 0.7.5.1 replaces the second Store screenshot with a direct 640x480
  DRM/KMS scanout capture of the currently running NSMB2 game (upscaled to
  1024x768). It also renames the listing to `3DS 模拟器` and adds the
  handheld-Store notice to the README, description and about page. The
  capture read the active CRTC framebuffer through a small libdrm helper.
- Gizlet reports `visibility: published` and
  `visibility_reason: awaiting editorial approval`. Its documentation says
  handheld Store listing is an editorial decision informed by likes and
  comments, with no documented numeric threshold or application form.

## 0.7.5.2: ROM storage in TF1 user space

- On this four-partition TF1 card, p3 is a 4GB ext4 system data partition
  mounted at `/var/lib/gizlet`, and p4 is a 26GB exFAT user partition
  mounted at `/media/tf1`. The Pocket Native library was entirely on p3
  (`library/roms` was 1.2GB); p4 had about 40MB used.
- Settings → Storage → ROM storage switches `library/roms` between its
  normal directory and a symlink to this app's `GIZLET_SHARED_DIR/roms`.
  The app writes only to its own TF1 shared directory; `/media/tf1` stays
  read-only and noexec for it. Only ROMs move. `games/title.so`, saves,
  mods and settings stay on p3 because `title.so` is loaded with dlopen.
- The first real move failed with `Operation not permitted`: Rust's
  `std::fs::copy` also tries to copy source permission bits, and chmod on
  this exFAT shared mount is EPERM. `rom_storage.rs` now writes bytes with
  `File::create` plus `std::io::copy`, stages a `.part` file and renames it.
  The aarch64 unit test for moving the folder to TF1 and back passed on the
  handheld.
- Moving the real 1.2GB folder with the controller left
  `library/roms -> /media/tf1/shared/dev.local.pocket-native/roms`; the
  three ROM/update files were on p4 and p3 free space rose from 2.1GB to
  3.3GB. Both games stayed in the Games list with unchanged sizes.
  Yokai Watch launched from the TF1-resident ROM through its LEVEL-5
  startup logo and ran at about 30 fps.
- To exercise a rebuild, its NSMB2 `games/.../built.txt` was temporarily
  changed to `0.7.4`; choosing Update all then produced a new
  `title.so` (mtime 00:46:02), wrote `built.txt` back to `0.7.5`, and left
  the ROM symlink on TF1. The app then returned to the NSMB2 page showing
  0.7.5 and Up to date.
- The first 0.7.5.2 build moved ROMs synchronously on the UI thread; the
  owner reported the whole screen frozen for the 1.2GB copy. The move now
  runs in a worker thread while the UI draws a progress screen. On
  0.7.5.2-dev.15, a TF1-to-system move showed `2%` after one second and
  `45%` after five seconds, then returned to Storage with
  `ROM 已移回系统分区`; a system-to-TF1 move returned with
  `ROM 已移到 TF1 用户空间`. Both finished in about two to three minutes.
- The icon cache bug reported earlier came from the overlay keeping picture
  textures by row index and 48x48 size. The Games page's first row cached
  Mario's icon; the Add games page's first row (Yokai Watch) then reused
  that id without uploading its own pixels. The picture id now hashes the
  tag, size, pixels and filtering, so a changed icon gets a new texture.
- Build 0.7.5.3 fixes adding a game carrying an update while `roms` is on
  TF1. The updater's `std::fs::copy(update, part)` again hit exFAT chmod's
  EPERM at `...update.3ds.part`. `kit.rs` now copies bytes with
  `File::create` and `std::io::copy` and renames the result. This was
  found while re-adding NSMB2/Yokai Watch after a test interruption had
  left `.roms-restored` partial and their build folders missing; saves and
  all three TF1 ROM files were intact.
- On 0.7.5.3-dev.19, selecting only `本体.cia` in Add games got through
  `== copying its update` with the rebuilt `3dsrecomp`, then built
  `title.so` and wrote `built.txt` 0.7.5 for `00040000000CF400`. Both games
  were back in the Games list, with the ROMs still on TF1 and saves intact.

- Build 0.7.5.4 adds the percentage to count-based build progress text
  (`Compiling 25% (3 of 12)`), with the matching Chinese dynamic form.
- Build 0.7.5.5 bundles a public AES key set at
  `vendor/pocket-native-0.7.5/tools/aes_keys.txt`, copied to
  `engine/tools/aes_keys.txt` in the package. The recompiler and manager check
  the user's own file next to the ROM and in the library root first, then
  this bundled file. For Pocket Native the Boot9 `generatorConstant` line
  was also copied as the `generator` alias its loader expects.

## Remaining manual checks

1. Exit the in-game menu and confirm it returns to the Pocket Native manager.
2. Press B at the top-level manager and confirm it returns to Gizlet Launcher.
