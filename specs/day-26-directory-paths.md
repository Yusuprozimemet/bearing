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

- [x] C26.1 **new** — `ingest` says `--prs` is a directory and leaves no store.
      `ingest <repo> --prs <prs> --data <dir>`, `<prs>` an empty directory under the class's
      temporary directory and `<dir>` a directory there that does not exist, returns 1, its
      stdout is empty, its stderr is exactly "bearing: cannot read <prs>: is a directory" and a
      line feed (`<prs>` as given), and `<dir>` does not exist.
      Red today: "bearing: cannot read <prs>: Permission denied" on Windows (Linux: "Is a
      directory", capital I).
      Test: `tests/test_directory_paths.py::DirectoryPathsTest::test_prs`.
      Evidence: `python -m pytest -q tests/test_directory_paths.py::DirectoryPathsTest::test_prs` passed at
      the close on `210a584`, and failed on `ae4e1b9`, `main` before #186 (seen red, #186).
      broken: ingest's --prs directory check removed → 1 failed in 2.55s (#186)
- [x] C26.2 **new** — `page` says `--out` is a directory and leaves it as it was.
      `page <repo> --data <store> --config tests/fixtures/bearing.toml --out <out>`, `<out>` an
      empty directory under the class's temporary directory, returns 1, its stdout is empty, its
      stderr is exactly "bearing: cannot write <out>: is a directory" and a line feed (`<out>` as
      given), and `<out>` is still an empty directory.
      Red today: "bearing: cannot write <out>: [Errno 13] Permission denied: '<out>'", the
      second path in Python's quoting, its backslashes doubled on Windows (Linux:
      "[Errno 21] Is a directory: '<out>'"); after Day 23, "bearing: cannot write <out>:
      Permission denied" (Linux: "Is a directory").
      Test: `tests/test_directory_paths.py::DirectoryPathsTest::test_out`.
      Evidence: `python -m pytest -q tests/test_directory_paths.py::DirectoryPathsTest::test_out` passed at
      the close on `210a584`, and failed on `ae4e1b9`, `main` before #186 (seen red, #186).
- [x] C26.3 **new** — Both checks come before the file is opened. In-process,
      `bearing.cli.main` with C26.1's arguments and `bearing.cli.load_prs` patched to raise
      `AssertionError`, and with C26.2's arguments and `pathlib.Path.write_bytes` patched to
      raise `AssertionError`, each returns 1 with nothing written to stdout, and stderr is
      exactly C26.1's and C26.2's line respectively.
      Red today: each call raises the patch's `AssertionError`, on every OS.
      Test: `tests/test_directory_paths.py::DirectoryPathsTest::test_not_opened`.
      Evidence: `python -m pytest -q tests/test_directory_paths.py::DirectoryPathsTest::test_not_opened` passed at
      the close on `210a584`, and failed on `ae4e1b9`, `main` before #186 (seen red, #186).
      broken: page's --out directory check removed → 1 failed in 4.73s (#186)
- [x] C26.4 **hold** — The tests that pin these lines' other cases pass unedited:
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
      broken: the --prs line's reason taken as {exc} → 1 failed, 10 passed in 14.11s (#162)
      broken: a line of tests/test_prs_read.py changed → import sys (#162)
      Not proven: that `tests/test_os_errors.py` is unedited is not in this check: no Day 26
      spec-change PR added it (Notes). At the close, `git -c core.safecrlf=false diff
      --exit-code b6f7f0e -- tests/test_os_errors.py`, from the commit that added it (#174, Day
      23's Track A), printed nothing and exited 0, and the full run passed it.
- [x] C26.5 **hold** — No contract changes: `python -m pytest -q tests/contract/` passes, and
      `git -c core.safecrlf=false diff --exit-code 714412f -- tests/contract/ tests/fixtures/expected/ tests/fixtures/make_repo.py tests/fixtures/bearing.toml`
      prints nothing and exits 0 (`714412f` is `main` with Day 14's spec merged, #99); and
      `python -m pytest -q` passes; after Day 23 that run includes
      `tests/test_os_errors.py`, which pins Day 23's `--out` reason.
      This spec's PR breaks each half: the page data's version "page-v1" written "page-v0", and
      a line of `tests/contract/test_page.py` changed.
      broken: the page data's version "page-v1" written "page-v0" → 1 failed, 6 passed in 58.91s (#162)
      broken: a line of tests/contract/test_page.py changed → import subprocess (#162)
- [x] C26.6 **hold** — The day stays in `bearing/` and `tests/`, with no new dependency:
      `git -c core.safecrlf=false diff --exit-code --name-only 5e4df8b -- .github .claude scripts pyproject.toml plan.md ":(exclude).github/workflows/tests.yml"`
      prints nothing and exits 0. `.github/workflows/tests.yml` is left out because Day 23's
      Track A changes it (Day 23, In scope), and that day lands before this one.
      This spec's PR breaks it: a line of `plan.md` changed.
      broken: a line of plan.md changed → plan.md (#162)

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
- **Defect** D26.1 — found: close · cause: process · made: Day 26 · same-as: D25.1 · Day 25's
  close named the plan-auditor on Phases 17 and 18 (CLAUDE.md step 6) as the next step, and its
  hand-off asked the maintainer to run or waive the audits D25.1 names and say which here. No
  record shows either: the driver's run log (issue #184) goes from Day 25's close (#185, merged
  21:45) to Track A's session at 21:51, with no park issue, no spec-change PR and no auditor
  named in #186's body. With no spec-auditor run, no spec-change PR added
  `tests/test_os_errors.py` to C26.4 as this spec's Notes planned, so C26.4 carries a
  `Not proven:` line for that file. The close found the gap by reading the issues and PRs since
  #185; it did not run the audits after the fact.
- **Defect** D26.2 — found: Track A · cause: environment · made: none · same-as: D25.2 ·
  `ruff check .` failed locally with EXE002 errors (on 81 files in #186, 82 errors at the close), from the
  checkout's file modes and on no line the day wrote; CI's check passed.
- **Defect** D26.3 — found: self · cause: process · made: Day 26 · the close first kept #162's
  `broken:` line under C26.4, "2 failed, 9 passed", though its own replay of that break on
  `210a584` reported "1 failed, 10 passed"; CI's "A closed day's evidence replays" failed it on
  the closing PR's first push. The line now holds the close's report.
- Closed on `main` at `210a584` (Linux under WSL, Python 3.13.5), branch
  `day-26/close-the-day`, after `python -m pip install -e ".[dev]"` as `tests.yml` does.
  `python -m pytest -q` printed "159 passed, 131 subtests passed", the spec's count;
  `tests/test_directory_paths.py` "3 passed"; `tests/test_prs_read.py tests/test_page_cli.py`
  "11 passed"; `tests/test_os_errors.py` "3 passed"; `tests/contract/` "7 passed". The `git diff`
  checks of C26.4–C26.6 each printed nothing and exited 0; their bases needed no re-pin.
  `ruff format --check .` printed "132 files already formatted"; `ruff check .` reported 82
  errors and passed with `--extend-ignore EXE002`, so every one is EXE002 (D26.2).
- Seen red again at the close: `python scripts/seen-red.py --base ae4e1b9 -- python -m pytest
  -q tests/test_directory_paths.py::DirectoryPathsTest::test_prs
  tests/test_directory_paths.py::DirectoryPathsTest::test_out
  tests/test_directory_paths.py::DirectoryPathsTest::test_not_opened` reported "3 failed in
  2.59s", the spec's count. `ae4e1b9` is `main` just before #186.
- All 7 breaks in `specs/breaks/day-26.json` were replayed at the close with `scripts/break.py`
  on `210a584`'s code, and each failed its check. C26.1–C26.3's two are #186's; C26.4's and
  C26.5's two each and C26.6's one are #162's, at the base the spec still names. The entries
  were copied by script from the raw PR bodies (`gh pr view <n> --json body`), not retyped.
  None needs an `at`. Six reported what their `broken:` lines say, run times aside; the `--prs`
  `{exc}` break reported "1 failed, 10 passed" where #162 saw "2 failed, 9 passed": Track A's
  check now answers a directory before the open, so C20.3's test no longer reaches the broken
  line, and C20.5's missing file still catches it. Its `broken:` line under C26.4 holds the
  close's report, not #162's (D26.3).
- Phase 18's "Done when" (plan.md): `ingest --prs` naming a directory is C26.1, with no `--data`
  directory created; `page --out` naming a directory is C26.2; each a test in
  `tests/test_directory_paths.py` that CI's "Tests" check ran on #186. Days 20 and 23's tests
  passing unedited is C26.4, `tests/test_os_errors.py`'s unedited half shown by a command at the
  close rather than by C26.4's check.
- Track A (#186) was written by the implementer on Haiku from the main session's brief. The
  close re-counted its diff from `git diff --numstat ae4e1b9 210a584`: 138 changed lines
  (`bearing/cli.py` 4+, `tests/test_directory_paths.py` 134+), as #186 said.
- `docs/dashboard/token-usage.json`, refreshed at the close with `--transcripts
  /claude/projects`, now holds 124 rows, from 2026-10-28 to 2026-12-08, $400.74 (was 122 rows,
  $397.88). It tags 1 row with Day 26 (2026-12-08, $0.87), counted part-way through this close;
  no implementer row is tagged with Day 26. Day 25's rows went from 2 ($0.81) to 3 ($1.99) once
  its close's session and defect-rater were counted; the Tokens line of Day 25 in
  `docs/lab-notebook.md` gets that correction.
- Hand-off: to the maintainer: run the plan-auditor on Phases 17 and 18 and the spec-auditor on
  this day, or decide they are skipped (D25.1, D26.1). Day 24's hand-off on `--transcripts
  /claude/projects` (D24.1) still stands.
- This day leaves no other hand-off. It is Phase 18's only day, and Phase 18 is the last phase
  plan.md names, so after this close merges the next step is CLAUDE.md's step 6: the
  plan-auditor on Phase 18, in a new session; plan.md names no next phase for it to read.
- Blind relabel at the close (`scripts/relabel.py compare`): stage 3 of 3 agree, cause 3 of 3,
  `made:` 3 of 3; no tag changed.
