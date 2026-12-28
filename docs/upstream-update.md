# Updating from a newer Pocket Native release

Current upstream base: **0.7.5**, commit
`2799914381a9d576ce30abf5f305778b53e256cb`.

This repository is a downstream fork. A new upstream release should be
merged into it, not re-ported from scratch. Most of the diff is our Gizlet
integration, metadata, art and Chinese lookup; the engine-side changes are
small and localized.

## Fastest path (recommended)

1. Fetch the new upstream tag and read its release notes. Keep the old tag.
2. From `main`, make a branch:

   ```sh
   git fetch upstream --tags
   git switch -c sync/0.7.6
   git merge --no-commit upstream/0.7.6
   ```

   Git will probably auto-merge most files. Review conflicts and only the
   files listed under "Divergence" below.
3. Update `gizlet.toml`'s `version` to the new upstream `Cargo.toml` version,
   and update the pin in `README.md`, `AGENTS.md`, and this file.
4. If upstream ships refreshed recompiler tools, replace `vendor/pocket-native-0.7.5/tools`
   (rename the vendor directory to the new version) and adjust
   `scripts/package.sh` and the `SOURCE`/license notes. The tools bundle is
   needed for Add games; do not skip this if upstream changed it.
5. Run `./scripts/dev.sh test`, `./scripts/dev.sh build`,
   `./scripts/dev.sh package`. Install on the handheld and check:
   card1 display + Mesa, Gizlet virtual pad, Add games from TF2, Play,
   game-exit → manager, Chinese glyphs, and the 1024x768 screenshots.
6. Commit, push `main` (dev release), then tag `v<new version>` for stable.
   Never force-push or rewrite an already published tag.

If upstream did not touch the manager/menu, this is normally a small merge
and one rebuild (well under an hour of work). A refactor of `manage.rs` or
`menu.rs` may take longer because the Chinese lookup and screenshot hook may
need updating. Estimate: about 1–3 hours for a clean merge, 3–6 hours for a
larger UI refactor.

## Where this fork diverges (the files to protect during a merge)

| Area | Files | What to preserve |
| --- | --- | --- |
| KMS | `engine/gpu/src/raster/gles/display.rs` | Scan `card0`, `card1`, `card2` for usable KMS/GBM; Gizlet's DSI is card1 |
| Pad | `frontend/src/input.rs` | Prefer `gizlet-vpad/`, accept `Microsoft X-Box 360 pad` |
| Chinese | `frontend/src/i18n.rs`, `frontend/src/font.rs`, `assets/fonts/menu.font`, `assets/fonts/NotoSansSC*` | Localize both measure and draw; key-path strings only |
| Folder | `frontend/src/installed.rs`, `frontend/src/manage.rs`, `frontend/src/rom_storage.rs` | Default `/media/tf2/roms`; saved folder wins; optional TF1 `GIZLET_SHARED_DIR/roms` with `title.so` staying on p3 |
| Launcher | `gizlet/launch.c` | Manager status 4 → `next` → game; status 3 reset; return to manager; Mesa override; symlinks per mount |
| Gizlet package | `gizlet.toml`, `scripts/`, `store/`, `assets/logo/`, `vendor/` | Gizlet-facing metadata, build scripts, art, tools |
| Store | `.github/workflows/store-ci.yml` | GitHub-linked Store route only; no `hosted` field |

There are also small hooks: `lib.rs` declares `i18n`, `manage.rs` has the
`POCKET_NATIVE_START_PAGE` screenshot-only entry, and `font.rs` includes the
two logo atlases. Upstream changes elsewhere should merge without work.

## Prefer this over rebasing or re-porting

- **Merge** preserves published history and tags. Rebase is only for an
  unpublished private branch, and would require force-pushing.
- **Do not** start from upstream's release zip and redo the Gizlet port. The
  launcher loop, card scan, vpad choice, i18n hook and TF2 default are not in
  upstream and would all have to be re-written.
- **If upstream itself fixes the card scan, virtual pad or a shader issue**,
  delete the corresponding local fix and its paragraph in this document;
  that makes future merges smaller. Check upstream code before blindly
  replaying a patch.
- **Prebuilt binary shortcut:** if a new upstream release already runs on
  Gizlet without source fixes, replacing only its `pocket-native` binary and
  `titles/` under our launcher is possible but loses our Chinese UI. It is
  only a quick compatibility test, not the release path.

## Minimal context for a future AI

Read `README.md`, `AGENTS.md`, and
`skills/pocket-native-gizlet/SKILL.md` first. Run the four commands in the
skill; do not read the whole engine or vendor trees unless a merge conflict
puts you there. Use `git diff` to see this fork's patches rather than
re-reading the source.
