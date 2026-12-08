"""A --config that is a directory: what bearing direction and page print, and that they write nothing; and what load_config and load_rules raise."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


class ConfigDirTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.cfg = Path(cls.tmp.name) / "cfg-dir"
        cls.cfg.mkdir()

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def run_bearing(self, *args):
        result = subprocess.run(
            [sys.executable, "-m", "bearing", *args],
            cwd=REPO,
            capture_output=True,
            check=False,
        )
        return (
            result.returncode,
            result.stdout,
            result.stderr.decode("utf-8").replace("\r\n", "\n"),
        )

    def test_direction(self):
        # Each case has its own data directory, which must not exist yet.
        data = Path(self.tmp.name) / "data-direction"
        code, out, err = self.run_bearing(
            "direction", str(REPO), "--data", str(data), "--config", str(self.cfg)
        )
        self.assertEqual(code, 1)
        self.assertEqual(out, b"")
        self.assertEqual(
            err, f"bearing: cannot read config {self.cfg}: is a directory\n"
        )

    def test_page(self):
        data = Path(self.tmp.name) / "data-page"
        out_file = Path(self.tmp.name) / "page-out.html"
        code, out, err = self.run_bearing(
            "page",
            str(REPO),
            "--data",
            str(data),
            "--config",
            str(self.cfg),
            "--out",
            str(out_file),
        )
        self.assertEqual(code, 1)
        self.assertEqual(out, b"")
        self.assertEqual(
            err, f"bearing: cannot read config {self.cfg}: is a directory\n"
        )
        self.assertFalse(out_file.exists())

    def test_load(self):
        from bearing.direction.config import ConfigError, load_config, load_rules

        for fn in (load_config, load_rules):
            with self.assertRaises(ConfigError) as ctx:
                fn(str(self.cfg))
            self.assertEqual(
                str(ctx.exception), f"cannot read config {self.cfg}: is a directory"
            )
