---
id: T-3960
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/drill.py, plugin/tests/test_drill.py]
depends_on: []
source: discovered
created: 2026-11-08T17:35:33Z
updated: 2026-11-09T10:05:53Z
builder_model: sonnet
base: afbe9beafb221f7fbfaa7fde819392fc2684ac0b
base_tree: 946b8d1a88a331784fd2f677f7129e5ab590ff7b
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-08T18:34:44Z
plan0_scope: [plugin/lib/sampo/drill.py, plugin/tests/test_drill.py]
builder_returned: 2026-11-08T18:58:26Z
inferred_deps: [T-3811]
inferred_why: T-3811: named in its request
lane_stop: merged 2026-11-09T03:46:12Z
lane_verified: da8b5aeec72cc2be95ff7218548701986b9d559b
verified: strong
---
# drill.py writes briefs with write_atomic, and a test forbids direct brief writes
## Raw request
> drill.py writes brief files in place (open(..., 'w')), which bypasses the live page's tasks-folder mtime gate (T-3811): use core.write_atomic like every other brief writer, and a test that no brief writer opens a brief for 'w' directly
## Interpretation
S: drill.py lines ~146 and ~162 open a brief with open(brief, 'w'), bypassing the tasks-folder mtime gate (T-3811); use c.write_atomic as the other brief writers do.
## Assumptions (confidence)
## Acceptance criteria
- [x] no sampo module opens a brief path for writing directly (scan of plugin/lib/sampo/*.py for open(brief...'w')) — verify with `python3 plugin/tests/run.py test_drill`
- [x] the drill still plants its dropped-class and broken-lane faults — verify with `python3 plugin/tests/run.py test_drill`
## Non-goals
The non-brief fault writes in drill.py (state files, README) stay in place; they are not briefs.
## Approach (options → choice → why)
1) do less: fix the two drill writes only. fails if: another writer reintroduces it unseen. 2) use what exists: c.write_atomic (core.py ~1511, mkdir plus temp file plus replace) and a scan test. fails if: the regex misses a differently named path variable. 3) full: ban open(...,'w') in lib by a gate. fails if: it flags the many non-brief writes. Choice 2 (90%): the request asks for exactly the fix and the test.
## Risks and rollback
## Execution prompt
Files: plugin/lib/sampo/drill.py (the 'dropped class' and 'broken lane' branches of the fault planter), plugin/tests/test_drill.py. Write the scan test first (regex over the lib files, with a short allow list if a real exception appears). Then swap each with open(brief, 'w') for c.write_atomic(brief, new_text); c is already imported in drill.py.
## Steps
1. [x] Red first in plugin/tests/test_drill.py: a test that reads every plugin/lib/sampo/*.py and fails on a regex match of open( with a brief-named first argument (brief, bpath, brief_path) and mode w; red now on drill.py
2. [x] plugin/lib/sampo/drill.py: replace the two with-open-w blocks (dropped class ~146, broken lane ~162) with c.write_atomic(brief, text-transformed); then run test_drill
## Resume here
## Docs impact
none: internal
## Verification evidence
- (step 2) `python3 plugin/tests/run.py test_drill` → exit 0 · Ran 15 tests in 88.6s (5 jobs, 16 at a time; slowest: Drill 14s, RestoreDrill 2s, StateErrors 1s; cpu 17.5 s) / OK [ran] [tree 70208951c7cd] [world 3c28630d6b] (2026-11-08T18:36:33Z)
- (audit self) `read the diff: drill._plant's two brief writes (dropped class T-0003, broken lane T-0002) now c.write_atomic with the same text transforms; BriefWrites scans plugin/lib/sampo/*.py for open(brief|bpath|brief_path…, 'w'); test_drill 15 green per builder` → no issues [tree 70208951c7cd] (2026-11-08T18:39:10Z)
- `python3 plugin/tests/run.py test_drill` → ✗ exit 1 · Ran 15 tests in 20.4s (5 jobs, 16 at a time; slowest: Drill 10s, RestoreDrill 1s, StateErrors 1s; cpu 16.8 s) / FAILED (1 classes: test_drill.BriefWrites) (start tree + this task's tests) [ran] [tree 7ab6d3b26a0c] [world 3c28630d6b] (2026-11-09T09:56:15Z)
- `python3 plugin/tests/run.py test_drill` → exit 0 · Ran 14 tests in 13.7s (9 jobs, 16 at a time; slowest: Drill.test_a_dropped_ledger_class_passes_a_reader_that_names_it_and_fails_one_that_prints_a_zero 3s, Drill.test_every_kind_at_once_still_passes 2s [ran] [tree 7ab6d3b26a0c] [world 3c28630d6b] (2026-11-09T09:56:15Z)
- (ac 1) `python3 plugin/tests/run.py test_drill` → exit 0 · Ran 8 tests in 33.1s (8 jobs, 16 at a time; slowest: Drill.test_a_dropped_ledger_class_passes_a_reader_that_names_it_and_fails_one_that_prints_a_zero 4s, Drill.test_every_kind_at_once_still_passes 2s, [ran] [tree 057f9295ed83] [world 3c28630d6b] (2026-11-09T10:04:59Z)
- (ac 2) `python3 plugin/tests/run.py test_drill` → exit 0 · Ran 8 tests in 33.1s (8 jobs, 16 at a time; slowest: Drill.test_a_dropped_ledger_class_passes_a_reader_that_names_it_and_fails_one_that_prints_a_zero 4s, Drill.test_every_kind_at_once_still_passes 2s, [ran] [tree 057f9295ed83] [world 3c28630d6b] (2026-11-09T10:04:59Z)
- (step 1) `python3 plugin/tests/run.py test_drill` → exit 0 · Ran 8 tests in 33.1s (8 jobs, 16 at a time; slowest: Drill.test_a_dropped_ledger_class_passes_a_reader_that_names_it_and_fails_one_that_prints_a_zero 4s, Drill.test_every_kind_at_once_still_passes 2s, [ran] [tree 057f9295ed83] [world 3c28630d6b] (2026-11-09T10:04:59Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 96b7e293a)` → as recorded before the merge, after lane tip 96b7e293a [tree 057f9295ed83] (2026-11-09T10:04:59Z)
## Log
- 2026-11-08T17:35:33Z created
- 2026-11-08T18:26:03Z planned from capture
- 2026-11-08T18:34:14Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3960.builder.md
- 2026-11-08T18:34:44Z focused
- 2026-11-08T18:34:44Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-08T18:38:46Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-09T03:46:12Z merged worktree-agent-a9f8285f7e371abf5 in merge train
- 2026-11-09T03:46:22Z land: close refused: T-3960 not finished, nothing ran:; no red→green proof: sampo task prove T-3960 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3960 --run "<test cmd>", both times), or say why there is none (sampo task set T-3960 --section "Regression test" --text "none: <why>"); audit missing: adversary … @ b60ca5636d50 96b7e293a
- 2026-11-09T03:58:01Z verified: the full suite is green on 980336296, which contains da8b5aeec
- 2026-11-09T10:05:43Z done
- 2026-11-09T10:05:49Z committed 44bd60fc5 (1 file)
- 2026-11-09T10:05:53Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a9f8285f7e371abf5
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2766 [FEATURE M, done, 3 steps] sampo's verbs, SAMPO_* env and the Sampo-Task trailer (T-2742 step 2): smith, rune, moons, louhi, underworld and ward run silently as t…
- T-3565 [PERFORMANCE M, done, 5 steps] risk.json and genesis-step.json thrash between lane and main processes: risk._counts… — lesson: A cache file in shared state must k…
- T-3247 [FEATURE M, done, 5 steps] README figures (T-3245 part 1): demo/readme_figures.py draws every README table and four real-data charts as light and dark SVGs in Sam…
- decision 2026-11-03: [outward] [cites: user steer 2026-11-03: picked 1 Kirjokansi, then 'I like both 1 and 2'] Sampo's look is Kirjokansi fused with Ilmarinen's forge: t…
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_core.py, plugin/tests/test_drill.py
## Close fields
CHANGELOG: The drill writes the briefs it plants through write_atomic, and a test fails if any sampo module opens a brief for writing directly (T-3960)
TITLE: drill.py writes briefs with write_atomic; a test forbids direct brief writes (T-3960)
LESSON: When a gate depends on how files are written (the mtime gate), pair the fix with a scan test over every writer.
NUMBERS: none: a correctness fix
DOCS: none: internal
## Measurements
none: a correctness fix
## Lessons
- When a gate depends on how files are written (the mtime gate), pair the fix with a scan test over every writer.
## Files touched
- plugin/tests/test_drill.py
- plugin/lib/sampo/drill.py
