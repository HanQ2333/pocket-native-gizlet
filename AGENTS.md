# Pocket Native Local for Gizlet OS

A local-only Gizlet OS smoke test for Pocket Native 0.7.5. Setup, controls,
layout and the current phase-A scope are in
[README.md](README.md).

## Commands

Run these from the repository root. Set `PYTHON` to a Python 3.11+ executable
when the system `python3` is older.

| Command | Does |
| --- | --- |
| `./scripts/dev.sh run` | Explains that this device-only Gizlet app has no macOS desktop runner |
| `./scripts/dev.sh build` | Cross-compiles upstream `pocket-native` for aarch64-unknown-linux-gnu |
| `./scripts/dev.sh test` | Runs host-side source and built-package checks without a handheld |
| `./scripts/dev.sh package` | Writes the `.gzl` for aarch64-unknown-linux-gnu/lite to `dist/` |

`./scripts/dev.sh test` must pass before each commit. Run
`./scripts/dev.sh package` after changing the build, packaging, assets or
`gizlet.toml`.

## Gizlet rules

- `gizlet.toml` is the device-facing source of truth. Keep the app id, target
  and save layout stable once a device has used them.
- **Phase A only:** do not add game-launch, recompiler, localization or Store
  publishing work without a fresh user instruction. Keep this build English
  and local-only.
- The read-only app directory is `GIZLET_APP_DIR`; state belongs under
  `GIZLET_SAVE_DIR`. Never hard-code `/data` or `/media/tf1`.
- Gizlet apps are unprivileged: do not add root, systemctl, EmulationStation,
  `/dev/uinput`, `/sys` writes or other system-level operations.
- Do not include ROMs, `title.so`, saves, BIOS files or other user game data
  in a `.gzl`. Do not add the upstream Pocket Native logo; the upstream
  license reserves it for approved releases. Use the original test art in
  `store/`.
- A native Gizlet entry must remain an executable AArch64 ELF. Do not replace
  `bin/launch` with a shell script.
- Record third-party assets and copied code in `ASSETS.md`. Keep upstream
  `LICENSE`, `CREDITS.md` and font license notices intact.

Started with [gizlet/skill](https://github.com/gizlet/skill) at
`662b75076cebcbc89ce2a69692c6822e8fbb6a76`. Upstream Pocket Native is pinned at
`2799914381a9d576ce30abf5f305778b53e256cb`.
