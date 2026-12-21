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

- [ ] C28.1 **new** — `changelog` says `--data` is not a directory and leaves the file.
      `changelog --data <file>` returns 1, its stdout is empty, its stderr is its line, and
      `<file>` still holds the bytes `x`.
      Red today: "bearing: no store at <file>\bearing.db: run bearing ingest first" (`/` on
      Linux).
      Test: `tests/test_read_data_file.py::ReadDataFileTest::test_changelog`.
- [ ] C28.2 **new** — `timeline` says it too. `timeline . --data <file>` returns 1, its stdout
      is empty, its stderr is its line, and `<file>` still holds the bytes `x`.
      Red today: C28.1's "no store at" line.
      Test: `tests/test_read_data_file.py::ReadDataFileTest::test_timeline`.
- [ ] C28.3 **new** — `direction` says it too, after its config. `direction . --data <file>
      --config <config>` returns 1, its stdout is empty, its stderr is its line, and `<file>`
      still holds the bytes `x`.
      Red today: C28.1's "no store at" line.
      Test: `tests/test_read_data_file.py::ReadDataFileTest::test_direction`.
- [ ] C28.4 **new** — `page` says it too and writes no page. `page . --data <file> --config
      <config> --out <out>`, `<out>` a path under the class's temporary directory that does not
      exist, returns 1, its stdout is empty, its stderr is its line, `<file>` still holds the
      bytes `x`, and `<out>` does not exist.
      Red today: C28.1's "no store at" line.
      Test: `tests/test_read_data_file.py::ReadDataFileTest::test_page`.
- [ ] C28.5 **hold** — `direction` and `page` read the config before the store. `direction .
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
- [ ] C28.6 **hold** — The tests that pin the "no store at" lines pass unedited:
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
- [ ] C28.7 **hold** — No contract changes: `python -m pytest -q tests/contract/` passes, and
      `git -c core.safecrlf=false diff --exit-code 714412f -- tests/contract/ tests/fixtures/expected/ tests/fixtures/make_repo.py tests/fixtures/bearing.toml`
      prints nothing and exits 0 (`714412f` is `main` with Day 14's spec merged, #99); and
      `python -m pytest -q` passes.
      This spec's PR breaks each half: the page data's version "page-v1" written "page-v0", and
      a line of `tests/contract/test_page.py` changed.
- [ ] C28.8 **hold** — The day stays in `bearing/` and `tests/`, with no new dependency:
      `git -c core.safecrlf=false diff --exit-code --name-only 0d63fc7 -- .github .claude scripts pyproject.toml plan.md`
      prints nothing and exits 0.
      This spec's PR breaks it: a line of `plan.md` changed.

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
