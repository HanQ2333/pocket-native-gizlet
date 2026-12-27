# Pocket Native Local for Gizlet OS

A community Gizlet OS adaptation of Pocket Native 0.7.5. Setup, controls,
layout and the current local scope are in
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

For a rebuild on another device or with a fresh AI context, use
`skills/pocket-native-gizlet/SKILL.md`. For a newer upstream release, read
`docs/upstream-update.md` first.

## Gizlet rules

- `gizlet.toml` is the device-facing source of truth. Keep the app id, target
  and save layout stable once a device has used them.
- **Local scope:** the 0.7.5 key-path Simplified Chinese UI is the agreed
  scope; leave rare/deep settings and diagnostics in English. The owner has
  authorized the first GitHub-linked Store release.
- **Release route (chosen by the user):** GitHub-linked gizlet at
  `github.com/HanQ2333/pocket-native-gizlet`. Do not use the hosted
  `gizlet-publish.py create` route. The GitHub CLI has a persistent global
  login as HanQ2333; use `gh` from a login shell or `~/.local/bin/gh`.
- The read-only app directory is `GIZLET_APP_DIR`; state belongs under
  `GIZLET_SAVE_DIR`. Never hard-code `/data` or `/media/tf1`.
- `GIZLET_APP_DIR` is a new mount path on every launch. Any link created in
  the save folder must be refreshed on each launch, or be a real file.
- Gizlet apps are unprivileged: do not add root, systemctl, EmulationStation,
  `/dev/uinput`, `/sys` writes or other system-level operations.
- Do not include ROMs, `title.so`, saves, BIOS files or other user game data
  in a `.gzl`. Do not add the upstream Pocket Native logo; the upstream
  license reserves it for approved releases. Use the owner-supplied art in
  `store/`.
- A native Gizlet entry must remain an executable AArch64 ELF. Do not replace
  `bin/launch` with a shell script.
- Record third-party assets and copied code in `ASSETS.md`. Keep upstream
  `LICENSE`, `CREDITS.md` and font license notices intact.

Started with [gizlet/skill](https://github.com/gizlet/skill) at
`662b75076cebcbc89ce2a69692c6822e8fbb6a76`. Upstream Pocket Native is pinned at
`2799914381a9d576ce30abf5f305778b53e256cb`.
