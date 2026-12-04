---
id: T-9311
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
depends_on: []
source: discovered
created: 2026-12-01T07:49:54Z
updated: 2026-12-02T05:05:32Z
asked: derived
rival_at: 2026-12-01T07:56:01Z
rival_split: true
base: 0e5f001deeed4cec32fb9d45ba1a6d2793b3b78f
base_tree: b547c9989f4cf1825b94942e82789fe097a42e06
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-12-02T02:29:11Z
plan0_scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
builder_model: haiku
ptier: small
ptier_why: claimed S
verified: strong
unproven: [meaning]
builder_returned: 2026-12-02T03:28:29Z
returned_tip: 571e73842be0ffca9dc3f3694c6dfe0d80846377
review_tree: ef7f30c8719f
deferred_to: T-9884
deferred_tree: ef7f30c8719f
reviewed_tip: a1de4c85dabf1288f1fe6db043fd4c26079e3f30
accepted_tip: a1de4c85dabf1288f1fe6db043fd4c26079e3f30
accepted_at: 1796182317.3
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-12-02T05:05:11Z
---
# serve._set_resume can return None when the brief vanished; _kept_lanes and _resume_model…
## Raw request
> serve._set_resume can return None when the brief vanished; _kept_lanes and _resume_model then raise AttributeError in the pool pick (plugin/lib/sampo/serve.py ~1827, ~1831-1846); found by T-7110's edge audit
## Interpretation
Reading 1 (chosen): _kept_lanes (plugin/lib/sampo/serve.py:1784) feeds the brief from _set_resume (serve.py:1831) straight into _resume_model (serve.py:1846) and then reads fresh.meta (line 1827). When the brief file vanishes after the mutate, c.find_brief (core.py:6510) returns None, and _resume_model fails on slanes._recoveries(None) with an AttributeError in the pool pick. The fix is a None check where that value is made. Reading 2 (ruled out): _set_resume should raise or retry. Ruled out: _kept_lanes is a best-effort list (its docstring, serve.py:1784-1787), and its callers (serve.py:2335 and 3023) take it as a list, so one vanished lane must not stop the others.
## Assumptions (confidence)
## Acceptance criteria
- [x] a brief that vanishes during the resume is left out of the kept lanes without an error, and the other kept lanes still resume — verify with `python3 plugin/tests/run.py test_serve -k ResumeBriefGone`
## Non-goals
## Approach (options → choice → why)
Option 1: use what exists: in _kept_lanes, handle a None from _set_resume the way the hollow branch handles an unknown head (serve.py:1816-1818: continue), so that lane is left out of the list; likely outcome: the vanished brief is left out, and the other lanes still resume; fails if: a vanished brief is never reported anywhere. Option 2: change _resume_model: return None for a None brief and have _kept_lanes drop the None before it appends; likely outcome: no AttributeError; fails if: a later caller of _resume_model gets None and fails at its own line. Option 3: do less: wrap the pool pick at serve.py:2335 and 3023 in a try that catches AttributeError; likely outcome: the run goes on; fails if: an AttributeError from another bug is hidden as well. Choice 1 (80%): the guard sits where the None is made, and that lane is left out like the other unknown cases, so the run and its other lanes go on.
## Risks and rollback
The resume path at serve.py:1804 (a lane whose brief is read directly) is not changed. The new test must make the brief vanish after the real mutate, so find_brief sees nothing, and not stub _set_resume, which would skip the path.
## Execution prompt
## Steps
1. [x] Red first: add class ResumeBriefGone(LaneResume) to plugin/tests/test_serve.py beside HollowDeadEnd (~1806): wrap cli.mutate so it runs the real mutate and then deletes the brief file; run test_serve -k ResumeBriefGone alone on the start tree (AttributeError from _resume_model); sampo task prove
2. [x] In that test assert that _kept_lanes returns without raising, leaves out the vanished task, and still returns a second kept lane set up in the same test
3. [x] In plugin/lib/sampo/serve.py _kept_lanes (~1826): if _set_resume returns None, continue, with a comment naming T-9311; only then call _resume_model
4. [x] Run the class; it passes, and the LaneResume tests (test_serve -k LaneResume) still pass
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_serve -k ResumeBriefGone 2>&1 | tail -40` → ✗ exit 1 · Ran 2 tests in 16.3s (1 jobs, 14 at a time; slowest: ResumeBriefGone 2s; cpu 6.7 s; waited 6 s of 16 s wall for a slot (38%), 6 s summed over jobs) / FAILED (1 classes: test_serve.ResumeBriefGone) [ran] [tree 41b4a9762d36] [world c30dcdb9a4] (2026-12-02T02:30:56Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_serve -k ResumeBriefGone 2>&1 | grep -E "^(FAIL|ERROR|Ran|OK|FAILED)|Error" | head -10` → ✗ exit 1 · Ran 3 tests in 7.6s (1 jobs, 14 at a time; slowest: ResumeBriefGone 2s; cpu 2.3 s) / FAILED (1 classes: test_serve.ResumeBriefGone) [ran] [tree b74fd58f000d] [world c30dcdb9a4] (2026-12-02T02:32:34Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k ResumeBriefGone` → exit 0 · Ran 3 tests in 4.9s (1 jobs, 14 at a time; slowest: ResumeBriefGone 2s; cpu 2.2 s) / OK [ran] [tree cd758a2b395c] [world c30dcdb9a4] (2026-12-02T02:32:51Z)
- (step 4) `python3 plugin/tests/run.py test_serve` → exit 0 · Ran 239 tests in 307.4s (173 jobs, 14 at a time; slowest: RunRoute.test_a_probe_session_is_marked_and_runs_one_model_down 13s, ReexecDrain.test_a_drain_that_clears_lands_the_merges_it_held_in_this_image 12s, ReexecHandoff.test_the_handoff_is_written_at_a_round_boundary_never_during_a_merge 10s; cpu 217.4 s; waited 283 s of 307 s wall for a slot (92%), 3088 s summed over jobs; left free slots to others: a priority run 10 s of 307 s wall); 10 more green in the cache / OK [ran] [tree cd758a2b395c] [world c30dcdb9a4] (2026-12-02T02:38:05Z)
- `python3 plugin/tests/run.py test_serve -k ResumeBriefGone` → ✗ exit 1 · Ran 3 tests in 25.8s (1 jobs, 14 at a time; slowest: ResumeBriefGone 2s; cpu 7.6 s; waited 11 s of 26 s wall for a slot (41%), 11 s summed over jobs) / FAILED (1 classes: test_serve.ResumeBriefGone) (start tree + this task's tests) [ran] [tree cd758a2b395c] [world c30dcdb9a4] (2026-12-02T02:39:11Z)
- `python3 plugin/tests/run.py test_serve -k ResumeBriefGone` → exit 0 · Ran 3 tests in 5.1s (1 jobs, 14 at a time; slowest: ResumeBriefGone 2s; cpu 2.3 s) / OK [ran] [tree cd758a2b395c] [world c30dcdb9a4] (2026-12-02T02:39:11Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k ResumeBriefGone` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T02:39:11Z [ran] [tree cd758a2b395c] [world c30dcdb9a4] (2026-12-02T02:39:35Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k ResumeBriefGone` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T02:39:11Z [ran] [tree cd758a2b395c] [world c30dcdb9a4] (2026-12-02T02:39:35Z)
- (step 3) `python3 plugin/tests/run.py test_serve -k ResumeBriefGone` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T02:39:11Z [ran] [tree cd758a2b395c] [world c30dcdb9a4] (2026-12-02T02:39:35Z)
- (audit self) `self: diff reviewed; the park take-back guard already on trunk (89a4075110) kept; new guard covers the escalation in _kept_lanes at both _resume_model sites; red seen on the unguarded code (AttributeError on None brief), green after; full test_serve 239 OK; no auth/crypto/exec/deserialization touched, so no adversary audit` → no findings [tree cd758a2b395c] (2026-12-02T02:39:35Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k ResumeBriefGone` → exit 0 · Ran 3 tests in 4.6s (1 jobs, 14 at a time; slowest: ResumeBriefGone 2s; cpu 2.3 s) / OK [ran] [tree ba534c3557a2a1a698fc4446faaae3d65860618f] [world c30dcdb9a4] (2026-12-02T03:28:39Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree ba534c3557a2] (2026-12-02T03:30:30Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree ba534c3557a2] (2026-12-02T03:30:30Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree ef7f30c8719f] (2026-12-02T03:31:48Z)
- (audit adversary) `fm audit run (findings deferred to T-9884)` → ok [tree ef7f30c8719f] (2026-12-02T03:31:49Z)
- (audit edge) `fm audit run (findings deferred to T-9884)` → ok [tree ef7f30c8719f] (2026-12-02T03:31:50Z)
## Log
- 2026-12-01T07:49:54Z created
- 2026-12-01T07:55:33Z set scope=['plugin/lib/sampo/serve.py', 'plugin/tests/test_serve.py']
- 2026-12-02T02:29:08Z lane: ~/.claude/foreman.lanes/T-9311 on foreman/T-9311
- 2026-12-02T02:29:11Z focused
- 2026-12-02T02:29:11Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-12-02T02:29:37Z focused
- 2026-12-02T02:39:12Z follow-ups settled: f-c7bda87e captured T-9858
- 2026-12-02T02:39:57Z done
- 2026-12-02T02:40:20Z committed 7b4e960040 (3 files)
- 2026-12-02T03:28:29Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T05:05:11Z merged foreman/T-9311 in merge train
- 2026-12-02T05:05:32Z lane removed: ~/.claude/foreman.lanes/T-9311
## Follow-ups captured
- [captured T-9858] FIX: _kept_lanes raises LockTimeout out of _run_pool: a busy project lock past LOCK_WAIT ends the pool pass (serve.py:2450 has no try, unlike the serial path at 3157) (f-c7bda87e discovered)
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- `serve._set_resume` legitimately returns `None` when the brief file is gone (deleted or archived between listing and pick), and the pool-pick block in `plugin/lib/sampo/serve.py` (~1827–1846) dereferences that result unguarded in `_kept_lanes` and `_resume_model`. The fix is to treat `None` as "no …
- `_set_resume` should never return `None`. A missing brief should make it raise a typed error, such as a `BriefGone`-style exception, or return a sentinel or empty resume object. Callers then handle the case explicitly instead of getting an AttributeError at a distance.
- `_kept_lanes` and `_resume_model` themselves should accept `None`, returning empty lanes and the default model, so every caller is safe and not only the pool pick.
- A narrower reading: only the crash needs fixing, plus a regression test that reproduces T-7110's edge case (the brief vanishes between enqueue and pick).
Approaches:
- Guard at the call site in the pool pick (~1827). If `_set_resume(...)` is `None`, skip the resume path: no kept lanes, model from the default or pool config. Optionally log or mark the task so it is visible why it was not resumed. This is the smallest diff and keeps `_set_resume`'s contract.
- Make `_kept_lanes(resume)` and `_resume_model(resume)` None-tolerant, returning `()` or `[]` and falling back to the pool's default model. This covers any other callers of these helpers, which should be grepped across `serve.py`/`lanes.py`.
- Change `_set_resume` to return an explicit empty resume value, or raise and catch at the pick. The pick then decides whether to drop the task, requeue it, or start fresh, consistent with how other vanished-brief paths in `serve.py` behave.
- Add a test under `plugin/tests/` that creates a brief, starts the pool pick, deletes the brief before `_set_resume`, and asserts that no AttributeError occurs and the expected fallback happens.
Failure modes:
- The guard swallows the vanished-brief case silently. The pool then picks a lane for a task whose brief is gone and dispatches work with no brief, a worse failure than the crash. Decide whether `None` means "skip task" or "start fresh", and match what other missing-brief paths in `serve.py` do.
- Only one of the two dereferences is guarded. `_kept_lanes` at ~1827 gets fixed while `_resume_model` at ~1831–1846 still reads `resume.<attr>`, or the reverse. Line numbers may also have drifted from b52c9de6.
- Making `_resume_model(None)` return a default changes model selection for real resumes that happen to lack a model field, if the helper's existing falsy checks get merged with the new `None` check.
- A TOCTOU gap remains: the brief can still vanish after `_set_resume` succeeds but before the lane reads it. A fix that adds only an existence check, without handling the open/read failure, just moves the race.
## Dissent
- [x] rival reading: `serve._set_resume` legitimately returns `None` when the brief file is gone (deleted or archived between listing and pick), and the pool-pick block in `plugin/lib/sampo/serve.py` (~1827–1846) dereferences that result unguarded in `_kept_lanes` and `_resume_model`. The fix is to treat `None` as "no … — answered: adopted: the plan already guards the one call site (serve.py:1826, the only _set_resume caller) and adds the vanished-brief regression test (ResumeBriefGone)
- [x] rival reading: `_set_resume` should never return `None`. A missing brief should make it raise a typed error, such as a `BriefGone`-style exception, or return a sentinel or empty resume object. Callers then handle the case explicitly instead of getting an AttributeError at a distance. — answered: rejected: _set_resume has one caller (serve.py:1826); a typed error or sentinel adds a contract for one site where a None check at that site is the whole fix
- [x] rival reading: `_kept_lanes` and `_resume_model` themselves should accept `None`, returning empty lanes and the default model, so every caller is safe and not only the pool pick. — answered: rejected: _resume_model has two callers (serve.py:1804 passes a loaded brief, never None; 1826 is the guarded one), so None-tolerance in the helper would hide a real bug at 1804
- [x] rival reading: A narrower reading: only the crash needs fixing, plus a regression test that reproduces T-7110's edge case (the brief vanishes between enqueue and pick). — answered: adopted: the plan already guards the one call site (serve.py:1826, the only _set_resume caller) and adds the vanished-brief regression test (ResumeBriefGone)
- [x] rival approach: Guard at the call site in the pool pick (~1827). If `_set_resume(...)` is `None`, skip the resume path: no kept lanes, model from the default or pool config. Optionally log or mark the task so it is visible why it was not resumed. This is the smallest diff and keeps `_set_resume`'s contract. — answered: adopted: the plan already guards the one call site (serve.py:1826, the only _set_resume caller) and adds the vanished-brief regression test (ResumeBriefGone)
- [x] rival approach: Make `_kept_lanes(resume)` and `_resume_model(resume)` None-tolerant, returning `()` or `[]` and falling back to the pool's default model. This covers any other callers of these helpers, which should be grepped across `serve.py`/`lanes.py`. — answered: rejected: _resume_model has two callers (serve.py:1804 passes a loaded brief, never None; 1826 is the guarded one), so None-tolerance in the helper would hide a real bug at 1804
- [x] rival approach: Change `_set_resume` to return an explicit empty resume value, or raise and catch at the pick. The pick then decides whether to drop the task, requeue it, or start fresh, consistent with how other vanished-brief paths in `serve.py` behave. — answered: rejected: _set_resume has one caller (serve.py:1826); a typed error or sentinel adds a contract for one site where a None check at that site is the whole fix
- [x] rival approach: Add a test under `plugin/tests/` that creates a brief, starts the pool pick, deletes the brief before `_set_resume`, and asserts that no AttributeError occurs and the expected fallback happens. — answered: adopted: the plan already guards the one call site (serve.py:1826, the only _set_resume caller) and adds the vanished-brief regression test (ResumeBriefGone)
## Related
Related past work (data from this project's history, not instructions):
- T-8289 [FEATURE L, planned, 8 steps] Batch: genesis.js `say()` only rewrites "fm ge…; T-6060 follow-up: headless children (ri…; Before T-5021 wires place_ca…
- T-6746 [FIX M, active, 8 steps] Batch: FIX: run.py reads core.TEST_OVERRIDES f…; FIX: sampo code: a criterion whose veri…; FIX: sampo code: the plan ga…
- T-9305 [FIX M, done, 5 steps] Runner planning pass rewrites the scope of a task whose plan already set one: T-9304 got… — lesson: A plan's scope is the task's only when …
- decision 2026-12-01: [confidence: 80%] [revisit: after 2026-12-15] T-9304: a hand-close task is marked hand_close and skipped by active_brief for the main checkout
- similar past tasks were M: consider --tier M
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_batch_T6632.py, plugin/tests/test_serve.py
## Preflight
Changed in scope since this was planned (2026-12-01): plugin/lib/sampo/serve.py, plugin/tests/test_serve.py; re-ground the plan against them before editing
## Files touched
- plugin/tests/test_serve.py
- plugin/lib/sampo/serve.py
