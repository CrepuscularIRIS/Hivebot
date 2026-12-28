"""Exercise the runtime gate without a real installation or any secrets."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class RuntimeCheck(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "Hive 测试"
        self.files = {
            "package.json": {
                "version": "0.4.15",
                "dependencies": {"@deepseek-ai/dsh": "0.3.0-rc.5"},
            },
            "node_modules/ds-bot/package.json": {"version": "0.4.15"},
            "node_modules/@deepseek-ai/dsh/package.json": {"version": "0.3.0-rc.5"},
            "hive-engine.json": {"dsh": "0.3.0-rc.5", "node": "24.24.0"},
        }
        self.app = self.root / "resources/app"
        for name, values in self.files.items():
            path = self.app / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(values))

    def check(self, ok, *args):
        proc = subprocess.run(
            [
                sys.executable,
                "-IB",
                Path(__file__).with_name("runtime_check.py"),
                self.root,
                *args,
            ],
            text=True,
            capture_output=True,
            timeout=10,
        )
        self.assertEqual(proc.returncode, 0 if ok else 1, proc.stderr)
        if not ok:
            self.assertIn("Install-Hivebot.cmd" if args else "rebuild", proc.stderr)
            self.assertNotIn("PRIVATE", proc.stderr)
        return proc.stdout + proc.stderr

    def test_verified_versions(self):
        self.assertIn("DS-Bot 0.4.15", self.check(True))
        self.assertIn("DSH 0.3.0-rc.5", self.check(True, "--windows"))

    def test_reject_each_mismatch_even_if_other_manifests_agree(self):
        for name, original in self.files.items():
            for key in original:
                with self.subTest(name=name, key=key):
                    path = self.app / name
                    path.write_text(json.dumps({**original, key: "PRIVATE"}))
                    self.check(False, "--windows")
                    path.write_text(json.dumps(original))

    def test_missing_corrupt_or_unexpected_shape(self):
        path = self.app / "hive-engine.json"
        path.unlink()
        self.check(False)
        for malformed in [b"{PRIVATE", b"[]", b"null", b"\xff"]:
            path.write_bytes(malformed)
            self.check(False)

    def test_only_matching_historical_linux_build_can_use_legacy(self):
        (self.app / "hive-engine.json").unlink()
        path = self.app / "package.json"
        metadata = self.files["package.json"]
        metadata["dependencies"]["@deepseek-ai/dsh"] = "0.2.2-rc.5"
        path.write_text(json.dumps(metadata))
        self.check(False)
        (self.app / "node_modules/@deepseek-ai/dsh/package.json").write_text(
            '{"version":"0.2.2-rc.5"}'
        )
        self.assertIn("0.2.2-rc.5", self.check(True))
        self.check(False, "--windows")
        (self.app / "src").mkdir()
        (self.app / "src/hive_spaces.py").touch()
        self.check(False)

    def test_linux_stops_before_creating_profile(self):
        for script in ["start.sh", "local-start.sh"]:
            path = self.app / "node_modules/ds-bot/package.json"
            path.write_text('{"version":"0.4.7"}')
            home = self.root / "home"
            proc = subprocess.run(
                ["bash", Path(__file__).with_name(script), self.root],
                env={"HOME": str(home), "PATH": "/usr/bin:/bin"},
                text=True,
                capture_output=True,
                timeout=8,
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("DS-Bot 0.4.15", proc.stderr)
            self.assertFalse(home.exists())


if __name__ == "__main__":
    unittest.main()
