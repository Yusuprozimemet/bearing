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

- [ ] C25.1 **new** — `direction` says it is a directory. `direction <repo> --data <dir> --config
      <cfg>`, `<dir>` a directory that does not exist, returns 1, its stdout is empty, and its
      stderr is exactly "bearing: cannot read config <cfg>: is a directory" and a line feed
      (`<cfg>` as given).
      Red today: "bearing: no config at <cfg>: pass --config FILE".
      Test: `tests/test_config_dir.py::ConfigDirTest::test_direction`.
- [ ] C25.2 **new** — `page` says it and writes nothing. `page <repo> --data <dir> --config <cfg>
      --out <out>`, `<out>` a path under the class's temporary directory that does not exist,
      returns 1, its stdout is empty, its stderr is C25.1's line, and `<out>` does not exist.
      Red today: C25.1's "no config at" line.
      Test: `tests/test_config_dir.py::ConfigDirTest::test_page`.
- [ ] C25.3 **new** — Both readers raise it. `bearing.direction.config.load_config(<cfg>)` and
      `load_rules(<cfg>)` each raise `ConfigError` whose text is exactly
      "cannot read config <cfg>: is a directory".
      Red today: each raises `ConfigError` with "no config at <cfg>: pass --config FILE".
      Test: `tests/test_config_dir.py::ConfigDirTest::test_load`.
- [ ] C25.4 **hold** — A path that does not exist keeps its line, the default `bearing.toml`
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
- [ ] C25.5 **hold** — No contract changes: `python -m pytest -q tests/contract/` passes, and
      `git -c core.safecrlf=false diff --exit-code 714412f -- tests/contract/ tests/fixtures/expected/ tests/fixtures/make_repo.py tests/fixtures/bearing.toml`
      prints nothing and exits 0 (`714412f` is `main` with Day 14's spec merged, #99); and
      `python -m pytest -q` passes.
      This spec's PR breaks each half: the direction report's "## Churn" heading misspelt, and a
      line of `tests/contract/test_direction.py` changed.
- [ ] C25.6 **hold** — The day stays in `bearing/` and `tests/`, with no new dependency:
      `git -c core.safecrlf=false diff --exit-code --name-only 5e4df8b -- .github .claude scripts pyproject.toml plan.md ":(exclude).github/workflows/tests.yml"`
      prints nothing and exits 0. `.github/workflows/tests.yml` is left out because Day 23's
      spec change changes it (Day 23, In scope), and that day lands before this one.
      This spec's PR breaks it: a line of `pyproject.toml` changed.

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
