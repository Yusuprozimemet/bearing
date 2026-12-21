# Lab notebook

## Results to date

### Day 01: Skeleton (Phase 0), closed in #8

- **Delivered:** `bearing --version`, as a module and as a console script (#2); the ignore and
  line-ending rules (#2); `tests/fixtures/make_repo.py`, which builds a 12-step history with its
  `prs.json` (#3) and the contents of its structure and PR-text cases (#6); and the fixture's
  HEAD SHA pinned in `tests/contract/test_fixture.py`, the same on Linux CI and on Windows.
  `pytest -q`: 9 passed.
- **Criteria:** 11 of 11 ticked: 9 `new` and 2 `hold`. C01.11 was checked by a reader, from
  `gh variable list`.
- **Breaks on purpose:** 13 recorded across #1, #2, #3 and #6, and each one failed its check.
  12 are in `specs/breaks/day-01.json`. The 13th bites only where the environment sets
  `GIT_AUTHOR_NAME`, so a local Windows run guards it, not the replay.
- **PRs:** 5 at the day-spec rung (#1, #2, #3, #6, #8) and 3 area branches (#4, #5, #7). The
  three area branches fixed kit tooling: seen-red copied the code under test into the base
  (#4), the evidence workflow's install test (#5), and the replay compared pytest's run time
  (#7).
- **Defects:** 24 in the Notes (D01.24 added after the close, in `tooling/step-guard`).

  | Field | Count |
  | --- | --- |
  | found: auditor | 17 |
  | found: Track A | 1 |
  | found: Track C | 1 |
  | found: close | 2 |
  | found: self | 1 |
  | found: review | 2 |
  | cause: spec | 15 |
  | cause: process | 6 |
  | cause: environment | 3 |

  The spec-auditor found 11 of the 17 auditor defects (D01.7–D01.17) in the draft spec, before
  any code was written. Two defects were found only after merge, at the close (D01.20, D01.21).
- **The workflow's own gap (D01.23):** after a "merged", the session carried on into the next
  step in the same context. CLAUDE.md states the rule, and it was skipped anyway. The
  maintainer rejected a fix in the session's private memory: other users of the kit would never
  see it, and it would hide the gap from the measurement. The fix goes in the repository as a
  hook (H01.7). One merge later it happened again (D01.24): after #8's "merged" the session
  launched the end-of-phase auditors in the same context, reading step 6's "after step 5" as
  leave to go on. Prose alone held neither time; `scripts/step-guard.py` now refuses new work
  after a "merged" until a new session.
- **Tokens:** `docs/dashboard/token-usage.json` tags two rows with Day 1, both on 2026-11-04:
  the main session (92 replies, $5.15) and the implementer on Haiku (31 replies, $0.08). The
  folder's total from 2026-10-28 to 2026-11-04 is $168.85. Most of it was spent setting up the
  repository before the spec, and the script tags none of that to a day.

### Day 02: Ingest (Phase 1), closed in #17

- **Delivered:** `bearing ingest <repo> --prs <file> [--data DIR]`. It reads the first-parent
  line of `main` (#13) and maps the `gh` records to it, `mergeCommit` first and the merge subject
  only when there is no `oid` (#14). It stores both in SQLite through migration
  `001_history.sql` (#15). It prints the counts line and each unmatched item against the golden
  file `tests/fixtures/expected/ingest.txt` (#16). On the fixture:
  `merges 10  matched 9  unmatched merges 1  unmatched PRs 1  direct 2`. `pytest -q`: 20 passed,
  4 subtests passed.
- **Criteria:** 11 of 11 ticked: 10 `new` and 1 `hold`.
- **Breaks on purpose:** 11, all in `specs/breaks/day-02.json`: 1 in #11, 2 in #13, 3 in #14, 1
  in #15, 3 in #16, and 1 at the close. No track broke C02.4, so the close ran its first break
  (D02.14). Two `manifest:` lines had lost a level of backslashes in their PR bodies, as on Day 1
  (D02.12, D02.13). The close restored them and replayed all 11 in an LF worktree. Each one
  failed its check.
- **PRs:** 7 at the day-spec rung: the spec (#11), Tracks 0 and A–D (#12–#16), and the close.
  Before them, #10 was a plan-change PR from the Phase 0/1 plan-auditor.
- **Defects:** 15 in the Notes, 2 of them recurrences of D01.21.

  | Field | Count |
  | --- | --- |
  | found: auditor | 6 |
  | found: Track B | 1 |
  | found: Track D | 2 |
  | found: review | 2 |
  | found: close | 3 |
  | found: self | 1 |
  | cause: spec | 9 |
  | cause: implementation | 1 |
  | cause: process | 5 |

  The spec-auditor's six findings (D02.1–D02.6) all landed in the spec before any code. Four of
  them would have produced a criterion that could not be met or a test that could not fail. Two
  spec gaps came up only in Track D, both on the output side: the report crashes on a non-ASCII
  title when stdout is piped on Windows (D02.10), and a bad `--data` gives a traceback (D02.11).
  Both go to Day 3 (H02.2, H02.3).
- **Tokens:** `docs/dashboard/token-usage.json` tags three rows with Day 2, all on 2026-11-04:
  the main session (76 replies, $3.20), the spec-auditor (33 replies, $1.14) and the
  implementer on Haiku (39 replies, $0.04). The folder's total from 2026-10-28 to 2026-11-04 is
  $184.22, counted during the close, so the close's own session is only partly in it.

### Day 03: Changelog (Phase 1), closed in #24

- **Delivered:** `bearing changelog [--since DATE] [--until DATE] [--data DIR]`. A merge's area is
  its branch up to the first `/`, and its paragraph is the first one under "What I built" in
  the PR body, or the body's first paragraph (#21). The entries are ingest's `merges`, dated by
  the merge commit, not the record. They print as `# Changelog` and then one `## <area>` section
  per area, against the golden file `tests/fixtures/expected/changelog.md` (#22). The command
  and its contract test came in #23, with two hand-offs from Day 2. Stdout is UTF-8 whatever the
  code page (H02.2), and an unusable `--data` gives "bearing: ..." and exit 1, not a traceback
  (H02.3). On the fixture: 10 entries, the ingest line's `merges 10`. `pytest -q`: 30 passed,
  22 subtests passed.
- **Criteria:** 9 of 9 ticked: 8 `new` and 1 `hold`.
- **Breaks on purpose:** 11, all in `specs/breaks/day-03.json`: 1 in #19, 2 in #21, 3 in #22
  and 5 in #23. Every criterion had one before the close, so the close ran none. All 11
  `manifest:` lines arrived intact. On Days 1 and 2 some had lost backslashes (D01.21, D02.12,
  D02.13). The close replayed all 11 in an LF worktree, and each one failed its check.
- **PRs:** 5 at the day-spec rung: the spec (#19), Tracks A–C (#21–#23) and the close. #20, a
  `tooling/` PR that added the `human:` line, merged between the spec and Track A.
- **Defects:** 12 in the Notes.

  | Field | Count |
  | --- | --- |
  | found: spec-change PR | 1 |
  | found: auditor | 9 |
  | found: Track B | 1 |
  | found: self | 1 |
  | cause: spec | 9 |
  | cause: process | 2 |
  | cause: environment | 1 |

  Ten of the twelve were in the spec and were fixed before any code: the session's own count
  (D03.1) and nine spec-auditor findings (D03.2–D03.10). One finding (D03.3) would have let a
  format that sorted by number pass. Track B's break, which sorts by number, confirmed it: the
  golden file passes with that break in, and only the out-of-order pair catches it. No track
  found a spec gap, and the close found no escape. The two defects after the spec PR are an
  environment one (a corrupt Ruff cache, D03.11) and the close's own (D03.12).
- **Hand-offs:** H02.2 and H02.3 picked up (C03.7, C03.8). Left: H03.1 (stderr's encoding) and
  H03.3 (version strings in the text formats) to the maintainer, H03.2 (a broken `bearing.db`)
  to Day 4, with H02.1 still there.
- **Tokens:** `docs/dashboard/token-usage.json` tags three rows with Day 3, all on 2026-11-04:
  the main session (76 replies, $3.67), the spec-auditor (33 replies, $1.43) and the
  implementer on Haiku (27 replies, $0.04). The folder's total from 2026-10-28 to 2026-11-04 is
  $197.05, counted during the close, so the close's own session is only partly in it.

### Day 04: Live PRs (Phase 1), closed in #29

- **Delivered:** `bearing ingest <repo>` with no `--prs` reads the records from `gh pr list`
  itself, with the same command `--prs` files are recorded with. A missing `gh`, a failed call
  or output that is not JSON gives "bearing: ..." and exit 1, with no store written (#27). Two
  records on one merge commit now go to the one the merge subject names, or else the lowest
  number, whatever `gh`'s order (H02.1, #28). A broken `bearing.db` was already refused, and a
  test now pins it (H03.2, #26). Phase 1's done line holds on the kit at `44d7a55`:
  `merges 91  matched 91  unmatched merges 0  unmatched PRs 0  direct 11`, and 91 changelog
  entries, none of them falling back to its merge subject. `pytest -q`: 38 passed, 33 subtests
  passed.
- **Criteria:** 8 of 8 ticked: 4 `new` and 4 `hold`.
- **Breaks on purpose:** 9, all in `specs/breaks/day-04.json`: 1 in #25, 2 in #26, 5 in #27 and
  1 in #28. C04.6's break needs the kit, so it was run by hand in #25 and is in no manifest.
  The close replayed all 9 in an LF worktree, and each one failed its check.
- **PRs:** 5 at the day-spec rung: the spec (#25), Tracks 0, A and B (#26–#28) and the close.
- **Defects:** 12 in the Notes.

  | Field | Count |
  | --- | --- |
  | found: spec-change PR | 1 |
  | found: auditor | 8 |
  | found: Track A | 1 |
  | found: Track B | 2 |
  | cause: spec | 7 |
  | cause: process | 5 |

  The blind relabel agreed on 11 of 12 stages and causes. It moved D04.7 from `environment` to
  `spec`, and D04.8 stayed `found: auditor` (the spec's Notes give the reasons). Nine were found before any code: the session's own (D04.1, a Day 3 escape: #23 already
  refused a broken store, untested) and eight spec-auditor findings (D04.2–D04.9). Two of
  those would have let wrong code pass: a command check compared with the module's own constant
  (D04.5) and a shared-`oid` case with no subject naming neither record (D04.6). The three
  after the spec PR are process slips around the implementer: an expected count that missed
  Track 0's tests (D04.10), a count taken before formatting (D04.11) and a red value not
  reported (D04.12). The main session caught each before its PR. No escape was found at the close.
- **Hand-offs:** H02.1 and H03.2 picked up (C04.5, C04.1). H04.1, the Phase 1 stop, held in
  #30: the changelog judged useful enough to go on, with three findings; the kit copied in at
  `c12cfe5`; the token comparison, which separates nothing yet (plan.md, "Course correction
  after Phase 1"). Left to the maintainer: H04.2 (`gh`'s 1000-PR cap), with H03.1 and H03.3 still there.
- **Tokens:** `docs/dashboard/token-usage.json` tags two rows with Day 4, on 2026-11-04: the
  main session (51 replies, $2.09) and the implementer on Haiku (9 replies, $0.01). Most of the
  day went to rows with no day: since Day 3's close the untagged main session rose from 349 to
  415 replies and the untagged spec-auditor from 44 to 85. The folder's total from 2026-10-28
  to 2026-11-04 is $206.89, counted during the close, so the close's own session is only
  partly in it.

### Day 05: Snapshot (Phase 2), closed in #37

- **Delivered:** `bearing snapshot <repo> <ref>` prints the `snapshot-v1` JSON of a repository
  at one commit: one module per `.py` file, with its dotted name, path, line count and whether
  it parses, and the import edges between modules in the repository (#36). Names, line counts,
  import parsing and resolution are `bearing.snapshot.modules` (#34), and `snapshot(repo, ref)`
  reads the tree from git without writing to the target (#35). The golden file pins `448fc4d`,
  which holds the fixture's cycle: 15 modules and 8 imports. `main`'s 16 and 7 are pinned
  outside the contract. A bad ref or a directory that is not a repository gives "bearing: ..."
  and exit 1. `pytest -q`: 47 passed, 47 subtests passed.
- **Criteria:** 10 of 10 ticked: 9 `new` and 1 `hold`.
- **Breaks on purpose:** 11, all in `specs/breaks/day-05.json`: 1 in #32, 5 in #34, 2 in #35 and
  3 in #36. Track 0 (#33) had no criterion. The close replayed all 11 in an LF worktree, and
  each one failed its check.
- **PRs:** 6 at the day-spec rung: the spec (#32), Tracks 0, A, B and C (#33–#36) and the close.
- **Defects:** 10 in the Notes.

  | Field | Count |
  | --- | --- |
  | found: spec-change PR | 1 |
  | found: auditor | 7 |
  | found: Track B | 1 |
  | found: close | 1 |
  | cause: spec | 9 |
  | cause: process | 1 |

  The blind relabel agreed on all 10 stages, causes and `made:`; the rater marked D05.2,
  D05.8 and D05.10 as mixed, and no tag changed. Eight were found before any code: one by the session's own
  scratch implementation of the spec's rules (D05.1) and seven by the spec-auditor
  (D05.2–D05.8). Two of those would have let wrong code pass: a golden file checked only
  against the implementation's own output (D05.5), and a resolution case that a wrong rule
  passed too (D05.3). One would have crashed: deep nesting raising past `parse_imports` (D05.6).
  After the spec PR there was one process slip, a wrong expected count in a brief (D05.9),
  and one escape found at the close. The spec's red text for Track A was a guess, not a
  run, and the track PR recorded only the count (D05.10).
- **Hand-offs:** the plan-auditor's F1–F3 settled in the spec. H01.1 re-pointed to Day 7 as
  H05.5. Open: H05.1 (plan.md's Day 10 cut list) to the maintainer; H05.2–H05.4 (how
  `timeline` finds the repository and store, root and direct commits, the blob cache) to
  Day 6; H05.5 and H05.6 (`grew`, the module map) to Day 7.
- **Tokens:** `docs/dashboard/token-usage.json` tags three rows with Day 5, on 2026-11-04: the
  main session (84 replies, $4.72), the spec-auditor (38 replies, $1.38) and the implementer on
  Haiku (27 replies, $0.04). The untagged main session rose from 415 to 560 replies and the
  untagged plan-auditor from 70 to 118, its runs since Day 4's close. Day 4's close added
  a defect-rater row and raised Day 4's main row to 68 replies. The folder's total from
  2026-10-28 to 2026-11-04 is $224.13, counted during the close, so the close's own session is
  only partly in it.

### Day 06: Timeline (Phase 2), closed in #43

- **Delivered:** `bearing timeline <repo> [--data DIR] [--stats]` prints one line per
  structure event of each stored merge, `<sha7> #<pr or -> <event>`, in history order (#42).
  The events are `+module`, `-module`, `renamed`, `+import` and `-import`, and come from
  `structure_events`, which compares a merge's snapshot with its first parent's through git's
  renames (#40). A blob cache in `002_blobs.sql` stores each blob's line count and parsed
  imports by SHA, so a second run parses nothing (#41). On the fixture: 18 lines, "blobs parsed
  28  cache hits 0", then "blobs parsed 0  cache hits 28". `pytest -q`: 54 passed, 51
  subtests passed.
- **Criteria:** 10 of 10 ticked: 8 `new` and 2 `hold`.
- **Breaks on purpose:** 14, all in `specs/breaks/day-06.json`: 1 in #39, 4 in #40, 4 in #41 and
  5 in #42. The close replayed all 14 in an LF worktree, and each one failed its check.
- **PRs:** 5 at the day-spec rung: the spec (#39), Tracks A, B and C (#40–#42) and the close.
  There was no Track 0.
- **Defects:** 8 in the Notes.

  | Field | Count |
  | --- | --- |
  | found: auditor | 4 |
  | found: break on purpose | 2 |
  | found: self | 1 |
  | found: Track B | 1 |
  | cause: spec | 6 |
  | cause: process | 2 |

  The blind relabel agreed on 7 of 8 stages and all 8 causes and `made:`. On D06.8 the rater
  could not tell the stage from the text, which now names Track B's red run. No tag changed.
  The spec-auditor found four gaps before any code (D06.1–D06.4). Two of them would have let
  a wrong rename rule pass C06.1. Breaks on purpose found two more defects: a spec condition
  that no test could catch (D06.5), and a break that could not reach its test (D06.6). A
  hand-run stash mixed old and new code (D06.7). C06.4's red gave a second reason that no run
  reaches (D06.8, same-as D05.10). For the second day running, a red message was reasoned out
  rather than run. Nothing escaped to the close.
- **Hand-offs:** H05.2–H05.4 were settled in the spec. H05.5 and H05.6 stay with Day 7, and
  H06.1 (the `cycle+` rotation, and whether cycles go through the rename rule) joins them. H05.1
  stays with the maintainer.
- **Tokens:** `docs/dashboard/token-usage.json` tags two rows with Day 6, on 2026-11-04: the
  main session (60 replies, $2.57) and the implementer on Haiku (36 replies, $0.04). Day 6's
  spec-auditor run is in the untagged spec-auditor row, which rose from 85 to 122 replies. The
  untagged main session rose from 560 to 646 replies. Day 5's close added a defect-rater row
  and raised Day 5's main row to 104 replies. The folder's total from 2026-10-28 to 2026-11-04
  is $234.96, counted during the close, so the close's own session is only partly in it.

### Day 07: Cycles (Phase 2), closed in #46

- **Delivered:** `bearing timeline` adds `cycle+` and `cycle-` for each elementary import cycle
  a merge introduces or breaks, started at its least name and compared after the rename rule.
  It also adds `grew <name> <lines>` for a module that crosses 200 lines (#45). The timeline
  has its golden file and contract test: 21 lines on the fixture, with `cycle+` at #3,
  `grew app.core 253` at #6 and `cycle-` at #9. Phase 2's "Done when" on the targets, run at
  the close: the kit's 94 merges give 42 lines and wordtally's 56 give 29, with 6 and 5 `grew`
  and no cycle. A second run parses no blob ("blobs parsed 0  cache hits 204", and 94), in
  under 30 s. `pytest -q`: 56 passed, 51 subtests passed.
- **Criteria:** 5 of 5 ticked: 3 `new` and 2 `hold`.
- **Breaks on purpose:** 4, all in `specs/breaks/day-07.json`: 1 in #44 and 3 in #45. The close
  replayed all 4 on `main`, and each one failed its check. C07.4 was broken once by hand on
  the kit, not replayed, since it needs the clone: with the cache not committed, the second
  run printed "blobs parsed 204  cache hits 0".
- **PRs:** 3 at the day-spec rung: the spec with a plan change (#44), Track A (#45) and the
  close. There was no Track 0.
- **Defects:** 5 in the Notes.

  | Field | Count |
  | --- | --- |
  | found: auditor | 5 |
  | cause: spec | 5 |

  The blind relabel agreed on 3 of 5 stages, 4 of 5 causes and all 5 `made:`. On D07.4 the
  rater could not tell the stage from the text, which now says it was found before any code,
  and read the cause as process. On D07.5 it read Day 5's escape as found before code. No tag
  changed.
  The spec-auditor found all five before any code. Two would have let wrong code pass C07.1:
  a `cycle-` with no renamed module (D07.1), and a claim about edge order that was false
  (D07.2). Two were checks that could not fail: Verify's exit code (D07.3), and C07.4's check,
  which no break reached (D07.4). One went back to Day 5: plan.md still listed cycles as a cut
  (D07.5). Track A and the close found nothing, and for the first time this phase every red
  text matched its run.
- **Hand-offs:** H05.5 (`grew`) and H06.1 (the cycle's rotation and the rename rule) were
  settled in #45. H05.6 (the module map) was cut, and H05.1 (plan.md's Day 10 cut list) was
  settled by #44's plan change. H07.1, where `bearing.toml` is read from, goes to Day 8.
- **Tokens:** `docs/dashboard/token-usage.json` tags three rows with Day 7, on 2026-11-04: the
  main session (48 replies, $2.65), the spec-auditor (52 replies, $1.56) and the implementer on
  Haiku (16 replies, $0.02). The untagged main session rose from 646 to 686 replies. Day 6's
  close added a defect-rater row and raised Day 6's main row to 79 replies. The folder's total
  from 2026-10-28 to 2026-11-04 is $242.83, counted during the close, so the close's own
  session is only partly in it.

### Day 08: Churn and coupling (Phase 3), closed in #51

- **Delivered:** `bearing direction <repo> [--data DIR] [--config FILE]` reads its path areas
  and coupling threshold from a `bearing.toml` outside the target repository (default
  `bearing.toml` in the working directory). It prints a `## Churn` table, lines added and
  deleted per area per ISO week, and a `## Coupling` table, file pairs changed together in at
  least `min_prs` PRs (3 by default), with each file's area. The package `bearing/direction/`
  holds the config (#48), the numstat reader and churn (#48), coupling and the report (#50). On
  the fixture it prints the spec's 23 lines. It reads git at run time, with no new migration.
  `pytest -q`: 65 passed, 58 subtests passed.
- **Criteria:** 8 of 8 ticked: 7 `new` and 1 `hold`.
- **Breaks on purpose:** 9, all in `specs/breaks/day-08.json`: 2 in #47, 3 in #48 and 4 in
  #50. The close replayed all 9 on `main`, and each one failed its check.
- **PRs:** 4 at the day-spec rung: the spec with a plan change (#47), Track A (#48), Track B
  (#50) and the close. There was no Track 0. A `tooling/` branch (#49) fixed `seen-red.py`
  between the tracks, outside the day.
- **Defects:** 11 in the Notes.

  | Field | Count |
  | --- | --- |
  | found: auditor | 7 |
  | found: spec-change PR | 2 |
  | found: Track A | 1 |
  | found: self | 1 |
  | cause: spec | 9 |
  | cause: environment | 1 |
  | cause: process | 1 |

  The spec-auditor and plan-auditor found seven before any code. Three were plan.md
  questions the maintainer settled in #47's Course correction: what an "area" is (D08.1),
  whether the fixture's #5 is a lie (D08.2), and the contract-impact form no kit PR writes
  (D08.3). Two were stale plan.md lines (D08.8, D08.9), one a criterion Day 9 would have broken
  (D08.6) and one a missing test count (D08.7). The spec-change PR caught two hand counts in
  its own draft (D08.4, D08.5). In the tracks, `seen-red.py` and CI's "Track tests seen red"
  gave a false pass for a new subpackage (D08.10), fixed in #49 before track B; and one break
  was first tried with a multi-line `--find` on a CRLF file (D08.11). Every red text matched
  its run, as on Day 7.
  The blind relabel agreed on 8 of 11 stages and on every cause and `made:`. On D08.7 and
  D08.9 the rater could not tell the stage from the text, which now says the spec-auditor
  found them before any code. On D08.8 it read Day 7's escape as found before code. No tag
  changed.
- **Human interventions:** 4. In #47 the maintainer made three choices for plan.md: one table
  of path areas, the fixture's #5 flagged and judged at the stop, and the Phase 3 split across
  Days 8 to 10. In #48 they pointed at the failing "Track tests seen red" check, which led to
  #49.
- **Hand-offs:** H07.1 (where `bearing.toml` is read from) and H01.2 (the coupling threshold)
  were decided in #47 and built in #48 and #50. H05.1's remainder, coupling in the Day 10
  stop's cut list, was dropped by #47's plan change. H08.1, said vs done with its golden file
  and `bearing.toml.example`, goes to Day 9; H08.2, the kit's `bearing.toml` and run, to Day
  10.
- **Tokens:** `docs/dashboard/token-usage.json` tags four rows with Day 8: on 2026-11-04 the
  main session (25 replies, $1.76) and the spec-auditor (39 replies, $1.28); on 2026-11-05 the
  main session (61 replies, $2.32) and the implementer on Haiku (18 replies, $0.03). The
  untagged rows rose on 2026-11-04 (main from 686 to 725 replies, the plan-auditor from 118 to
  143), and 2026-11-05 adds an untagged main session (47 replies, $2.77). Day 7's close added a
  defect-rater row and raised Day 7's main row to 65 replies. The folder's total from
  2026-10-28 to 2026-11-05 is $255.49, counted during the close, so the close's own session is
  only partly in it.

### Day 09: Said vs done (Phase 3), closed in #57

- **Delivered:** `bearing direction` ends with a `## Said vs done` section: one list line per
  flag, in first-parent order, or "No flags.". Two rules come from `[rules.<id>]` tables in
  `bearing.toml`: `contract-impact` flags a PR whose body says "Contract impact: none" but
  changes one of the rule's `paths`, and `outside-area` flags a PR that changes files outside
  the path area its branch names. `load_rules` and `said_vs_done` came in #53, with
  `bearing.toml.example` at the root; the section, the fixture's rules and the direction report's
  golden file (`tests/fixtures/expected/direction.md`, 28 lines) in #54. No migration.
  `pytest -q`: 72 passed, 78 subtests passed.
- **Criteria:** 8 of 8 ticked: 7 `new` and 1 `hold`.
- **Breaks on purpose:** 10, all in `specs/breaks/day-09.json`: 2 in #52, 4 in #53 and 4 in
  #54. The close replayed all 10 on `main`, and each one failed its check. One more break, in
  #54, was not caught: dropping the branch's fallback for a merge without a PR record (D09.10).
- **PRs:** 4 at the day-spec rung: the spec (#52), Track A (#53), Track B (#54) and the close.
  There was no Track 0. Two `tooling/` branches changed the dashboard between track B and the
  close (#55, #56), outside the day.
- **Defects:** 11 in the Notes.

  | Field | Count |
  | --- | --- |
  | found: auditor | 7 |
  | found: self | 2 |
  | found: Track A | 1 |
  | found: Track B | 1 |
  | cause: spec | 10 |
  | cause: process | 1 |

  The spec-auditor found seven before any code (D09.2 to D09.8): a promise no criterion
  checked (rules read before the store), two open questions (`[areas]` in `load_rules`, an
  unused `paths` key), a hold with no named break, an unnamed join, a red that would not
  collect, and an area named "other". The spec-change PR reworded plan.md's direction contract
  itself (D09.1). Two spec gaps got past the audit: C09.4's red was one CI's "Track tests seen
  red" refuses (D09.9), and no criterion sees the branch's fallback (D09.10, handed to Day 10
  as H09.1). The close's Verify first ran in a directory left from an earlier run (D09.11).
  The blind relabel agreed on 10 of 11 stages, causes and `made:`. On D09.1 the rater could
  not tell the stage or the day that made it, and on D09.11 it read the cause as
  `environment`. No tag changed; both texts now say what the rater could not see.
- **Human interventions:** none recorded in #52 to #54. In the sessions between track A and
  the close, the maintainer first deferred the dashboard's "Needs attention" fixes until all
  days were done, then moved them to right after track B: that became #55 and #56.
- **Hand-offs:** H08.1 (said vs done, its golden file and `bearing.toml.example`) was built in
  #53 and #54. H08.2, the kit's `bearing.toml` and run, stays with Day 10, and H09.1, a test
  for the branch's fallback, joins it.
- **Tokens:** `docs/dashboard/token-usage.json` tags three rows with Day 9, all on
  2026-11-05: the main session (98 replies, $4.67), the spec-auditor (48 replies, $1.65) and
  the implementer on Haiku (32 replies, $0.04). Day 8's close raised its main row from 61 to 82
  replies, and the untagged main row for 2026-11-05 rose from 47 to 241 replies ($13.46),
  mostly the two `tooling/` branches. The folder's total from 2026-10-28 to 2026-11-05 is
  $273.69, counted during the close, so the close's own session is only partly in it.

### Day 10: The kit's flags and the Phase 3 stop (Phase 3), closed in #65

- **Delivered:** `bearing direction` run on the kit at `c12cfe5`, its flags judged by the
  maintainer, in two rounds. Round 1 (#59, #60): the kit's `docs/kit/bearing.toml`, a report of
  72 flags, and marks of 17 `real`, short of the half Phase 3's "Done when" asks. The plan
  change (#60) added a `shared` list to the `outside-area` rule; Track C (#62) built it, and
  Track D (#63) re-ran the kit with round 2's config: 94 of 94 merges matched, 26 flags,
  `docs/kit/direction.md` 181 lines. Track B (#64) holds the marks in `docs/kit/flags.md`:
  "Marks: real 13, rule 13", exactly half. H09.1 got its test in #59. No migration, no
  contract change. `pytest -q`: 78 passed, 107 subtests passed.
- **Criteria:** 7 of 7 ticked: 5 `new` and 2 `hold`.
- **Breaks on purpose:** 10 in the PRs: 3 in #58, 1 in #59, 2 in #62, 3 in #63 and 1 in #64.
  8 are in `specs/breaks/day-10.json`, all replayed at the close, each failing its check. The
  other 2 ran on a scratch clone of the kit, which CI's replay does not have. #64's entry was
  adapted to run on CI and on a CRLF tree (D10.19).
- **PRs:** 8: the spec (#58), Track A (#59), a plan change (#60), a second spec change for
  round 2 (#61), Tracks C (#62), D (#63) and B (#64), and the close. No Track 0.
- **Defects:** 20 in the Notes: 19 at the close, and D10.20 added by #66.

  | Field | Count |
  | --- | --- |
  | found: auditor | 15 |
  | found: spec-change PR | 2 |
  | found: Track C | 1 |
  | found: close | 2 |
  | cause: spec | 18 |
  | cause: process | 2 |

  The spec-auditor found 15 before any code, the most of any day so far. They included a
  C10.5 test that passed on any well-formed file (D10.2), holds that were really `new` (D10.3,
  D10.13), and literal output in backticks (D10.10). Round 2 found one more in plan.md's own
  sentence (D10.17): round 1's 17 `real` flags shrink to 13 under the `shared` list it chose.
  Round 2's marks then gave exactly 13. Two got past the review: a break whose text `ruff
  format` had moved (D10.18) and a `manifest:` line CI could not replay (D10.19). CI's replay of
  #65's merge (`6036555`) then failed, "4 failed": four `broken:` lines the close kept could not
  be replayed (D10.20). #66 fixed them, and the replay on `b352eb2` holds (run 42038468893).
- **Human interventions:** 17 `human:` lines in #58 to #64, 12 of them in the marking. In
  round 1 (#60) the maintainer asked to be asked rather than read the 72 lines, and asked for a
  Fable analysis and Mermaid graphs of the choices. They chose Fable's marks (17 `real`) and
  the `shared` list. In round 2 (#64) they took Claude's suggestion after a blind Fable
  reading that differed on #16 and #31. Under Fable's marks alone, 11 would be `real` and
  Phase 3's "Done when" unmet: the count rests on two low-confidence marks.
- **Hand-offs:** H08.2 (the kit's run) and H09.1 (the branch's fallback) are done. H10.2 is
  closed by #64. H10.1, the Phase 3 stop, held in #67: the plan-auditor on Phase 3, Phase 4
  and the whole plan, Phase 4 going ahead with its flags marked unverified, and the kit copied
  in at `9a50a3e` in #68 (plan.md, "Course correction after Phase 3").
- **Tokens:** `docs/dashboard/token-usage.json` tags three rows with Day 10, all on
  2026-11-05: the main session (125 replies, $6.61), the spec-auditor (50 replies, $1.83) and
  the implementer on Haiku (30 replies, $0.03). The untagged rows for 2026-11-05 include the
  round 1 marking and the Fable runs: the main row rose from 241 to 430 replies ($24.25), and
  a `general-purpose` Fable row is new ($7.36). The folder's total from 2026-10-28 to
  2026-11-05 is $303.23, counted during the close.

### Day 11: The page's data and its layout (Phase 4), closed in #73

- **Delivered:** `bearing page <repo> --out <file>` writes one HTML file holding the
  `page-v1` data in a `bearing-data` element: one step per first-parent merge, with its number,
  title and paragraph (the changelog's choice), its structural events (the timeline's) and its
  flags (direction's, computed per merge). The contract is new: `tests/contract/test_page.py`
  and `tests/fixtures/expected/page-v1.json` (138 lines), in #70. #71 added the command's
  one-line errors, `--out` left alone when one happens, and every `<` in the element written as
  a JSON escape, so PR text cannot end it. #72 added `bearing/page/layout.py`: `layers`, the
  layered layout plan.md decided, each import cycle one node, the same under two hash seeds.
  The page does not draw yet (Day 12). No migration; no existing contract changed. `pytest -q`:
  89 passed, 109 subtests passed.
- **Criteria:** 9 of 9 ticked: 7 `new` and 2 `hold`.
- **Breaks on purpose:** 12, all in `specs/breaks/day-11.json`: 2 in #69, 3 in #70, 4 in #71
  and 3 in #72. The close replayed all 12 on `main`, each failing its check. #69's contract
  break now reports "6 passed" where it read "5 passed": Track A added a contract test.
- **PRs:** 5 at the day-spec rung: the spec (#69), Tracks A (#70), B (#71) and C (#72), and the
  close. No Track 0. Track A's diff was 398 changed lines, so the split the spec planned for
  it (D11.6) was not needed.
- **Defects:** 14 in the Notes.

  | Field | Count |
  | --- | --- |
  | found: auditor | 7 |
  | found: self | 1 |
  | found: break on purpose | 2 |
  | found: Track C | 2 |
  | found: review | 1 |
  | found: close | 1 |
  | cause: spec | 7 |
  | cause: process | 6 |
  | cause: implementation | 1 |

  The spec-auditor found seven before any code (D11.1 to D11.7), among them a JSON escape the
  Write tool had turned into its character, two wrong reds after Track A, and a stderr whose
  order the spec did not pin. In the tracks, five were the record around the code: the same
  Write tool escape in a commit message (D11.8), break finds that did not match (D11.9,
  D11.10), a brief's wrong merge walk (D11.11) and a test module that failed to load on `main`,
  which local `seen-red.py` printed as an error and CI's "Track tests seen red" refused
  (D11.13). One was the implementer's: a walk that gave the wrong 10 merges (D11.12). The close
  found Verify's subtest count off by two (D11.14). The blind relabel agreed on all 14 stages
  and `made:` tags and on 11 of 14 causes. The rater read D11.1 and D11.8 as `environment` and
  D11.13 as `implementation`. No tag changed; D11.8's and D11.13's texts now say why.
- **Human interventions:** 6 `human:` lines in #69 to #72. In #69 the maintainer started the
  day with the plan-auditor on Phase 4, pointed out a failing template check, and kept the
  spec's two decisions: a missing config is an error, and the layout stays out of `page-v1`.
  Each track and the close began from the previous session's suggested prompt.
- **Hand-offs:** H11.1 → Day 12: the graph drawn from `layers` as inline SVG in Mermaid's look,
  the step-through controls, every flag marked "unverified", the HTML's bytes the same under two
  hash seeds, and Phase 4's "Done when" on the kit at `c12cfe5`.
- **Tokens:** `docs/dashboard/token-usage.json` tags two rows with Day 11, on 2026-11-05: the
  main session (104 replies, $5.34) and the implementer on Haiku (59 replies, $0.08). The
  plan-auditor's and spec-auditor's runs are in the untagged rows for that date (109 replies,
  $3.83, and 105 replies, $4.03). The folder's total from 2026-10-28 to 2026-11-05 is $325.53,
  counted during the close, so the close's own session is only partly in it.

### Day 12: The timeline page, its graph and its controls (Phase 4), closed in #81

- **Delivered:** `bearing page` now writes a page a person can step through. #75 added
  `bearing/page/svg.py`: `draw(old, new, events)` draws a step's import graph as inline SVG in
  Mermaid's look, with the boxes in `layers`' rows, a wide layer wrapped at 960, added parts
  marked, removed ones faded, cycles in red, and module names escaped. #77 wrote one section per
  step around Day 11's data element: date, number, branch, events and paragraph, each flag as
  "unverified: ...", and a Previous/Next script with the arrow keys and a counter, with no
  `src=` and no outside URL. #80 put each step's graph into its section, the same bytes under
  two hash seeds. `page-v1` and every golden file are unchanged. No migration. `pytest -q`: 97
  passed, 109 subtests passed.
- **Criteria:** 10 of 10 ticked: 9 `new` and 1 `hold`.
- **Phase 4's "Done when", on the kit:** at `c12cfe5`, the page has 94 sections and 94 graphs,
  0 `src=` or `href="http`, and 2 `<script` and 2 `</script` (5317 lines). The maintainer
  stepped through the first merge (#1, 2026-10-28) and the last (#95, 2026-11-04) in a
  browser; the screenshots are in #81.
- **Breaks on purpose:** 10, all in `specs/breaks/day-12.json`: 1 in #74, 3 in #75, 4 in #77
  and 2 in #80. The close replayed all 10 on `main`, and each failed its check.
- **PRs:** 6 at the day-spec rung: the spec (#74), a second spec change (#76), Tracks A (#75),
  B (#77) and C (#80), and the close (#81); after the close, a third spec change moved the kit's
  commands out of Verify, and a fourth reworded three criteria's evidence so the dashboard
  counts it. No Track 0.
- **Defects:** 13 in the Notes (D12.10 added after the close, in the third spec change; D12.11
  to D12.13 in the fourth).

  | Field | Count |
  | --- | --- |
  | found: auditor | 6 |
  | found: self | 2 |
  | found: Track A | 1 |
  | found: close | 1 |
  | found: dashboard | 3 |
  | cause: spec | 8 |
  | cause: process | 4 |
  | cause: environment | 1 |

  The spec-auditor found six before any code (D12.1 to D12.6). Two were wrong numbers in the
  layout criterion, one was a drawing the spec left open, one a `hold` that passed with no
  graphs, one a grep that could not see CSS URLs, and one a repeat of D11.7's backticks. CI's
  "Track tests seen red" found the seventh on track A's PR: the Tracks table owned neither
  C12.8 nor C12.10 (D12.8), fixed in #76. The tracks recorded no mistake of their own. The close
  found two of its own slips: a break whose report said nothing (D12.7) and a replay script
  stopped by Windows' cp1252 (D12.9). The blind relabel agreed on all 9 causes, 7 of 8
  stages and 8 of 9 `made:` tags. D12.8's "found: CI" was not a README value and is now
  `found: Track A`. The rater read D12.9 as an escape outside any day; it stays `self` and
  `Day 12`. The evidence replay after #81 found D12.10: Verify held the kit's commands, which
  only the close's machine can run, and four of them failed in CI. They now sit in the Notes.
  The two screenshots were not in #81 when it merged; the maintainer pasted them in afterwards.
  The dashboard then found D12.11 to D12.13: the evidence of C11.8, C12.9 and C12.10 named no
  command it reads, C12.10's cited no PR of this repository, and C12.10's red line began "Red:"
  where it reads "Seen red". D12.11 is an escape from Day 11 (C11.8), recorded here, where it
  was found.
- **Human interventions:** 5 `human:` lines in #74 to #80. In #74 the maintainer started the
  day and set its order: the plan-auditor, then the spec-auditor, then the spec. In #76 they
  chose the spec-change PR over leaving #75's check red. Each track and the close began from
  the previous session's suggested prompt. At the close the maintainer stepped through the kit's
  page in a browser (C12.10).
- **Hand-offs:** Phase 4 ends here. The plan-auditor runs on Phase 4 and on the next phase, and
  the three end-of-phase auditors run once, all on fresh `main` after this close merges.
- **Tokens:** `docs/dashboard/token-usage.json` tags four rows with Day 12, on 2026-11-05: the
  main session (110 replies, $5.14), the implementer on Haiku (29 replies, $0.05), the
  plan-auditor (8 replies, $0.30) and the spec-auditor (27 replies, $0.88). The folder's total
  from 2026-10-28 to 2026-11-05 is $341.09, counted during the close, so the close's own
  session is only partly in it.

### Day 13: Loose ends, stderr as UTF-8 and the 1000-PR warning (Phase 5), closed in #96

- **Delivered:** two hand-offs no day owned are closed in `bearing/cli.py`. #90 made every
  "bearing: ..." line and the `--stats` line UTF-8 whatever the console's code page, after the
  arguments are parsed, keeping stderr's error handler so a lone surrogate is still an escape
  (H03.1). #91 made `bearing ingest` write one warning line on stderr when it has exactly 1000 PR
  records, from `gh` or from `--prs` (H04.2). No contract or golden file changed. No migration.
  `pytest -q`: 104 passed, 116 subtests passed.
- **Criteria:** 9 of 9 ticked: 4 `new` and 5 `hold`.
- **Breaks on purpose:** 9, all in `specs/breaks/day-13.json`: 1 in #88, 3 in #90 and 5 in #91.
  The close replayed all 9 on `main`, and each failed its check.
- **PRs:** 4 at the day-spec rung: the spec (#88), Tracks A (#90) and B (#91), and the close
  (#96). No Track 0. The plan change that created Phase 5 was #87, before the day.
- **Defects:** 7 in the Notes.

  | Field | Count |
  | --- | --- |
  | found: auditor | 7 |
  | cause: spec | 7 |

  The auditors found all seven in the draft, before any code: the plan-auditor one (D13.1, no
  criterion on the `hasattr` guard) and the spec-auditor six. The one that mattered most is D13.2:
  the draft said stderr's error handler would not change, and `reconfigure` with an encoding alone
  sets it to "strict", so a lone surrogate in a path would have ended in a traceback with every
  other criterion passing. C13.9 now holds it. The tracks and the close recorded no defect. The
  blind relabel agreed on all 7 stages, 7 causes and 7 `made:` tags.
- **Human interventions:** the track and closing PRs carry no `human:` line beyond "none yet": a
  driver started those sessions, and no maintainer directed them in chat. #88 has one, that no
  track starts from that session, and #87 before it has six on the phase's scope.
- **Hand-offs:** none new. Phase 5 ends here. The plan-auditor runs on Phase 5 on fresh `main`
  after this close merges; plan.md names no later phase.
- **Tokens:** `docs/dashboard/token-usage.json` tags five rows with Day 13: on 2026-11-10 the
  main session (19 replies), the plan-auditor (2) and the spec-auditor (18), all on
  `claude-fable-5-2`, listed at $0.00 only because `scripts/token-usage.py` has no price for that
  model; on 2026-11-11 the implementer on Haiku (18 replies, $0.02) and the main session on Opus
  (18 replies, $1.07). The folder's total from 2026-10-28 to 2026-11-11 is $358.44, counted during
  the close, so the close's own session is only partly in it.

### Day 14: Description length, one or two sentences (Phase 6), closed in #108

- **Delivered:** `what_i_built` in `bearing/ingest/text.py` returns at most the first two
  sentences of the paragraph it finds, exactly as written, a sentence ending at ".", "!" or "?"
  followed by a space, a tab, a line feed or the end of the text (#101). `bearing changelog` and
  the page's `paragraph` read it and nothing else, so both are cut; the store keeps the body
  whole. No contract or golden file changed: every description on the fixture is at most one
  sentence. No migration. `pytest -q`: 107 passed, 128 subtests passed.
- **Criteria:** 5 of 5 ticked: 2 `new` and 3 `hold`.
- **Breaks on purpose:** 3, all in `specs/breaks/day-14.json`: 2 in #99 and 1 in #101. The
  close replayed all 3 on `main`, and each failed its check.
- **PRs:** 3 at the day-spec rung: the spec (#99), Track A (#101) and the close (#108). No
  Track 0. The plan change that created Phase 6 was #98, before the day; #102 to #106 (the plan
  change for Phases 7 to 10 and Days 15 to 18's specs) merged between #99 and #101.
- **Defects:** 6 in the Notes.

  | Field | Count |
  | --- | --- |
  | found: auditor | 2 |
  | found: review | 2 |
  | found: Track A | 1 |
  | found: close | 1 |
  | cause: spec | 2 |
  | cause: implementation | 1 |
  | cause: process | 1 |
  | cause: environment | 2 |

  The spec-auditor found the one that mattered (D14.1): no case had an end mark followed by a
  line feed, so a cut that ignored line feeds passed every criterion. Track A's review found a
  comment that misdescribed the cut (D14.3) and a line count the implementer got wrong (D14.4,
  45 for 50). The other two are the machine's: `ruff check .` fails locally on file modes CI does
  not see (D14.6), and `scripts/token-usage.py` reads no transcripts by default in the driver's
  container (D14.5). The blind relabel agreed on all 6 stages, 6 causes and 6 `made:` tags.
- **Human interventions:** #99 has two `human:` lines, the spec's scope and that the driver
  takes the next step. #101 and the close have none: a driver started those sessions.
- **Hand-offs:** none new. "e.g. " ending a sentence stays a known limit no day owns. Phase 6
  ends here; the plan-auditor runs on Phases 6 and 7 on fresh `main` after this close merges.
- **Tokens:** `docs/dashboard/token-usage.json` tags three rows with Day 14: on 2026-11-12 the
  implementer on Haiku (8 replies, $0.01) and the main session on Opus (13 replies, $0.35), for
  Track A; on 2026-11-21 the close's main session on Opus (11 replies, $0.25, counted part-way
  through it). The spec's session and its spec-auditor ran where these transcripts are not, so
  they have no row. The folder's total from 2026-10-28 to 2026-11-21 is $359.61.

### Day 15: Coupling follows renames (Phase 7), closed in #123

- **Delivered:** `parse_renames` and `commit_changes` in `bearing/direction/changes.py`,
  `latest_names` in `bearing/direction/coupling.py`, and `bearing direction`'s report reading
  each commit once with `commit_changes` and passing the merges' paths to `coupling` by their
  last names (#116). A file renamed on the first-parent line, by a merge or a direct commit, is
  one file in Coupling; churn, said vs done and the page keep the paths as changed. On the
  fixture at `min_prs = 2` the pair `scripts/run.py`, `scripts/tools.py` (#2, #8) appears; at
  3, the golden file's, nothing changed. No contract, golden file or migration changed.
  `pytest -q`: 111 passed, 128 subtests passed.
- **Criteria:** 8 of 8 ticked: 5 `new` and 3 `hold`.
- **Breaks on purpose:** 9, all in `specs/breaks/day-15.json`: 4 in #116, 4 in #103 and 1 in
  #119 (C15.8's, re-run on its new base). The close replayed all 9 on `main`, and each failed
  its check.
- **PRs:** 3 at the day-spec rung: the spec (#103), Track A (#116) and the close (#123). Two
  spec-change PRs: #111 (Verify's pytest count), #119 (C15.8's base re-pinned after the plan
  change #118, which edited `plan.md`). No Track 0.
- **Defects:** 12 in the Notes.

  | Field | Count |
  | --- | --- |
  | found: auditor | 10 |
  | found: Track A | 1 |
  | found: self | 1 |
  | cause: spec | 10 |
  | cause: process | 1 |
  | cause: environment | 1 |

  The spec-auditor found all ten spec defects before any code, over two runs and #111's.
  Several were about whether a check could fail at all: a seen-red command that stopped at an
  import error and never ran `test_threshold` (D15.1), `hold` breaks that never touched the
  `git diff` half (D15.6), and a fake that could not tell a second `commit_changes` call
  (D15.7). Track A had none of its own: the review fixed nothing. D15.11 is the local `ruff`
  mode-bit failure again (same as D14.6); D15.12 is the close's own manifest slip, caught before
  the commit. The blind relabel agreed on 9 of 12 stages, 10 of 12 causes and 10 of 12 `made:`
  tags; every tag was kept, with D15.11 reworded (the spec's Notes give each reason).
- **Human interventions:** #103 has two `human:` lines (the spec asked for, the scope held);
  #111 one (the step directed); #119 two (the re-pin named, then one PR for four days' re-pins).
  #116 and the close have none: a driver started those sessions.
- **Hand-offs:** none new. A commit that swaps two names stays untested. Phase 7 ends here;
  the plan-auditor runs on Phases 7 and 8 on fresh `main` after this close merges.
- **Tokens:** `docs/dashboard/token-usage.json` tags two rows with Day 15, both on 2026-11-21:
  the implementer on Haiku (19 replies, $0.02) and a main session on Opus (12 replies, $0.45),
  for Track A. The close's own session was not yet in the transcripts when counted, and the
  spec's session ran where these transcripts are not. The folder's total from 2026-10-28 to
  2026-11-21 is $361.85.
  Corrected at Day 24's close (D24.1): counted with `--transcripts /claude/projects`, the file
  tags three rows with Day 15, all on 2026-11-21, $1.47: the implementer on Haiku (19 replies,
  $0.02), the defect-rater on Opus (2 replies, $0.10) and the main session on Opus (34 replies,
  $1.34), now with the close's session in it. The folder's total is $392.76, to 2026-12-08.

### Day 16: The command line's silent successes (Phase 8), closed in #128

- **Delivered:** in `main` in `bearing/cli.py`, the subparsers are required and a `changelog`
  whose `--since` is after its `--until` calls the subparser's `error` right after
  `parse_args` (#127). `bearing` with no command and reversed dates now print the usage and
  one error line on stderr and exit 2, where both exited 0; reversed dates never look for the
  store. Equal dates still print one day, and `--version` is unchanged. No contract, golden
  file or migration changed. `pytest -q`: 115 passed, 128 subtests passed.
- **Criteria:** 7 of 7 ticked: 3 `new` and 4 `hold`.
- **Breaks on purpose:** 6, all in `specs/breaks/day-16.json`: 1 in #127, 4 in #104 and 1 in
  #119 (C16.7's, on its new base). The close replayed all 6 on `main`, and each failed its
  check.
- **PRs:** 3 at the day-spec rung: the spec (#104), Track A (#127) and the close (#128). Two
  spec-change PRs touched it: #112 (Verify's pytest count) and #119 (C16.7's base re-pinned
  after the plan change #118). No Track 0.
- **Defects:** 5 in the Notes.

  | Field | Count |
  | --- | --- |
  | found: auditor | 2 |
  | found: maintainer | 1 |
  | found: Track A | 1 |
  | found: self | 1 |
  | cause: spec | 3 |
  | cause: process | 1 |
  | cause: environment | 1 |

  The spec-auditor found two spec defects before any code: a `hold` test with no run on
  `main`'s code (D16.1), and two In scope promises with no check (D16.2). The maintainer found
  the Verify count the replay could not match (D16.3). Track A had none of its own; the review
  added two asserts. D16.4 is the local `ruff` mode-bit failure again (same as D14.6); D16.5 is
  the close's own `broken:` suffix slip, caught before the commit. The blind relabel agreed on
  4 of 4 stages compared, 5 of 5 causes and 5 of 5 `made:` tags; every tag was kept.
- **Human interventions:** #104 has two `human:` lines (the spec asked for, the scope held);
  #112 one (the step directed); #119 two, shared with Days 15, 17 and 18. #127 and the close
  have none: a driver started those sessions.
- **Hand-offs:** none new. Phase 8 ends here; the plan-auditor runs on Phases 8 and 9 on fresh
  `main` after this close merges.
- **Tokens:** `docs/dashboard/token-usage.json` tags no row with Day 16: #127's session and
  this close's were not in the transcripts when counted, and the spec's session ran where
  these transcripts are not. The folder's total from 2026-10-28 to 2026-11-21 is $361.85.
  Corrected at Day 24's close (D24.1): that count read no transcripts; counted with
  `--transcripts /claude/projects`, the file tags 2 rows with Day 16, $0.79.

### Day 17: A branch other than `main` (Phase 9), closed in #132

- **Delivered:** `bearing ingest <repo> --branch NAME`, default `main`, stores NAME's
  first-parent line and asks `gh` for the PRs merged into NAME only (`--base NAME`) (#131). A
  NAME that is not a local branch (a missing name, a tag, a SHA), and a repository without
  `main`, give "bearing: --branch NAME: not a local branch in <repo>", exit 1 and no store,
  where the latter gave git's "fatal: bad revision 'main'"; a directory outside any repository
  keeps git's error. No contract, golden file or migration changed. `pytest -q`: 121 passed,
  131 subtests passed.
- **Criteria:** 11 of 11 ticked: 6 `new` and 5 `hold`.
- **Breaks on purpose:** 7, all in `specs/breaks/day-17.json`: 1 in #131, 5 in #105 and 1 in
  #119 (C17.10's, on its new base). The close replayed all 7, one at #105's merge commit
  (`at`), since #131 replaced the text it edits, and each failed its check.
- **PRs:** 3 at the day-spec rung: the spec (#105), Track A (#131) and the close (#132). Two
  spec-change PRs touched it: #113 (Verify's pytest count) and #119 (C17.10's base re-pinned
  after the plan change #118). No Track 0.
- **Defects:** 6 in the Notes.

  | Field | Count |
  | --- | --- |
  | found: auditor | 3 |
  | found: maintainer | 1 |
  | found: Track A | 2 |
  | cause: spec | 4 |
  | cause: process | 1 |
  | cause: environment | 1 |

  The spec-auditor found three spec defects before any code: the seen-red count under pytest
  9's subtests (D17.1), a `Replaces:` that would have retired C04.2's error texts (D17.2), and
  the first fix's `new` criterion on a passing test (D17.3). The maintainer found the Verify
  count the replay could not match (D17.4). D17.5 is the local `ruff` mode-bit failure again
  (same as D16.4); D17.6 is Track A's session skipping the first-day auditors, said in its
  body. The blind relabel agreed on 2 of 5 stages compared (the rater left 3 unclear), 6 of 6
  causes and 5 of 6 `made:` tags; every tag was kept.
- **Human interventions:** #105 has two `human:` lines (the spec asked for, the scope held);
  #113 one (the step directed); #119 two, shared with Days 15, 16 and 18. #131 and the close have none: a driver started those sessions.
- **Hand-offs:** none new.
- **Tokens:** `docs/dashboard/token-usage.json` tags no row with Day 17: refreshed at the
  close, it still holds 87 rows, from 2026-10-28 to 2026-11-21, $361.85; #131's session and
  this close's were not in the transcripts it reads.
  Corrected at Day 24's close (D24.1): that count read no transcripts; counted with
  `--transcripts /claude/projects`, the file tags 2 rows with Day 17, $1.30.

### Day 18: `direction`'s git errors in one line (Phase 10), closed in #134

- **Delivered:** `bearing direction` on a directory that is not a git repository prints
  "bearing: not a git repository: <repo>", and on a repository without the store's commits
  "bearing: not a commit: <sha>", exit 1 and stdout empty, the lines `timeline` gives, where it
  printed git's own text (#133). `snapshot`'s two checks became `check_commit` in
  `bearing/snapshot/tree.py`, and `bearing/direction/changes.py` calls it only when a commit's
  `git diff --numstat` fails, so success is still one git call per commit. No contract, golden
  file or migration changed. `pytest -q`: 125 passed, 131 subtests passed.
- **Criteria:** 8 of 8 ticked: 3 `new` and 5 `hold`.
- **Breaks on purpose:** 8, all in `specs/breaks/day-18.json`: 2 in #133, 5 in #106 and 1 in
  #119 (C18.7's, on its new base). The close replayed all 8 on `9efc581`, and each failed its
  check.
- **PRs:** 3 at the day-spec rung: the spec (#106), Track A (#133) and the close (#134). Two
  spec-change PRs touched it: #114 (Verify's pytest count) and #119 (C18.7's base re-pinned
  after the plan change #118). No Track 0.
- **Defects:** 8 in the Notes.

  | Field | Count |
  | --- | --- |
  | found: auditor | 4 |
  | found: maintainer | 1 |
  | found: Track A | 2 |
  | found: close | 1 |
  | cause: spec | 5 |
  | cause: process | 2 |
  | cause: environment | 1 |

  The spec-auditor found four spec defects before any code: stderr read raw, red on Windows
  after the fix (D18.1), a "no extra git call" with no criterion (D18.2), a missing
  `snapshot` test (D18.3) and a wrong cite with unbreakable holds (D18.4). The maintainer found
  the Verify count the replay could not match (D18.5). D18.6 is the local `ruff` mode-bit
  failure again (same as D16.4); D18.7 is the main session's brief naming an `ingest` option
  that does not exist; D18.8, found at the close, is Track A's session leaving no record of the
  first-day auditors (same as D17.6). The blind relabel agreed on 2 of 7 stages compared (the
  rater left 5 unclear), 8 of 8 causes and 8 of 8 `made:` tags; every tag was kept.
- **Human interventions:** #106 has two `human:` lines (the spec asked for, the scope held);
  #114 one (the step directed); #119 two, shared with Days 15, 16 and 17. #133 and the close
  have none: a driver started those sessions.
- **Hand-offs:** none new. Phase 10 ends with this close: next is the plan-auditor on Phases
  10 and 11 (CLAUDE.md, step 6).
- **Tokens:** `docs/dashboard/token-usage.json` tags no row with Day 18: refreshed at the
  close, it still holds 87 rows, from 2026-10-28 to 2026-11-21, $361.85; #133's session and
  this close's were not in the transcripts it reads.
  Corrected at Day 24's close (D24.1): that count read no transcripts; counted with
  `--transcripts /claude/projects`, the file tags 3 rows with Day 18, $1.32.

### Day 19: a `--prs` file that is not PR records (Phase 11), closed in #136

- **Delivered:** `bearing ingest <repo> --prs FILE` stops with one line on stderr, exit 1, an
  empty stdout and no `bearing.db` when FILE's JSON is not a list of PR records, where it ended
  in a traceback, a UNIQUE constraint or a silent exit 0 (#135). The new `check_records` in
  `bearing/ingest/mapping.py` names the first failure (not a list, a record not an object, a
  field missing or of the wrong type, a repeated number), and `ingest` calls it right after
  `load_prs`, before the 1000-record warning and the store. No contract, golden file or
  migration changed. `pytest -q`: 133 passed, 131 subtests passed.
- **Criteria:** 11 of 11 ticked: 8 `new` and 3 `hold`.
- **Breaks on purpose:** 8, all in `specs/breaks/day-19.json`: 3 in #135 and 5 in #121. The
  close replayed all 8 on `93fd6bf`, and each failed its check.
- **PRs:** 3 at the day-spec rung: the spec (#121, shared with Days 20 to 24), Track A (#135)
  and the close (#136). No spec-change PR and no Track 0.
- **Defects:** 4 in the Notes.

  | Field | Count |
  | --- | --- |
  | found: auditor | 1 |
  | found: spec-change PR | 1 |
  | found: self | 1 |
  | found: Track A | 1 |
  | cause: spec | 1 |
  | cause: process | 1 |
  | cause: implementation | 1 |
  | cause: environment | 1 |

  The spec-auditor found that the spec left a `mergeCommit` `oid` that is absent or `null`
  undecided (D19.1); the spec PR's break records were lost when the auditor cleared the
  scratchpad (D19.2). In #135's review the main session removed two `noqa` comments it took for
  dead code and put them back when `ruff` failed (D19.3). D19.4 is the local `ruff` mode-bit
  failure again (same as D16.4). The blind relabel agreed on 2 of 4 stages (the rater left 2
  unclear), 3 of 4 causes and 4 of 4 `made:` tags; D19.3's cause was changed from `process` to
  `implementation`.
- **Human interventions:** #121 has four `human:` lines, shared with Days 20 to 24. #135 and
  the close have none: a driver started those sessions.
- **Hand-offs:** none new. Phase 11 ends with this close: next is the plan-auditor on Phases
  11 and 12 (CLAUDE.md, step 6).
- **Tokens:** `docs/dashboard/token-usage.json` tags no row with Day 19: refreshed at the
  close, it still holds 87 rows, from 2026-10-28 to 2026-11-21, $361.85; #135's session and
  this close's were not in the transcripts it reads.
  Corrected at Day 24's close (D24.1): that count read no transcripts; counted with
  `--transcripts /claude/projects`, the file tags 3 rows with Day 19, $1.44.

### Day 20: a `--prs` file that cannot be read names it (Phase 12), closed in #143

- **Delivered:** every failure to read `bearing ingest`'s `--prs` file prints "bearing: cannot
  read FILE: " and a reason on one line, exit 1, an empty stdout and no `bearing.db` (#142).
  Text that is not JSON gives "not JSON: <msg> (line L, column C)", bytes that are not UTF-8
  "not UTF-8", and a directory or a missing file the `OSError`'s `strerror`, where the first
  three printed Python's message alone. A byte order mark is still not JSON. Day 19's record
  lines keep their wording. No contract, golden file or migration changed. `pytest -q`: 138
  passed, 131 subtests passed.
- **Criteria:** 9 of 9 ticked: 4 `new` and 5 `hold`.
- **Breaks on purpose:** 8, all in `specs/breaks/day-20.json`: 2 in #142, 5 in #121 and 1 at
  the close. The close replayed all 8, and each failed its check; #121's "cannot load" break
  runs `at` `dac5747`, since #142 made its text occur three times (D20.5).
- **PRs:** 4 at the day-spec rung: the spec (#121, shared with Days 19 and 21 to 24), a
  spec-change PR (#139), Track A (#142) and the close (#143). No Track 0.
- **Defects:** 5 in the Notes.

  | Field | Count |
  | --- | --- |
  | found: auditor | 3 |
  | found: Track A | 1 |
  | found: close | 1 |
  | cause: spec | 3 |
  | cause: process | 1 |
  | cause: environment | 1 |

  The spec-auditor in #121 found that In scope kept the missing file's own `except`, so C20.5's
  break could not fail (D20.1); the first-day audits found a Note naming the wrong file (D20.2)
  and an auditor run that left a `--help/` directory in the repository (D20.3). D20.4 is the
  local `ruff` mode-bit failure again (same as D16.4). The close found that a spec-PR break no
  longer applies to the closing commit (D20.5, an escape). The blind relabel agreed on 4 of 5
  stages (the rater left 1 unclear), 4 of 5 causes and 4 of 5 `made:` tags; no tag changed.
- **Human interventions:** #121 has four `human:` lines, shared with Days 19 and 21 to 24.
  #139, #142 and the close have none: a driver started those sessions.
- **Hand-offs:** none new. Phase 12 ends with this close: next is the plan-auditor on Phases
  12 and 13 (CLAUDE.md, step 6).
- **Tokens:** `docs/dashboard/token-usage.json` tags no row with Day 20: refreshed at the
  close, it still holds 87 rows, from 2026-10-28 to 2026-11-21, $361.85.
  Corrected at Day 24's close (D24.1): that count read no transcripts; counted with
  `--transcripts /claude/projects`, the file tags 2 rows with Day 20, $0.97.

### Day 21: a date that is not YYYY-MM-DD (Phase 13), closed in #148

- **Delivered:** `bearing changelog --since` and `--until` take only YYYY-MM-DD for a day that
  exists, through a new type, `_date` in `bearing/cli.py` (#147). Anything else, `20260121`,
  `2026-W03-2` and `2026-02-30` among them, gives argparse's usage and "argument --since: not a
  date in YYYY-MM-DD form: 'VALUE'", exit 2, before the store is looked for; where the first two
  passed as dates and the rest said "invalid fromisoformat value". It reverses Day 3's D03.9.
  No contract, golden file or migration changed. `pytest -q`: 144 passed, 131 subtests passed.
- **Criteria:** 9 of 9 ticked: 6 `new` and 3 `hold`.
- **Breaks on purpose:** 7, all in `specs/breaks/day-21.json`: 2 in #147, 1 in #146, 3 in #121
  and 1 at the close. The close replayed all 7, and each failed its check; #121's `--since`
  break runs `at` `02ee59e`, since #147 rewrote its line (D21.3, foreseen by the audit).
- **PRs:** 4 at the day-spec rung: the spec (#121, shared with Days 19, 20 and 22 to 24), a
  spec-change PR (#146), Track A (#147) and the close (#148). No Track 0.
- **Defects:** 4 in the Notes.

  | Field | Count |
  | --- | --- |
  | found: auditor | 3 |
  | found: Track A | 1 |
  | cause: spec | 3 |
  | cause: environment | 1 |

  The spec-auditor in #121 found a Note naming the wrong test file (D21.1); the first-day audits
  found a Note undercounting C21.7's break (D21.2) and a spec-PR break that Track A would make
  unrunnable (D21.3, same as D20.5, caught this time before the close). D21.4 is the local
  `ruff` mode-bit failure again (same as D20.4). The blind relabel agreed on 1 of 4 stages (the
  rater left 3 unclear), 4 of 4 causes and 1 of 4 `made:` tags; no tag changed.
- **Human interventions:** #121 has four `human:` lines, shared with Days 19, 20 and 22 to 24.
  #146, #147 and the close have none: a driver started those sessions.
- **Hand-offs:** none new. Phase 13 ends with this close: next is the plan-auditor on Phases
  13 and 14 (CLAUDE.md, step 6).
- **Tokens:** `docs/dashboard/token-usage.json` tags no row with Day 21: refreshed at the
  close, it still holds 87 rows, from 2026-10-28 to 2026-11-21, $361.85.
  Corrected at Day 24's close (D24.1): that count read no transcripts; counted with
  `--transcripts /claude/projects`, the file tags 3 rows with Day 21, $1.40.

### Day 22: `ingest`'s "not a git repository" in one line (Phase 14), closed in #154

- **Delivered:** `bearing ingest` on a directory that is not a git repository, or on a path
  that does not exist, prints "bearing: not a git repository: <repo>", exit 1 and no store,
  the line `snapshot`, `timeline`, `page` and `direction` print; before, it printed git's
  "fatal: ..." text (#153). The check is one function, `check_repo` in
  `bearing/snapshot/tree.py`, which `check_commit` and `read_first_parent` both call. It
  replaces C17.7. No contract, golden file or migration changed. `pytest -q`: 146 passed, 131
  subtests passed.
- **Criteria:** 8 of 8 ticked: 3 `new` and 5 `hold`.
- **Breaks on purpose:** 11, all in `specs/breaks/day-22.json`: 2 in #153, 2 in #151 and 7 in
  #121. The close replayed all 11, and each failed its check; none needed an `at`.
- **PRs:** 4 at the day-spec rung: the spec (#121, shared with Days 19 to 21, 23 and 24), a
  spec-change PR (#151), Track A (#153) and the close (#154). No Track 0.
- **Defects:** 7 in the Notes.

  | Field | Count |
  | --- | --- |
  | found: auditor | 5 |
  | found: Track A | 2 |
  | cause: spec | 5 |
  | cause: environment | 1 |
  | cause: process | 1 |

  The spec-auditor in #121 found a dropped default, an unpinned In scope claim and an
  unplaced directory (D22.1–D22.3); the first-day audits found C22.5's unpinned Day 18 test
  (D22.4) and a comment Track A would make false (D22.5). D22.6 is the local `ruff` mode-bit
  failure again (same as D21.4); D22.7 a two-line `--find` that `break.py` refused on the CRLF
  tree. The blind relabel agreed on 7 of 7 stages, causes and `made:` tags; no tag changed.
- **Human interventions:** #121 has four `human:` lines, shared with Days 19 to 21, 23 and 24.
  #151, #153 and the close have none: a driver started those sessions.
- **Hand-offs:** none new. Phase 14 ends with this close: next is the plan-auditor on Phases
  14 and 15 (CLAUDE.md, step 6).
- **Tokens:** `docs/dashboard/token-usage.json` tags no row with Day 22: refreshed at the
  close, it still holds 87 rows, from 2026-10-28 to 2026-11-21, $361.85.
  Corrected at Day 24's close (D24.1): that count read no transcripts; counted with
  `--transcripts /claude/projects`, the file tags 4 rows with Day 22, $2.39.

### Day 23: OS errors name the path once (Phase 15), closed in #175

- **Delivered:** `bearing page --out` that cannot be written prints "bearing: cannot write
  <out>: <reason>", and `bearing ingest --data` that cannot be made a store directory "bearing:
  cannot open store at <data>: <reason>", the path once and the OS's `strerror`; before, both
  repeated the path in Python's quoting (#174). A `sqlite3.Error` at the store keeps its text.
  CI's `pytest` step now runs `python -m pytest -q -rf` (#171, the maintainer's). No contract,
  golden file or migration changed. `pytest -q`: 149 passed, 131 subtests passed.
- **Criteria:** 6 of 6 ticked: 2 `new` and 4 `hold`.
- **Breaks on purpose:** 8, all in `specs/breaks/day-23.json`: 3 in #174, 4 in #121 and 1 in
  #168 (C23.6 at its re-pinned base). The close replayed all 8, and each failed its check;
  none needed an `at`.
- **PRs:** 6 at the day-spec rung: the spec (#121, shared with Days 19 to 22 and 24), three
  spec changes (#156, #168, #171), Track A (#174) and the close (#175). No Track 0.
- **Defects:** 6 in the Notes.

  | Field | Count |
  | --- | --- |
  | found: Track A | 5 |
  | found: close | 1 |
  | cause: spec | 3 |
  | cause: process | 2 |
  | cause: environment | 1 |

  The driver's Track A sessions parked twice on the spec: C23.6's base was stale (D23.1), and
  Track A was told to edit `.github/workflows/tests.yml`, first against C23.6 (D23.2), then
  against the driver's `human_only` and its token's missing `workflow` scope (D23.3). D23.4:
  no record of Phase 15's first-day audits. D23.5 is the local `ruff` mode-bit failure again;
  D23.6 a two-line `--find` refused on the CRLF tree again (same as D22.7). The blind relabel
  agreed on 6 of 6 causes and `made:` tags and 3 of 6 stages; no tag changed.
- **Human interventions:** #156 has one `human:` line (kit: the maintainer asked for the CI
  line), #168 and #171 one each (park: the maintainer chose a spec change after a driver
  park). #174 and the close have none: a driver started those sessions.
- **Hand-offs:** none new. Phase 15 ends with this close: next is the plan-auditor on Phases
  15 and 16 (CLAUDE.md, step 6).
- **Tokens:** `docs/dashboard/token-usage.json` tags no row with Day 23: refreshed at the
  close, it still holds 87 rows, from 2026-10-28 to 2026-11-21, $361.85.
  Corrected at Day 24's close (D24.1): that count read no transcripts; counted with
  `--transcripts /claude/projects`, the file tags 2 rows with Day 23, $1.35.

### Day 24: a config that is not UTF-8 names the file (Phase 16), closed in #182

- **Delivered:** `bearing direction` and `bearing page` with a `--config` whose bytes are not
  UTF-8 print "bearing: cannot read config <cfg>: not UTF-8", exit 1 with an empty stdout, and
  `page` writes no `--out`; before, both ended in a `UnicodeDecodeError` traceback (#181). A
  config with a UTF-8 byte order mark keeps its "Invalid statement" line. No contract, golden
  file or migration changed. `pytest -q`: 153 passed, 131 subtests passed.
- **Criteria:** 7 of 7 ticked: 3 `new` and 4 `hold`.
- **Breaks on purpose:** 6, all in `specs/breaks/day-24.json`: 1 in #181, 4 in #121 and 1 in
  #168 (C24.7 at its re-pinned base). The close replayed all 6, and each failed its check;
  none needed an `at`. C24.1–C24.3 rest on their tests, seen red on `4bfcd44`.
- **PRs:** 4 at the day-spec rung: the spec (#121, shared with Days 19 to 23), a spec change
  recording the day's empty audit (#179), Track A (#181) and the close (#182). No Track 0.
- **Defects:** 5 in the Notes.

  | Field | Count |
  | --- | --- |
  | found: auditor | 1 |
  | found: Track A | 1 |
  | found: self | 1 |
  | found: review | 2 |
  | cause: process | 4 |
  | cause: environment | 1 |

  D24.1: every close from Day 16 to Day 23 counted no transcripts and wrote that the token file
  "tags no row" with its day; the plan-auditor on Phase 16 (issue #176) found it, and this close
  recounted and corrected those lines. D24.2 is the local `ruff` mode-bit failure again (same as
  D23.5). D24.3: the close first ticked C24.1–C24.3 with nothing `scripts/evidence.py` reads as
  proof, and CI's rehearsal of the closing merge failed them; each now has an `Evidence:` line.
  D24.4 and D24.5: the token correction first left out Day 15's notebook line, then the Notes
  of Days 19 to 23, which make the same claim; two reviews of #182 found them. The blind
  relabel agreed on 5 of 5 stages, causes and `made:` tags; no tag changed.
- **Human interventions:** #179 has one `human:` line (park: the maintainer chose a spec-change
  PR recording the empty audit). #181 and the close have none: a driver started those sessions.
- **Hand-offs:** one, to the maintainer: CLAUDE.md step 3 should pass `--transcripts
  /claude/projects` to `scripts/token-usage.py` in the driver's container (Day 14's D14.5,
  unapplied). Phase 16 ends with this close: next is the plan-auditor on Phases 16 and 17
  (CLAUDE.md, step 6).
- **Tokens:** `docs/dashboard/token-usage.json`, refreshed at the close with `--transcripts
  /claude/projects`, holds 119 rows, from 2026-10-28 to 2026-12-08, $392.76. It tags one row
  with Day 24 (2026-12-08, $0.84), counted part-way through the close.
  Correction at Day 25's close: the refreshed file tags 2 rows with Day 24 ($4.49 together), the
  close's session counted in full.

### Day 25: a `--config` that is a directory says so (Phase 17), closed in #185

- **Delivered:** `bearing direction` and `bearing page` with a `--config` that is a directory
  print "bearing: cannot read config <cfg>: is a directory", exit 1 with an empty stdout, and
  `page` writes no `--out`; before, both said "no config at <cfg>: pass --config FILE" (#183).
  A path that does not exist keeps that line, the default `bearing.toml` included. No contract,
  golden file or migration changed. `pytest -q`: 156 passed, 131 subtests passed.
- **Criteria:** 6 of 6 ticked: 3 `new` and 3 `hold`.
- **Breaks on purpose:** 6, all in `specs/breaks/day-25.json`: 1 in #183 and 5 in #161. The
  close replayed all 6, and each failed its check; none needed an `at`. C25.1–C25.3 were seen
  red on `3c9034a` again at the close.
- **PRs:** 3 at the day-spec rung: the spec (#161), Track A (#183) and the close (#185). No
  spec change and no Track 0.
- **Defects:** 2 in the Notes.

  | Field | Count |
  | --- | --- |
  | found: close | 1 |
  | found: Track A | 1 |
  | cause: process | 1 |
  | cause: environment | 1 |

  D25.1: the day started Phase 17 with no record of the plan-auditor on Phases 16 and 17 or of
  the day's spec-auditor; the close found it from the issues and PRs since #182. D25.2 is the
  local `ruff` mode-bit failure again (same as D24.2). The blind relabel agreed on 2 of 2
  stages, causes and `made:` tags; no tag changed.
- **Human interventions:** none: a driver started #183's session and the close's.
- **Hand-offs:** to the maintainer: run or waive the audits D25.1 names. Day 24's
  `--transcripts` hand-off still stands. Phase 17 ends with this close: next is the
  plan-auditor on Phases 17 and 18 (CLAUDE.md, step 6).
- **Tokens:** `docs/dashboard/token-usage.json`, refreshed at the close with `--transcripts
  /claude/projects`, holds 122 rows, from 2026-10-28 to 2026-12-08, $397.88. It tags 2 rows
  with Day 25 (2026-12-08, $0.81 together), counted part-way through the close.
  Correction at Day 26's close: the refreshed file tags 3 rows with Day 25 ($1.99 together), the
  close's session and its defect-rater counted in full.

### Day 26: a `--prs` or `--out` that is a directory says so (Phase 18), closed in the closing PR

- **Delivered:** `bearing ingest --prs DIR` prints "bearing: cannot read DIR: is a directory"
  and `bearing page --out DIR` "bearing: cannot write DIR: is a directory", each exit 1 with an
  empty stdout, from a check for a directory before the file is opened, so the line is the same
  on every OS; `ingest` leaves no `--data` directory and `page` leaves the directory as it was
  (#186). Every other OS error keeps Day 20's and Day 23's lines. No contract, golden file or
  migration changed. `pytest -q`: 159 passed, 131 subtests passed.
- **Criteria:** 6 of 6 ticked: 3 `new` and 3 `hold`. C26.4 carries a `Not proven:` line for
  `tests/test_os_errors.py`'s unedited half, shown by a command at the close instead.
- **Breaks on purpose:** 7, all in `specs/breaks/day-26.json`: 2 in #186 and 5 in #162. The
  close replayed all 7, and each failed its check; none needed an `at`. C26.1–C26.3 were seen
  red on `ae4e1b9` again at the close.
- **PRs:** 3 at the day-spec rung: the spec (#162), Track A (#186) and the close. No spec
  change and no Track 0.
- **Defects:** 3 in the Notes.

  | Field | Count |
  | --- | --- |
  | found: close | 1 |
  | found: Track A | 1 |
  | found: self | 1 |
  | cause: process | 2 |
  | cause: environment | 1 |

  D26.1 repeats D25.1: no record of the plan-auditor on Phases 17 and 18 or of the day's
  spec-auditor, so no spec-change PR added `tests/test_os_errors.py` to C26.4. D26.2 is the
  local `ruff` mode-bit failure again (same as D25.2). D26.3: the close first kept #162's
  `broken:` count for a break that now reports one failure fewer, and CI's evidence replay
  failed it before the merge. The blind relabel agreed on 3 of 3 stages, causes and `made:`
  tags; no tag changed.
- **Human interventions:** none: a driver started #186's session and the close's.
- **Hand-offs:** to the maintainer: run or waive the audits D25.1 and D26.1 name. Day 24's
  `--transcripts` hand-off still stands. Phase 18, the last phase plan.md names, ends with this
  close: next is the plan-auditor on Phase 18 (CLAUDE.md, step 6).
- **Tokens:** `docs/dashboard/token-usage.json`, refreshed at the close with `--transcripts
  /claude/projects`, holds 124 rows, from 2026-10-28 to 2026-12-08, $400.74. It tags 1 row
  with Day 26 (2026-12-08, $0.87), counted part-way through the close.
  Correction at Day 27's close: the refreshed file tags 2 rows with Day 26 ($2.68 together), the
  close's session and its defect-rater counted in full.

### Day 27: a `--data` that is a file says so (Phase 19), closed in the closing PR

- **Delivered:** `bearing ingest --data FILE`, FILE a file that exists, prints "bearing: cannot
  open store at FILE: not a directory", exit 1 with an empty stdout, from a check for a file
  before the store is opened, so the line is the same on every OS; the file is left as it was
  (#198). A `--data` under a file still gets Day 23's `OSError` line, now pinned by its own test
  (#194). No contract, golden file or migration changed. `pytest -q`: 162 passed, 131 subtests
  passed.
- **Criteria:** 6 of 6 ticked: 2 `new` and 4 `hold`.
- **Breaks on purpose:** 7, all in `specs/breaks/day-27.json`: 5 in #191, 1 in #194 and 1 in
  #198. The close replayed all 7, and each failed its check; none needed an `at`. C27.1 and
  C27.2 were seen red on `632461b` again at the close, on Linux. Day 23's C23.2 break no longer
  bites on today's code but still replays at Day 23's close, so its entry was left as it was.
- **PRs:** 5: the plan change (#190), the spec (#191), Track 0 (#194),
  Track A (#198) and the close. No spec-change PR.
- **Defects:** 5 in the Notes.

  | Field | Count |
  | --- | --- |
  | found: auditor | 1 |
  | found: Track 0 | 1 |
  | found: close | 1 |
  | found: review | 2 |
  | cause: process | 4 |
  | cause: environment | 1 |

  D27.1: the spec did not carry D24.1's `--transcripts` hand-off; the plan-auditor caught it
  (#192) and the close applied it. D27.2 is the local `ruff` mode-bit failure again (same as
  D26.2). D27.3: the driver parked Track A twice (#195, #196) after its first session stopped
  with no PR. D27.4: the close first ticked C27.3–C27.6 with no `Evidence:` line, caught in
  the maintainer's review of #199, as was D27.5, Day 27's token cost summed from rounded rows.
  The blind relabel agreed on 3 of 3 stages, 1 of 3 causes and 2 of 3 `made:` tags;
  D27.3's cause and `made:` changed to the rater's, D27.1's cause was kept. Re-run with D27.4: 4 of 4
  stages, 3 of 4 causes, 4 of 4 `made:` tags; D27.1's cause kept again. Re-run with D27.5: 5 of 5,
  4 of 5, 5 of 5; D27.1's cause kept.
- **Human interventions:** the maintainer chose the day and the Track 0 hold test (#191), and
  closed the driver's park issues #192, #195 and #196 from Telegram; in review, asked for the
  missing `Evidence:` lines of C27.3–C27.6 (D27.4) and the Day 27 token cost (D27.5).
- **Hand-offs:** to the maintainer: the plan-auditor on Phase 17's end and the spec-auditor on
  Day 26 are still neither run nor waived; a `--data` under a file and the read commands with a
  `--data` file keep their lines, owned by no day. D24.1's `--transcripts` hand-off still
  stands. Phase 19 ends with this close: next is the plan-auditor on Phase 19 (CLAUDE.md, step
  6).
- **Tokens:** `docs/dashboard/token-usage.json`, refreshed at the close with `--transcripts
  /claude/projects`, holds 131 rows, from 2026-10-28 to 2026-12-20, $406.17. It tags 4 rows
  with Day 27 ($1.43 together), counted part-way through the close.
  Correction at Day 28's close: the refreshed file tags 5 rows with Day 27 ($5.17 together), the
  close's session and its defect-rater counted in full.

### Day 28: the read commands with a `--data` that is a file (Phase 20), closed in the closing PR

- **Delivered:** `bearing changelog`, `timeline`, `direction` and `page` with `--data FILE`,
  FILE a file that exists, print Day 27's "bearing: cannot open store at FILE: not a
  directory", exit 1 with an empty stdout, from a check for a file before their "no store at"
  checks; the file is left as it was and `page` writes no `--out` (#206, #207). `direction` and
  `page` still read the config first, pinned by Track 0's tests (#205). No contract, golden file
  or migration changed. `pytest -q`: 168 passed, 131 subtests passed.
- **Criteria:** 8 of 8 ticked: 4 `new` and 4 `hold`.
- **Breaks on purpose:** 11, all in `specs/breaks/day-28.json`: 5 in #202, 2 in #205, 1 in
  #206 and 3 in #207. The close replayed all 11, and each failed its check; none needed an
  `at`. C28.1–C28.4 were seen red again at the close, on Linux.
- **PRs:** 6: the plan change (#201), the spec (#202), Track 0 (#205), Track A (#206), Track B
  (#207) and the close. No spec-change PR.
- **Defects:** 4 in the Notes.

  | Field | Count |
  | --- | --- |
  | found: self | 3 |
  | found: Track 0 | 1 |
  | cause: process | 3 |
  | cause: environment | 1 |

  D28.1 and D28.2: Track 0's break runs went wrong twice before the third was recorded, a
  multi-line find on the CRLF tree and a local interpreter path in the manifest's command. D28.3
  is the local `ruff` mode-bit failure again (same as D27.2). D28.4: the close's first session
  committed the close and stopped with no push and no PR (park issue #208); a second session
  recovered the commit and opened the PR. The blind relabel agreed on 3 of 4 stages, 4 of 4
  causes and 4 of 4 `made:` tags; D28.4 moved from `found: close` to the rater's `self`.
- **Human interventions:** the maintainer chose the day and its shape (#202) and started the
  driver and closed its park issues #203 and #208 from Telegram.
- **Hand-offs:** to the maintainer: the plan-auditor on Phase 17's end and the spec-auditor on
  Day 26 are still neither run nor waived; a `--data` under a file and a `bearing.db` that is a
  directory keep their lines, owned by no day. D24.1's `--transcripts` hand-off still stands.
  Phase 20 ends with this close: next is the plan-auditor on Phase 20 (CLAUDE.md, step 6).
- **Tokens:** `docs/dashboard/token-usage.json`, refreshed at the close with `--transcripts
  /claude/projects`, holds 136 rows, from 2026-10-28 to 2026-12-21, $415.64. It tags 3 rows
  with Day 28 ($2.93 together), counted part-way through the close's second session.

## What is being measured

| Question | Evidence it will be judged on |
| --- | --- |
| What does a merged PR cost, by rung? | `docs/dashboard/token-usage.json`; at the Day 4 and Day 10 stops, `scripts/token-usage.py --compare --split`, and per-rung counts by hand from the merged branches (plan.md, "Measurement") |
| Where are defects found, and what causes them? | Each day's `Defect` lines (`found:`, `cause:`, `made:`), the dashboard's defect-tag table, and the blind relabel at each close |
| Can each criterion's check fail? | The `broken:` lines under the ticked criteria, `specs/breaks/day-NN.json`, and the post-merge evidence replay (`evidence.yml`) |
| Does the work stay reviewable? | The PR diff stays under 400 changed lines; uses of `Oversized:` so far: none |

**The name gap and name coverage were recounted after Day 12's close** (branch
`tooling/spec-drift-file-names`). Name coverage had stayed near 84% since Day 03 with every
planned name built: 36 of the 41 names it called missing were test files the specs cite by path
(`tests/test_config.py`), whose names no line of code holds, and 3 were Python's own errors the
specs cite for a failure. A file or folder named after a spec name now counts as that name in
the code, and Python's own names are not spec names. Every past point moved. At the last merge,
name coverage went from 84.2% to 99.2% (the 2 left, "DatabaseError" and "ruff_cache", are not in
Bearing's code), the gap from 40.7° to 33.6°, and its distance below chance from 4.4° to 6.9°.
The shapes did not change: the daily dips, and spec changes opening the gap while code tracks
close it.

## Retrospective
