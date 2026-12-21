"""The read commands with a --data that is a file: they say it is not a directory, and direction and page read their config before the store."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
ENV = {k: v for k, v in os.environ.items() if k not in ("GIT_DIR", "GIT_WORK_TREE")}


def err(result):
    return result.stderr.decode("utf-8").replace("\r\n", "\n")


class ReadDataFileTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.file = Path(cls.tmp.name) / "afile"
        cls.file.write_bytes(b"x")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    @classmethod
    def bearing(cls, *args):
        return subprocess.run(
            [sys.executable, "-m", "bearing", *map(str, args)],
            cwd=REPO,
            capture_output=True,
            env=ENV,
            check=False,
        )

    def test_direction_config_first(self):
        # The config is read before the store, so a check on --data put before load_config would print another line.
        missing = Path(self.tmp.name) / "missing.toml"
        r = self.bearing("direction", ".", "--data", self.file, "--config", missing)
        self.assertEqual(r.returncode, 1)
        self.assertEqual(r.stdout, b"")
        e = err(r)
        self.assertEqual(e.count("\n"), 1, e)
        self.assertTrue(e.endswith("\n"), e)
        self.assertTrue(e.startswith("bearing: no config at "), e)
        self.assertTrue(e.strip().endswith(": pass --config FILE"), e)
        self.assertEqual(self.file.read_bytes(), b"x")

    def test_page_config_first(self):
        # The config is read before the store, so a check on --data put before load_config would print another line.
        missing = Path(self.tmp.name) / "page-missing.toml"
        out = Path(self.tmp.name) / "page-out"
        r = self.bearing(
            "page", ".", "--data", self.file, "--config", missing, "--out", out
        )
        self.assertEqual(r.returncode, 1)
        self.assertEqual(r.stdout, b"")
        e = err(r)
        self.assertEqual(e.count("\n"), 1, e)
        self.assertTrue(e.endswith("\n"), e)
        self.assertTrue(e.startswith("bearing: no config at "), e)
        self.assertTrue(e.strip().endswith(": pass --config FILE"), e)
        self.assertEqual(self.file.read_bytes(), b"x")
        self.assertFalse(out.exists())

    def test_changelog(self):
        r = self.bearing("changelog", "--data", self.file)
        self.assertEqual(r.returncode, 1)
        self.assertEqual(r.stdout, b"")
        self.assertEqual(
            err(r), f"bearing: cannot open store at {self.file}: not a directory\n"
        )
        self.assertEqual(self.file.read_bytes(), b"x")

    def test_timeline(self):
        r = self.bearing("timeline", ".", "--data", self.file)
        self.assertEqual(r.returncode, 1)
        self.assertEqual(r.stdout, b"")
        self.assertEqual(
            err(r), f"bearing: cannot open store at {self.file}: not a directory\n"
        )
        self.assertEqual(self.file.read_bytes(), b"x")

    def test_direction(self):
        r = self.bearing(
            "direction",
            ".",
            "--data",
            self.file,
            "--config",
            REPO / "tests" / "fixtures" / "bearing.toml",
        )
        self.assertEqual(r.returncode, 1)
        self.assertEqual(r.stdout, b"")
        self.assertEqual(
            err(r), f"bearing: cannot open store at {self.file}: not a directory\n"
        )
        self.assertEqual(self.file.read_bytes(), b"x")

    def test_page(self):
        out = Path(self.tmp.name) / "page-new-out"
        r = self.bearing(
            "page",
            ".",
            "--data",
            self.file,
            "--config",
            REPO / "tests" / "fixtures" / "bearing.toml",
            "--out",
            out,
        )
        self.assertEqual(r.returncode, 1)
        self.assertEqual(r.stdout, b"")
        self.assertEqual(
            err(r), f"bearing: cannot open store at {self.file}: not a directory\n"
        )
        self.assertEqual(self.file.read_bytes(), b"x")
        self.assertFalse(out.exists())
