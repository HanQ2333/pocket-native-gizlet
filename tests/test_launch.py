#!/usr/bin/env python3
"""Host-side test of the phase-A launcher's directory and environment mapping."""

from __future__ import annotations

import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parent.parent


class LaunchTest(unittest.TestCase):
    def test_launcher_sets_writable_paths_and_arguments(self) -> None:
        cc = shutil.which("cc") or shutil.which("clang")
        if cc is None:
            self.skipTest("no host C compiler")
        with tempfile.TemporaryDirectory(prefix="pocket-native-launch-test.") as raw:
            temp = Path(raw).resolve()
            app = temp / "app"
            (app / "engine" / "titles").mkdir(parents=True)
            (app / "engine" / "pocket-native").write_text("", encoding="utf-8")
            runtime = temp / "runtime"
            (runtime / "bin").mkdir(parents=True)
            capture = temp / "capture.txt"
            gizlet_run = runtime / "bin" / "gizlet-run"
            gizlet_run.write_text(
                "#!/bin/sh\n"
                "{\n"
                "  printf '%s\\n' \"$@\"\n"
                "  printf 'ROOT=%s\\n' \"$ZAKURO_ROOT\"\n"
                "  printf 'DATA=%s\\n' \"$ZAKURO_DATA\"\n"
                "  printf 'TITLES=%s\\n' \"$POCKET_NATIVE_TITLES\"\n"
                "  printf 'CONFIG=%s\\n' \"$POCKET_NATIVE_CONFIG\"\n"
                "  printf 'LOG=%s\\n' \"$POCKET_NATIVE_LOG\"\n"
                "  printf 'CARRIED=%s\\n' \"$POCKET_NATIVE_CARRIED_DRIVERS\"\n"
                "  printf 'GPU=%s\\n' \"$GIZLET_GPU_DRIVER\"\n"
                "} > \"$CAPTURE\"\n",
                encoding="utf-8",
            )
            gizlet_run.chmod(0o755)
            binary = temp / "launch-host"
            subprocess.run(
                [
                    cc,
                    "-std=c11",
                    "-Wall",
                    "-Wextra",
                    "-Werror",
                    str(ROOT / "gizlet" / "launch.c"),
                    "-o",
                    str(binary),
                ],
                check=True,
            )
            save = temp / "save"
            env = {
                "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
                "GIZLET_APP_DIR": str(app),
                "GIZLET_SAVE_DIR": str(save),
                "GIZLET_RUNTIME_1": str(runtime),
                "CAPTURE": str(capture),
            }
            result = subprocess.run([binary], env=env, text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            lines = capture.read_text(encoding="utf-8").splitlines()
            values = dict(line.split("=", 1) for line in lines[2:])
            self.assertEqual(lines[0], str(app / "engine" / "pocket-native"))
            self.assertEqual(lines[1], "--manage")
            root = str(save / "library")
            self.assertEqual(values["ROOT"], root)
            self.assertEqual(values["DATA"], str(save / "library" / "config" / "manage"))
            self.assertEqual(values["TITLES"], str(app / "engine" / "titles"))
            self.assertEqual(values["CONFIG"], str(save / "library" / "config"))
            self.assertEqual(values["LOG"], str(save / "library" / "config" / "manage" / "log.txt"))
            self.assertEqual(values["CARRIED"], str(save / "library" / "no-carried-drivers"))
            self.assertEqual(values["GPU"], "mesa")
            for child in ("games", "roms", "saves", "mods", "cheats", "textures", "amiibo", "filters", "engine"):
                self.assertTrue((Path(root) / child).is_dir(), child)
            self.assertTrue((Path(root) / "config" / "manage").is_dir())


if __name__ == "__main__":
    unittest.main()
