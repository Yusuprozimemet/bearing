# Day 24 — A `bearing.toml` that is not UTF-8

**Phase:** 16 · **Depends on:** Day 23 · **Expected PRs:** 2 (track A, the close; this spec is in the Days 19 to 24 spec PR)

## Goal
`bearing direction` and `bearing page` stop with "bearing: cannot read config FILE: not UTF-8",
exit 1 and nothing on stdout, when the config's bytes are not UTF-8, as they do for a config
that is not TOML, where today both end in a `UnicodeDecodeError` traceback; and every new
behaviour is a test CI runs (plan.md, Phase 16).

## In scope
- **The read** (Track A), in `_read` in `bearing/direction/config.py`, which `load_config` and
  `load_rules` (Day 9) share: `UnicodeDecodeError` from `tomllib.load` raises
  `ConfigError(f"cannot read config {path}: not UTF-8")`, `path` as given, the prefix the
  `TOMLDecodeError` line has and the reason Day 20's `--prs` line gives. Both commands already
  print a `ConfigError` through `_fail`, and they read the config before the store is looked
  for, so the line comes first whatever `--data` holds.
- A config that starts with a UTF-8 byte order mark keeps today's line, "bearing: cannot read
  config FILE: Invalid statement (at line 1, column 1)" (`tomllib` reads UTF-8, not
  `utf-8-sig`), as Day 20 keeps `--prs`'s. A missing config and a config that is not TOML keep
  theirs (C24.5).
- The new tests go in a new file, `tests/test_config_bytes.py`. Its class writes each config
  under its temporary directory and runs `python -m bearing` with `subprocess.run` from the
  repository root, as `tests/test_direction_cli.py` does, with `<repo>` the repository root and
  `--data` a directory that does not exist; it needs no fixture. Its stderr is read as UTF-8
  with `\r\n` as `\n`. It imports what it tests from `bearing` inside the test, so a missing name
  fails that test and not the file's collection.

## Out of scope
- Reading a config with a byte order mark, or in another encoding: TOML is UTF-8, and plan.md's
  Phase 16 keeps the mark an error.
- The other config errors' wording: unchanged (C24.5).
- A new contract version: neither command's output on the fixture changes (C24.6).
- `.github/`, `.claude/`, `scripts/`, `plan.md` and the dependencies: the day's code stays in
  `bearing/` and `tests/` (plan.md, Phases 11 to 16). C24.7 holds it.

## Tracks

One track. C24.1–C24.3 are `new`: Track A's PR shows their tests failing on `main`'s code with
`python scripts/seen-red.py -- python -m pytest -q tests/test_config_bytes.py::ConfigBytesTest::test_direction tests/test_config_bytes.py::ConfigBytesTest::test_page tests/test_config_bytes.py::ConfigBytesTest::test_load`,
which reports "3 failed". C24.4 is `hold` with a test Track A adds, without a Track 0 (as Day
17's C17.7): Track A's PR shows it passing on `main`'s code with
`python scripts/seen-red.py -- python -m pytest -q tests/test_config_bytes.py::ConfigBytesTest::test_bom`,
which exits 1 ("passes there"), and then breaks it. C24.5–C24.7 are `hold` and their checks
exist: their breaks ran in the spec PR for Days 19 to 24.

`tests/test_config_bytes.py` holds 4 tests and no subtests. So `python -m pytest -q` goes from
Day 23's end, "149 passed, 131 subtests passed", to "153 passed, 131 subtests passed".

| Track | Owner | Work |
|---|---|---|
| A | implementer | C24.1–C24.4: `bearing/direction/config.py`, `tests/test_config_bytes.py` |

## Acceptance criteria
Tick each box in the closing PR once its evidence is in it; under a box left unticked, write
`Not proven: <why>` (`specs/README.md`, "Evidence at the close").

`<cfg>` is a file holding the bytes `ff fe` followed by `[areas]` and a line feed.

- [x] C24.1 **new** — `direction` names the config. `direction <repo> --data <dir> --config
      <cfg>`, `<dir>` a directory that does not exist, returns 1, its stdout is empty, and its
      stderr is exactly "bearing: cannot read config <cfg>: not UTF-8" and a line feed (`<cfg>`
      as given).
      Red today: a traceback ending "UnicodeDecodeError: 'utf-8' codec can't decode byte 0xff
      in position 0: invalid start byte".
      Test: `tests/test_config_bytes.py::ConfigBytesTest::test_direction`.
      Evidence: `python -m pytest -q tests/test_config_bytes.py::ConfigBytesTest::test_direction` passed at
      the close on `a2cfdba`, and failed on `4bfcd44`, `main` before #181 (seen red, #181).
- [x] C24.2 **new** — `page` names the config and writes nothing. `page <repo> --data <dir>
      --config <cfg> --out <out>`, `<out>` a path under the class's temporary directory that
      does not exist, returns 1, its stdout is empty, its stderr is C24.1's line, and `<out>`
      does not exist.
      Red today: C24.1's traceback.
      Test: `tests/test_config_bytes.py::ConfigBytesTest::test_page`.
      Evidence: `python -m pytest -q tests/test_config_bytes.py::ConfigBytesTest::test_page` passed at
      the close on `a2cfdba`, and failed on `4bfcd44`, `main` before #181 (seen red, #181).
- [x] C24.3 **new** — Both readers raise it. `bearing.direction.config.load_config(<cfg>)` and
      `load_rules(<cfg>)` each raise `ConfigError` whose text is exactly
      "cannot read config <cfg>: not UTF-8".
      Red today: each raises `UnicodeDecodeError`.
      Test: `tests/test_config_bytes.py::ConfigBytesTest::test_load`.
      Evidence: `python -m pytest -q tests/test_config_bytes.py::ConfigBytesTest::test_load` passed at
      the close on `a2cfdba`, and failed on `4bfcd44`, `main` before #181 (seen red, #181).
- [x] C24.4 **hold** — A byte order mark keeps its line. With `<bom>` a file holding the bytes
      `ef bb bf` and then `tests/fixtures/bearing.toml`'s bytes, `direction <repo> --data <dir>
      --config <bom>` returns 1, its stdout is empty, and its stderr is exactly "bearing: cannot
      read config <bom>: Invalid statement (at line 1, column 1)" and a line feed.
      Test: `tests/test_config_bytes.py::ConfigBytesTest::test_bom`.
      Track A's PR breaks it: the config read through `utf-8-sig`, so the mark is dropped and
      the command reaches the missing store.
      broken: config read through utf-8-sig, the byte order mark dropped → 1 failed in 0.81s (#181)
- [x] C24.5 **hold** — The other config errors stay word for word:
      `python -m pytest -q tests/test_config.py tests/test_direction_cli.py tests/test_page_cli.py`
      passes, and
      `git -c core.safecrlf=false diff --exit-code 714412f -- tests/test_config.py tests/test_page_cli.py`
      prints nothing and exits 0. Day 15 edits `tests/test_direction_cli.py` (C15.5), so it has
      no `git diff` half here.
      The spec PR breaks each half: the `TOMLDecodeError` line's "cannot read config " reading
      "cannot parse config ", and a line of `tests/test_config.py` changed.
      broken: the TOMLDecodeError line's cannot read config reading cannot parse config → 2 failed, 17 passed, 16 subtests passed in 29.16s (#121)
      broken: a line of tests/test_config.py changed → import unittest (#121)
- [x] C24.6 **hold** — No contract changes: `python -m pytest -q tests/contract/` passes, and
      `git -c core.safecrlf=false diff --exit-code 714412f -- tests/contract/ tests/fixtures/expected/ tests/fixtures/make_repo.py tests/fixtures/bearing.toml`
      prints nothing and exits 0 (`714412f` is `main` with Day 14's spec merged, #99); and
      `python -m pytest -q` passes.
      The spec PR breaks each half: the direction report's "## Churn" heading misspelt, and a
      line of `tests/fixtures/bearing.toml` changed.
      broken: the direction report's Churn heading misspelt → 1 failed, 6 passed in 46.40s (#121)
      broken: a line of tests/fixtures/bearing.toml changed → tooling = ["scripts/", "ci.txt"] (#121)
- [x] C24.7 **hold** — The day stays in `bearing/` and `tests/`, with no new dependency:
      `git -c core.safecrlf=false diff --exit-code --name-only 5e4df8b -- .github .claude scripts pyproject.toml plan.md ":(exclude).github/workflows/tests.yml"`
      prints nothing and exits 0 (`5e4df8b` is `main` with Phases 17 and 18 planned, #160).
      `.github/workflows/tests.yml` is left out because Day 23's spec change changes it (Day 23, In
      scope), and that day lands before this one.
      The spec change breaks it: a line of `pyproject.toml` changed.
      broken: a line of pyproject.toml changed → pyproject.toml (#168)

## Verify
```bash
python -m pytest -q                                              # 153 passed, (131 subtests passed)
python -m pytest -q tests/test_config_bytes.py
python -m pytest -q tests/test_config.py tests/test_direction_cli.py tests/test_page_cli.py
python -m pytest -q tests/contract/
git -c core.safecrlf=false diff --exit-code 714412f -- tests/test_config.py tests/test_page_cli.py
git -c core.safecrlf=false diff --exit-code 714412f -- tests/contract/ tests/fixtures/expected/ tests/fixtures/make_repo.py tests/fixtures/bearing.toml
git -c core.safecrlf=false diff --exit-code --name-only 5e4df8b -- .github .claude scripts pyproject.toml plan.md ":(exclude).github/workflows/tests.yml"
ruff check . && ruff format --check .
```

## Notes
- What today's code does, run in the spec PR's session on `main` at `8a17f82` with Python
  3.12.10: `direction` and `page` with `<cfg>` each end in a 22-line traceback ending
  "UnicodeDecodeError: 'utf-8' codec can't decode byte 0xff in position 0: invalid start byte",
  exit 1, empty stdout, and `page` writes no `--out`; with `<bom>`, "bearing: cannot read config
  <bom>: Invalid statement (at line 1, column 1)". `_read` catches only
  `tomllib.TOMLDecodeError`, and `tomllib.load` decodes the bytes as UTF-8 first.
- `tests/test_config.py::ConfigTest::test_errors` checks the not-TOML line by its prefix,
  "cannot read config <path>: ", which the new line shares; it passes unedited (C24.5).
- Written ahead of its day, against `main` at `8a17f82`, before the code of Days 15 to 23 has
  merged: the test count assumes they land as their specs say (plan.md, Course correction after
  Day 15's track A, item 5). The day's own spec-auditor run reads this spec against `main` as it
  is then, and re-pins C24.7's base if anything under its paths has merged since `1472abc`.
- Re-pinned on 2026-12-08, in Day 23's spec change `day-23/spec-holds-repinned`, before this
  day's own audit: C24.7 at `1472abc` already failed on `main` (#157 to #160 changed `.claude/`,
  `.github/`, `scripts/` and `plan.md` since), as C23.6 did when the driver's Day 23 Track A
  session parked on it, and once Day 23 lands `tests.yml` differs too. C24.7 now diffs against
  `5e4df8b` and leaves `tests.yml` out, as C25.6 does; its break changes `pyproject.toml`, since
  a line of `tests.yml` no longer trips it.
- C24.5–C24.7's `git diff` checks are commands, not tests: plan.md's "every check is a test" is
  read as every new behaviour, as Days 15 to 18 did.
- Spec-auditor, in the spec PR for Days 19 to 24 (one run over all six): no finding here. It
  confirmed both tracebacks, that `page` writes no `--out`, the byte order mark's line, and the
  count.
- Phase 16 is the course correction's margin, found by #118's plan-auditor (plan.md, Course
  correction after Day 15's track A, item 7); no hand-off ID names it. No criterion in force
  pins a non-UTF-8 config, so no `Replaces:` line.
- The day's own audit, 2026-12-08, by the driver's Day 24 spec session
  `f53fc9ad-b9d8-4ed9-b393-5b5d80922b79` on `main` at `84629d1` (Python 3.13.5, WSL), found
  nothing to fix and parked (#178): "149 passed, 131 subtests passed", the spec's starting count;
  C24.1–C24.3 still fail as stated; C24.4–C24.7 hold, each planned break caught; C24.7's diff
  against `5e4df8b` empty; no hand-off names Day 24. Two remarks, no change: on Python 3.13.5
  the `<cfg>` traceback is 19 lines, not the 22 above (3.12.10), and no criterion counts its
  lines; the re-pin the earlier Note expects is done (the Note after it). Not run there:
  `ruff check .` gives 79 EXE002 from the WSL drive's file modes (clean with that rule off), and
  `scripts/behaviour-index.py` and `scripts/spec-drift.py` stop without `numpy`, so the session
  searched the specs for a criterion this day replaces by hand, and found none.
- **Defect** D24.1 — found: auditor · cause: process · made: Day 16 · Every close from Day 16
  to Day 23 ran `python scripts/token-usage.py` without `--transcripts`; its default,
  `~/.claude/projects`, does not exist in the driver's container, so each counted nothing,
  committed the file unchanged and wrote that it "tags no row" with its day. Day 14's hand-off
  (D14.5) had named the fix, and no one applied it. The plan-auditor on Phase 16 (issue #176)
  found it, before Track A.
- **Defect** D24.2 — found: Track A · cause: environment · made: none · same-as: D23.5 ·
  `ruff check .` failed locally with EXE002 errors (79 in #181, 80 at the close), from the
  checkout's file modes and on no line the day wrote; CI's check passed.
- **Defect** D24.3 — found: self · cause: process · made: Day 24 · The close first ticked
  C24.1–C24.3 with only their `Test:` lines, which give a pytest path; `scripts/evidence.py`
  reads a named test only as `Class.test_name`, and these criteria have no break, so CI's
  rehearsal of the closing merge failed "C24.1 proved by nothing" for all three. Each now has
  an `Evidence:` line with the command run at the close.
- **Defect** D24.4 — found: review · cause: process · made: Day 24 · The close's token
  refresh changed Day 15's rows too (2 rows, $0.47, to 3 rows, $1.47), but it corrected only the
  Tokens lines of Days 16 to 23, so Day 15's line still gave the old count; the review of #182
  found it, and Day 15's line now has its correction.
- **Defect** D24.5 — found: review · cause: process · made: Day 24 · same-as: D24.4 · The
  close corrected the token claims only in `docs/lab-notebook.md`, though the Notes of Days 19
  to 23 make the same claim ("is unchanged: 87 rows ... it tags no row with Day NN"), and issue
  #176 names `specs/day-23-os-errors.md` among them; the second review of #182 found it, and
  each of those Notes now has its correction.
- Phase 16's first-day audits are on record: the plan-auditor on Phases 15 and 16, in issue
  #176 (session `f90b3ebc-28d5-42ca-96f4-3b14d3ad65b5`, "no plan change", 2 findings), and the
  day's audit in #179. The first finding, "fix before Day 24's close", is D24.1, fixed here.
- Closed on `main` at `a2cfdba` (Linux under WSL, Python 3.13.5), branch
  `day-24/close-the-day`, after `python -m pip install -e ".[dev]"` as `tests.yml` does.
  `python -m pytest -q` printed "153 passed, 131 subtests passed", the spec's count;
  `tests/test_config_bytes.py` "4 passed"; `tests/test_config.py tests/test_direction_cli.py
  tests/test_page_cli.py` "18 passed, 17 subtests passed"; `tests/contract/` "7 passed". The
  `git diff` checks of C24.5–C24.7 each printed nothing and exited 0. `ruff format --check .`
  printed "130 files already formatted"; `ruff check .` reported 80 errors, every one EXE002,
  and passed with `--extend-ignore EXE002` (D24.2).
- Seen red again at the close: `python scripts/seen-red.py --base 4bfcd44 -- python -m pytest
  -q tests/test_config_bytes.py::ConfigBytesTest::test_direction
  tests/test_config_bytes.py::ConfigBytesTest::test_page
  tests/test_config_bytes.py::ConfigBytesTest::test_load` reported "3 failed in 0.28s", the
  spec's count; for C24.4's test it reported "The check passed on 4bfcd44" ("1 passed in
  0.24s"), as a `hold` should. `4bfcd44` is `main` just before #181. C24.1–C24.3 have no break
  on purpose: their evidence is their tests and this red run, as the spec's Tracks section asks.
- All 6 breaks in `specs/breaks/day-24.json` were replayed at the close with `scripts/break.py`
  on `a2cfdba`'s code; each failed its check and reported what its `broken:` line says, run
  times aside. C24.4's is #181's; C24.5's and C24.6's two each are #121's; C24.7's is #168's,
  at the re-pinned base, which replaces #121's `tests.yml` break at `1472abc`. The entries were
  copied by script from the raw PR bodies (`gh pr view <n> --json body`), not retyped. None
  needs an `at`.
- Phase 16's "Done when" (plan.md): the `ff fe` config's line for `direction` is C24.1 and for
  `page`, with no `--out` written, C24.2, each a test in `tests/test_config_bytes.py` that CI's
  "Tests" check ran on #181; `tests/test_config.py` passing unedited is C24.5.
- Track A (#181) was written by the implementer on Haiku from the main session's brief. The
  close re-counted its diff from `git diff --numstat 4bfcd44 a2cfdba`: 89 changed lines
  (`bearing/direction/config.py` 2+, `tests/test_config_bytes.py` 87+).
- `docs/dashboard/token-usage.json`, refreshed at the close with `--transcripts
  /claude/projects` (D24.1), now holds 119 rows, from 2026-10-28 to 2026-12-08, $392.76 (was 87
  rows to 2026-11-21, $361.85). It tags rows with each of Days 15 to 24; Day 24's one row
  (2026-12-08, $0.84) was counted part-way through this close. The Tokens lines of Days 15 to
  23 in `docs/lab-notebook.md` each get a correction with their day's rows: Day 15's file went
  from 2 rows ($0.47) to 3 ($1.47) once the close's session was counted. The Notes of Days 19 to 23, each of which
  said the file tags no row with its day, get the same correction (D24.5). Days 15 to 18's
  Notes make no such claim.
- Hand-off: to the maintainer, for CLAUDE.md step 3: in the driver's container, run
  `python scripts/token-usage.py --transcripts /claude/projects`, and check that the day's rows
  appear before committing (Day 14's hand-off, D14.5, still unapplied; D24.1).
- This day leaves no other hand-off. It is Phase 16's only day, so after this close merges the
  next step is CLAUDE.md's step 6: the plan-auditor on Phase 16 and on Phase 17, in a new
  session.
- Blind relabel at the close (`scripts/relabel.py compare`), last rerun after D24.5 was added:
  stage 5 of 5 agree, cause 5 of 5, `made:` 5 of 5; no tag changed. The run on 4 entries (after
  D24.4) read D24.1 as found before code; the tag was kept, since its `made:` is Day 16, so it is
  an escape from Days 16 to 23 whatever `found:` says (`specs/README.md`), and this run and the
  ones on 2 and 3 entries read it so. The rater marked D24.1 mixed (process, with an environment
  part: the missing default directory); its cause stays `process`, since the step was run
  without the option the hand-off named.
