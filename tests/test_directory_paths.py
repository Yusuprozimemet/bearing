"""A --prs or --out that is a directory: what ingest and page print, that they write nothing, and that the store is not opened first."""

import contextlib
import io
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parents[1]
BUILDER = REPO / "tests" / "fixtures" / "make_repo.py"
TOML = REPO / "tests" / "fixtures" / "bearing.toml"
ENV = {k: v for k, v in os.environ.items() if k not in ("GIT_DIR", "GIT_WORK_TREE")}


class DirectoryPathsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        cls.out = Path(cls.tmp.name) / "out"
        cls.repo = cls.out / "repo"
        cls.prs = cls.out / "prs.json"
        cls.store = Path(cls.tmp.name) / "store"
        subprocess.run(
            [sys.executable, str(BUILDER), str(cls.out)],
            cwd=REPO,
            capture_output=True,
            env=ENV,
            check=False,
        )
        result = cls.bearing("ingest", cls.repo, "--prs", cls.prs, "--data", cls.store)
        assert result.returncode == 0, result.stderr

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

    def test_prs(self):
        # The data directory must not exist after the error: the store is never opened.
        prs = Path(self.tmp.name) / "prs-dir"
        prs.mkdir()
        data = Path(self.tmp.name) / "data-prs"
        result = self.bearing("ingest", self.repo, "--prs", prs, "--data", data)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, b"")
        self.assertEqual(
            result.stderr.decode("utf-8").replace("\r\n", "\n"),
            f"bearing: cannot read {prs}: is a directory\n",
        )
        self.assertFalse(data.exists())

    def test_out(self):
        out = Path(self.tmp.name) / "out-dir"
        out.mkdir()
        result = self.bearing(
            "page",
            self.repo,
            "--data",
            self.store,
            "--config",
            REPO / "tests" / "fixtures" / "bearing.toml",
            "--out",
            out,
        )
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, b"")
        self.assertEqual(
            result.stderr.decode("utf-8").replace("\r\n", "\n"),
            f"bearing: cannot write {out}: is a directory\n",
        )
        self.assertEqual(list(out.iterdir()), [])

    def test_not_opened(self):
        # In process, so a patched function shows whether the store or the file was reached.
        from bearing import cli

        prs = Path(self.tmp.name) / "prs-dir-2"
        prs.mkdir()
        data = Path(self.tmp.name) / "data-prs-2"
        out = Path(self.tmp.name) / "out-dir-2"
        out.mkdir()
        stdout, stderr = io.StringIO(), io.StringIO()
        with (
            mock.patch("bearing.cli.load_prs", side_effect=AssertionError("opened")),
            contextlib.redirect_stdout(stdout),
            contextlib.redirect_stderr(stderr),
        ):
            code = cli.main(
                ["ingest", str(self.repo), "--prs", str(prs), "--data", str(data)]
            )
        self.assertEqual(code, 1)
        self.assertEqual(stdout.getvalue(), "")
        self.assertEqual(
            stderr.getvalue(), f"bearing: cannot read {prs}: is a directory\n"
        )

        stdout, stderr = io.StringIO(), io.StringIO()
        with (
            mock.patch(
                "pathlib.Path.write_bytes", side_effect=AssertionError("opened")
            ),
            contextlib.redirect_stdout(stdout),
            contextlib.redirect_stderr(stderr),
        ):
            code = cli.main(
                [
                    "page",
                    str(self.repo),
                    "--data",
                    str(self.store),
                    "--config",
                    str(TOML),
                    "--out",
                    str(out),
                ]
            )
        self.assertEqual(code, 1)
        self.assertEqual(stdout.getvalue(), "")
        self.assertEqual(
            stderr.getvalue(), f"bearing: cannot write {out}: is a directory\n"
        )
