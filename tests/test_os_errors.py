"""The OS and SQLite errors from --out and --data: their text names the reason, not the exception."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
BUILDER = REPO / "tests" / "fixtures" / "make_repo.py"
TOML = REPO / "tests" / "fixtures" / "bearing.toml"
ENV = {k: v for k, v in os.environ.items() if k not in ("GIT_DIR", "GIT_WORK_TREE")}


def run(*args):
    return subprocess.run(
        [sys.executable, *map(str, args)],
        check=False,
        cwd=REPO,
        capture_output=True,
        env=ENV,
    )


def bearing(*args):
    return run("-m", "bearing", *args)


def err(result):
    return result.stderr.decode("utf-8").replace("\r\n", "\n")


class OsErrorsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.out = Path(cls.tmp.name) / "out"
        cls.repo = cls.out / "repo"
        cls.data = Path(cls.tmp.name) / "store"
        built = run(BUILDER, cls.out)
        assert built.returncode == 0, built.stderr
        ingested = bearing(
            "ingest", cls.repo, "--prs", cls.out / "prs.json", "--data", cls.data
        )
        assert ingested.returncode == 0, ingested.stderr

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_out_missing_dir(self):
        out = Path(self.tmp.name) / "missing" / "x.html"
        r = bearing(
            "page", self.repo, "--data", self.data, "--config", TOML, "--out", out
        )
        self.assertEqual(r.returncode, 1)
        self.assertEqual(r.stdout, b"")
        self.assertEqual(
            err(r), f"bearing: cannot write {out}: No such file or directory\n"
        )
        self.assertFalse(out.exists())

    def test_data_is_a_file(self):
        f = Path(self.tmp.name) / "afile"
        f.write_bytes(b"x")
        r = bearing("ingest", self.repo, "--prs", self.out / "prs.json", "--data", f)
        self.assertEqual(r.returncode, 1)
        self.assertEqual(r.stdout, b"")
        e = err(r)
        self.assertTrue(e.startswith(f"bearing: cannot open store at {f}: "), e)
        self.assertTrue(e.endswith("\n"), e)
        self.assertEqual(e.count("\n"), 1, e)
        self.assertNotIn("[Errno", e)
        self.assertNotIn("[WinError", e)
        self.assertEqual(f.read_bytes(), b"x")

    def test_sqlite_text(self):
        d = Path(self.tmp.name) / "notdb"
        d.mkdir()
        (d / "bearing.db").write_bytes(b"not a database, just text")
        r = bearing("ingest", self.repo, "--prs", self.out / "prs.json", "--data", d)
        self.assertEqual(r.returncode, 1)
        self.assertEqual(r.stdout, b"")
        self.assertEqual(
            err(r), f"bearing: cannot open store at {d}: file is not a database\n"
        )
