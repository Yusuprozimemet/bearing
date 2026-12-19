# Day 27 — A `--data` that is a file

**Phase:** 19 · **Depends on:** Day 26 · **Expected PRs:** 3 (track 0, track A, the close; this spec is its own spec PR)

## Goal
`bearing ingest REPO --data FILE`, FILE a file that exists, stops with "bearing: cannot open
store at FILE: not a directory", exit 1 and nothing on stdout, the same on every OS, where today
it prints the OS's reason, which on Windows is "Cannot create a file when that file already
exists"; and every new behaviour is a test CI runs (plan.md, Phase 19).

## In scope
- **`ingest`** (Track A), in `main` in `bearing/cli.py`: when `--data` names a file that exists,
  it prints `f"cannot open store at {args.data}: not a directory"` through `_fail` before
  `open_store` is called. The file is left as it was.
- `args.data` is printed as given. The reason is lower case, from a check for a file and not
  from the OS, so it reads the same on every OS (plan.md, Course correction before the driver's
  Day 24 trial, item 3).
- Every other error of the store keeps Day 23's lines: `exc.strerror or exc` for an `OSError`,
  and `{exc}` for an `sqlite3.Error` ("file is not a database", C27.3). A `--data` that does not
  exist is still made by `open_store`, as today.
- **Track 0** pins the store's `OSError` line before Track A: today Day 23's
  `test_data_is_a_file` is the only test that reaches it, and once the new check comes first
  none would. Its test gives `--data` a path under the file, `<file>/sub`, which is not a file,
  so it still reaches `open_store` and its `OSError` line after Track A (C27.6).
- CI runs on Linux only, where the OS's reason is "File exists", so C27.1 alone fails there
  too. C27.2 runs `bearing.cli.main` in-process with `open_store` made to fail, and holds the
  line exact: it fails on every OS unless the check comes before the store is opened.
- The new tests go in a new file, `tests/test_data_file.py`, which Track 0 adds. Its class builds the fixture with
  `tests/fixtures/make_repo.py` once, in `setUpClass`, writes a file holding the bytes `x` under
  the class's temporary directory, and runs `python -m bearing` with `subprocess.run` from the
  repository root, as `tests/test_directory_paths.py` does, with the fixture's `prs.json` as
  `--prs`. Its stderr is read as UTF-8 with `\r\n` as `\n`. C27.2's test calls
  `bearing.cli.main` with `unittest.mock.patch("bearing.cli.open_store")` and `contextlib`'s
  `redirect_stdout` and `redirect_stderr`, and imports `bearing.cli` inside the test.

## Out of scope
- `changelog`, `timeline`, `direction` and `page` with a `--data` that is a file: they say "no
  store at FILE\bearing.db: run bearing ingest first" (plan.md, Course correction before the
  driver's Day 24 trial, item 6).
- A `--data` whose parent is a file, and a `bearing.db` that is a directory: unchanged. Nothing
  in plan.md asks for them; C27.6 holds the first unchanged.
- A new contract version: no golden file holds an error line (C27.4).
- `.github/`, `.claude/`, `scripts/`, `plan.md` and the dependencies: the day's code stays in
  `bearing/` and `tests/`. C27.5 holds it.

## Tracks

Two tracks; Track 0 lands first. C27.1–C27.2 are `new`: Track A's PR shows their tests failing on `main`'s code
with
`python scripts/seen-red.py -- python -m pytest -q tests/test_data_file.py::DataFileTest::test_data_file tests/test_data_file.py::DataFileTest::test_not_opened`,
which reports "2 failed". C27.3–C27.5 are `hold` and their checks
exist: their breaks ran in this spec's PR. C27.6 is `hold` and its test passes on `main`'s
code: Track 0 adds it, and Track 0's PR runs its break.

`tests/test_data_file.py` holds 3 tests and no subtests (1 from Track 0, 2 from Track A). So
`python -m pytest -q` goes from Day 26's end, "159 passed, 131 subtests passed", to "160 passed,
131 subtests passed" after Track 0 and "162 passed, 131 subtests passed" after Track A.

| Track | Owner | Work |
|---|---|---|
| 0 | implementer | C27.6: `tests/test_data_file.py` (the class and `test_parent_is_a_file`) |
| A | implementer | C27.1–C27.2: `bearing/cli.py`, `tests/test_data_file.py` |

## Acceptance criteria
Tick each box in the closing PR once its evidence is in it; under a box left unticked, write
`Not proven: <why>` (`specs/README.md`, "Evidence at the close").

`<repo>` is the fixture's repository, `<prs>` its `prs.json` and `<file>` the file `setUpClass`
wrote.

- [ ] C27.1 **new** — `ingest` says `--data` is not a directory and leaves the file.
      `ingest <repo> --prs <prs> --data <file>` returns 1, its stdout is empty, its stderr is
      exactly "bearing: cannot open store at <file>: not a directory" and a line feed (`<file>`
      as given), and `<file>` still holds the bytes `x`.
      Red today: "bearing: cannot open store at <file>: Cannot create a file when that file
      already exists" on Windows (Linux: "File exists").
      Test: `tests/test_data_file.py::DataFileTest::test_data_file`.
- [ ] C27.2 **new** — The check comes before the store is opened. In-process,
      `bearing.cli.main` with C27.1's arguments and `bearing.cli.open_store` patched to raise
      `AssertionError` returns 1 with nothing written to stdout, and stderr is exactly C27.1's
      line.
      Red today: the call raises the patch's `AssertionError`, on every OS.
      Test: `tests/test_data_file.py::DataFileTest::test_not_opened`.
- [ ] C27.3 **hold** — The tests that pin the store's other lines pass unedited:
      `python -m pytest -q tests/test_os_errors.py tests/test_broken_store.py`
      passes, and
      `git -c core.safecrlf=false diff --exit-code f206a33 -- tests/test_os_errors.py tests/test_broken_store.py`
      prints nothing and exits 0 (`f206a33` is `main` with plan.md's Phase 19 merged, #190). They pin a
      file as `--data` starting "bearing: cannot open store at <file>: " with no "[Errno" and no
      "[WinError" and the file left (Day 23's `test_data_is_a_file`), a `bearing.db` that is not
      a database ("file is not a database", `test_sqlite_text`) and a broken store's refusals;
      the new line keeps all of them.
      This spec's PR breaks each half: the store's `sqlite3.Error` line's reason taken as
      `{exc!r}`, and a line of `tests/test_os_errors.py` changed. (The `OSError` line's break is
      C27.6's: after Track A no test of these two files reaches that line.)
- [ ] C27.4 **hold** — No contract changes: `python -m pytest -q tests/contract/` passes, and
      `git -c core.safecrlf=false diff --exit-code 714412f -- tests/contract/ tests/fixtures/expected/ tests/fixtures/make_repo.py tests/fixtures/bearing.toml`
      prints nothing and exits 0 (`714412f` is `main` with Day 14's spec merged, #99); and
      `python -m pytest -q` passes.
      This spec's PR breaks each half: the page data's version "page-v1" written "page-v0", and
      a line of `tests/contract/test_page.py` changed.
- [ ] C27.5 **hold** — The day stays in `bearing/` and `tests/`, with no new dependency:
      `git -c core.safecrlf=false diff --exit-code --name-only f206a33 -- .github .claude scripts pyproject.toml plan.md`
      prints nothing and exits 0.
      This spec's PR breaks it: a line of `plan.md` changed.
- [ ] C27.6 **hold** — A `--data` under a file still gets the store's `OSError` line.
      `ingest <repo> --prs <prs> --data <file>/sub` returns 1, its stdout is empty, its stderr
      is one line that starts "bearing: cannot open store at <file>/sub: " (as given; on Windows
      the separator prints as `\`) and holds
      no "[Errno" and no "[WinError", and `<file>` still holds the bytes `x`.
      True today: Windows prints "Cannot create a file when that file already exists" after
      the colon, Linux "Not a directory"; Track A's check does not catch `<file>/sub`, which is
      not a file.
      Track 0's PR breaks it: the store's `OSError` line's reason taken as `{exc}`.
      Test: `tests/test_data_file.py::DataFileTest::test_parent_is_a_file`.

## Verify
```bash
python -m pytest -q                                              # 162 passed, (131 subtests passed)
python -m pytest -q tests/test_data_file.py
python -m pytest -q tests/test_os_errors.py tests/test_broken_store.py
python -m pytest -q tests/contract/
git -c core.safecrlf=false diff --exit-code f206a33 -- tests/test_os_errors.py tests/test_broken_store.py
git -c core.safecrlf=false diff --exit-code 714412f -- tests/contract/ tests/fixtures/expected/ tests/fixtures/make_repo.py tests/fixtures/bearing.toml
git -c core.safecrlf=false diff --exit-code --name-only f206a33 -- .github .claude scripts pyproject.toml plan.md
ruff check . && ruff format --check .
```

## Notes
- What today's code does, run in the spec PR's session on `main` at `c29e381` (#187 merged)
  with Python 3.12.10 on Windows: `ingest <bearing> --data <file>` printed "bearing: cannot open
  store at <file>: Cannot create a file when that file already exists", exit 1 with an empty
  stdout, and left `<file>` holding `x`. `python -m pytest -q` printed "159 passed, 131 subtests
  passed".
- Spec-auditor, on this spec's draft at `f206a33`: with Track A's check first, no test reached
  the store's `OSError` line, so C27.3's first break and Day 23's recorded C23.2 break
  ("ingest's OSError store line printed as {exc}", against `test_data_is_a_file`) would pass
  with the break in. The maintainer chose a Track 0 hold test (C27.6) for the `OSError` line, and C27.3's first
  break moved to the `sqlite3.Error` line's `{exc!r}`, which its tests still catch.
  Hand-off to the close: C23.2's entry in `specs/breaks/day-23.json` is no longer caught after
  Track A; the close pins it with `"at"` at `f206a33` or points it at C27.6's test, and says
  which in the Notes. No criterion is replaced: C23.2's line is unchanged and C27.6 holds it.
- This Day is run by the agentic-workflow-driver's Day 24 trial, every command sent from
  Telegram (plan.md, Course correction before the driver's Day 24 trial).
