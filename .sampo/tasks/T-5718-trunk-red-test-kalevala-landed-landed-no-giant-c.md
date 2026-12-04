---
id: T-5718
type: FIX
tier: S
status: dropped
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T06:39:29Z
updated: 2026-11-22T06:45:41Z
builder_model: haiku
lane_branch: worktree-agent-a000ebaea81f97178
base: 19f47b5ba0e93292f89fa8a02db4523e88ad0b77
base_tree: 03d2b5868c2445f10057fdad56c3cfb3588a94e1
predict_minutes: 29
predict_attempts: 1
plan0_at: 2026-11-22T06:40:14Z
plan0_scope: []
builder_returned: 2026-11-22T06:44:42Z
reviewed_tip: 143d563aee26339ed94d48c925d4552dda843dee
accepted_at: 1795329892.2
---
# Trunk red: test_kalevala_landed.Landed no-GIANT case fails (select.md lacks 'Landed: no GIANT task recorded for gen 1'); blocks the closes of T-3265 and T-3510
## Raw request
> Trunk red: test_kalevala_landed.Landed no-GIANT case fails (select.md lacks 'Landed: no GIANT task recorded for gen 1'); blocks the closes of T-3265 and T-3510
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] the no-GIANT select case is green on trunk — verify with `python3 plugin/tests/run.py test_kalevala_landed test_kalevala`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] reproduce, find which merge (T-3843 c46fb91df vs T-5025 8b605fe07) broke it, fix the code or the test to match the intended behaviour
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_kalevala_landed test_kalevala` → ✗ exit 1 · Ran 25 tests in 74.4s (5 jobs, 16 at a time; slowest: Landed 5s, KalevalaGiant 2s, KalevalaDepth 2s; cpu 20.5 s; waited 40 s of 74 s wall for a slot (54%), 83 s summed over jobs); 135 more green in the cache / FAILED (1 classes: test_kalevala_landed.Landed) [ran] [tree 03d2b5868c24] [world c30dcdb9a4] (2026-11-22T06:41:35Z)
- (step 1) `python3 plugin/tests/run.py test_kalevala_landed -k no_giant` → ✗ exit 1 · Ran 1 tests in 3.0s (1 jobs, 16 at a time; slowest: Landed 0s; cpu 1.2 s) / FAILED (1 classes: test_kalevala_landed.Landed) [ran] [tree 03d2b5868c24] [world c30dcdb9a4] (2026-11-22T06:42:34Z)
- (step 1) `python3 plugin/tests/run.py test_kalevala_landed -k no_giant` → exit 0 · Ran 1 tests in 4.6s (1 jobs, 16 at a time; slowest: Landed 1s; cpu 1.2 s) / OK [ran] [tree c2fed8ca38e0] [world c30dcdb9a4] (2026-11-22T06:42:51Z)
- (step 1) `python3 plugin/tests/run.py test_kalevala_landed test_kalevala` → exit 0 · Ran 44 tests in 39.6s (5 jobs, 16 at a time; slowest: Landed 5s, Kalevala 3s, KalevalaDepthRerun 2s; cpu 18.2 s; waited 16 s of 40 s wall for a slot (39%), 46 s summed over jobs); 117 more green in the cache / OK [ran] [tree c2fed8ca38e0] [world c30dcdb9a4] (2026-11-22T06:43:44Z)
- `python3 plugin/tests/run.py test_kalevala_landed` → exit 0 · Ran 0 tests in 11.4s (0 jobs, 16 at a time; slowest: ; cpu 8.0 s); 13 more green in the cache / OK (start tree + this task's tests) [ran] [tree c2fed8ca38e0] [world c30dcdb9a4] (2026-11-22T06:44:18Z)
- `python3 plugin/tests/run.py test_kalevala_landed` → exit 0 · Ran 0 tests in 5.5s (0 jobs, 16 at a time; slowest: ; cpu 3.9 s); 13 more green in the cache / OK [ran] [tree c2fed8ca38e0] [world c30dcdb9a4] (2026-11-22T06:44:18Z)
- (audit intent) `lead read of diff (test-only, test_kalevala_landed.py)` → approve: code is right since T-5014 (every gen writes a GIANT); the test now models a pre-T-5014 record; new test pins the no-children message [tree c2fed8ca38e0] (2026-11-22T06:44:50Z)
- (audit edge) `lead read of diff (test-only, test_kalevala_landed.py)` → approve: writes only to the temp home via _save; 44 tests green [tree c2fed8ca38e0] (2026-11-22T06:44:51Z)
## Log
- 2026-11-22T06:39:29Z created
- 2026-11-22T06:39:53Z set priority=urgent
- 2026-11-22T06:39:55Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5718.builder.md
- 2026-11-22T06:40:14Z focused
- 2026-11-22T06:40:14Z predicted from its closes: 29 min, 1 attempt(s)
- 2026-11-22T06:44:42Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T06:45:40Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a000ebaea81f97178 (branch worktree-agent-a000ebaea81f97178 kept: not merged); dropped: duplicate of T-5552, which fixes the same test_kalevala_landed red plus test_panels_term and test_readme_claims and was never accepted; now queued
- 2026-11-22T06:45:41Z dropped: duplicate of T-5552 (same test_kalevala_landed fix, plus two more trunk reds); T-5552 now queued in the land
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5552 [FIX M, active, 4 steps] Trunk red in three places: test_panels_term (an <animateTransform> in a panel SVG raises in the terminal renderer), test_kalevala_landed.…
- T-5328 [FEATURE M, planned, 2 steps] Each kalevala step round closes or blocks the generation's milestones
- T-5329 [FEATURE M, planned, 2 steps] Select reviews, judges and closes the generation's GIANT
- decision 2026-11-17: JARVIS box synced from the T-4910 lane (trunk 47e01ca53 merged with T-4910's README rules) on the user's 'update sampo on the jarvis machine and hav…
## Close fields
CHANGELOG: The Landed test for a generation with no GIANT now builds that state the way an older record has it, matching the GIANT every generation has written since T-5014, so trunk is green again (T-5718).
TITLE: Trunk green: Landed no-GIANT test models a pre-T-5014 gen (T-5718)
LESSON: a test for a state that the new code no longer produces must build that state the way old data holds it (the field absent), not rely on the new code's default.
NUMBERS: none: test-only fix; the trunk red was one test in two modules.
DOCS: none: no doc describes the no-GIANT case.
