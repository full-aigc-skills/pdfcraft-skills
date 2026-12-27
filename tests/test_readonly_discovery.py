"""查询原生命令须保留运行时目录，不触发安装。"""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/pdfcraft-cli/scripts"


class ReadOnlyDiscoveryTest(unittest.TestCase):
    def test_live_discovery_with_missing_runtime_never_installs(self):
        with TemporaryDirectory() as temporary:
            base = Path(temporary)
            missing = base / "runtime"
            absent_archive = base / "absent.zip"
            plan = base / "plan.json"
            plan.write_text(json.dumps({
                "domain": "pdfcraft",
                "steps": [{"command": "bookmark_list", "params": {"doc": 1}}],
            }))
            for args in (["list"], ["describe", "bookmark_list"], ["check", str(plan)]):
                with self.subTest(action=args[0]):
                    result = subprocess.run(
                        [sys.executable, "-I", "-B", str(SCRIPTS / "commands.py"), *args,
                         "--runtime-home", str(missing), "--archive", str(absent_archive)],
                        capture_output=True, text=True, check=False, timeout=30,
                    )
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn("native_runtime_unavailable", result.stdout + result.stderr)
                    self.assertFalse(missing.exists())

    def test_explicit_offline_catalog_does_not_require_a_binary(self):
        with TemporaryDirectory() as temporary:
            base = Path(temporary)
            catalog = base / "tools.json"
            catalog.write_text(json.dumps([{
                "name": "bookmark_list", "input_schema": {"type": "object"},
            }]))
            result = subprocess.run(
                [sys.executable, "-I", "-B", str(SCRIPTS / "commands.py"), "list",
                 "--runtime-home", str(base / "missing"), "--catalog", str(catalog)],
                capture_output=True, text=True, check=True, timeout=30,
            )
            reply = json.loads(result.stdout)
            self.assertEqual(reply["catalogSource"], "offline-explicit")
            self.assertEqual(reply["commands"][0]["id"], "bookmark_list")
            self.assertFalse((base / "missing").exists())
