# Day 28 — The read commands with a `--data` that is a file

**Phase:** 20 · **Depends on:** Day 27 · **Expected PRs:** 4 (track 0, track A, track B, the close; this spec is its own spec PR)

## Goal
`changelog`, `timeline`, `direction` and `page` with `--data FILE`, FILE a file that exists,
stop with "bearing: cannot open store at FILE: not a directory", Day 27's line word for word,
exit 1 and nothing on stdout, where today each says "bearing: no store at FILE\bearing.db: run
bearing ingest first"; and every new behaviour is a test CI runs (plan.md, Phase 20).

## In scope
- **`changelog`** (Track A), in `_changelog` in `bearing/cli.py`: when `--data` names a file
  that exists, it prints `f"cannot open store at {args.data}: not a directory"` through `_fail`
  before the `bearing.db` check. The file is left as it was.
- **`timeline`, `direction` and `page`** (Track B), in `_timeline`, `_direction` and `_page`:
  the same check and line, before their `bearing.db` checks. `direction` and `page` read the
  config first, as today, so a missing or broken config is still said before the store (C28.5);
  `page` writes no `--out`.
- `args.data` is printed as given, as Day 27's `ingest` does (`bearing/cli.py:274`). A `--data`
  that does not exist, or a directory with no `bearing.db`, keeps the "no store at" line
  (C28.6).
- **Track 0** pins the config-first order before Track B: today a `--data` that is a file with a
  missing config gets the config's line, and Track B's check must not come before it (C28.5).
- The new tests go in a new file, `tests/test_read_data_file.py`, which Track 0 adds. Its class,
  `ReadDataFileTest`, writes a file holding the bytes `x` under a temporary directory in
  `setUpClass`, and runs `python -m bearing` with `subprocess.run` from the repository root, as
  `tests/test_data_file.py` does, with `.` as the repository and
  `tests/fixtures/bearing.toml` as `--config` where a config is wanted. Its stderr is read as
  UTF-8 with `\r\n` as `\n`. No test needs the fixture repository: every check here comes
  before the repository is read.

## Out of scope
- `snapshot`: it has no `--data`.
- A `--data` whose parent is a file, and a `bearing.db` that is a directory: unchanged, as on
  Day 27. Nothing in plan.md asks for them.
- A shared helper for the check across the five commands: each command keeps its own lines, as
  today; the check is two lines.
- A new contract version: no golden file holds an error line (C28.7).
- `.github/`, `.claude/`, `scripts/`, `plan.md` and the dependencies: the day's code stays in
  `bearing/` and `tests/`. C28.8 holds it.

## Tracks

Three tracks; Track 0 lands first, then Track A, then Track B (plan.md, Course correction before
the driver's Day 25 trial, item 3). C28.1 is `new`: Track A's PR shows its test failing on
`main`'s code with
`python scripts/seen-red.py -- python -m pytest -q tests/test_read_data_file.py::ReadDataFileTest::test_changelog`,
which reports "1 failed". C28.2–C28.4 are `new`: Track B's PR shows their tests failing on
`main`'s code after Track A with
`python scripts/seen-red.py -- python -m pytest -q tests/test_read_data_file.py::ReadDataFileTest::test_timeline tests/test_read_data_file.py::ReadDataFileTest::test_direction tests/test_read_data_file.py::ReadDataFileTest::test_page`,
which reports "3 failed". C28.5 is `hold` and its tests pass on `main`'s code: Track 0 adds
them, and Track 0's PR runs its break. C28.6–C28.8 are `hold` and their checks exist: their
breaks ran in this spec's PR.

`tests/test_read_data_file.py` holds 6 tests and no subtests (2 from Track 0, 1 from Track A, 3
from Track B). So `python -m pytest -q` goes from Day 27's end, "162 passed, 131 subtests
passed", to "164 passed, 131 subtests passed" after Track 0, "165 passed, 131 subtests passed"
after Track A and "168 passed, 131 subtests passed" after Track B.

| Track | Owner | Work |
|---|---|---|
| 0 | implementer | C28.5: `tests/test_read_data_file.py` (the class, `test_direction_config_first`, `test_page_config_first`) |
| A | implementer | C28.1: `bearing/cli.py` (`_changelog`), `tests/test_read_data_file.py` |
| B | implementer | C28.2–C28.4: `bearing/cli.py` (`_timeline`, `_direction`, `_page`), `tests/test_read_data_file.py` |

## Acceptance criteria
Tick each box in the closing PR once its evidence is in it; under a box left unticked, write
`Not proven: <why>` (`specs/README.md`, "Evidence at the close").

`<file>` is the file `setUpClass` wrote, `<config>` is `tests/fixtures/bearing.toml`, and
"its line" is exactly "bearing: cannot open store at <file>: not a directory" and a line feed,
`<file>` as given.

- [x] C28.1 **new** — `changelog` says `--data` is not a directory and leaves the file.
      `changelog --data <file>` returns 1, its stdout is empty, its stderr is its line, and
      `<file>` still holds the bytes `x`.
      Red today: "bearing: no store at <file>\bearing.db: run bearing ingest first" (`/` on
      Linux).
      Test: `tests/test_read_data_file.py::ReadDataFileTest::test_changelog`.
      Evidence: `python -m pytest -q tests/test_read_data_file.py::ReadDataFileTest::test_changelog` passed at
      the close on `07acd42`, and failed on `98a5b79`, `main` before #206 (seen red, #206, and
      again at the close).
      broken: _changelog checking <data>/x, not --data, for a file → 1 failed in 1.13s (#206)
- [x] C28.2 **new** — `timeline` says it too. `timeline . --data <file>` returns 1, its stdout
      is empty, its stderr is its line, and `<file>` still holds the bytes `x`.
      Red today: C28.1's "no store at" line.
      Test: `tests/test_read_data_file.py::ReadDataFileTest::test_timeline`.
      Evidence: `python -m pytest -q tests/test_read_data_file.py::ReadDataFileTest::test_timeline` passed at
      the close on `07acd42`, and failed on `8ac645e`, `main` before #207 (seen red, #207, and
      again at the close).
      broken: _timeline looks for its store beside --data, so the file check never sees the file → 1 failed in 0.51s (#207)
- [x] C28.3 **new** — `direction` says it too, after its config. `direction . --data <file>
      --config <config>` returns 1, its stdout is empty, its stderr is its line, and `<file>`
      still holds the bytes `x`.
      Red today: C28.1's "no store at" line.
      Test: `tests/test_read_data_file.py::ReadDataFileTest::test_direction`.
      Evidence: `python -m pytest -q tests/test_read_data_file.py::ReadDataFileTest::test_direction` passed at
      the close on `07acd42`, and failed on `8ac645e`, `main` before #207 (seen red, #207, and
      again at the close).
      broken: _direction looks for its store beside --data, so the file check never sees the file → 1 failed in 0.51s (#207)
- [x] C28.4 **new** — `page` says it too and writes no page. `page . --data <file> --config
      <config> --out <out>`, `<out>` a path under the class's temporary directory that does not
      exist, returns 1, its stdout is empty, its stderr is its line, `<file>` still holds the
      bytes `x`, and `<out>` does not exist.
      Red today: C28.1's "no store at" line.
      Test: `tests/test_read_data_file.py::ReadDataFileTest::test_page`.
      Evidence: `python -m pytest -q tests/test_read_data_file.py::ReadDataFileTest::test_page` passed at
      the close on `07acd42`, and failed on `8ac645e`, `main` before #207 (seen red, #207, and
      again at the close).
      broken: _page looks for its store beside --data, so the file check never sees the file → 1 failed in 0.51s (#207)
- [x] C28.5 **hold** — `direction` and `page` read the config before the store. `direction .
      --data <file> --config <missing>` and `page . --data <file> --config <missing> --out
      <out>`, `<missing>` a path under the class's temporary directory that does not exist,
      each return 1 with an empty stdout and a stderr of one line that starts "bearing: no config
      at " and ends ": pass --config FILE"; `<file>` still holds the bytes `x`, and `<out>` does
      not exist.
      True today: `_direction` and `_page` call `load_config` before the store
      (`bearing/cli.py:103-108`, `bearing/cli.py:131-136`); Track B's check goes after it.
      The same tests catch Track B's likeliest slip, the new check put before `load_config`:
      it would print "not a directory", not "no config at".
      Track 0's PR breaks each half, one break each, the find a single line (the tree is CRLF
      on Windows, LF in CI): a `bearing.db` check that returns "no store at" inserted before
      `_direction`'s `areas, min_prs = load_config(args.config)`, and the same before `_page`'s
      `areas, _ = load_config(args.config)`.
      Test: `tests/test_read_data_file.py::ReadDataFileTest::test_direction_config_first`,
      `tests/test_read_data_file.py::ReadDataFileTest::test_page_config_first`.
      Evidence: `python -m pytest -q tests/test_read_data_file.py::ReadDataFileTest::test_direction_config_first tests/test_read_data_file.py::ReadDataFileTest::test_page_config_first`
      passed at the close on `07acd42`, after Track B's checks (#207); the tests landed in
      Track 0 (#205).
      broken: a bearing.db check before _direction's load_config → 1 failed in 0.50s (#205)
      broken: a bearing.db check before _page's load_config → 1 failed in 0.49s (#205)
- [x] C28.6 **hold** — The tests that pin the "no store at" lines pass unedited:
      `python -m pytest -q tests/test_stderr.py tests/test_timeline_cli.py tests/test_direction_cli.py tests/test_page_cli.py`
      passes, and
      `git -c core.safecrlf=false diff --exit-code 0d63fc7 -- tests/test_stderr.py tests/test_timeline_cli.py tests/test_direction_cli.py tests/test_page_cli.py`
      prints nothing and exits 0 (`0d63fc7` is `main` with plan.md's Phase 20 merged, #201). They
      pass a `--data` that does not exist or an empty directory, never a file
      (`tests/test_stderr.py:64-88`, `tests/test_timeline_cli.py:176`,
      `tests/test_direction_cli.py:190`, `tests/test_page_cli.py:162`); the new check leaves
      their lines as they are.
      This spec's PR breaks each half: `_timeline` looking for its store under `<data>/x`
      (its comment line "Never creates the store, as changelog" replaced by `args.data =
      str(Path(args.data) / "x")`, a single-line find: the "no store at" line occurs four
      times), and a line of `tests/test_stderr.py` changed.
      Evidence: `python -m pytest -q tests/test_stderr.py tests/test_timeline_cli.py tests/test_direction_cli.py tests/test_page_cli.py`
      printed "19 passed, 9 subtests passed" at the close on `07acd42`, and
      `git -c core.safecrlf=false diff --exit-code 0d63fc7 -- tests/test_stderr.py tests/test_timeline_cli.py tests/test_direction_cli.py tests/test_page_cli.py`
      printed nothing and exited 0; the check landed in the spec (#202) and held through #205,
      #206 and #207.
      broken: _timeline looks for its store under <data>/x → 8 failed, 15 passed, 5 subtests passed in 42.82s (#202)
      broken: a line of tests/test_stderr.py changed → import os (#202)
- [x] C28.7 **hold** — No contract changes: `python -m pytest -q tests/contract/` passes, and
      `git -c core.safecrlf=false diff --exit-code 714412f -- tests/contract/ tests/fixtures/expected/ tests/fixtures/make_repo.py tests/fixtures/bearing.toml`
      prints nothing and exits 0 (`714412f` is `main` with Day 14's spec merged, #99); and
      `python -m pytest -q` passes.
      This spec's PR breaks each half: the page data's version "page-v1" written "page-v0", and
      a line of `tests/contract/test_page.py` changed.
      Evidence: `python -m pytest -q tests/contract/` printed "7 passed" and `python -m pytest -q`
      "168 passed, 131 subtests passed" at the close on `07acd42`, and
      `git -c core.safecrlf=false diff --exit-code 714412f -- tests/contract/ tests/fixtures/expected/ tests/fixtures/make_repo.py tests/fixtures/bearing.toml`
      printed nothing and exited 0; the check landed in the spec (#202) and held through #205,
      #206 and #207.
      broken: the page data's version "page-v1" written "page-v0" → 1 failed, 6 passed in 46.14s (#202)
      broken: a line of tests/contract/test_page.py changed → import subprocess (#202)
- [x] C28.8 **hold** — The day stays in `bearing/` and `tests/`, with no new dependency:
      `git -c core.safecrlf=false diff --exit-code --name-only 0d63fc7 -- .github .claude scripts pyproject.toml plan.md`
      prints nothing and exits 0.
      This spec's PR breaks it: a line of `plan.md` changed.
      Evidence: `git -c core.safecrlf=false diff --exit-code --name-only 0d63fc7 -- .github .claude scripts pyproject.toml plan.md`
      printed nothing and exited 0 at the close on `07acd42`; the check landed in the spec (#202)
      and held through #205, #206 and #207.
      broken: a line of plan.md changed → plan.md (#202)

## Verify
```bash
python -m pytest -q                                              # 168 passed, (131 subtests passed)
python -m pytest -q tests/test_read_data_file.py
python -m pytest -q tests/test_stderr.py tests/test_timeline_cli.py tests/test_direction_cli.py tests/test_page_cli.py
python -m pytest -q tests/contract/
git -c core.safecrlf=false diff --exit-code 0d63fc7 -- tests/test_stderr.py tests/test_timeline_cli.py tests/test_direction_cli.py tests/test_page_cli.py
git -c core.safecrlf=false diff --exit-code 714412f -- tests/contract/ tests/fixtures/expected/ tests/fixtures/make_repo.py tests/fixtures/bearing.toml
git -c core.safecrlf=false diff --exit-code --name-only 0d63fc7 -- .github .claude scripts pyproject.toml plan.md
ruff check . && ruff format --check .
```

## Notes
- What today's code does, run in the spec PR's session on `main` at `4d9f6c5` (#199 merged)
  with Python 3.12.10 on Windows: `changelog --data <file>`, `timeline . --data <file>`, and
  `direction .` and `page . --out <out>` with `--data <file> --config bearing.toml.example`
  each printed "bearing: no store at <file>\bearing.db: run bearing ingest first", exit 1, and
  `page` wrote no `<out>`; with `--config <missing>`, `direction` and `page` printed "bearing:
  no config at <missing>: pass --config FILE" first.
- Hand-off from Day 27 (D27.1): at the close, the token cost is
  `python scripts/token-usage.py --transcripts /claude/projects` in the driver's container.
- This Day is run by the agentic-workflow-driver's Day 25 trial, from Telegram with nobody at
  the PC (plan.md, Course correction before the driver's Day 25 trial).
- Plan-auditor on Phase 19's end and Phase 20, run by the driver on `main` at `a354da0`, after
  this spec merged (#202) and before Track 0 (issue #203): verdict "no plan change". Its
  hand-off to this close: Track B was to keep `_timeline`'s comment line "Never creates the
  store, as changelog: a missing file is an error.", the find of C28.6's first break, or the
  close was to pin that entry with `"at"`. Track B (#207) kept the line, and the close replayed
  the entry unpinned: it failed its check. It also repeated that the plan-auditor on Phase 17's
  end and the spec-auditor on Day 26 are still neither run nor waived.
- **Defect** D28.1 — found: self · cause: process · made: Day 28 · Track 0's first break run
  gave `scripts/break.py` a find ending in `\n`; on the session's CRLF tree it occurs 0 times,
  and `break.py` refused it and recorded nothing. C28.5 already said the find must be a single
  line for that reason. The session re-ran it with a single-line find (#205).
- **Defect** D28.2 — found: self · cause: process · made: Day 28 · Track 0's second break run
  passed `sys.executable` as the check's command, so its `manifest:` lines held the session's
  local interpreter path, which the replay could not run elsewhere. The third run used
  `python`, as earlier manifests do; #205's lines come from it.
- **Defect** D28.3 — found: Track 0 · cause: environment · made: none · same-as: D27.2 ·
  `ruff check .` failed locally with EXE002 errors (82 in #205, 81 in #206 and at the close),
  from the WSL checkout's file modes and on no line the day wrote; with EXE002 ignored it
  printed "All checks passed!", and CI's check passed.
- **Defect** D28.4 — found: self · cause: process · made: Day 28 · the first session of this
  close (`a3b5514a`) committed the close as `428f4eb` on `day-28/close-the-day` and stopped
  with nothing pushed and no PR. The driver parked it (issue #208, "the project is on
  day-28/close-the-day, not on main"); the maintainer closed the issue from Telegram, and the
  checkout came back on `main` with the local branch gone, `428f4eb` reachable only by its
  hash. A second session (`a8f1a13b`, issue #209) found it from the reflog, took its four files,
  re-ran every check, seen-red run and break on them, and opened the PR. No record says why the
  first session stopped.
- Closed on `main` at `07acd42` (Linux under WSL, Python 3.13.5), branch
  `day-28/close-the-day`, after `python -m pip install -e ".[dev]"` as `tests.yml` does.
  `python -m pytest -q` printed "168 passed, 131 subtests passed", the spec's count;
  `tests/test_read_data_file.py` "6 passed"; C28.6's four files "19 passed, 9 subtests passed";
  `tests/contract/` "7 passed". The three `git diff --exit-code` checks of C28.6–C28.8 each
  printed nothing and exited 0. `ruff format --check .` printed "136 files already formatted".
- Seen red again at the close, on Linux, with `scripts/seen-red.py --base`: C28.1's test on
  `98a5b79` (`main` before #206) "1 failed in 0.10s"; C28.2–C28.4's three tests on `8ac645e`
  (`main` before #207) "3 failed in 0.25s", the spec's counts.
- Break manifest `specs/breaks/day-28.json`: 11 entries, copied by a script from the raw bodies
  of #205 (2), #206 (1), #207 (3) and #202 (5), not retyped. The close replayed all 11 with
  `scripts/break.py` on `07acd42`; each failed its check with the report its PR recorded,
  run times aside. None needed an `at`.
- Phase 20's "Done when" (plan.md): the four commands with `--data` naming a file are C28.1–C28.4,
  each a test in `tests/test_read_data_file.py` that CI's "Tests" check ran on #207; the four
  files that pin the "no store at" lines pass unedited, C28.6.
- Track 0 (#205), Track A (#206) and Track B (#207) were written by the implementer on Haiku from
  the main session's brief. The close re-counted their diffs with `git diff --numstat`: #205 67
  changed lines (`tests/test_read_data_file.py` 67+), as its PR said; #206 13
  (`bearing/cli.py` 2+, `tests/test_read_data_file.py` 10+ 1-); #207 51 (`bearing/cli.py` 6+,
  `tests/test_read_data_file.py` 45+).
- `docs/dashboard/token-usage.json`, refreshed at the close with `--transcripts
  /claude/projects`, now holds 136 rows, from 2026-10-28 to 2026-12-21, $415.64 (was 131 rows,
  $406.17). It tags 3 rows with Day 28 ($2.93 together: 1 main, 1 implementer, 1 defect-rater;
  $2.9346 summed unrounded), counted part-way through this close's second session; 1 main row
  on 2026-12-21 ($2.79) carries no day. The first close session's figures ($414.11, 2 rows and
  $2.01 for Day 28) were read before its defect-rater and the second session were counted. Day 27's rows went from 4 ($1.43) to 5 ($5.17, $5.1733 unrounded) once its close's
  session and defect-rater were counted; the Tokens line of Day 27 in `docs/lab-notebook.md`
  gets that correction.
- Hand-off: to the maintainer: the plan-auditor on Phase 17's end and the spec-auditor on Day
  26 are still neither run nor waived (D25.1, D26.1; #192, #203). A `--data` whose parent is a
  file and a `bearing.db` that is a directory keep their lines, owned by no day (this spec's Out
  of scope). D24.1's `--transcripts /claude/projects` still stands for every close the driver
  runs.
- Phase 20 is the last phase plan.md names, and Day 28 its only day: after this close merges
  the next step is CLAUDE.md's step 6, the plan-auditor on Phase 20, in a new session.
- Blind relabel at the close (`scripts/relabel.py compare`): stage 3 of 3 agree, cause 3 of 3,
  `made:` 3 of 3; no tag changed.
  Re-run in the close's second session after D28.4 was added, on 4 entries: stage 3 of 4,
  cause 4 of 4, `made:` 4 of 4. D28.4 was tagged `found: close` (an escape); the rater read it
  as before merge. Changed to the rater's reading, `found: self`: the defect sat in the close's
  own unmerged work and the close's second session found it before its PR. Compared again:
  stage 4 of 4.
