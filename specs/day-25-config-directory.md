# Day 25 — A `--config` that is a directory

**Phase:** 17 · **Depends on:** Day 24 · **Expected PRs:** 2 (track A, the close; this spec is its own spec PR)

## Goal
`bearing direction` and `bearing page` stop with "bearing: cannot read config DIR: is a
directory", exit 1 and nothing on stdout, when `--config` names a directory, where today both
say there is no config there; and every new behaviour is a test CI runs (plan.md, Phase 17).

## In scope
- **The read** (Track A), in `_read` in `bearing/direction/config.py`, which `load_config` and
  `load_rules` (Day 9) share: a path that is a directory raises
  `ConfigError(f"cannot read config {path}: is a directory")`, `path` as given, before the file
  is opened and before `_read`'s check for a missing file. The prefix is the one the
  `TOMLDecodeError` line and Day 24's "not UTF-8" line have. Both commands already print a
  `ConfigError` through `_fail`, and they read the config before the store is looked for, so the
  line comes first whatever `--data` holds.
- The reason is lower case, from a check for a directory and not from the OS, so it reads the
  same on every OS (plan.md, Course correction before the driver's Day 18 trial, item 3).
- A path that does not exist keeps "bearing: no config at PATH: pass --config FILE", the default
  `bearing.toml` included (C25.4).
- The new tests go in a new file, `tests/test_config_dir.py`. Its class makes the directory under
  its temporary directory and runs `python -m bearing` with `subprocess.run` from the repository
  root, as `tests/test_config_bytes.py` (Day 24) does, with `<repo>` the repository root and
  `--data` a directory that does not exist; it needs no fixture. Its stderr is read as UTF-8 with
  `\r\n` as `\n`. It imports what it tests from `bearing` inside the test, so a missing name
  fails that test and not the file's collection.

## Out of scope
- `--prs` and `--out` that are directories: Day 26 (plan.md, Phase 18).
- Other config errors' wording, and a config path that exists but cannot be opened for another
  reason (no permission): unchanged. Nothing in plan.md asks for it.
- A new contract version: neither command's output on the fixture changes (C25.5).
- `.github/`, `.claude/`, `scripts/`, `plan.md` and the dependencies: the day's code stays in
  `bearing/` and `tests/`. C25.6 holds it.

## Tracks

One track. C25.1–C25.3 are `new`: Track A's PR shows their tests failing on `main`'s code with
`python scripts/seen-red.py -- python -m pytest -q tests/test_config_dir.py::ConfigDirTest::test_direction tests/test_config_dir.py::ConfigDirTest::test_page tests/test_config_dir.py::ConfigDirTest::test_load`,
which reports "3 failed". C25.4–C25.6 are `hold` and their checks exist: their breaks ran in
this spec's PR.

`tests/test_config_dir.py` holds 3 tests and no subtests. So `python -m pytest -q` goes from Day
24's end, "153 passed, 131 subtests passed", to "156 passed, 131 subtests passed".

| Track | Owner | Work |
|---|---|---|
| A | implementer | C25.1–C25.3: `bearing/direction/config.py`, `tests/test_config_dir.py` |

## Acceptance criteria
Tick each box in the closing PR once its evidence is in it; under a box left unticked, write
`Not proven: <why>` (`specs/README.md`, "Evidence at the close").

`<cfg>` is a directory, empty, under the class's temporary directory.

- [x] C25.1 **new** — `direction` says it is a directory. `direction <repo> --data <dir> --config
      <cfg>`, `<dir>` a directory that does not exist, returns 1, its stdout is empty, and its
      stderr is exactly "bearing: cannot read config <cfg>: is a directory" and a line feed
      (`<cfg>` as given).
      Red today: "bearing: no config at <cfg>: pass --config FILE".
      Test: `tests/test_config_dir.py::ConfigDirTest::test_direction`.
      Evidence: `python -m pytest -q tests/test_config_dir.py::ConfigDirTest::test_direction` passed at
      the close on `388cfe9`, and failed on `3c9034a`, `main` before #183 (seen red, #183).
- [x] C25.2 **new** — `page` says it and writes nothing. `page <repo> --data <dir> --config <cfg>
      --out <out>`, `<out>` a path under the class's temporary directory that does not exist,
      returns 1, its stdout is empty, its stderr is C25.1's line, and `<out>` does not exist.
      Red today: C25.1's "no config at" line.
      Test: `tests/test_config_dir.py::ConfigDirTest::test_page`.
      Evidence: `python -m pytest -q tests/test_config_dir.py::ConfigDirTest::test_page` passed at
      the close on `388cfe9`, and failed on `3c9034a`, `main` before #183 (seen red, #183).
- [x] C25.3 **new** — Both readers raise it. `bearing.direction.config.load_config(<cfg>)` and
      `load_rules(<cfg>)` each raise `ConfigError` whose text is exactly
      "cannot read config <cfg>: is a directory".
      Red today: each raises `ConfigError` with "no config at <cfg>: pass --config FILE".
      Test: `tests/test_config_dir.py::ConfigDirTest::test_load`.
      Evidence: `python -m pytest -q tests/test_config_dir.py::ConfigDirTest::test_load` passed at
      the close on `388cfe9`, and failed on `3c9034a`, `main` before #183 (seen red, #183).
      broken: the directory line in _read reading 'is a folder' → 3 failed in 1.79s (#183)
- [x] C25.4 **hold** — A path that does not exist keeps its line, the default `bearing.toml`
      included:
      `python -m pytest -q tests/test_config.py tests/test_direction_cli.py tests/test_page_cli.py`
      passes, and
      `git -c core.safecrlf=false diff --exit-code 5e4df8b -- tests/test_config.py tests/test_direction_cli.py tests/test_page_cli.py`
      prints nothing and exits 0 (`5e4df8b` is `main` with plan.md's Phases 17 and 18 merged,
      #160). They pin "no config at" for a missing path in `test_config.py`,
      `test_direction_cli.py` and `test_page_cli.py`, and for the default `bearing.toml` in
      `test_direction_cli.py`.
      This spec's PR breaks each half: "no config at " reading "no config file at ", and a line
      of `tests/test_direction_cli.py` changed.
      broken: "no config at " reading "no config file at " → 4 failed, 16 passed, 15 subtests passed in 35.83s (#161)
      broken: a line of tests/test_direction_cli.py changed → import sqlite3 (#161)
- [x] C25.5 **hold** — No contract changes: `python -m pytest -q tests/contract/` passes, and
      `git -c core.safecrlf=false diff --exit-code 714412f -- tests/contract/ tests/fixtures/expected/ tests/fixtures/make_repo.py tests/fixtures/bearing.toml`
      prints nothing and exits 0 (`714412f` is `main` with Day 14's spec merged, #99); and
      `python -m pytest -q` passes.
      This spec's PR breaks each half: the direction report's "## Churn" heading misspelt, and a
      line of `tests/contract/test_direction.py` changed.
      broken: the direction report heading "## Churn" misspelt "## Chrun" → 1 failed, 6 passed in 57.54s (#161)
      broken: a line of tests/contract/test_direction.py changed → import subprocess (#161)
- [x] C25.6 **hold** — The day stays in `bearing/` and `tests/`, with no new dependency:
      `git -c core.safecrlf=false diff --exit-code --name-only 5e4df8b -- .github .claude scripts pyproject.toml plan.md ":(exclude).github/workflows/tests.yml"`
      prints nothing and exits 0. `.github/workflows/tests.yml` is left out because Day 23's
      spec change changes it (Day 23, In scope), and that day lands before this one.
      This spec's PR breaks it: a line of `pyproject.toml` changed.
      broken: a line of pyproject.toml changed → pyproject.toml (#161)

## Verify
```bash
python -m pytest -q                                              # 156 passed, (131 subtests passed)
python -m pytest -q tests/test_config_dir.py
python -m pytest -q tests/test_config.py tests/test_direction_cli.py tests/test_page_cli.py
python -m pytest -q tests/contract/
git -c core.safecrlf=false diff --exit-code 5e4df8b -- tests/test_config.py tests/test_direction_cli.py tests/test_page_cli.py
git -c core.safecrlf=false diff --exit-code 714412f -- tests/contract/ tests/fixtures/expected/ tests/fixtures/make_repo.py tests/fixtures/bearing.toml
git -c core.safecrlf=false diff --exit-code --name-only 5e4df8b -- .github .claude scripts pyproject.toml plan.md ":(exclude).github/workflows/tests.yml"
ruff check . && ruff format --check .
```

## Notes
- What today's code does, run in the spec PR's session on `main` at `5e4df8b` with Python
  3.12.10 on Windows: `direction` and `page` with `<cfg>` each print "bearing: no config at
  <cfg>: pass --config FILE", exit 1 with an empty stdout, and `page` writes no `--out`; with no
  `--config` and no `bearing.toml`, "bearing: no config at bearing.toml: pass --config FILE".
  `_read` checks `Path(path).is_file()`, which is false for a directory as for a missing path.
- Written ahead of its day, against `main` at `5e4df8b`, before the code of Days 23 and 24 has
  merged: the test count assumes they land as their specs say (plan.md, Course correction before
  the driver's Day 18 trial, item 2). Day 24 adds an `except UnicodeDecodeError` to `_read`;
  this day's check goes before the `open`, so the two do not meet. The day's own spec-auditor run
  reads this spec against `main` as it is then, and re-pins C25.4's and C25.6's base if anything
  under their paths has merged since `5e4df8b`.
- C25.4–C25.6's `git diff` checks are commands, not tests: plan.md's "every check is a test" is
  read as every new behaviour, as Days 15 to 24 did.
- No criterion in force pins a directory as `--config`: C08.7 and C11.5 name a `--config` that
  does not exist, and no test makes a directory one. So no `Replaces:` line.
- Spec-auditor, in this spec's PR: no finding here. It confirmed the three red lines and that
  `page` writes no `--out`, the wording against plan.md, the count chain (146 on `main`, 149,
  153, 156), that C25.4's tests pin the missing path and the default `bearing.toml`, and that
  C25.6's exclusion drops only `.github/workflows/tests.yml`. It noted that Day 23's C23.6 and
  Day 24's C24.7 have no such exclusion, so Day 23's own CI change breaks both. Those are the
  driver's Day 23 and Day 24 spec-change PRs to re-pin (plan.md, Course correction before the
  driver's Day 18 trial, item 5), not this day's. It also noted that any tooling PR under
  `.github`, `.claude` or `scripts` merged after `5e4df8b` breaks C25.6 too: when the day starts,
  `git diff --name-only 5e4df8b main -- .github .claude scripts pyproject.toml plan.md` shows
  whether to re-pin.
- **Defect** D25.1 — found: close · cause: process · made: Day 25 · Day 25 is Phase 17's first
  day, yet no record shows the plan-auditor run on Phases 16 and 17 (CLAUDE.md step 6, which
  Day 24's Notes named as the next step) or the spec-auditor run on this day (step 1): no park
  issue, no spec-change PR, and #183's body names neither. The driver's issues show Day 24's
  close (#182) followed by Track A's session. The close found the gap by reading the issues
  and PRs since #182; it did not run the audits after the fact.
- **Defect** D25.2 — found: Track A · cause: environment · made: none · same-as: D24.2 ·
  `ruff check .` failed locally with EXE002 errors (80 in #183, 81 at the close), from the
  checkout's file modes and on no line the day wrote; CI's check passed.
- Closed on `main` at `388cfe9` (Linux under WSL, Python 3.13.5), branch
  `day-25/close-the-day`, after `python -m pip install -e ".[dev]"` as `tests.yml` does.
  `python -m pytest -q` printed "156 passed, 131 subtests passed", the spec's count;
  `tests/test_config_dir.py` "3 passed"; `tests/test_config.py tests/test_direction_cli.py
  tests/test_page_cli.py` "18 passed, 17 subtests passed"; `tests/contract/` "7 passed". The
  `git diff` checks of C25.4–C25.6 each printed nothing and exited 0; C25.4's and C25.6's base,
  `5e4df8b`, needed no re-pin. `ruff format --check .` printed "131 files already formatted";
  `ruff check .` reported 81 errors and passed with `--extend-ignore EXE002`, so every one is
  EXE002 (D25.2).
- Seen red again at the close: `python scripts/seen-red.py --base 3c9034a -- python -m pytest
  -q tests/test_config_dir.py::ConfigDirTest::test_direction
  tests/test_config_dir.py::ConfigDirTest::test_page
  tests/test_config_dir.py::ConfigDirTest::test_load` reported "3 failed in 0.22s", the spec's
  count. `3c9034a` is `main` just before #183.
- All 6 breaks in `specs/breaks/day-25.json` were replayed at the close with `scripts/break.py`
  on `388cfe9`'s code; each failed its check and reported what its `broken:` line says, run
  times aside. C25.1–C25.3's one is #183's; C25.4's and C25.5's two each and C25.6's one are
  #161's, at the base the spec still names. The entries were copied by script from the raw PR
  bodies (`gh pr view <n> --json body`), not retyped. None needs an `at`.
- Phase 17's "Done when" (plan.md): the directory line for `direction` is C25.1 and for `page`,
  with no `--out` written, C25.2, each a test in `tests/test_config_dir.py` that CI's "Tests"
  check ran on #183; the missing path's line, the default `bearing.toml` included, is C25.4.
- Track A (#183) was written by the implementer on Haiku from the main session's brief. The
  close re-counted its diff from `git diff --numstat 3c9034a 388cfe9`: 78 changed lines
  (`bearing/direction/config.py` 2+, `tests/test_config_dir.py` 76+), as #183 said.
- `docs/dashboard/token-usage.json`, refreshed at the close with `--transcripts
  /claude/projects`, now holds 122 rows, from 2026-10-28 to 2026-12-08, $397.88 (was 119 rows,
  $392.76). It tags 2 rows with Day 25 (2026-12-08, $0.81 together), counted part-way through
  this close. Day 24's rows went from 1 ($0.84) to 2 ($4.49) once its close's session was
  counted; the Tokens line of Day 24 in `docs/lab-notebook.md` gets that correction.
- Hand-off: to the maintainer: run the plan-auditor on Phases 16 and 17 and the spec-auditor on
  this day, or decide they are skipped, and say which in Day 26's Notes (D25.1). Day 24's
  hand-off on `--transcripts /claude/projects` (D24.1) still stands.
- This day leaves no other hand-off. It is Phase 17's only day, so after this close merges the
  next step is CLAUDE.md's step 6: the plan-auditor on Phase 17 and on Phase 18, in a new
  session.
- Blind relabel at the close (`scripts/relabel.py compare`): stage 2 of 2 agree, cause 2 of 2,
  `made:` 2 of 2; no tag changed.
