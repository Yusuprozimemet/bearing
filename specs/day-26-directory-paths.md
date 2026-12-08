# Day 26 — `--prs` and `--out` that are directories

**Phase:** 18 · **Depends on:** Day 25 · **Expected PRs:** 2 (track A, the close; this spec is its own spec PR)

## Goal
`bearing ingest --prs DIR` stops with "bearing: cannot read DIR: is a directory" and `bearing
page --out DIR` with "bearing: cannot write DIR: is a directory", each exit 1 and nothing on
stdout, the same on every OS, where today each prints the OS's reason, which on Windows is
"Permission denied"; and every new behaviour is a test CI runs (plan.md, Phase 18).

## In scope
- **`ingest`** (Track A), in `main` in `bearing/cli.py`: when `--prs` is given and names a
  directory, it prints `f"cannot read {args.prs}: is a directory"` through `_fail` before
  `load_prs` opens the file. The `--prs` file is still read before the store is opened (Day
  20), so this line leaves no `--data` directory behind.
- **`page`** (Track A), in `_page` in `bearing/cli.py`: when `--out` names a directory, it
  prints `f"cannot write {args.out}: is a directory"` through `_fail` before the page is
  written, after everything else is computed, as the code's comment there says; the directory
  is left as it was.
- `args.prs` and `args.out` are printed as given. The reason is lower case, from a check for a
  directory and not from the OS, so it reads the same on every OS (plan.md, Course correction
  before the driver's Day 18 trial, item 3).
- Every other OS error keeps its reason: Day 20's `--prs` line and Day 23's `--out` line,
  `exc.strerror or exc`, a missing `--prs` file's "No such file or directory" (C26.4) and
  Day 23's `--out` in a missing directory (C26.5's full run) included.
- CI runs on Linux only, where the OS's reason is "Is a directory": there `exc.strerror.lower()`
  would print the same lines as a check. So C26.3 runs `bearing.cli.main` in-process with the
  file's opening made to fail, and holds the lines exact: it fails on every OS unless the check
  comes before the open.
- The new tests go in a new file, `tests/test_directory_paths.py`. Its class builds the fixture
  with `tests/fixtures/make_repo.py` once, in `setUpClass`, ingests it with its `prs.json` into a
  `--data` directory under the class's temporary directory, and runs `python -m bearing` with
  `subprocess.run` from the repository root, as `tests/test_page_cli.py` does, with
  `--config tests/fixtures/bearing.toml` for `page`. Its stderr is read as UTF-8 with `\r\n` as
  `\n`. C26.3's test calls `bearing.cli.main` with `unittest.mock.patch` and `contextlib`'s
  `redirect_stdout` and `redirect_stderr`, and imports `bearing.cli` inside the test.

## Out of scope
- A `--data` that is a file, and `--out` in a directory that does not exist: Day 23 (C23.1,
  C23.2).
- A `--config` that is a directory: Day 25.
- Other paths that name a directory (`--repo`, the store file itself): unchanged. Nothing in
  plan.md asks for them.
- A new contract version: no golden file holds an error line (C26.5).
- `.github/`, `.claude/`, `scripts/`, `plan.md` and the dependencies: the day's code stays in
  `bearing/` and `tests/`. C26.6 holds it.

## Tracks

One track. C26.1–C26.3 are `new`: Track A's PR shows their tests failing on `main`'s code
with
`python scripts/seen-red.py -- python -m pytest -q tests/test_directory_paths.py::DirectoryPathsTest::test_prs tests/test_directory_paths.py::DirectoryPathsTest::test_out tests/test_directory_paths.py::DirectoryPathsTest::test_not_opened`,
which reports "3 failed". C26.4–C26.6 are `hold` and their checks exist: their breaks ran in
this spec's PR.

`tests/test_directory_paths.py` holds 3 tests and no subtests. So `python -m pytest -q` goes
from Day 25's end, "156 passed, 131 subtests passed", to "159 passed, 131 subtests passed".

| Track | Owner | Work |
|---|---|---|
| A | implementer | C26.1–C26.3: `bearing/cli.py`, `tests/test_directory_paths.py` |

## Acceptance criteria
Tick each box in the closing PR once its evidence is in it; under a box left unticked, write
`Not proven: <why>` (`specs/README.md`, "Evidence at the close").

`<repo>` is the fixture's repository and `<store>` the `--data` directory `setUpClass` ingested
it into.

- [ ] C26.1 **new** — `ingest` says `--prs` is a directory and leaves no store.
      `ingest <repo> --prs <prs> --data <dir>`, `<prs>` an empty directory under the class's
      temporary directory and `<dir>` a directory there that does not exist, returns 1, its
      stdout is empty, its stderr is exactly "bearing: cannot read <prs>: is a directory" and a
      line feed (`<prs>` as given), and `<dir>` does not exist.
      Red today: "bearing: cannot read <prs>: Permission denied" on Windows (Linux: "Is a
      directory", capital I).
      Test: `tests/test_directory_paths.py::DirectoryPathsTest::test_prs`.
- [ ] C26.2 **new** — `page` says `--out` is a directory and leaves it as it was.
      `page <repo> --data <store> --config tests/fixtures/bearing.toml --out <out>`, `<out>` an
      empty directory under the class's temporary directory, returns 1, its stdout is empty, its
      stderr is exactly "bearing: cannot write <out>: is a directory" and a line feed (`<out>` as
      given), and `<out>` is still an empty directory.
      Red today: "bearing: cannot write <out>: [Errno 13] Permission denied: '<out>'", the
      second path in Python's quoting, its backslashes doubled on Windows (Linux:
      "[Errno 21] Is a directory: '<out>'"); after Day 23, "bearing: cannot write <out>:
      Permission denied" (Linux: "Is a directory").
      Test: `tests/test_directory_paths.py::DirectoryPathsTest::test_out`.
- [ ] C26.3 **new** — Both checks come before the file is opened. In-process,
      `bearing.cli.main` with C26.1's arguments and `bearing.cli.load_prs` patched to raise
      `AssertionError`, and with C26.2's arguments and `pathlib.Path.write_bytes` patched to
      raise `AssertionError`, each returns 1 with nothing written to stdout, and stderr is
      exactly C26.1's and C26.2's line respectively.
      Red today: each call raises the patch's `AssertionError`, on every OS.
      Test: `tests/test_directory_paths.py::DirectoryPathsTest::test_not_opened`.
- [ ] C26.4 **hold** — The tests that pin these lines' other cases pass unedited:
      `python -m pytest -q tests/test_prs_read.py tests/test_page_cli.py`
      passes, and
      `git -c core.safecrlf=false diff --exit-code 5e4df8b -- tests/test_prs_read.py tests/test_page_cli.py`
      prints nothing and exits 0 (`5e4df8b` is `main` with plan.md's Phases 17 and 18 merged,
      #160). They pin a missing `--prs` file's "No such file or directory" (C20.5), a directory
      as `--prs` starting "bearing: cannot read <file>: " with no "[Errno" (C20.3), and a
      directory as `--out` starting "bearing: cannot write " (C11's
      `PageErrorTest::test_out_is_a_directory`); the new lines keep all three.
      This spec's PR breaks each half: the `--prs` line's reason taken as `{exc}`, and a line of
      `tests/test_prs_read.py` changed.
- [ ] C26.5 **hold** — No contract changes: `python -m pytest -q tests/contract/` passes, and
      `git -c core.safecrlf=false diff --exit-code 714412f -- tests/contract/ tests/fixtures/expected/ tests/fixtures/make_repo.py tests/fixtures/bearing.toml`
      prints nothing and exits 0 (`714412f` is `main` with Day 14's spec merged, #99); and
      `python -m pytest -q` passes; after Day 23 that run includes
      `tests/test_os_errors.py`, which pins Day 23's `--out` reason.
      This spec's PR breaks each half: the page data's version "page-v1" written "page-v0", and
      a line of `tests/contract/test_page.py` changed.
- [ ] C26.6 **hold** — The day stays in `bearing/` and `tests/`, with no new dependency:
      `git -c core.safecrlf=false diff --exit-code --name-only 5e4df8b -- .github .claude scripts pyproject.toml plan.md ":(exclude).github/workflows/tests.yml"`
      prints nothing and exits 0. `.github/workflows/tests.yml` is left out because Day 23's
      Track A changes it (Day 23, In scope), and that day lands before this one.
      This spec's PR breaks it: a line of `plan.md` changed.

## Verify
```bash
python -m pytest -q                                              # 159 passed, (131 subtests passed)
python -m pytest -q tests/test_directory_paths.py
python -m pytest -q tests/test_prs_read.py tests/test_page_cli.py
python -m pytest -q tests/contract/
git -c core.safecrlf=false diff --exit-code 5e4df8b -- tests/test_prs_read.py tests/test_page_cli.py
git -c core.safecrlf=false diff --exit-code 714412f -- tests/contract/ tests/fixtures/expected/ tests/fixtures/make_repo.py tests/fixtures/bearing.toml
git -c core.safecrlf=false diff --exit-code --name-only 5e4df8b -- .github .claude scripts pyproject.toml plan.md ":(exclude).github/workflows/tests.yml"
ruff check . && ruff format --check .
```

## Notes
- What today's code does, run in the spec PR's session on `main` at `dc82eed` (#161 merged)
  with Python 3.12.10 on Windows: `ingest` with `<prs>` printed "bearing: cannot read <prs>:
  Permission denied", exit 1, and made no `--data` directory; `page` with `<out>` on the
  ingested fixture printed "bearing: cannot write <out>: [Errno 13] Permission denied:
  '<out>'", exit 1 with an empty stdout, and left `<out>` empty.
- Written ahead of its day, against `main` at `dc82eed`, before the code of Days 23 to 25 has
  merged: the test count assumes they land as their specs say (plan.md, Course correction before
  the driver's Day 18 trial, item 2). Day 23 changes `page`'s `except OSError` to
  `exc.strerror or exc`; this day's check goes before the write, so the two do not meet. The
  day's own spec-auditor run reads this spec against `main` as it is then, and re-pins C26.4's
  and C26.6's base if anything under their paths has merged since `5e4df8b`.
- plan.md's "Days 20 and 23's tests pass unedited" is half open here: Day 23's
  `tests/test_os_errors.py` does not exist at `5e4df8b`, so C26.4 cannot name it (a `git diff`
  from `5e4df8b` would always list it as added). C26.5's full `python -m pytest -q` runs it. The
  day's spec-change PR, on the `main` it starts from (after Day 23's close), adds
  `tests/test_os_errors.py` to both halves of C26.4 and moves C26.4's base to that `main`. If no
  spec-change PR does, the closing PR marks C26.4's "unedited" half for that file
  `Not proven:`.
- C26.4–C26.6's `git diff` checks are commands, not tests: plan.md's "every check is a test" is
  read as every new behaviour, as Days 15 to 25 did.
- The spec-auditor, in this spec's PR, ran each red line on Linux too (a `python:3.12`
  container): `ingest` printed "Is a directory" and `page` "[Errno 21] Is a directory:
  '<out>'", so C26.1 and C26.2 are red there as well. It found that Linux's reason lower-cased
  is the wanted line, which only C26.3 tells apart in CI.
- No `Replaces:` line. C20.3 and C11's `--out` case pin a directory only by the line's start,
  and their tests hold no "Permission denied" or "Is a directory"; the new lines keep both
  starts.
