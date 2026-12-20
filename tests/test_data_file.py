"""A --data that is a file, or under one: what ingest prints, and that the file is left as it was."""

import contextlib
import io
import os
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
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

    def test_data_file(self):
        # A file given as --data is refused before open_store, so the file keeps its bytes.
        r = self.bearing("ingest", self.repo, "--prs", self.prs, "--data", self.file)
        self.assertEqual(r.returncode, 1)
        self.assertEqual(r.stdout, b"")
        self.assertEqual(
            err(r), f"bearing: cannot open store at {self.file}: not a directory\n"
        )
        self.assertEqual(self.file.read_bytes(), b"x")

    def test_not_opened(self):
        # In-process check: open_store must never be reached when --data is a file.
        import bearing.cli

        out, errs = io.StringIO(), io.StringIO()
        with (
            unittest.mock.patch(
                "bearing.cli.open_store",
                side_effect=AssertionError("open_store called"),
            ),
            contextlib.redirect_stdout(out),
            contextlib.redirect_stderr(errs),
        ):
            code = bearing.cli.main(
                [
                    "ingest",
                    str(self.repo),
                    "--prs",
                    str(self.prs),
                    "--data",
                    str(self.file),
                ]
            )
        self.assertEqual(code, 1)
        self.assertEqual(out.getvalue(), "")
        self.assertEqual(
            errs.getvalue(),
            f"bearing: cannot open store at {self.file}: not a directory\n",
        )
