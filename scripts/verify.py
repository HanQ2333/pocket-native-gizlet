#!/usr/bin/env python3
"""Host-side checks for the phase-A Gizlet smoke package."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tomllib
import zipfile


ROOT = Path(__file__).resolve().parent.parent


def fail(message: str) -> None:
    raise SystemExit(f"FAIL: {message}")


def main() -> None:
    spec = tomllib.loads((ROOT / "gizlet.toml").read_text(encoding="utf-8"))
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
    print("PASS: phase-A Gizlet smoke package structure and checksums")


if __name__ == "__main__":
    main()
