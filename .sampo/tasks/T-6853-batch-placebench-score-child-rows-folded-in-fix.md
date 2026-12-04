---
id: T-6853
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/placebench.py, plugin/lib/sampo/louhi.py, plugin/tests/test_placebench.py, plugin/tests/test_louhi_models.py]
depends_on: []
source: discovered
created: 2026-11-26T01:51:53Z
updated: 2026-12-01T04:52:10Z
asked: derived
batch: [T-6478, T-6494]
inferred_deps: [T-5247]
inferred_why: T-5247: named in its request
base: 09b975139186c7c55d14483e01b680d3779a738f
base_tree: 9f811157ed2d4332a9519f2184c35e26d4f625b2
predict_minutes: 34
predict_attempts: 1
plan0_at: 2026-12-01T03:29:37Z
plan0_scope: [plugin/lib/sampo/placebench.py, plugin/lib/sampo/louhi.py, plugin/tests/test_placebench.py, plugin/tests/test_louhi_models.py]
builder_model: haiku
review_tree: dbd44f51162b
changes_asked: a64b1898affbbb1f7
changes_asked_at: 2026-12-01T03:43:13Z
changes_asked_tree: 98133037b39e
ptier: normal
ptier_why: claimed M; 5 files; 97 changed lines; no linked test for plugin/lib/sampo/louhi.py, plugin/lib/sampo/placebench.py
verified: strong
unproven: [docs]
builder_returned: 2026-12-01T03:52:12Z
returned_tip: 16119fd9fa0e8754cbee4ee37a527fb2861ea733
deferred_to: T-9217
deferred_tree: dbd44f51162b
reviewed_tip: af0b1667b86e6607d0a3a5ae462b0d29e5205383
accepted_tip: af0b1667b86e6607d0a3a5ae462b0d29e5205383
accepted_at: 1796097402.6
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-12-01T04:38:07Z
---
# Batch: Placebench score: child rows (folded_in…; FIX: louhi.adopt_models (louhi.py ~1524…
## Raw request
> T-6478: FIX: placebench score: child rows (folded_into) count as misses for both rule and model since no placer outputs child; leave them out of score or score them apart
> T-6494: FIX: louhi.adopt_models (louhi.py ~1524) takes a caller-supplied result, the same class as the placebench adopt fix in T-5247; make it read its own rows
## Interpretation
Reading 1: do T-6478, T-6494 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6853. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-6478: child rows (folded_into) are left out of the score for both the rule and the model, or scored apart, and never count as misses — verify with `python3 plugin/tests/run.py test_placebench -k ChildRowsScoredApart`
- [x] T-6494: louhi.adopt_models reads its own rows and ignores a caller-supplied result for the live decision — verify with `python3 plugin/tests/run.py test_louhi_models -k AdoptReadsOwnRows`
## Non-goals
## Approach (options → choice → why)
1. One lane, one pass, two members: a failing test for each, then the fix in placebench.score (T-6478) and louhi.adopt_models (T-6494). Fails if: the pass runs out after the placebench fix and louhi stays red; the two fixes touch separate files, so a partial pass is still mergeable. 2. Two lanes, one per member (placebench.py for T-6478, louhi.py for T-6494). Fails if: the second lane's gate waits on the first lane's merge because both run the same exam tests, which adds a land round for no gain. 3. Reuse what exists: placebench.adopt already reads its own rows through rows(p) and scores them itself, so copy that shape into louhi.adopt_models instead of the caller's res, and leave out child rows the same way placebench.score leaves them out for both sides. Likely outcome: the louhi live decision reads the same rows as the placebench one. Choice 3 (70%): it reuses the placebench fix already on trunk, so the louhi change is a mirror of working code with the same test shape. 4. Do less: fix only T-6478 and leave the louhi caller-supplied result. Likely outcome: adopt_models stays able to authorise a live model from a caller's result, the same hole T-5247 closed. 5. Do nothing: keep both planned. Likely outcome: the rule and the model keep scoring child rows as misses, which skews the live decision.
## Risks and rollback
placebench.score feeds the live decision for capture-place: leaving child rows out changes the hit rates and can flip a use between live and shadow. louhi.adopt_models writes decisions.md and the models state through models._set_state, so a reread of the rows that differs from the caller's result changes what is written. Rollback: git revert of the merge commit; no state is migrated, and a live use that flips back goes to shadow on the next adopt. Scope note: the scope is filled with the four files the change edits and their tests.
Blast radius (sampo graph blast): co-changes docs/map/files-lib-3.md, CHANGELOG.md, plugin/tests/test_louhi.py, plugin/tests/test_claude_gate.py, plugin/lib/sampo/models.py; past FIXes T-8282, T-8413.
## Execution prompt
## Steps
1. [x] T-6478: failing test in test_placebench that a folded child row is not a miss; then score in placebench.py skips or scores apart the child rows
2. [x] T-6494: failing test in test_louhi_models that adopt_models with a caller result that disagrees with the rows writes what the rows say; then louhi.adopt_models reads its rows (the placebench adopt shape) instead of res
## Resume here
## Docs impact
docs/map/files-lib-3.md placebench line names the child_* keys
## Verification evidence
- (ac 2) `timeout 600 python3 plugin/tests/run.py test_louhi_models -k AdoptReadsOwnRows 2>&1 | tail -40` → ✗ exit 1 · Ran 2 tests in 21.3s (1 jobs, 14 at a time; slowest: AdoptReadsOwnRows 0s; cpu 1.6 s; waited 17 s of 21 s wall for a slot (82%), 17 s summed over jobs) / FAILED (1 classes: test_louhi_models.AdoptReadsOwnRows) [ran] [tree b70bb49131b6] [world c30dcdb9a4] (2026-12-01T03:33:49Z)
- (step 1) `python3 plugin/tests/run.py test_placebench -k ChildRowsScoredApart` → exit 0 · Ran 2 tests in 5.8s (1 jobs, 14 at a time; slowest: ChildRowsScoredApart 0s; cpu 1.5 s) / OK [ran] [tree 98133037b39e] [world c30dcdb9a4] (2026-12-01T03:37:21Z)
- (step 2) `python3 plugin/tests/run.py test_louhi_models -k AdoptReadsOwnRows` → exit 0 · Ran 2 tests in 4.8s (1 jobs, 14 at a time; slowest: AdoptReadsOwnRows 1s; cpu 1.6 s) / OK [ran] [tree 98133037b39e] [world c30dcdb9a4] (2026-12-01T03:37:32Z)
- (ac 2) `timeout 110 python3 plugin/tests/run.py test_louhi_models -k AdoptReadsOwnRows 2>&1 | grep -E "^(FAIL|ERROR|OK|FAILED|Ran)|Error:" | head -20` → ✗ exit 1 · Ran 4 tests in 16.1s (1 jobs, 14 at a time; slowest: AdoptReadsOwnRows 1s; cpu 1.8 s; waited 10 s of 16 s wall for a slot (60%), 10 s summed over jobs) / FAILED (1 classes: test_louhi_models.AdoptReadsOwnRows) [ran] [tree 87931ca64863] [world c30dcdb9a4] (2026-12-01T03:43:50Z)
- (step 1) `python3 plugin/tests/run.py test_placebench -k ChildRowsScoredApart` → exit 0 · Ran 2 tests in 16.8s (1 jobs, 14 at a time; slowest: ChildRowsScoredApart 1s; cpu 1.6 s; waited 9 s of 17 s wall for a slot (55%), 9 s summed over jobs) / OK [ran] [tree 50be75b25774] [world c30dcdb9a4] (2026-12-01T03:47:35Z)
- (step 2) `python3 plugin/tests/run.py test_louhi_models -k AdoptReadsOwnRows` → exit 0 · Ran 4 tests in 17.0s (1 jobs, 14 at a time; slowest: AdoptReadsOwnRows 1s; cpu 1.7 s; waited 10 s of 17 s wall for a slot (59%), 10 s summed over jobs) / OK [ran] [tree 50be75b25774] [world c30dcdb9a4] (2026-12-01T03:47:55Z)
- (step 2) `python3 plugin/tests/run.py test_placebench test_louhi_models test_louhi -k test_adopt -k test_a_corrupt -k test_a_run_with` → exit 0 · Ran 9 tests in 7.5s (6 jobs, 14 at a time; slowest: Placebench.test_adopt_a_second_time_writes_nothing 1s, Placebench.test_adopt_keeps_shadow_when_the_model_does_not_beat_the_rule 1s, Placebench.test_adopt_reads_its_rows_from_the_ledger_not_a_caller 1s; cpu 3.7 s; left free slots to others: a priority run 1 s of 8 s wall) / OK [ran] [tree 50be75b25774] [world c30dcdb9a4] (2026-12-01T03:48:05Z)
- (audit intent) `reviewer pass on the diff` → intent ok; child-row test name fixed to what it asserts (adopt rates unchanged) [tree 50be75b25774] (2026-12-01T03:48:17Z)
- (audit edge) `reviewer pass on the diff` → torn bench line blocking demotion and silent unknown run both fixed test-first (AdoptReadsOwnRows); suite 89 OK + 8 cached [tree 50be75b25774] (2026-12-01T03:48:18Z)
- `python3 plugin/tests/run.py test_placebench test_louhi_models -k ChildRowsScoredApart -k AdoptReadsOwnRows` → ✗ exit 1 · Ran 6 tests in 12.4s (2 jobs, 14 at a time; slowest: AdoptReadsOwnRows 1s, ChildRowsScoredApart 0s; cpu 7.1 s) / FAILED (2 classes: test_louhi_models.AdoptReadsOwnRows, test_placebench.ChildRowsScoredApart) (start tree + this task's tests) [ran] [tree 50be75b25774] [world c30dcdb9a4] (2026-12-01T03:48:58Z)
- `python3 plugin/tests/run.py test_placebench test_louhi_models -k ChildRowsScoredApart -k AdoptReadsOwnRows` → exit 0 · Ran 6 tests in 5.1s (2 jobs, 14 at a time; slowest: AdoptReadsOwnRows 1s, ChildRowsScoredApart 0s; cpu 1.9 s) / OK [ran] [tree 50be75b25774] [world c30dcdb9a4] (2026-12-01T03:48:58Z)
- (ac 1) `python3 plugin/tests/run.py test_placebench -k ChildRowsScoredApart` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T03:47:35Z [ran] [tree 50be75b25774] [world c30dcdb9a4] (2026-12-01T03:49:15Z)
- (ac 2) `python3 plugin/tests/run.py test_louhi_models -k AdoptReadsOwnRows` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T03:47:55Z [ran] [tree 50be75b25774] [world c30dcdb9a4] (2026-12-01T03:49:15Z)
- (audit intent) `intent + edge reviewer pass; reviewer findings fixed test-first or captured (T-9211); tests: test_placebench, test_louhi_models, test_louhi green (89 OK + 8 cached)` → child-row test name matches its asserts [tree 50be75b25774] (2026-12-01T03:49:15Z)
- (audit edge) `intent + edge reviewer pass; reviewer findings fixed test-first or captured (T-9211); tests: test_placebench, test_louhi_models, test_louhi green (89 OK + 8 cached)` → torn bench line no longer blocks demotion; unknown run id raises [tree 50be75b25774] (2026-12-01T03:49:15Z)
- (ac 1) `python3 plugin/tests/run.py test_placebench -k ChildRowsScoredApart` → exit 0 · Ran 2 tests in 4.7s (1 jobs, 14 at a time; slowest: ChildRowsScoredApart 0s; cpu 1.6 s) / OK [ran] [tree f3a543abd7833302e18ea7d3950b658bd999e919] [world c30dcdb9a4] (2026-12-01T03:52:30Z)
- (ac 2) `python3 plugin/tests/run.py test_louhi_models -k AdoptReadsOwnRows` → exit 0 · Ran 4 tests in 4.6s (1 jobs, 14 at a time; slowest: AdoptReadsOwnRows 1s; cpu 1.7 s) / OK [ran] [tree f3a543abd7833302e18ea7d3950b658bd999e919] [world c30dcdb9a4] (2026-12-01T03:52:30Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree f3a543abd783] (2026-12-01T03:55:07Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree f3a543abd783] (2026-12-01T03:55:07Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree dbd44f51162b] (2026-12-01T03:56:36Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree dbd44f51162b] (2026-12-01T03:56:37Z)
- (audit edge) `fm audit run (findings deferred to T-9217)` → ok [tree dbd44f51162b] (2026-12-01T03:56:37Z)
## Log
- 2026-11-26T01:51:53Z created
- 2026-12-01T03:25:59Z set scope=['plugin/lib/sampo/placebench.py', 'plugin/lib/sampo/louhi.py', 'plugin/tests/test_placebench.py', 'plugin/tests/test_louhi_models.py']
- 2026-12-01T03:29:33Z lane: ~/.claude/foreman.lanes/T-6853 on foreman/T-6853
- 2026-12-01T03:29:37Z focused
- 2026-12-01T03:29:37Z predicted from its closes: 34 min, 1 attempt(s)
- 2026-12-01T03:30:01Z focused
- 2026-12-01T03:44:25Z scope: docs/map/files-lib-3.md (placebench line) — the map must name the child_* keys score() now returns (docs impact)
- 2026-12-01T03:49:46Z done
- 2026-12-01T03:50:13Z committed 525dc122ad (6 files)
- 2026-12-01T03:52:12Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T04:38:07Z merged foreman/T-6853 in merge train
- 2026-12-01T04:52:10Z lane removed: ~/.claude/foreman.lanes/T-6853
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6725 [FIX M, done, 3 steps] Batch: FIX: sampo lease drop with no arguments…; Sampo lease drop with no arguments drop…; Sampo lease drop <paths> pri… — lesson: A drop's…
- T-8312 [FIX M, active, 3 steps] Batch: place.py drops the model answer on the …; Bench swe: T-3775 item 2 (matplotlib P2…; Bench swe: git add -u drops … — lesson: A test…
- T-6627 [SECURITY S, done, 2 steps] Batch: Guard: write classification never treat…; Guard: _EVAL_WORD (fmguard ~834) misses…
- decision 2026-11-27: [costly] Parked T-6598 at a one-way, ambiguous step: T-3708: Never disable a useful capability outright (`rm`, `mv`, `git clean`, `truncate`, `dd`,…
- similar finished tasks took 2–3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_bench.py, plugin/tests/test_core.py, plugin/tests/test_louhi.py, plugin/tests/test_mint.py, plugin/tests/test_placebench.py, plugin/tests/te…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/louhi.py, plugin/lib/sampo/placebench.py, plugin/tests/test_louhi_models.py, plugin/tests/test_placebench.py; re-ground the plan against them before editing
## Why not caught
test_adopt_reads_its_rows_from_the_ledger_not_a_caller covered only the ledger read path; no test had a torn bench line or a child-only row set
## Lessons
- A bench reader must skip a torn line, not drop the whole file; and a child row is a scored-apart case, never a miss
## Files touched
- plugin/tests/test_placebench.py
- plugin/tests/test_louhi_models.py
- plugin/lib/sampo/placebench.py
- plugin/lib/sampo/louhi.py
- docs/map/files-lib-3.md
