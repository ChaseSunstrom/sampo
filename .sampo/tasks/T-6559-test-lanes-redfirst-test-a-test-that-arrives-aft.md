---
id: T-6559
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/redfirst.py, plugin/tests/test_lanes.py]
depends_on: []
source: discovered
created: 2026-11-26T00:03:53Z
updated: 2026-11-26T00:19:39Z
asked: derived
builder_model: haiku
base: 967d1a1e3efaee31157da38a34ebf6cb1bf63703
ptier: trivial
ptier_why: tests only
verified: strong
unproven: [meaning]
---
# test_lanes.RedFirst.test_a_test_that_arrives_after_the_brief_is_dropped is red on trunk…
## Raw request
> FIX: test_lanes.RedFirst.test_a_test_that_arrives_after_the_brief_is_dropped is red on trunk HEAD 36505a812 ('ready' != 'late' at test_lanes.py:8226): redfirst.briefs() count does not see the brief's lane_redfirst event when the job ends (T-6155 merge); blocks every finish whose linked tests include test_lanes
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] test_lanes.RedFirst.test_a_test_that_arrives_after_the_brief_is_dropped passes on trunk, with the whole RedFirst class — verify with `python3 plugin/tests/run.py test_lanes -k RedFirst`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] find why redfirst job status is ready not late after a brief logged lane_redfirst (briefs() count vs rec['briefs'] at job start, ledger_events cache), fix the cause test-first
## Resume here
## Docs impact
none: test-only
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes -k RedFirst` → exit 0 · Ran 53 tests in 2.6s (51 jobs, 16 at a time; slowest: RedFirst.test_each_criterion_without_a_red_test_says_why_in_the_brief 1s, RedFirst.test_a_base_move_unpacks_the_base_once_for_all_its_patches 1s, RedFirst.test_a_base_move_that_removes_the_module_drops_the_red_test 1s; cpu 19.9 s) / OK [ran] [tree 4cde3200ce8b] [world c30dcdb9a4] (2026-11-26T00:16:57Z)
- `python3 plugin/tests/run.py test_lanes -k test_a_test_that_arrives_after_the_brief_is_dropped` → ✗ exit 1 · Ran 1 tests in 6.1s (1 jobs, 16 at a time; slowest: RedFirst 1s; cpu 5.6 s) / FAILED (1 classes: test_lanes.RedFirst) (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 4cde3200ce8b] [world c30dcdb9a4] (2026-11-26T00:17:33Z)
- `python3 plugin/tests/run.py test_lanes -k test_a_test_that_arrives_after_the_brief_is_dropped` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: RedFirst 1s; cpu 1.5 s) / OK [ran] [tree 4cde3200ce8b] [world c30dcdb9a4] (2026-11-26T00:17:33Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k RedFirst` → exit 0 · reused: the same command passed on this tree and world at 2026-11-26T00:16:57Z [ran] [tree 4cde3200ce8b] [world c30dcdb9a4] (2026-11-26T00:17:42Z)
- (audit edge) `self: the test was stale after aeacda4b5 (a job counts only briefs since it began, so a brief before the job is an older plan's); the test now sends the brief mid-job, the real race; the code is right and test_a_task_briefed_before_its_replan still holds` → brief before job = ready (replan test), brief during job = late (this test); both green [tree 4cde3200ce8b] (2026-11-26T00:17:42Z)
- (audit self) `self: the test was stale after aeacda4b5 (a job counts only briefs since it began, so a brief before the job is an older plan's); the test now sends the brief mid-job, the real race; the code is right and test_a_task_briefed_before_its_replan still holds` → no findings [tree 4cde3200ce8b] (2026-11-26T00:17:42Z)
## Log
- 2026-11-26T00:03:53Z created
- 2026-11-26T00:05:01Z set scope=['plugin/lib/sampo/redfirst.py', 'plugin/tests/test_lanes.py']
- 2026-11-26T00:05:01Z planned: it has criteria and steps
- 2026-11-26T00:05:50Z lane: ~/.claude/foreman.lanes/T-6559 on foreman/T-6559
- 2026-11-26T00:08:07Z lane removed: ~/.claude/foreman.lanes/T-6559
- 2026-11-26T00:08:12Z blocked: fm run: no progress in its lane (exit 0)
- 2026-11-26T00:16:57Z start point recorded late (no focus had kept one): its diff starts at 967d1a1
- 2026-11-26T00:19:33Z done
- 2026-11-26T00:19:39Z committed 715b13004 (1 file)
## Follow-ups captured
## Measurements
RedFirst class: 1 red of 53 -> 0 red
## Files touched
- plugin/tests/test_lanes.py
