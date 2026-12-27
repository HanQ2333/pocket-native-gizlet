# Pocket Native 0.7.5 recompiler tools

`tools/` is the engine tools directory from the upstream 0.7.5 handheld
package at commit `2799914381a9d576ce30abf5f305778b53e256cb`. It contains
`3dsrecomp`, `llvm.zst`, the C headers it uses, `shared_font.bin`, and its
`LICENSES.txt`. It is included so Add games can run on the handheld without
downloading a separate tool bundle.

The engine executable and title profiles are rebuilt from the pinned source;
only this compiled upstream tool bundle is vendored because its LLVM blob is
part of the release build.
