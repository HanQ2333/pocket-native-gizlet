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
    def compile_launcher(self, temp: Path) -> Path:
        cc = shutil.which("cc") or shutil.which("clang")
        if cc is None:
            self.skipTest("no host C compiler")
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
        return binary

    def test_launcher_sets_writable_paths_and_arguments(self) -> None:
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
            binary = self.compile_launcher(temp)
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

    def test_launcher_follows_next_and_returns_to_manager(self) -> None:
        with tempfile.TemporaryDirectory(prefix="pocket-native-next-test.") as raw:
            temp = Path(raw).resolve()
            app = temp / "app"
            (app / "engine" / "titles").mkdir(parents=True)
            (app / "engine" / "tools").mkdir(parents=True)
            (app / "engine" / "pocket-native").write_text("", encoding="utf-8")
            runtime = temp / "runtime"
            (runtime / "bin").mkdir(parents=True)
            capture = temp / "capture.txt"
            calls = temp / "calls.txt"
            gizlet_run = runtime / "bin" / "gizlet-run"
            gizlet_run.write_text(
                "#!/bin/sh\n"
                "count=$(cat \"$CALLS\" 2>/dev/null || echo 0)\n"
                "count=$((count + 1))\n"
                "echo \"$count\" > \"$CALLS\"\n"
                "{\n"
                "  echo \"CALL=$count\"\n"
                "  printf 'ARG=%s\\n' \"$@\"\n"
                "  echo \"PWD=$(pwd)\"\n"
                "  printf 'DATA=%s\\n' \"$ZAKURO_DATA\"\n"
                "  printf 'RECOMP=%s\\n' \"$ZAKURO_RECOMPILED\"\n"
                "  printf 'SHADER=%s\\n' \"$ZAKURO_SHADER_MANIFEST\"\n"
                "  printf 'VERTEX=%s\\n' \"$ZAKURO_VERTEX_LIST\"\n"
                "  printf 'LOG=%s\\n' \"$POCKET_NATIVE_LOG\"\n"
                "} >> \"$CAPTURE\"\n"
                "if [ \"$2\" = \"--manage\" ] && [ \"$count\" -eq 1 ]; then\n"
                "  printf '%s\\n' 0004000000137E00 > \"$ZAKURO_ROOT/engine/next\"\n"
                "  exit 4\n"
                "fi\n"
                "exit 0\n",
                encoding="utf-8",
            )
            gizlet_run.chmod(0o755)
            binary = self.compile_launcher(temp)
            save = temp / "save"
            (save / "library" / "games" / "0004000000137E00").mkdir(parents=True)
            env = {
                "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
                "GIZLET_APP_DIR": str(app),
                "GIZLET_SAVE_DIR": str(save),
                "GIZLET_RUNTIME_1": str(runtime),
                "CAPTURE": str(capture),
                "CALLS": str(calls),
            }
            result = subprocess.run([binary], env=env, text=True, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            blocks: list[dict[str, list[str]]] = []
            for line in capture.read_text(encoding="utf-8").splitlines():
                if line.startswith("CALL="):
                    blocks.append({"CALL": [line.split("=", 1)[1]]})
                else:
                    key, value = line.split("=", 1)
                    blocks[-1].setdefault(key, []).append(value)
            self.assertEqual(len(blocks), 3)
            self.assertEqual(blocks[0]["ARG"], [str(app / "engine" / "pocket-native"), "--manage"])
            self.assertEqual(blocks[1]["ARG"], [str(app / "engine" / "pocket-native"), str(save / "library" / "roms" / "0004000000137E00.3ds")])
            self.assertEqual(blocks[2]["ARG"], [str(app / "engine" / "pocket-native"), "--manage"])
            ident = str(save / "library" / "games" / "0004000000137E00")
            self.assertEqual(blocks[1]["DATA"], [str(save / "library" / "saves" / "0004000000137E00")])
            self.assertEqual(blocks[1]["RECOMP"], [str(Path(ident) / "title.so")])
            self.assertEqual(blocks[1]["SHADER"], [str(save / "library" / "saves" / "0004000000137E00" / "shaders.txt")])
            self.assertEqual(blocks[1]["LOG"], [str(save / "library" / "saves" / "0004000000137E00" / "log.txt")])
            self.assertEqual(blocks[1]["PWD"], [ident])
            self.assertFalse((save / "library" / "engine" / "next").exists())


if __name__ == "__main__":
    unittest.main()
