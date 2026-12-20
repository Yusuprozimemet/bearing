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

- [x] C27.1 **new** — `ingest` says `--data` is not a directory and leaves the file.
      `ingest <repo> --prs <prs> --data <file>` returns 1, its stdout is empty, its stderr is
      exactly "bearing: cannot open store at <file>: not a directory" and a line feed (`<file>`
      as given), and `<file>` still holds the bytes `x`.
      Red today: "bearing: cannot open store at <file>: Cannot create a file when that file
      already exists" on Windows (Linux: "File exists").
      Test: `tests/test_data_file.py::DataFileTest::test_data_file`.
      Evidence: `python -m pytest -q tests/test_data_file.py::DataFileTest::test_data_file` passed at
      the close on `17a22dd`, and failed on `632461b`, `main` before #198 (seen red, #198).
      broken: ingest's --data file check never taken → 2 failed in 3.57s (#198)
- [x] C27.2 **new** — The check comes before the store is opened. In-process,
      `bearing.cli.main` with C27.1's arguments and `bearing.cli.open_store` patched to raise
      `AssertionError` returns 1 with nothing written to stdout, and stderr is exactly C27.1's
      line.
      Red today: the call raises the patch's `AssertionError`, on every OS.
      Test: `tests/test_data_file.py::DataFileTest::test_not_opened`.
      Evidence: `python -m pytest -q tests/test_data_file.py::DataFileTest::test_not_opened` passed at
      the close on `17a22dd`, and failed on `632461b`, `main` before #198 (seen red, #198).
      broken: ingest's --data file check never taken → 2 failed in 3.57s (#198)
- [x] C27.3 **hold** — The tests that pin the store's other lines pass unedited:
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
      Evidence: `python -m pytest -q tests/test_os_errors.py tests/test_broken_store.py` printed
      "5 passed, 3 subtests passed" at the close on `17a22dd`, and
      `git -c core.safecrlf=false diff --exit-code f206a33 -- tests/test_os_errors.py tests/test_broken_store.py`
      printed nothing and exited 0; the check landed in the spec (#191) and held through #194
      and #198.
      broken: the store's sqlite3.Error line's reason taken as {exc!r} → 1 failed, 4 passed, 3 subtests passed in 13.98s (#191)
      broken: a line of tests/test_os_errors.py changed → import subprocess (#191)
- [x] C27.4 **hold** — No contract changes: `python -m pytest -q tests/contract/` passes, and
      `git -c core.safecrlf=false diff --exit-code 714412f -- tests/contract/ tests/fixtures/expected/ tests/fixtures/make_repo.py tests/fixtures/bearing.toml`
      prints nothing and exits 0 (`714412f` is `main` with Day 14's spec merged, #99); and
      `python -m pytest -q` passes.
      This spec's PR breaks each half: the page data's version "page-v1" written "page-v0", and
      a line of `tests/contract/test_page.py` changed.
      Evidence: `python -m pytest -q tests/contract/` printed "7 passed" and `python -m pytest -q`
      "162 passed, 131 subtests passed" at the close on `17a22dd`, and
      `git -c core.safecrlf=false diff --exit-code 714412f -- tests/contract/ tests/fixtures/expected/ tests/fixtures/make_repo.py tests/fixtures/bearing.toml`
      printed nothing and exited 0; the check landed in the spec (#191) and held through #194
      and #198.
      broken: the page data's version "page-v1" written "page-v0" → 1 failed, 6 passed in 46.32s (#191)
      broken: a line of tests/contract/test_page.py changed → import subprocess (#191)
- [x] C27.5 **hold** — The day stays in `bearing/` and `tests/`, with no new dependency:
      `git -c core.safecrlf=false diff --exit-code --name-only f206a33 -- .github .claude scripts pyproject.toml plan.md`
      prints nothing and exits 0.
      This spec's PR breaks it: a line of `plan.md` changed.
      Evidence: `git -c core.safecrlf=false diff --exit-code --name-only f206a33 -- .github .claude scripts pyproject.toml plan.md`
      printed nothing and exited 0 at the close on `17a22dd`; the check landed in the spec (#191)
      and held through #194 and #198.
      broken: a line of plan.md changed → plan.md (#191)
- [x] C27.6 **hold** — A `--data` under a file still gets the store's `OSError` line.
      `ingest <repo> --prs <prs> --data <file>/sub` returns 1, its stdout is empty, its stderr
      is one line that starts "bearing: cannot open store at <file>/sub: " (as given; on Windows
      the separator prints as `\`) and holds
      no "[Errno" and no "[WinError", and `<file>` still holds the bytes `x`.
      True today: Windows prints "Cannot create a file when that file already exists" after
      the colon, Linux "Not a directory"; Track A's check does not catch `<file>/sub`, which is
      not a file.
      Track 0's PR breaks it: the store's `OSError` line's reason taken as `{exc}`.
      Test: `tests/test_data_file.py::DataFileTest::test_parent_is_a_file`.
      Evidence: `python -m pytest -q tests/test_data_file.py::DataFileTest::test_parent_is_a_file`
      passed at the close on `17a22dd`, after Track A's check (#198); the test landed in Track 0
      (#194).
      broken: ingest's OSError store line printed as {exc} → 1 failed in 1.50s (#194)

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
- **Defect** D27.1 — found: auditor · cause: process · made: Day 27 · the spec did not carry
  Day 24's hand-off D24.1 (`python scripts/token-usage.py --transcripts /claude/projects` at the
  close, in the driver's container), which until now only Days 24 to 26's Notes held. The
  plan-auditor on Phase 18's end and Phase 19, run by the driver before Track 0 (issue #192,
  finding 1), marked it "fix before Day 27's close". No spec-change PR followed; this close ran
  the command with `--transcripts /claude/projects`.
- **Defect** D27.2 — found: Track 0 · cause: environment · made: none · same-as: D26.2 ·
  `ruff check .` failed locally with EXE002 errors (82 in #194, 81 in #198 and at the close),
  from the WSL checkout's file modes and on no line the day wrote; CI's check passed.
- **Defect** D27.3 — found: close · cause: process · made: Day 27 · the driver parked Track A
  twice: issue #195, its session (`f6716ccc`) stopped on `day-27/track-a-data-file` at
  `632461b` with nothing committed, and issue #196, the run log naming that session with no
  end. The maintainer closed both from Telegram, and a later session opened #198. The close
  found it in the issues since #191; no track's PR says why the first session stopped.
- **Defect** D27.4 — found: review · cause: process · made: Day 27 · the close first ticked
  C27.3–C27.6 with only their `broken:` lines under them, the commands run at the close and the
  PR each check landed in left in the Notes, against CLAUDE.md step 3; `scripts/spec-drift.py`
  reads only a criterion's own `Evidence:` line and would have flagged all four as
  `evidence_missing`. The maintainer's review of #199 caught it; each now has an `Evidence:`
  line.
- **Defect** D27.5 — found: review · cause: process · made: Day 27 · the close gave Day 27's
  tagged token rows as "$1.42 together" in the Notes, the lab notebook and #199's body: the
  four costs rounded to cents one by one and then added. Summed unrounded they are $1.4257,
  $1.43. The maintainer's review of #199 caught it; the three places now say $1.43.
- Closed on `main` at `17a22dd` (Linux under WSL, Python 3.13.5), branch
  `day-27/close-the-day`, after `python -m pip install -e ".[dev]"` as `tests.yml` does.
  `python -m pytest -q` printed "162 passed, 131 subtests passed", the spec's count;
  `tests/test_data_file.py` "3 passed"; `tests/test_os_errors.py tests/test_broken_store.py`
  "5 passed, 3 subtests passed"; `tests/contract/` "7 passed". The three `git diff` checks of
  C27.3–C27.5 each printed nothing and exited 0; their bases needed no re-pin.
  `ruff format --check .` printed "134 files already formatted"; `ruff check .` reported 81
  errors and passed with `--extend-ignore EXE002`, so every one is EXE002 (D27.2).
- Seen red again at the close: `python scripts/seen-red.py --base 632461b -- python -m pytest
  -q tests/test_data_file.py::DataFileTest::test_data_file
  tests/test_data_file.py::DataFileTest::test_not_opened` reported "2 failed in 0.74s", the
  spec's count, on Linux, so C27.1 is red there too (the spec-auditor's open point, #191's
  finding 2). `632461b` is `main` just before #198.
- All 7 breaks in `specs/breaks/day-27.json` were replayed at the close with `scripts/break.py`
  on `17a22dd`'s code, and each failed its check with the report its PR recorded, run times
  aside: 1 from #198 (under C27.1 and C27.2), 5 from #191 and 1 from #194. The entries were
  copied by script from the raw PR bodies (`gh pr view <n> --json body`), not retyped. None
  needs an `at`.
- C23.2's hand-off: neither edit was made. Day 23's break, run on `17a22dd`'s code, passed with
  the break in ("1 passed"), as the spec said. But the replay runs each day's breaks in a
  worktree at that day's own closing commit (`scripts/evidence.py`), and Day 23's is `84629d1`,
  where `test_data_is_a_file` still reaches the `OSError` line; the plan-auditor said the same
  (#192, finding 2). At the close, `python scripts/evidence.py specs/day-23-os-errors.md --ref
  main` on `17a22dd` printed "ok    C23.2 broken: ingest's OSError store line printed as {exc}"
  and "all evidence holds". C27.6's test holds the line on today's code.
- Phase 19's "Done when" (plan.md): `ingest --data` naming a file is C27.1, the same line on
  every OS by C27.2, each a test in `tests/test_data_file.py` that CI's "Tests" check ran on
  #198; Day 23's store lines kept are C27.3 and C27.6.
- Track 0 (#194) and Track A (#198) were written by the implementer on Haiku from the main
  session's brief. The close re-counted their diffs with `git diff --numstat`: #194 62 changed
  lines (`tests/test_data_file.py` 62+), #198 45 (`bearing/cli.py` 2+,
  `tests/test_data_file.py` 43+), as their PRs said.
- `docs/dashboard/token-usage.json`, refreshed at the close with `--transcripts
  /claude/projects`, now holds 131 rows, from 2026-10-28 to 2026-12-20, $406.17 (was 124 rows,
  $400.74). It tags 4 rows with Day 27 ($1.43 together: 2 main, 2 implementer), counted
  part-way through this close; 2 main rows on 2026-12-19 and 2026-12-20 ($2.20 together) carry
  no day. Day 26's rows went from 1 ($0.87) to 2 ($2.68) once its close's session and
  defect-rater were counted; the Tokens line of Day 26 in `docs/lab-notebook.md` gets that
  correction.
- Hand-off: to the maintainer: the plan-auditor on Phase 17's end and the spec-auditor on Day
  26 are still neither run nor waived (D25.1, D26.1; #192, finding 3). A `--data` whose parent
  is a file still prints the OS's reason ("Not a directory" on Linux, "Cannot create a file
  when that file already exists" on Windows), and the read commands with a `--data` that is a
  file say "no store at ..."; no day owns either (#192, finding 4). D24.1's `--transcripts
  /claude/projects` still stands for every close the driver runs.
- Phase 19 is the last phase plan.md names, and Day 27 its only day: after this close merges
  the next step is CLAUDE.md's step 6, the plan-auditor on Phase 19, in a new session.
- Blind relabel at the close (`scripts/relabel.py compare`): stage 3 of 3 agree, cause 1 of 3,
  `made:` 2 of 3. D27.1's cause kept `process` (rater: `spec`): no criterion was wrong or
  missing a case; what the spec left out was a hand-off about running a script, the record
  around the code. D27.3's cause and `made:` changed from `environment` and `none` to the
  rater's `process` and `Day 27`: a Day 27 track session stopped with no PR and no record of
  why, which README's `process` names ("a track announced and never opened"), whatever made
  the session stop.
  Re-run after D27.4 was added, on 4 entries: stage 4 of 4 agree, cause 3 of 4, `made:` 4 of
  4; the one disagreement is D27.1's cause again, kept as above.
  Re-run after D27.5 was added, on 5 entries: stage 5 of 5 agree, cause 4 of 5, `made:` 5 of
  5; again only D27.1's cause differs, kept as above.
