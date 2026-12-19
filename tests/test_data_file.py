"""A --data that is a file, or under one: what ingest prints, and that the file is left as it was."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
BUILDER = REPO / "tests" / "fixtures" / "make_repo.py"
ENV = {k: v for k, v in os.environ.items() if k not in ("GIT_DIR", "GIT_WORK_TREE")}


def err(result):
    return result.stderr.decode("utf-8").replace("\r\n", "\n")


class DataFileTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.out = Path(cls.tmp.name) / "out"
        cls.repo = cls.out / "repo"
        cls.prs = cls.out / "prs.json"
        subprocess.run(
            [sys.executable, str(BUILDER), str(cls.out)],
            cwd=REPO,
            capture_output=True,
            env=ENV,
            check=False,
        )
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

    def test_parent_is_a_file(self):
        # The path under a file is not itself a file, so it reaches open_store's OSError line.
        data = self.file / "sub"
        r = self.bearing("ingest", self.repo, "--prs", self.prs, "--data", data)
        self.assertEqual(r.returncode, 1)
        self.assertEqual(r.stdout, b"")
        e = err(r)
        self.assertTrue(e.startswith(f"bearing: cannot open store at {data}: "), e)
        self.assertTrue(e.endswith("\n"), e)
        self.assertEqual(e.count("\n"), 1, e)
        self.assertNotIn("[Errno", e)
        self.assertNotIn("[WinError", e)
        self.assertEqual(self.file.read_bytes(), b"x")
