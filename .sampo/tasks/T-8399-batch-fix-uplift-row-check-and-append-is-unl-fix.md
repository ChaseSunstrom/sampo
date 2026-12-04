---
id: T-8399
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/fmgenesis.py, plugin/lib/sampo/louhi.py, plugin/tests/test_genesis.py, plugin/tests/test_louhi_loop.py, plugin/lib/sampo/rune.py, plugin/lib/sampo/rebound.py, plugin/tests/test_rebound.py, plugin/lib/sampo/callcards.py]
depends_on: []
source: discovered
created: 2026-11-29T23:27:30Z
updated: 2026-12-03T15:02:54Z
asked: derived
batch: [T-7201, T-7202, T-7215, T-7391, T-7392, T-7394, T-8080, T-8081]
plan_verify: [python3 -m pytest -q plugin/tests/test_genesis.py, python3 -m pytest -q plugin/tests/test_louhi_loop.py, python3 -m pytest -q plugin/tests/test_louhi_models.py]
inferred_deps: [T-3971, T-6815]
inferred_why: T-3971: named in its request; T-6815: named in its request
lane_branch: foreman/T-8399
base: 6cb83238f2204ea6dea7cc00345ed47f287f7c07
base_tree: 9381bab070d3d04095d05110147c9a544f58992e
lane_born: 2026-12-03T05:16:04Z
predict_minutes: 52
predict_attempts: 1
plan0_at: 2026-12-03T05:16:20Z
plan0_scope: [plugin/lib/fmgenesis.py, plugin/lib/sampo/louhi.py, plugin/tests/test_genesis.py, plugin/tests/test_louhi_loop.py, plugin/lib/sampo/rune.py, plugin/lib/sampo/rebound.py, plugin/tests/test_rebound.py, plugin/lib/sampo/callcards.py]
builder_model: haiku
paused_tree: 5907c88caf884f2c396bf1f337de1fb31e117984
---
# Batch: FIX: uplift row check-and-append is unl…; FIX: an exception other than ValueError…; Rebound lint misses a loop-c…
## Raw request
> T-7201: FIX: uplift row check-and-append is unlocked; two concurrent fm genesis select N can each write a row (T-3971 review)
> T-7202: FIX: an exception other than ValueError/OSError/ModelError from louhi.exam_loop writes no uplift row (T-3971 review)
> T-7215: rebound lint misses a loop-carried rebinding (for it in xs: cbs.append(lambda: it)) and rebinding by import, except-as or nested def (rebound.py store detection, T-6617 review)
> (a follow-up captured on T-6617)
> T-7391: uplift export collapses distinct skip causes into one public phrase: rune.py _uplift_export maps any skip that is not 'no exam run' or 'smith answers' to 'the local models did not answer' (T-3971 review, adversary LOW)
> (a follow-up captured on T-3971)
> T-7392: uplift export passes a non-list profiles value through unchanged; coerce to a list of strings (T-3971 review, adversary LOW)
> (a follow-up captured on T-3971)
> T-7394: uplift close and retry race: check, bench and append are not under one lock, so two closes of one generation can both bench (cost); take a non-blocking store lock around the check and append (T-3971 review, edge)
> (a follow-up captured on T-3971)
> T-8080: FIX: the model cap checks asked >= MODEL_CALLS before a call, but a call can ask MODEL_ASKS times (the bad-answer retry), so a Session can reach MODEL_CALLS + 1 asks; thread the remaining budget into _model_step so the retry is skipped when no room is left (T-6815 audit, LOW)
> T-8081: FIX: two card exam runs read-modify-write exam.json unlocked, so one run can drop the other's fail record and _ask stops skipping that model (the write itself is atomic now; T-6815 audit, LOW)
## Interpretation
Reading 1: do T-7201, T-7202, T-7215, T-7391, T-7392, T-7394, T-8080, T-8081 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8399. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-7201: one uplift row per generation under two concurrent select calls — verify with `python3 plugin/tests/run.py test_genesis`
- [ ] T-7202: a KeyError from exam_loop writes a skipped uplift row, and ValueError, OSError and ModelError behave as before — verify with `python3 plugin/tests/run.py test_genesis`
- [ ] T-7215: rebound flags a loop-carried rebinding and rebinding by import, except-as or nested def — verify with `python3 plugin/tests/run.py test_rebound`
- [ ] T-7391: the uplift export names each distinct skip cause — verify with `python3 plugin/tests/run.py test_genesis`
- [ ] T-7392: the uplift export coerces a non-list profiles value to a list of strings — verify with `python3 plugin/tests/run.py test_genesis`
- [ ] T-7394: two closes of one generation bench once under the store lock — verify with `python3 plugin/tests/run.py test_louhi_loop`
- [ ] T-8080: a Session never makes more than MODEL_CALLS asks, the retry included — verify with `python3 plugin/tests/run.py test_louhi_loop`
- [ ] T-8081: two card exam runs keep both fail records under the lock — verify with `python3 plugin/tests/run.py test_louhi_models`
## Non-goals
## Approach (options → choice → why)
Eight small defects in the genesis uplift path, the louhi exam loop, the rebound lint, and the callcards model budget. Each is a local fix with one test. 1. Fix each member at its named function: a per-generation lock around the uplift row check and append (rune.py select 2610 and _uplift_rows 2627 and _uplift_after_close 2672); a broad except in louhi.exam_loop (4894) that also writes a skipped row; the cause label in _uplift_export (2644); a list coercion of profiles in the same export; a non-blocking store lock around check, bench and append; the rebound store detection for loop-carried, import, except-as and nested def bindings (rebound.py _own_stores 26); a remaining-budget argument through callcards._model_step (1268) so the bad-answer retry skips when no room is left; a lock or per-write merge for the card exam record. fails if: the lock is taken around bench, so a slow local bench blocks every select. 2. Reuse the existing helpers and writers: rune._uplift_rows and the existing append path already write one row per generation, so the fix wraps them instead of adding a writer; callcards already counts self.asked, so the retry check reuses that counter. likely outcome: small diffs with no new storage format. fails if: the row writer is not the only writer of exam records, which then needs a second guard. 3. Do less: fix only T-7201 and T-7202, the two members that lose or duplicate a row, and capture the other six as follow-ups. likely outcome: a smaller diff now, with six known defects left open for another round. Choice 2 (72%): reuse the existing row writer and the existing asked counter, add one narrow lock per store, one test per member. Option 3 is the fallback if the store locks conflict.
## Risks and rollback
Touches the genesis uplift store (select and close paths, which run on every library close), the louhi exam loop, the model call budget (every card model step), and the rebound lint (run on the whole tree). Affected: fm genesis select, uplift export, card exams, and the lint result. A lock held across a model call would slow every close, so bench stays outside the lock. Rollback: revert the merge commit; rows already written are unaffected because the format does not change.
Blast radius (sampo graph blast): co-changes CHANGELOG.md, plugin/tests/test_louhi_models.py, plugin/tests/test_callcards.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/cli.py; past FIXes T-6767, T-6853, T-8282, T-8369, T-8413.
## Execution prompt
## Steps
1. [x] Write one failing test per member in test_genesis, test_rebound, test_louhi_loop or test_louhi_models, and run each alone with -k to see it red.
2. [x] Fix T-7201 with a per-generation lock around the check and append in rune.select, then rerun test_genesis -k for that test.
3. [x] Fix T-7202 by widening the except in louhi.exam_loop only for the skipped row, keeping the three named exceptions unchanged.
4. [x] Fix T-7215 in rebound._own_stores for loop targets, import, except-as and nested def stores.
5. [x] Fix T-7391, T-7392 and T-7394 in rune._uplift_export and the store lock, then T-8080 in callcards._model_step and T-8081 in the exam record writer.
6. [ ] Run the full gates once at close.  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
- (ac 3) `timeout 100 python3 plugin/tests/run.py test_rebound 2>&1 | tail -40` → ✗ exit 1 · Ran 14 tests in 21.0s (1 jobs, 14 at a time; slowest: ReboundClosureRead 1s; cpu 7.6 s) / FAILED (1 classes: test_rebound.ReboundClosureRead) [ran] [tree 5af23ce78e3b] [world c30dcdb9a4] (2026-12-03T05:21:21Z)
- (ac 3) `timeout 100 python3 plugin/tests/run.py test_rebound 2>&1 | tail -15` → exit 0 · Ran 14 tests in 25.0s (1 jobs, 14 at a time; slowest: ReboundClosureRead 0s; cpu 9.7 s) / OK [ran] [tree 0308612a8d5c] [world c30dcdb9a4] (2026-12-03T05:22:07Z)
- (step 1) `timeout 100 python3 plugin/tests/run.py test_rebound 2>&1 | tail -15` → exit 0 · Ran 14 tests in 25.0s (1 jobs, 14 at a time; slowest: ReboundClosureRead 0s; cpu 9.7 s) / OK [ran] [tree 0308612a8d5c] [world c30dcdb9a4] (2026-12-03T05:22:07Z)
- (step 4) `python3 plugin/tests/run.py test_rebound` → exit 0 · Ran 0 tests in 10.5s (0 jobs, 14 at a time; slowest: ; cpu 3.3 s); 14 more green in the cache / OK [ran] [tree 91e6133ce58b] [world c30dcdb9a4] (2026-12-03T05:30:38Z)
- (step 2) `python3 -m pytest -q plugin/tests/test_genesis.py -k uplift` → exit 0 · ................                                                         [100%] / 16 passed, 252 deselected in 11.18s [ran] [tree 91e6133ce58b] [world c30dcdb9a4] (2026-12-03T05:30:56Z)
- (step 3) `python3 -m pytest -q plugin/tests/test_genesis.py -k 'model_error or key_error or runtime_error or down or disk_full'` → exit 0 · ......                                                                   [100%] / 6 passed, 262 deselected in 5.04s [ran] [tree 5907c88caf88] [world c30dcdb9a4] (2026-12-03T05:50:06Z)
- (step 5) `python3 -m pytest -q -p no:cacheprovider plugin/tests/test_louhi_models.py` → 67 passed in 179.42s, exit 0 (run in this lane before the block) [tree 5907c88caf88] (2026-12-03T06:31:17Z)
## Log
- 2026-11-29T23:27:30Z created
- 2026-12-01T03:23:37Z set scope=['plugin/lib/fmgenesis.py', 'plugin/lib/sampo/louhi.py', 'plugin/tests/test_genesis.py', 'plugin/tests/test_louhi_loop.py', 'plugin/lib/sampo/rune.py', 'plugin/lib/sampo/rebound.py', 'plugin/tests/test_rebound.py', 'plugin/lib/sampo/callcards.py']
- 2026-12-03T05:16:04Z lane: ~/.claude/foreman.lanes/T-8399 on foreman/T-8399
- 2026-12-03T05:16:20Z focused
- 2026-12-03T05:16:20Z predicted from its closes: 52 min, 1 attempt(s)
- 2026-12-03T05:17:10Z focused
- 2026-12-03T05:34:59Z scope: plugin/tests/test_callcards.py — the T-8080 handover test sits beside the Session tests it extends (test_model_step_*)
- 2026-12-03T06:31:24Z blocked: Two members cannot close here. T-8080 (Session model-ask cap): the fix must edit Session._call in plugin/lib/sampo/callcards.py, which foreman/T-6819 (unmerged, about ten commits of other tasks) changes; sampo's intent guard refuses the edit until that branch is merged, and merging it would pull unrelated work into this lane. The partial fix and its regression test are at ~/.cache/t8080-partial.diff. T-8081 (card exam fail-record lock): no exam.json writer or reader exists in this tree; the nearest record writer, examhard.record, already holds c.lock and writes atomically, so the race cannot be reproduced here. Verified green in this lane: test_rebound (14), test_genesis full (268 passed, exit 0), test_louhi_loop (6), test_louhi_models (67). Members T-7215, T-7201, T-7202, T-7391, T-7392, T-7394 are done on this branch, uncommitted.
- 2026-12-03T15:02:52Z lane removed: ~/.claude/foreman.lanes/T-8399 (branch foreman/T-8399 kept: not merged)
- 2026-12-03T15:02:54Z unblocked
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6589 [FEATURE M, done, 2 steps] Batch: Genesis gen 2: run the rebuild-from-gen…; Kalevala writes a fresh tower's gen-1 s… — lesson: pytest is not installed here: verif…
- T-8431 [FEATURE L, done, 3 steps] Batch: T-3971 review: a KeyError from louhi.ex…; T-3971 review: the uplift row's gap and… — lesson: A lock on a row append must wait lo…
- T-6815 [FEATURE L, blocked, 8 steps] Batch: `sampo digest` ends with one `cards:` l…; `sampo graph pack WORDS --budget N` ret…; `sampo data FILE --sql "<sel… — lesson: a…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_callcards.py, plugin/tests/test_core.py, plugin/tests/test_genesis.py, plugin/tests/test_louhi.py, plugin/tests/test_mint.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/callcards.py, plugin/lib/sampo/louhi.py, plugin/lib/sampo/rune.py, plugin/tests/test_genesis.py; re-ground the plan against them before editing
