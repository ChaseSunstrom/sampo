---
id: T-9011
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/bench_swe.py, plugin/lib/sampo/bench.py, plugin/tests/test_bench_swe.py, plugin/rules/sampo.md]
depends_on: []
source: user
created: 2026-11-30T19:08:15Z
updated: 2026-12-02T17:39:27Z
asked: derived
base: d566f9daa953220c3c6026600e0f988f21b8ca41
base_tree: 92d9ea0cbe9dc9d3e87b481af7d8dec124c30a78
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-30T19:08:31Z
plan0_scope: []
predict_noted: 2026-11-30T20:04:04Z
plan_verify: [python3 plugin/tests/run.py test_serve -k MaxCapRaise, python3 -m unittest plugin.tests.test_lanepilot_trigger, sampo research show brainstorm-20261130-intelligence]
lane: ~/.claude/foreman.lanes/T-9011
lane_branch: foreman/T-9011
lane_born: 2026-12-02T17:29:41Z
lane_started: 2026-12-02T17:29:55Z
builder_model: haiku
ptier: small
ptier_why: claimed S
verified: ok
builder_returned: 2026-12-02T17:38:42Z
returned_tip: d566f9daa953220c3c6026600e0f988f21b8ca41
lane_passed: {"tree": "92d9ea0cbe9dc9d3e87b481af7d8dec124c30a78", "cmds": ["python3 -m unittest discover -s plugin/tests -p test_bench_swe.py"]}
---
# FIX: SWE bench review round: unreadable baseline recorded, None git codes fail loud, note and root-probe rules (T-8312)
## Raw request
> FIX: SWE bench review round: unreadable baseline recorded, None git codes fail loud, note and root-probe rules (T-8312)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] bench SWE tests pass — verify with `python3 -m unittest discover -s plugin/tests -p test_bench_swe.py`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] fix the review findings in bench_swe.py, test them, commit
## Resume here
<!-- auto -->
- 2026-11-30T23:50:43Z step 1/1: fix the review findings in bench_swe.py, test them, commit
- git: foreman/build; 0 uncommitted
- failures met: 0), and what they start inherits all three. a runaway class then fails alone, by name and…; e.g.: sampo batch; ls: cannot access 't-0': no such file or directory
## Docs impact
## Verification evidence
- (step 1) `python3 -m unittest discover -s plugin/tests -p test_bench_swe.py` → exit 0 · Ran 38 tests in 43.047s / OK [ran] [tree 92d9ea0cbe9d] [world c30dcdb9a4] (2026-12-02T17:35:35Z)
- (step 1) `python3 plugin/tests/run.py test_bench_swe` → exit 0 · Ran 38 tests in 139.9s (23 jobs, 14 at a time; slowest: SweBench.test_a_fixed_instance_is_resolved_and_a_do_nothing_one_is_not 7s, BaselineExclusion 7s, NewSourceFiles.test_new_source_files_are_in_the_patch_and_scratch_is_not 7s; cpu 35.6 s; waited 116 s of 140 s wall for a slot (83%), 999 s summed over jobs; left free slots to others: a priority run 14 s of 140 s wall) / OK [ran] [tree 92d9ea0cbe9d] [world c30dcdb9a4] (2026-12-02T17:37:58Z)
- (ac 1) `python3 -m unittest discover -s plugin/tests -p test_bench_swe.py` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T17:35:35Z [ran] [tree 92d9ea0cbe9d] [world c30dcdb9a4] (2026-12-02T17:38:28Z)
- (audit self) `no edit: main already carries the three named fixes (_must fails loud on a None code, unreadable-baseline note, BUILD_TEXT and ROOT_SCRATCH); test_bench_swe 38 OK via unittest and run.py; planning verify commands OK` → no findings [tree 92d9ea0cbe9d] (2026-12-02T17:38:28Z)
- (ac 1) `python3 -m unittest discover -s plugin/tests -p test_bench_swe.py` → exit 0 · Ran 38 tests in 40.218s / OK [ran] [tree 92d9ea0cbe9dc9d3e87b481af7d8dec124c30a78] [world c30dcdb9a4] (2026-12-02T17:39:27Z)
## Log
- 2026-11-30T19:08:15Z created
- 2026-11-30T19:08:31Z focused
- 2026-11-30T19:08:31Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-30T23:54:13Z paused: focus moved to T-8892
- 2026-12-02T01:21:08Z planning pass: scope plugin/lib/sampo/bench_swe.py, plugin/lib/sampo/bench.py, plugin/tests/test_bench_swe.py, plugin/rules/sampo.md
- 2026-12-02T17:29:41Z lane: ~/.claude/foreman.lanes/T-9011 on foreman/T-9011
- 2026-12-02T17:29:44Z focused
- 2026-12-02T17:30:21Z focused
- 2026-12-02T17:38:36Z done
- 2026-12-02T17:38:42Z fm run: its session returned; the lane pilot reviews it
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-9005 [FIX S, active, 1 steps] FIX: bench_swe review round 2 (T-8312 lane): fail loudly on null git codes, unreadable baseline recorded, build files and root probes
- T-5098 [PERFORMANCE M, active, 1 steps] One verb flags reach only the classes that parsed that verb
- T-8312 [FIX M, done, 3 steps] Batch: place.py drops the model answer on the …; Bench swe: T-3775 item 2 (matplotlib P2…; Bench swe: git add -u drops … — lesson: A test t…
- decision 2026-11-29: Mission pack sections capped (README 120 words, 5 commits, 15 open work, 20 steers, 8 user voice) and compose fails loud past 2000 words
- similar past tasks were M: consider --tier M
- the similar finished task took 3 steps
## Preflight
Changed in scope since this was planned (2026-11-30): plugin/lib/sampo/bench.py, plugin/lib/sampo/bench_swe.py, plugin/tests/test_bench_swe.py; re-ground the plan against them before editing
## Regression test
none: no edit; the existing tests pin the three findings on main (GradedDiff, BaselineNote, _must)
## Lessons
- a review-round task whose findings already merged needs a dup check against its sibling lane before it is briefed
