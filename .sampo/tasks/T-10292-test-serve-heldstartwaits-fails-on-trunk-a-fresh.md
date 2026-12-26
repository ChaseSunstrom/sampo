---
id: T-10292
type: FIX
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T04:01:57Z
updated: 2026-12-03T18:40:13Z
asked: derived
---
# test_serve.HeldStartWaits fails on trunk: a fresh start whose lane a pilot round holds…
## Raw request
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] test_serve.HeldStartWaits passes on trunk: a fresh start whose lane a pilot round holds leaves no lane on the task, waits, and starts exactly once after the hold is gone — verify with `python3 plugin/tests/run.py test_serve -k HeldStartWaits`
- [ ] the rest of test_serve stays green — verify with `python3 plugin/tests/run.py test_serve`
## Non-goals
## Approach (options → choice → why)
Option 1: find why the lane survives. In start(), the removal runs only when `not kept and not _lane_has_work(p, path)`; _lane_has_work returns True when git status in the fresh lane is non-empty or any git call fails, so a fresh lane that carries an untracked or modified file (or a git error in the test repo) is kept and its meta lane stays, which hides the task. Reproduce by hand (run the test with a temporary print of _fm lane rm output and _lane_has_work in a scratch copy, or read the lane's git status), then fix the real cause (make a lane that this very start made and that has no commits ahead of HEAD count as workless, or have the refusal path clear the task's lane meta without deleting a worktree that has work). likely outcome: green, one small change in serve.py. Option 2: use-what-exists: reuse the lane rm path the merge stand-in uses (self.fm lane rm) and core's lane-meta clear, so the refusal path always unsets meta lane even when the worktree is kept. likely outcome: green and the task is visible to the pool, but a kept worktree with stray files is orphaned unless handled. Option 3: do-less: loosen the test assertion added by T-10254. fails if: the pool still never starts the task once the hold clears on a real run, so the bug stays and the test only stops saying so. Option 4: serialise the held check before _new_lane so no lane is ever made for a held path. fails if: the held path is only known from the lane's path, which exists only after the lane is made. Choice 1 (70%): find the true cause of the surviving lane and fix it at the start() refusal path, keeping the T-10254 assertion; fall back to Option 2 if the cause is a worktree that legitimately has work.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Reproduce: run python3 plugin/tests/run.py test_serve -k HeldStartWaits, then find why the lane made by start() in plugin/lib/sampo/serve.py is still set on the brief after the held refusal (_lane_has_work true? fm lane rm failing? meta lane set again?) by reading the lane's git status and the fm lane rm output, without changing code yet  <- CURRENT
3. [ ] Run python3 plugin/tests/run.py test_serve and the affected gates (sampo check --affected); confirm the test is green and nothing else in test_serve moved
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_serve -k HeldStartWaits` → ✗ exit 1 · Ran 1 tests in 13.7s (1 jobs, 16 at a time; slowest: HeldStartWaits 1s; cpu 7.3 s) / FAILED (1 classes: test_serve.HeldStartWaits) [ran] [world c30dcdb9a4] (2026-12-03T18:40:13Z)
- (ac 2) `python3 plugin/tests/run.py test_serve` → ✗ exit 1 · not run class: test_serve.ForgeCssOrphans / not run class: test_doctor.Checks [ran] [world c30dcdb9a4] (2026-12-03T18:40:13Z)
## Log
- 2026-12-03T04:01:57Z created
## Follow-ups captured
