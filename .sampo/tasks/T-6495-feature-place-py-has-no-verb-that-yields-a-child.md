---
id: T-6495
type: FEATURE
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/place.py, plugin/lib/sampo/placebench.py, plugin/tests/test_place.py, plugin/tests/test_placebench.py]
depends_on: []
source: discovered
created: 2026-11-25T18:39:29Z
updated: 2026-11-27T14:44:32Z
asked: derived
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_place.py -q, python3 -m pytest plugin/tests/test_placebench.py -q]
base: cb54c0e0bd8508918519b9388b1a9596cf20c01e
base_tree: ebb5aed323d99269cf2de3b5812a45ce004d2e65
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-27T14:14:49Z
plan0_scope: [plugin/lib/sampo/place.py, plugin/lib/sampo/placebench.py, plugin/tests/test_place.py, plugin/tests/test_placebench.py]
builder_model: haiku
ptier: small
ptier_why: claimed S
verified: ok
unproven: [typed]
builder_returned: 2026-11-27T14:23:49Z
review_tree: 459962238de0
reviewed_tip: 6c501386effe2d487888c8c729a6ce038d251118
accepted_tip: 6c501386effe2d487888c8c729a6ce038d251118
accepted_at: 1795789529.3
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-27T14:44:27Z
---
# FEATURE: place.py has no verb that yields a child placement, so placebench's child truth rows only lower both hit rates; add the verb or drop child from scoring
## Raw request
> FEATURE: place.py has no verb that yields a child placement, so placebench's child truth rows only lower both hit rates; add the verb or drop child from scoring
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] place.py exposes a verb that yields a child placement, so child truth rows can score — verify with `python3 -m unittest discover -s plugin/tests -p 'test_place*.py'`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Read the place.py verbs and the placebench child truth row scoring to confirm that no verb yields a child placement.
2. [x] Decide between adding a child verb to place.py and dropping child rows from placebench scoring. Take the verb route unless it needs a schema change.
3. [x] Implement the chosen path, and update placebench scoring so child rows count toward hit rates only when the verb produces them.
4. [x] Run the criterion command and placebench, and confirm that both hit rates recompute.
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 -m unittest discover -s plugin/tests -p 'test_place*.py'` → exit 0 · Ran 36 tests in 10.160s / OK [ran] [tree 149afe2bb6e0] [world c30dcdb9a4] (2026-11-27T14:16:47Z)
- (step 2) `python3 -m unittest discover -s plugin/tests -p 'test_place*.py'` → exit 0 · Ran 36 tests in 10.700s / OK [ran] [tree 149afe2bb6e0] [world c30dcdb9a4] (2026-11-27T14:17:08Z)
- (step 3) `python3 -m unittest discover -s plugin/tests -p 'test_place*.py'` → exit 0 · Ran 36 tests in 10.772s / OK [ran] [tree 149afe2bb6e0] [world c30dcdb9a4] (2026-11-27T14:17:22Z)
- (step 4) `python3 -m unittest discover -s plugin/tests -p 'test_place*.py'` → exit 0 · Ran 36 tests in 10.815s / OK [ran] [tree 149afe2bb6e0] [world c30dcdb9a4] (2026-11-27T14:17:34Z)
- (ac 1) `python3 -m unittest discover -s plugin/tests -p 'test_place*.py'` → OK, 36 tests (2026-11-27T14:17:39Z)
- `python3 plugin/tests/run.py test_place test_placebench` → exit 0 · Ran 0 tests in 5.8s (0 jobs, 16 at a time; slowest: ; cpu 5.3 s); 36 more green in the cache / OK [ran] [tree 1e794f4f043f] [world c30dcdb9a4] (2026-11-27T14:18:51Z)
- (audit self) `self: child verb offered only for an open big join target; rule and adopt unchanged; new tests cover the child candidate, the model pick, and the child score; docstring updated` → no findings [tree 1e794f4f043f] (2026-11-27T14:18:51Z)
- `python3 plugin/tests/run.py test_place test_placebench` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T14:18:51Z [ran] [tree 1e794f4f043f] [world c30dcdb9a4] (2026-11-27T14:19:12Z)
- (audit self) `self: child verb offered only for an open big join target; rule and adopt unchanged; new tests cover the child candidate, the model pick, and the child score; docstring updated` → no findings [tree 1e794f4f043f] (2026-11-27T14:19:12Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 3cf8913d920e] (2026-11-27T14:24:38Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 459962238de0] (2026-11-27T14:25:26Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 459962238de0] (2026-11-27T14:25:26Z)
## Log
- 2026-11-25T18:39:29Z created
- 2026-11-27T14:14:36Z planning pass: wrote criteria, steps from one model call
- 2026-11-27T14:14:44Z planning pass: scope plugin/lib/sampo/place.py, plugin/lib/sampo/placebench.py, plugin/tests/test_place.py, plugin/tests/test_placebench.py
- 2026-11-27T14:14:47Z lane: ~/.claude/foreman.lanes/T-6495 on foreman/T-6495
- 2026-11-27T14:14:49Z focused
- 2026-11-27T14:14:49Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-27T14:16:52Z criterion 1 verify: `python3 place.py --help | grep -qi child` → `python3 -m unittest discover -s plugin/tests -p 'test_place*.py'`
- 2026-11-27T14:19:18Z affected tests waived: worker lane: the affected set (397 of 739 files) is not runnable in a close; sampo run runs the full gates once at the lane merge
- 2026-11-27T14:19:22Z done
- 2026-11-27T14:19:30Z committed 5f28c91d0 (4 files)
- 2026-11-27T14:23:49Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T14:44:27Z merged foreman/T-6495 in merge train
- 2026-11-27T14:44:32Z lane removed: ~/.claude/foreman.lanes/T-6495
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5247 [FEATURE M, blocked, 2 steps] Capture-place bench: what happened to each capture scores the rule and the model, adopt writes the live or shadow row
- T-5105 [FEATURE S, done, 1 steps] The 10% goal as data: per-surface shares and per-call allowances — lesson: every plugin/lib module needs its own MASTER.md bullet and a…
- T-6789 [FEATURE M, planned, 16 steps] Batch: ahead.wake: a foresight hit booked afte…; A prediction is scored against the next…; Foresight numbers in sampo m…
- decision 2026-11-04: Moon growth runs both endpoint slots with reasoning off; reasoning on stays an A/B sample (32 rows) judged by the funnel
- the similar finished task took 1 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_bench.py, plugin/tests/test_place.py, plugin/tests/test_placebench.py
## Preflight
Changed in scope since this was planned (2026-11-25): plugin/lib/sampo/placebench.py, plugin/tests/test_placebench.py; re-ground the plan against them before editing
## Files touched
- plugin/lib/sampo/place.py
- plugin/tests/test_place.py
- plugin/tests/test_placebench.py
