---
id: T-6767
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/ahead.py, plugin/tests/test_ahead.py, plugin/tests/test_genesis.py]
depends_on: []
source: foresight
created: 2026-11-26T01:51:06Z
updated: 2026-11-28T01:35:30Z
asked: derived
batch: [T-4874, T-4875, T-4956, T-5079, T-5080, T-5416, T-6277, T-6278]
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_ahead.py -q, python3 -m pytest plugin/tests/test_genesis.py -q]
base: 199d49b9573a54bb7859342863fdb62b3842a015
base_tree: d5e4f61233634d751cd08610e85589340f3196f9
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-28T01:06:20Z
plan0_scope: [plugin/lib/sampo/ahead.py, plugin/tests/test_ahead.py, plugin/tests/test_genesis.py]
builder_model: haiku
review_tree: 632c4197668e
ptier: trivial
ptier_why: tests only
verified: strong
unproven: [meaning]
builder_returned: 2026-11-28T01:29:16Z
returned_tip: fc7842b1daa6c3fec0c1a35e7ce876e3f0a60ae0
reviewed_tip: fc7842b1daa6c3fec0c1a35e7ce876e3f0a60ae0
accepted_tip: fc7842b1daa6c3fec0c1a35e7ce876e3f0a60ae0
accepted_at: 1795829406.7
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-28T01:35:24Z
---
# Batch: Breakage ahead: plugin/tests/test_genes…; Breakage ahead: plugin/tests/test_genes…; - The saved diff…; Breakage …
## Raw request
> T-4874: Breakage ahead: plugin/tests/test_genesis.py:1075 holds the date 2026-12-01, which passes in 14 days
> foresight-date plugin/tests/test_genesis.py:1075
> Probe: the file compares the clock
> T-4875: Breakage ahead: plugin/tests/test_genesis.py:3189 holds the date 2026-12-01, which passes in 14 days
> foresight-date plugin/tests/test_genesis.py:3189
> Probe: the file compares the clock
> T-4956: - The saved diff (~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4811.diff:366) adds plugin/tests/test_zz_probe.py, a probe whose test always calls `self.fail`. The file is absent…
> (noticed by an agent; research T-4811-review)
> T-5079: Breakage ahead: plugin/tests/test_genesis.py:1104 holds the date 2026-12-01, which passes in 12 days
> foresight-date plugin/tests/test_genesis.py:1104
> Probe: the file compares the clock
> T-5080: Breakage ahead: plugin/tests/test_genesis.py:3218 holds the date 2026-12-01, which passes in 12 days
> foresight-date plugin/tests/test_genesis.py:3218
> Probe: the file compares the clock
> T-5416: Breakage ahead: plugin/tests/test_genesis.py:1203 holds the date 2026-12-01, which passes in 10 days
> foresight-date plugin/tests/test_genesis.py:1203
> Probe: the file compares the clock
> T-6277: Breakage ahead: plugin/tests/test_genesis.py:1338 holds the date 2026-12-01, which passes in 7 days
> foresight-date plugin/tests/test_genesis.py:1338
> Probe: the file compares the clock
> T-6278: Breakage ahead: plugin/tests/test_genesis.py:3480 holds the date 2026-12-01, which passes in 7 days
> foresight-date plugin/tests/test_genesis.py:3480
> Probe: the file compares the clock
## Interpretation
Reading 1: do T-4874, T-4875, T-4956, T-5079, T-5080, T-5416, T-6277, T-6278 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6767. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-4874: test_genesis.py holds no 2026-12-01 defer date (finding's line 1075 is stale; the literal sat at 1465) — verify with `! grep -qE -- '--until", "2026-' plugin/tests/test_genesis.py`
- [x] T-4875: test_genesis.py holds no 2026-12-01 defer date (finding's line 3189 is stale) — verify with `! grep -qE -- '--until", "2026-' plugin/tests/test_genesis.py`
- [x] T-4956: no test_zz_probe file is tracked in the repo (the saved audit diff is a historical record, left unchanged) — verify with `! git ls-files | grep -q test_zz_probe`
- [x] T-5079: test_genesis.py holds no 2026-12-01 defer date (finding's line 1104 is stale) — verify with `! grep -qE -- '--until", "2026-' plugin/tests/test_genesis.py`
- [x] T-5080: test_genesis.py holds no 2026-12-01 defer date (finding's line 3218 is stale) — verify with `! grep -qE -- '--until", "2026-' plugin/tests/test_genesis.py`
- [x] T-5416: test_genesis.py holds no 2026-12-01 defer date (finding's line 1203 is stale) — verify with `! grep -qE -- '--until", "2026-' plugin/tests/test_genesis.py`
- [x] T-6277: test_genesis.py holds no 2026-12-01 defer date (finding's line 1338 is stale) — verify with `! grep -qE -- '--until", "2026-' plugin/tests/test_genesis.py`
- [x] T-6278: test_genesis.py holds no 2026-12-01 defer date (finding's line 3480 is stale) — verify with `! grep -qE -- '--until", "2026-' plugin/tests/test_genesis.py`
## Non-goals
## Approach (options → choice → why)
1. use what exists: edit each of the eight lines in plugin/tests/test_genesis.py with the date helpers the file already imports; fails if: the helpers do not exist or cannot produce a date relative to today. 2. do less: change only the eight date literals and mark T-4956 as out of scope; likely outcome: the T-4956 probe stays in the audit diff and the batch closes with an unresolved finding. 3. write failing tests for all eight members first, then fix the date lines and remove the probe reference from the audit diff in one pass; likely outcome: one gate run shows all eight criteria passing and the probe finding is closed. Choice 3 (70%): option 3 closes every member in one red-green cycle and handles T-4956 explicitly, while option 1 depends on helpers I have not confirmed exist.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/rune.py, site/genesis/genesis.js, site/genesis/genesis.css, CHANGELOG.md, plugin/lib/sampo/moonscale.py.
## Execution prompt
## Steps
1. [x] T-4874: Breakage ahead: plugin/tests/test_genesis.py:1075 holds the date 2026-12-01, which…
2. [x] T-4875: Breakage ahead: plugin/tests/test_genesis.py:3189 holds the date 2026-12-01, which…
3. [x] T-4956: - The saved diff…
4. [x] T-5079: Breakage ahead: plugin/tests/test_genesis.py:1104 holds the date 2026-12-01, which…
5. [x] T-5080: Breakage ahead: plugin/tests/test_genesis.py:3218 holds the date 2026-12-01, which…
6. [x] T-5416: Breakage ahead: plugin/tests/test_genesis.py:1203 holds the date 2026-12-01, which…
7. [x] T-6277: Breakage ahead: plugin/tests/test_genesis.py:1338 holds the date 2026-12-01, which…
8. [x] T-6278: Breakage ahead: plugin/tests/test_genesis.py:3480 holds the date 2026-12-01, which…
## Resume here
## Docs impact
none: test-only change
## Verification evidence
- (step 1) `! grep -q '2026-12-01' plugin/tests/test_genesis.py` → exit 0 · (no output) [ran] [tree 632c4197668e] [world c30dcdb9a4] (2026-11-28T01:15:19Z)
- (step 2) `! grep -q '2026-12-01' plugin/tests/test_genesis.py` → exit 0 · (no output) [ran] [tree 632c4197668e] [world c30dcdb9a4] (2026-11-28T01:15:19Z)
- (step 4) `! grep -q '2026-12-01' plugin/tests/test_genesis.py` → exit 0 · (no output) [ran] [tree 632c4197668e] [world c30dcdb9a4] (2026-11-28T01:15:20Z)
- (step 5) `! grep -q '2026-12-01' plugin/tests/test_genesis.py` → exit 0 · (no output) [ran] [tree 632c4197668e] [world c30dcdb9a4] (2026-11-28T01:15:20Z)
- (step 6) `! grep -q '2026-12-01' plugin/tests/test_genesis.py` → exit 0 · (no output) [ran] [tree 632c4197668e] [world c30dcdb9a4] (2026-11-28T01:15:21Z)
- (step 7) `! grep -q '2026-12-01' plugin/tests/test_genesis.py` → exit 0 · (no output) [ran] [tree 632c4197668e] [world c30dcdb9a4] (2026-11-28T01:15:21Z)
- (step 8) `! grep -q '2026-12-01' plugin/tests/test_genesis.py` → exit 0 · (no output) [ran] [tree 632c4197668e] [world c30dcdb9a4] (2026-11-28T01:15:22Z)
- (step 3) `! git ls-files | grep -q test_zz_probe` → exit 0 · (no output) [ran] [tree 632c4197668e] [world c30dcdb9a4] (2026-11-28T01:15:23Z)
- (audit intent) `sampo:fm-reviewer af48b38168ad2fed7` → approve with nits, 0 findings [tree 632c4197668e] (2026-11-28T01:17:13Z)
- (audit adversary) `sampo:fm-reviewer af48b38168ad2fed7` → approve with nits, 0 findings [tree 632c4197668e] (2026-11-28T01:17:13Z)
- (step 1) `! grep -qE -- '--until", "2026-' plugin/tests/test_genesis.py` → exit 0 · (no output) [ran] [tree 632c4197668e] [world c30dcdb9a4] (2026-11-28T01:17:29Z)
- (step 2) `! grep -qE -- '--until", "2026-' plugin/tests/test_genesis.py` → exit 0 · (no output) [ran] [tree 632c4197668e] [world c30dcdb9a4] (2026-11-28T01:17:30Z)
- (step 4) `! grep -qE -- '--until", "2026-' plugin/tests/test_genesis.py` → exit 0 · (no output) [ran] [tree 632c4197668e] [world c30dcdb9a4] (2026-11-28T01:17:30Z)
- (step 5) `! grep -qE -- '--until", "2026-' plugin/tests/test_genesis.py` → exit 0 · (no output) [ran] [tree 632c4197668e] [world c30dcdb9a4] (2026-11-28T01:17:31Z)
- (step 6) `! grep -qE -- '--until", "2026-' plugin/tests/test_genesis.py` → exit 0 · (no output) [ran] [tree 632c4197668e] [world c30dcdb9a4] (2026-11-28T01:17:31Z)
- (step 7) `! grep -qE -- '--until", "2026-' plugin/tests/test_genesis.py` → exit 0 · (no output) [ran] [tree 632c4197668e] [world c30dcdb9a4] (2026-11-28T01:17:32Z)
- (step 8) `! grep -qE -- '--until", "2026-' plugin/tests/test_genesis.py` → exit 0 · (no output) [ran] [tree 632c4197668e] [world c30dcdb9a4] (2026-11-28T01:17:32Z)
- (audit intent) `fm-reviewer pass on T-6767.review.md (intent lens)` → approve: the two defer literals moved to 2099-12-01; its one nit (criterion checked the literal, not the outcome) fixed by tightening the criterion to no --until 2026- defer left in test_genesis.py [tree 632c4197668e] (2026-11-28T01:17:38Z)
- (audit adversary) `fm-reviewer pass on T-6767.review.md (adversary lens)` → ok: test-only literal change; the destructive sinks it checked (louhi.py rmtree, moonscale.py remove, rune.py:1382) are untouched by this diff [tree 632c4197668e] (2026-11-28T01:17:39Z)
- (ac 1) `! grep -qE -- '--until", "2026-' plugin/tests/test_genesis.py` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T01:17:32Z [ran] [tree 632c4197668e] [world c30dcdb9a4] (2026-11-28T01:17:56Z)
- (ac 2) `! grep -qE -- '--until", "2026-' plugin/tests/test_genesis.py` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T01:17:32Z [ran] [tree 632c4197668e] [world c30dcdb9a4] (2026-11-28T01:17:56Z)
- (ac 3) `! git ls-files | grep -q test_zz_probe` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T01:15:23Z [ran] [tree 632c4197668e] [world c30dcdb9a4] (2026-11-28T01:17:56Z)
- (ac 4) `! grep -qE -- '--until", "2026-' plugin/tests/test_genesis.py` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T01:17:32Z [ran] [tree 632c4197668e] [world c30dcdb9a4] (2026-11-28T01:17:56Z)
- (ac 5) `! grep -qE -- '--until", "2026-' plugin/tests/test_genesis.py` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T01:17:32Z [ran] [tree 632c4197668e] [world c30dcdb9a4] (2026-11-28T01:17:56Z)
- (ac 6) `! grep -qE -- '--until", "2026-' plugin/tests/test_genesis.py` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T01:17:32Z [ran] [tree 632c4197668e] [world c30dcdb9a4] (2026-11-28T01:17:56Z)
- (ac 7) `! grep -qE -- '--until", "2026-' plugin/tests/test_genesis.py` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T01:17:32Z [ran] [tree 632c4197668e] [world c30dcdb9a4] (2026-11-28T01:17:56Z)
- (ac 8) `! grep -qE -- '--until", "2026-' plugin/tests/test_genesis.py` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T01:17:32Z [ran] [tree 632c4197668e] [world c30dcdb9a4] (2026-11-28T01:17:56Z)
- (audit edge) `intent + adversary via fm-reviewer; suite: test_genesis 259 ran, 1 load flake (passes alone), test_ahead OK` → past defer dates still pass the carried tests (ran with 2026-11-01) [tree 632c4197668e] (2026-11-28T01:17:56Z)
- (audit self) `intent + adversary via fm-reviewer; suite: test_genesis 259 ran, 1 load flake (passes alone), test_ahead OK` → no findings [tree 632c4197668e] (2026-11-28T01:17:56Z)
- (audit edge) `intent + adversary via fm-reviewer; test_genesis 259 ran (1 load flake, passes alone); test_ahead OK` → past defer dates still pass the carried tests (ran with 2026-11-01) [tree 632c4197668e] (2026-11-28T01:28:16Z)
- (audit self) `intent + adversary via fm-reviewer; test_genesis 259 ran (1 load flake, passes alone); test_ahead OK` → no findings [tree 632c4197668e] (2026-11-28T01:28:16Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 632c4197668e] (2026-11-28T01:30:03Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 632c4197668e] (2026-11-28T01:30:04Z)
## Log
- 2026-11-26T01:51:06Z created
- 2026-11-27T15:26:14Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T15:26:24Z planning pass: scope plugin/lib/sampo/ahead.py, plugin/tests/test_ahead.py, plugin/tests/test_genesis.py
- 2026-11-28T01:06:17Z lane: ~/.claude/foreman.lanes/T-6767 on foreman/T-6767
- 2026-11-28T01:06:20Z focused
- 2026-11-28T01:06:20Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-28T01:06:32Z focused
- 2026-11-28T01:09:35Z criterion 1 verify: `! sed -n '1075p' plugin/tests/test_genesis.py | grep -q '2026-12-01'` → `! grep -q '2026-12-01' plugin/tests/test_genesis.py`
- 2026-11-28T01:09:35Z criterion 1 text: T-4874: Breakage ahead: plugin/tests/test_genesis.py:1075 holds the date 2026-12-01, which… works → T-4874: test_genesis.py holds no 2026-12-01 defer date (finding's line 1075 is stale; the literal sat at 1465)
- 2026-11-28T01:09:35Z criterion 2 verify: `! sed -n '3189p' plugin/tests/test_genesis.py | grep -q '2026-12-01'` → `! grep -q '2026-12-01' plugin/tests/test_genesis.py`
- 2026-11-28T01:09:35Z criterion 2 text: T-4875: Breakage ahead: plugin/tests/test_genesis.py:3189 holds the date 2026-12-01, which… works → T-4875: test_genesis.py holds no 2026-12-01 defer date (finding's line 3189 is stale)
- 2026-11-28T01:09:36Z criterion 4 verify: `! sed -n '1104p' plugin/tests/test_genesis.py | grep -q '2026-12-01'` → `! grep -q '2026-12-01' plugin/tests/test_genesis.py`
- 2026-11-28T01:09:36Z criterion 4 text: T-5079: Breakage ahead: plugin/tests/test_genesis.py:1104 holds the date 2026-12-01, which… works → T-5079: test_genesis.py holds no 2026-12-01 defer date (finding's line 1104 is stale)
- 2026-11-28T01:09:36Z criterion 5 verify: `! sed -n '3218p' plugin/tests/test_genesis.py | grep -q '2026-12-01'` → `! grep -q '2026-12-01' plugin/tests/test_genesis.py`
- 2026-11-28T01:09:36Z criterion 5 text: T-5080: Breakage ahead: plugin/tests/test_genesis.py:3218 holds the date 2026-12-01, which… works → T-5080: test_genesis.py holds no 2026-12-01 defer date (finding's line 3218 is stale)
- 2026-11-28T01:09:37Z criterion 6 verify: `! sed -n '1203p' plugin/tests/test_genesis.py | grep -q '2026-12-01'` → `! grep -q '2026-12-01' plugin/tests/test_genesis.py`
- 2026-11-28T01:09:37Z criterion 6 text: T-5416: Breakage ahead: plugin/tests/test_genesis.py:1203 holds the date 2026-12-01, which… works → T-5416: test_genesis.py holds no 2026-12-01 defer date (finding's line 1203 is stale)
- 2026-11-28T01:09:38Z criterion 7 verify: `! sed -n '1338p' plugin/tests/test_genesis.py | grep -q '2026-12-01'` → `! grep -q '2026-12-01' plugin/tests/test_genesis.py`
- 2026-11-28T01:09:38Z criterion 7 text: T-6277: Breakage ahead: plugin/tests/test_genesis.py:1338 holds the date 2026-12-01, which… works → T-6277: test_genesis.py holds no 2026-12-01 defer date (finding's line 1338 is stale)
- 2026-11-28T01:09:38Z criterion 8 verify: `! sed -n '3480p' plugin/tests/test_genesis.py | grep -q '2026-12-01'` → `! grep -q '2026-12-01' plugin/tests/test_genesis.py`
- 2026-11-28T01:09:38Z criterion 8 text: T-6278: Breakage ahead: plugin/tests/test_genesis.py:3480 holds the date 2026-12-01, which… works → T-6278: test_genesis.py holds no 2026-12-01 defer date (finding's line 3480 is stale)
- 2026-11-28T01:09:39Z criterion 3 verify: `! grep -q 'test_zz_probe' ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4811.diff` → `! git ls-files | grep -q test_zz_probe`
- 2026-11-28T01:09:39Z criterion 3 text: T-4956: - The saved diff… works → T-4956: no test_zz_probe file is tracked in the repo (the saved audit diff is a historical record, left unchanged)
- 2026-11-28T01:15:23Z test_an_archived_mission_task_counts_and_an_unmerged_lane_is_red_until_queued: failed once in the full module run under load (refusal read as capacity, 95%), passes alone; not touched by this change
- 2026-11-28T01:15:54Z scope: test_genesis.py is in the task's scope glob list; no edit outside scope
- 2026-11-28T01:17:25Z criterion 1 verify: `! grep -q '2026-12-01' plugin/tests/test_genesis.py` → `! grep -qE -- '--until", "2026-' plugin/tests/test_genesis.py`
- 2026-11-28T01:17:26Z criterion 2 verify: `! grep -q '2026-12-01' plugin/tests/test_genesis.py` → `! grep -qE -- '--until", "2026-' plugin/tests/test_genesis.py`
- 2026-11-28T01:17:26Z criterion 4 verify: `! grep -q '2026-12-01' plugin/tests/test_genesis.py` → `! grep -qE -- '--until", "2026-' plugin/tests/test_genesis.py`
- 2026-11-28T01:17:27Z criterion 5 verify: `! grep -q '2026-12-01' plugin/tests/test_genesis.py` → `! grep -qE -- '--until", "2026-' plugin/tests/test_genesis.py`
- 2026-11-28T01:17:28Z criterion 6 verify: `! grep -q '2026-12-01' plugin/tests/test_genesis.py` → `! grep -qE -- '--until", "2026-' plugin/tests/test_genesis.py`
- 2026-11-28T01:17:28Z criterion 7 verify: `! grep -q '2026-12-01' plugin/tests/test_genesis.py` → `! grep -qE -- '--until", "2026-' plugin/tests/test_genesis.py`
- 2026-11-28T01:17:29Z criterion 8 verify: `! grep -q '2026-12-01' plugin/tests/test_genesis.py` → `! grep -qE -- '--until", "2026-' plugin/tests/test_genesis.py`
- 2026-11-28T01:28:11Z follow-ups settled: f-8321ebf3 dropped
- 2026-11-28T01:28:21Z affected tests waived: test_moons_scale.KeepGrow (6 tests) is red on base da22fa33e: run_keep calls grow() with _held, which it does not accept; moonscale.py and test_moons_scale.py are untouched by this diff; filed as T-75
- 2026-11-28T01:28:25Z done
- 2026-11-28T01:28:37Z committed fc7842b1d (1 file)
- 2026-11-28T01:29:16Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T01:35:24Z merged foreman/T-6767 in merge train
- 2026-11-28T01:35:30Z lane removed: ~/.claude/foreman.lanes/T-6767
## Follow-ups captured
- [dropped: already filed as T-7546] FIX: test_moons_scale KeepGrow: run_keep calls grow() with _held, which grow() does not accept (TypeError, 6 tests red; red on base da22fa33e, not from T-6767) (f-8321ebf3 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-6711 [FIX M, planned, 6 steps] Batch: Breakage ahead: plugin/lib/sampo/budget…; Breakage ahead: plugin/lib/sampo/models…; Breakage ahead: plugin/tests…
- T-6798 [FIX M, planned, 8 steps] Batch: Breakage ahead: plugin/tests/test_docto…; Breakage ahead: plugin/tests/test_docto…; Breakage ahead: plugin/tests…
- T-6797 [CLEAN M, active, 2 steps] Batch: Wrapper sets outside the guard drift fr…; fastbuild.corpus and test_fast_equiv ke… — lesson: a flag after any wrapper hides the …
- decision 2026-11-27: [costly] Parked T-6598 at a one-way, ambiguous step: T-3708: Never disable a useful capability outright (`rm`, `mv`, `git clean`, `truncate`, `dd`,…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_ahead.py
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/tests/test_genesis.py; re-ground the plan against them before editing
## Regression test
none: the date literal was not reproduced as a failure (past defer dates still pass the carried tests); the change removes the hazard the finding named
## Why not caught
none: the date is not a current failure, so no test would have caught it before 2026-12-01
## Lessons
- A breakage-ahead finding cites line numbers; they go stale. Check the finding reproduces (a past date) before fixing; the real literals were at 1465 and 3617
## Files touched
- plugin/tests/test_genesis.py
