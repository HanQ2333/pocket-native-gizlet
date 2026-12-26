#!/usr/bin/env python3
"""Pack the staged Gizlet app folder and its Schema-1 .gzl."""

import hashlib
import json
from pathlib import Path
import sys
import tomllib
import zipfile


def main(project_dir: str) -> int:
    root = Path(project_dir).resolve()
    spec = tomllib.loads((root / "gizlet.toml").read_text(encoding="utf-8"))
    package, = (
        item for item in spec["packages"]
        if item["target"] == "aarch64-unknown-linux-gnu" and item["tier"] == "lite"
    )
    app = root / "dist/app"
    if not app.is_dir():
        raise SystemExit(f"missing staged app folder: {app}")

    manifest = {"schema": 1}
    for key in ("id", "name", "names", "version", "description", "descriptions", "color", "runtime"):
        if key in spec:
            manifest[key] = spec[key]
    for key in ("target", "tier", "entry"):
        manifest[key] = package[key]
    if "icon" in spec:
        manifest["icon"] = "icon.png"

    (app / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )

    checksum_path = app / "CHECKSUMS"
    if checksum_path.exists():
        checksum_path.unlink()
    paths = sorted(path for path in app.rglob("*") if path.is_file())
    lines = []
    for path in paths:
        with path.open("rb") as source:
            digest = hashlib.file_digest(source, "sha256").hexdigest()
        lines.append(f"{digest}  {path.relative_to(app).as_posix()}\n")
    checksum_path.write_text("".join(lines), encoding="utf-8", newline="\n")

    output = root / "dist" / (
        f"{manifest['id']}-{manifest['version']}-{manifest['target']}-{manifest['tier']}.gzl"
    )
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED, allowZip64=False) as archive:
        for path in [*paths, checksum_path]:
            archive.write(path, path.relative_to(app).as_posix())
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
