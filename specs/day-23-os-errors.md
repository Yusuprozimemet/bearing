# Day 23 — OS errors name the path once

**Phase:** 15 · **Depends on:** Day 22 · **Expected PRs:** 2 (track A, the close; this spec is in the Days 19 to 24 spec PR)

## Goal
`bearing page --out` that cannot be written prints "bearing: cannot write OUT: <reason>", and
`bearing ingest --data` that cannot be made a store directory prints "bearing: cannot open store
at DATA: <reason>", the path once and the OS's reason, where today both print the path a second
time in Python's quoting; and every new behaviour is a test CI runs (plan.md, Phase 15).

## In scope
- **`page`** (Track A), in `_page` in `bearing/cli.py`: the `except OSError` around writing
  `--out` prints `f"cannot write {args.out}: {exc.strerror or exc}"`, where today it prints
  `{exc}`.
- **`ingest`** (Track A), in `main` in `bearing/cli.py`: the `except (OSError, sqlite3.Error)`
  around `open_store` and `save` splits in two. An `OSError` prints
  `f"cannot open store at {args.data}: {exc.strerror or exc}"`; a `sqlite3.Error` keeps
  `f"cannot open store at {args.data}: {exc}"`, its text as today (C23.3).
- The reason is `exc.strerror or exc`, as `ingest`'s "cannot run git" line and Day 20's
  `--prs` line have it. Every other error keeps its text.
- The new tests go in a new file, `tests/test_os_errors.py`. Its class builds the fixture with
  `tests/fixtures/make_repo.py` once, in `setUpClass`, ingests it with its `prs.json` into a
  `--data` directory under the class's temporary directory, and runs `python -m bearing` with
  `subprocess.run` from the repository root, as `tests/test_page_cli.py` does, with
  `--config tests/fixtures/bearing.toml` for `page`. Its stderr is read as UTF-8 with `\r\n` as
  `\n`.
- **CI** (the maintainer's, not Track A's), in `.github/workflows/tests.yml`: the `pytest`
  step runs `python -m pytest -q -rf`, where it ran `pytest -q`, so the log names each failure
  in its short summary. Made in this day's spec change `day-23/spec-ci-maintainer`, merged by
  the maintainer before Track A: `.github/` is the maintainer's (the driver's `human_only`), and
  a session's push token cannot change a workflow file.

## Out of scope
- Other OS errors: the store's own reads (`changelog`, `timeline`, `direction`, `page`) go
  through `sqlite3`, whose errors keep their text; `snapshot`'s and `ingest`'s "cannot run git"
  lines already use `strerror`.
- The OS's reason itself: it differs between Windows and Linux for a file where a directory
  should be ("Cannot create a file when that file already exists", "File exists"), so C23.2
  checks the form, not the reason.
- A new contract version: neither line is in a golden file (C23.5).
- `.github/`, `.claude/`, `scripts/`, `plan.md` and the dependencies: the day's code stays in
  `bearing/` and `tests/` (plan.md, Phases 11 to 16). Track A does not touch
  `.github/workflows/tests.yml`: its `pytest` step is changed before it (In scope). C23.6 holds
  it.

## Tracks

One track. C23.1 and C23.2 are `new`: Track A's PR shows their tests failing on `main`'s code
with
`python scripts/seen-red.py -- python -m pytest -q tests/test_os_errors.py::OsErrorsTest::test_out_missing_dir tests/test_os_errors.py::OsErrorsTest::test_data_is_a_file`,
which reports "2 failed". C23.3 is `hold` with a test Track A adds, without a Track 0 (as Day
17's C17.7): Track A's PR shows it passing on `main`'s code with
`python scripts/seen-red.py -- python -m pytest -q tests/test_os_errors.py::OsErrorsTest::test_sqlite_text`,
which exits 1 ("passes there"), and then breaks it. C23.4–C23.6 are `hold` and their checks
exist: their breaks ran in the spec PR for Days 19 to 24.

`tests/test_os_errors.py` holds 3 tests and no subtests. So `python -m pytest -q` goes from Day
22's end, "146 passed, 131 subtests passed", to "149 passed, 131 subtests passed".

| Track | Owner | Work |
|---|---|---|
| A | implementer | C23.1–C23.3: `bearing/cli.py`, `tests/test_os_errors.py` |

## Acceptance criteria
Tick each box in the closing PR once its evidence is in it; under a box left unticked, write
`Not proven: <why>` (`specs/README.md`, "Evidence at the close").

- [x] C23.1 **new** — `--out` in a directory that does not exist names it once. On the ingested
      fixture, `page <repo> --data <store> --config tests/fixtures/bearing.toml --out <out>`,
      `<out>` the path `missing/x.html` under the class's temporary directory, `missing` not
      made, returns 1, its stdout is empty, its stderr is exactly
      "bearing: cannot write <out>: No such file or directory" and a line feed (`<out>` as
      given; ENOENT's `strerror` reads the same on Windows and Linux), and `<out>` does not
      exist.
      Red today: "bearing: cannot write <out>: [Errno 2] No such file or directory: '<out>'",
      the second path in Python's quoting, its backslashes doubled on Windows.
      Test: `tests/test_os_errors.py::OsErrorsTest::test_out_missing_dir`.
      broken: page's write error printed as {exc} → 1 failed in 2.40s (#174)
- [x] C23.2 **new** — A file where the store's directory should be names it once. With `<file>`
      a file under the class's temporary directory holding the bytes `x`,
      `ingest <repo> --prs <the fixture's prs.json> --data <file>` returns 1, its stdout is
      empty, its stderr is one line that starts "bearing: cannot open store at <file>: " and
      holds neither "[Errno" nor "[WinError", and `<file>` still holds `x`.
      Red today: "bearing: cannot open store at <file>: [WinError 183] Cannot create a file
      when that file already exists: '<file>'" (Linux: "[Errno 17] File exists: '<file>'").
      Test: `tests/test_os_errors.py::OsErrorsTest::test_data_is_a_file`.
      broken: ingest's OSError store line printed as {exc} → 1 failed in 2.05s (#174)
- [x] C23.3 **hold** — A store that is not a database keeps SQLite's text. With `<data>` a
      directory whose `bearing.db` holds the bytes "not a database, just text",
      `ingest <repo> --prs <the fixture's prs.json> --data <data>` returns 1, its stdout is
      empty, and its stderr is exactly "bearing: cannot open store at <data>: file is not a
      database" and a line feed.
      Test: `tests/test_os_errors.py::OsErrorsTest::test_sqlite_text`.
      Track A's PR breaks it: the `sqlite3.Error` reason taken as `exc.strerror or exc`, which
      a `sqlite3.Error` does not have.
      broken: the sqlite3.Error reason taken as exc.strerror or exc → 1 failed in 2.24s (#174)
- [x] C23.4 **hold** — The two tests that pin these lines' starts pass unedited:
      `python -m pytest -q tests/test_broken_store.py tests/test_page_cli.py`
      passes, and
      `git -c core.safecrlf=false diff --exit-code 714412f -- tests/test_broken_store.py tests/test_page_cli.py`
      prints nothing and exits 0.
      The spec PR breaks each half: "cannot write " in `page`'s line reading "cannot save ",
      and a line of `tests/test_broken_store.py` changed.
      broken: page's cannot write line reading cannot save → 1 failed, 7 passed, 3 subtests passed in 26.58s (#121)
      broken: a line of tests/test_broken_store.py changed → import subprocess (#121)
- [x] C23.5 **hold** — No contract changes: `python -m pytest -q tests/contract/` passes, and
      `git -c core.safecrlf=false diff --exit-code 714412f -- tests/contract/ tests/fixtures/expected/ tests/fixtures/make_repo.py`
      prints nothing and exits 0 (`714412f` is `main` with Day 14's spec merged, #99); and
      `python -m pytest -q` passes.
      The spec PR breaks each half: the page data's version "page-v1" written "page-v0", and a
      line of `tests/contract/test_page.py` changed.
      broken: the page data's version page-v1 written page-v0 → 1 failed, 6 passed in 45.73s (#121)
      broken: a line of tests/contract/test_page.py changed → import subprocess (#121)
- [x] C23.6 **hold** — The day stays in `bearing/` and `tests/`, with no new dependency:
      `git -c core.safecrlf=false diff --exit-code --name-only 5e4df8b -- .github .claude scripts pyproject.toml plan.md ":(exclude).github/workflows/tests.yml"`
      prints nothing and exits 0 (`5e4df8b` is `main` with Phases 17 and 18 planned, #160).
      `.github/workflows/tests.yml` is left out because this day's spec change changes it (In
      scope).
      The spec PR breaks it: a line of `scripts/spec-drift.py` changed.
      broken: a line of scripts/spec-drift.py changed → scripts/spec-drift.py (#168)

## Verify
```bash
python -m pytest -q                                              # 149 passed, (131 subtests passed)
python -m pytest -q tests/test_os_errors.py
python -m pytest -q tests/test_broken_store.py tests/test_page_cli.py
python -m pytest -q tests/contract/
git -c core.safecrlf=false diff --exit-code 714412f -- tests/test_broken_store.py tests/test_page_cli.py
git -c core.safecrlf=false diff --exit-code 714412f -- tests/contract/ tests/fixtures/expected/ tests/fixtures/make_repo.py
git -c core.safecrlf=false diff --exit-code --name-only 5e4df8b -- .github .claude scripts pyproject.toml plan.md ":(exclude).github/workflows/tests.yml"
ruff check . && ruff format --check .
```

## Notes
- What today's code does, run in the spec PR's session on `main` at `8a17f82` with Python
  3.12.10 on Windows, on the ingested fixture: `page --out missing/x.html` prints "bearing:
  cannot write missing/x.html: [Errno 2] No such file or directory: 'missing\\x.html'";
  `ingest --data <a file>` prints "bearing: cannot open store at <file>: [WinError 183] Cannot
  create a file when that file already exists: '<file>'", from `open_store`'s `mkdir`; and a
  `bearing.db` that is not a database prints "bearing: cannot open store at <data>: file is not
  a database". Each exits 1 with an empty stdout. `FileExistsError`'s `strerror` there is
  "Cannot create a file when that file already exists".
- `tests/test_broken_store.py::BrokenStoreTest::test_ingest_refuses` pins the third line's
  start only, so C23.3 pins its whole text before the `except` is split.
- Written ahead of its day, against `main` at `8a17f82`, before the code of Days 15 to 22 has
  merged: the test count assumes they land as their specs say (plan.md, Course correction after
  Day 15's track A, item 5). The day's own spec-auditor run reads this spec against `main` as it
  is then, and re-pins C23.6's base if anything under its paths has merged since `1472abc`.
- Re-pinned on 2026-12-08, in the spec change `day-23/spec-holds-repinned`: the driver's Day 23
  Track A session (`81f7c90f-66ae-45ce-a319-8c94b78fd5ab`) parked before any code, because
  C23.6 at `1472abc` already failed on `main` (#157 to #160 changed `.claude/`, `.github/`,
  `scripts/` and `plan.md` since; #156, this day's spec change, merged before them and did not
  re-pin it), and because In scope had Track A edit `.github/workflows/tests.yml`, which C23.6
  and Out of scope forbade. C23.6 now diffs against `5e4df8b` and leaves `tests.yml` out, as
  C25.6 already does.
- Moved on 2026-12-08, in the spec change `day-23/spec-ci-maintainer`: the driver's next Day 23
  Track A session (`aa2bf81c-9ba8-4576-a817-728745049025`) wrote the track, `tests.yml` edit
  included, and parked (#170) because its push token has no `workflow` scope; `.github/` is in
  the driver's `human_only` too, so the re-pin above had left a conflict between the spec and
  the driver. The CI edit is now the maintainer's, made in that spec change, and Track A stays
  in `bearing/` and `tests/`. Departure: a spec change that also changes a workflow file, to
  save a second merge; plan.md's Phase 15 does not name the CI edit, so no commitment moves.
- C23.4–C23.6's `git diff` checks are commands, not tests: plan.md's "every check is a test" is
  read as every new behaviour, as Days 15 to 18 did.
- Spec-auditor, in the spec PR for Days 19 to 24 (one run over all six): no finding here. It
  confirmed the three lines above, that `<file>` still holds `x`, and the count.
- No criterion in force pins the text after these lines' starts, so no `Replaces:` line. No
  hand-off ID names this gap: plan.md's Course correction after Day 15's track A, item 1, found
  it by running `bearing`.
- **Defect** D23.1 — found: Track A · cause: spec · made: Day 23 · C23.6 diffed against
  `1472abc`, which `main` had already passed: #157 to #160 changed `.claude/`, `.github/`,
  `scripts/` and `plan.md` after #156, this day's first spec change, merged, and no one
  re-pinned it, so the hold failed before any code; the driver's Track A session parked, and
  #168 re-pinned it to `5e4df8b`.
- **Defect** D23.2 — found: Track A · cause: spec · made: Day 23 · #156 put a
  `.github/workflows/tests.yml` edit in Track A's In scope while Out of scope and C23.6 kept the
  day out of `.github/`, so the criterion could not be met as written; #168 left `tests.yml`
  out of C23.6.
- **Defect** D23.3 — found: Track A · cause: spec · made: Day 23 · #168 kept the `tests.yml`
  edit in Track A, though `.github/` is the driver's `human_only` and its push token has no
  `workflow` scope; Track A wrote the track and parked again (#170), and #171 made the CI line
  the maintainer's.
- **Defect** D23.4 — found: close · cause: process · made: Day 23 · Day 23 is Phase 15's first
  day, but none of its spec changes (#156, #168, #171) records a plan-auditor run on Phase 15 or
  a spec-auditor run on the day; #168 and #171 name the missing spec-auditor run as a
  departure. The only audit on record is the spec PR's (#121), against `main` at `8a17f82`.
  D23.1 is the kind of finding the day's spec-auditor run exists to catch.
- Closed on `main` at `e40a118` (Linux under WSL, Python 3.13.5), branch
  `day-23/close-the-day`, after `python -m pip install -e ".[dev]"` as `tests.yml` does.
  `python -m pytest -q` printed "149 passed, 131 subtests passed", the spec's count;
  `tests/test_os_errors.py` "3 passed"; `tests/test_broken_store.py tests/test_page_cli.py`
  "8 passed, 3 subtests passed"; `tests/contract/` "7 passed". The `git diff` checks of
  C23.4–C23.6 each printed nothing and exited 0. `ruff format --check .` printed "129 files
  already formatted"; `ruff check .` reported 79 errors, every one EXE002, and passed with
  `--extend-ignore EXE002` (D23.5).
- Seen red again at the close: `python scripts/seen-red.py --base a398554 -- python -m pytest
  -q tests/test_os_errors.py::OsErrorsTest::test_out_missing_dir
  tests/test_os_errors.py::OsErrorsTest::test_data_is_a_file` reported "2 failed in 1.41s",
  the spec's count; for C23.3's test it reported "The check passed on a398554" ("1 passed in
  0.93s"), as a `hold` should. `a398554` is `main` just before #174.
- All 8 breaks in `specs/breaks/day-23.json` were replayed at the close with `scripts/break.py`
  on `e40a118`'s code; each failed its check and reported what its `broken:` line says, run
  times aside. C23.1–C23.3's are #174's; C23.4's and C23.5's two each are #121's; C23.6's is
  #168's, at the re-pinned base with `tests.yml` left out, which replaces #121's break at
  `1472abc`. None needs an `at`: #174 kept `f"cannot write {args.out}: ` word for word.
- Phase 15's "Done when" (plan.md): the `--out` line is C23.1 and the `--data` line C23.2,
  each a test in `tests/test_os_errors.py` that CI's "Tests" check ran on #174, with
  `python -m pytest -q -rf` from #171; the two tests that pin the lines' starts passing
  unedited is C23.4. SQLite's text kept, from the Goal, is C23.3.
- Track A (#174) was written by the implementer on Haiku from the main session's brief. The
  close re-counted its diff from `git diff --numstat a398554 e40a118`: 93 changed lines
  (`bearing/cli.py` 4+/2−, `tests/test_os_errors.py` 87+).
- `docs/dashboard/token-usage.json`, refreshed at the close, is unchanged: 87 rows, from
  2026-10-28 to 2026-11-21, $361.85; it tags no row with Day 23.
  Corrected at Day 24's close (D24.1): that refresh read no transcripts; counted with
  `--transcripts /claude/projects`, the file tags 2 rows with Day 23, $1.35.
- This day leaves no new hand-off. It is Phase 15's only day, so after this close merges the
  next step is CLAUDE.md's step 6: the plan-auditor on Phase 15 and on Phase 16, in a new
  session.
- **Defect** D23.5 — found: Track A · cause: environment · made: none · same-as: D21.4 ·
  `ruff check .` failed locally with EXE002 errors (77 in #174, 79 at the close), from the
  checkout's file modes and on no line the day wrote; CI's check passed.
- **Defect** D23.6 — found: Track A · cause: process · made: Day 23 · same-as: D22.7 · Track
  A's first try at C23.3's break gave `scripts/break.py` a two-line `--find`, which matched
  nothing on the CRLF tree; `break.py` refused it ("occurs 0 times") and changed nothing, and
  the break was rerun with a one-line find.
- Blind relabel at the close (`scripts/relabel.py compare`): stage 3 of 6 agree, cause 6 of
  6, `made:` 6 of 6. Three disagreements, each tag kept. D23.1 and D23.2 (rater: before code,
  not Track A): the Track A session did find them before writing code, but it was a track
  session, not a spec-change PR, that found them; the day's audit stage missed them, which is
  what `found: Track A` records. D23.4 (rater: before code, not close): #168 and #171 named
  only their own missing spec-auditor run, as a departure; no PR recorded the missing
  first-day audits as a defect before the close.
