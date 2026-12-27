#!/usr/bin/env python3
"""Host-side checks for the Gizlet package and its localized menu font."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import subprocess
import struct
import sys
import tomllib
import zipfile


ROOT = Path(__file__).resolve().parent.parent


def fail(message: str) -> None:
    raise SystemExit(f"FAIL: {message}")


def main() -> None:
    spec = tomllib.loads((ROOT / "gizlet.toml").read_text(encoding="utf-8"))
    cargo = tomllib.loads((ROOT / "Cargo.toml").read_text(encoding="utf-8"))
    source_version = cargo["workspace"]["package"]["version"]
    build_version = spec["version"]
    # The port may add a dotted packaging revision (0.7.5.1), and the Store CI
    # version action appends "-dev.<run>" on the runner. The checked-in file
    # only keeps the plain source version plus an optional packaging revision.
    plain = build_version.split("-dev.", 1)[0]
    valid_plain = plain == source_version or re.fullmatch(re.escape(source_version) + r"(?:\.\d+)+", plain)
    if not valid_plain:
        fail("gizlet.toml version does not match the source Cargo.toml version")
    package, = spec["packages"]
    package_path = ROOT / "dist" / (
        f"{spec['id']}-{spec['version']}-{package['target']}-{package['tier']}.gzl"
    )
    launcher = (ROOT / "gizlet" / "launch.c").read_text(encoding="utf-8")
    for forbidden in ("systemctl", "emulationstation", "sudo", "/dev/uinput"):
        if forbidden.lower() in launcher.lower():
            fail(f"launcher contains a system-level dependency: {forbidden}")
    if spec["id"] != "dev.local.pocket-native" or package["entry"] != "bin/launch":
        fail("unexpected app identity or entry")
    check_chinese_font()
    if not package_path.is_file():
        print("PASS: source checks (package not built yet)")
        return
    with zipfile.ZipFile(package_path) as archive:
        names = archive.namelist()
        for required in (
            "bin/launch",
            "engine/pocket-native",
            "engine/tools/3dsrecomp",
            "engine/tools/llvm.zst",
            "manifest.json",
            "CHECKSUMS",
            "icon.png",
        ):
            if required not in names:
                fail(f"missing {required}")
        if any(name.startswith("games/") or name.endswith((".3ds", ".cia", ".cci", ".cxi")) for name in names):
            fail("package contains game data")
        manifest = json.loads(archive.read("manifest.json"))
        if manifest["schema"] != 1 or manifest["entry"] != "bin/launch":
            fail("unexpected manifest")
        if manifest["id"] != spec["id"] or manifest["version"] != spec["version"]:
            fail("manifest identity does not match gizlet.toml")
        checksum_lines = archive.read("CHECKSUMS").decode("utf-8").splitlines()
        expected = set(names) - {"CHECKSUMS"}
        seen: dict[str, str] = {}
        for line in checksum_lines:
            digest, name = line.split("  ", 1)
            seen[name] = digest
        if set(seen) != expected:
            fail("CHECKSUMS coverage mismatch")
        for name, digest in seen.items():
            if hashlib.sha256(archive.read(name)).hexdigest() != digest:
                fail(f"checksum mismatch: {name}")
        for name in ("bin/launch", "engine/pocket-native"):
            path = ROOT / "dist" / "app" / name
            with path.open("rb") as stream:
                header = stream.read(20)
            if header[:4] != b"\x7fELF" or header[4] != 2 or int.from_bytes(header[18:20], "little") != 183:
                fail(f"{name} is not a 64-bit AArch64 ELF")
            mode = (path.stat().st_mode & 0o777)
            if mode & 0o111 != 0o111:
                fail(f"{name} is not executable")
    subprocess.run([sys.executable, "-m", "py_compile", str(ROOT / "scripts" / "pack.py")], check=True)
    print("PASS: Gizlet package structure, version, checksums and Chinese font")


def check_chinese_font() -> None:
    """Every non-ASCII character in the lookup must be present in the atlas."""
    data = (ROOT / "assets" / "fonts" / "menu.font").read_bytes()
    if data[:4] != b"PNF1":
        fail("menu.font is not a PNF1 atlas")
    _, _, faces = struct.unpack_from("<HHH", data, 4)
    offset = 10
    glyphs: set[int] = set()
    for _ in range(faces):
        _, _, _, count = struct.unpack_from("<HHHH", data, offset)
        offset += 8
        for _ in range(count):
            glyph, = struct.unpack_from("<I", data, offset)
            glyphs.add(glyph)
            offset += 18
    lookup = (ROOT / "frontend" / "src" / "i18n.rs").read_text(encoding="utf-8")
    missing = sorted({char for char in lookup if ord(char) >= 128 and ord(char) not in glyphs})
    if missing:
        fail("Chinese font is missing glyphs from i18n.rs: " + " ".join(missing[:20]))


if __name__ == "__main__":
    main()
