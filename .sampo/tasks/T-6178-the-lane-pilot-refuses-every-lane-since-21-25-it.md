---
id: T-6178
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-23T04:40:14Z
updated: 2026-11-23T05:04:47Z
asked: derived
builder_model: haiku
base: 469ce08ef8d92434099829fe65427b33f57bfc68
base_tree: 723acd5926ebe92c06279317f02866c3105068ac
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-23T04:40:55Z
plan0_scope: []
builder_returned: 2026-11-23T04:51:13Z
pilot_for: 2026-11-23T04:51:13Z
pilot_done_for: 2026-11-23T04:51:13Z
pilot_done_tip: b64193822bc27319b49d7ffe39e8c0a159853388
pilot_outcome: exception
reviewed_tip: b64193822bc27319b49d7ffe39e8c0a159853388
ptier: small
ptier_why: claimed S
accepted_tip: b64193822bc27319b49d7ffe39e8c0a159853388
accepted_at: 1795409543.4
lane_stop: merged 2026-11-23T05:04:18Z
verified: strong
unproven: [docs]
---
# The lane pilot refuses every lane since 21:25: its driver check counts Sampo's own sampo-map merge driver (T-5472) as a planted one, so 35 returns ended in exception and the lead reviewed by hand
## Raw request
> The lane pilot refuses every lane since 21:25: its driver check counts Sampo's own sampo-map merge driver (T-5472) as a planted one, so 35 returns ended in exception and the lead reviewed by hand
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the pilot's driver check passes a lane whose only configured driver is merge.sampo-map.driver equal to mapmerge.command() (and its .name), and still refuses a sampo-map driver with any other command, any other defined driver an attributes file names, and a nested repo — verify with `python3 plugin/tests/run.py test_lanepilot -k OwnMapDriver`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: OwnMapDriver red on trunk (own driver passes; other command, other driver, nested repo refused)
2. [x] lanepilot._driver_problem: drop merge.sampo-map from the defined set only when its driver value equals mapmerge.command() exactly; docs/map line
## Resume here
## Docs impact
docs/map/ops-1.md (the driver check's exemption), the _driver_problem docstring
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanepilot -k OwnMapDriver` → ✗ exit 1 · Ran 6 tests in 7.8s (1 jobs, 16 at a time; slowest: OwnMapDriver 1s; cpu 5.3 s) / FAILED (1 classes: test_lanepilot.OwnMapDriver) [ran] [tree b6208392e616] [world c30dcdb9a4] (2026-11-23T04:41:54Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot -k OwnMapDriver` → ✗ exit 1 · Ran 6 tests in 8.3s (1 jobs, 16 at a time; slowest: OwnMapDriver 2s; cpu 2.4 s) / FAILED (1 classes: test_lanepilot.OwnMapDriver) [ran] [tree 8a173126e007] [world c30dcdb9a4] (2026-11-23T04:42:10Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k OwnMapDriver` → ✗ exit 1 · Ran 6 tests in 6.2s (1 jobs, 16 at a time; slowest: OwnMapDriver 2s; cpu 2.4 s) / FAILED (1 classes: test_lanepilot.OwnMapDriver) [ran] [tree 8a173126e007] [world c30dcdb9a4] (2026-11-23T04:42:21Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot -k OwnMapDriver` → ✗ exit 1 · Ran 6 tests in 5.9s (1 jobs, 16 at a time; slowest: OwnMapDriver 2s; cpu 2.4 s) / FAILED (1 classes: test_lanepilot.OwnMapDriver) [ran] [tree d8e5df0afe77] [world c30dcdb9a4] (2026-11-23T04:42:45Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot -k OwnMapDriver` → exit 0 · Ran 6 tests in 5.1s (1 jobs, 16 at a time; slowest: OwnMapDriver 3s; cpu 2.5 s) / OK [ran] [tree 0644991ed96f] [world c30dcdb9a4] (2026-11-23T04:44:08Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k OwnMapDriver` → exit 0 · Ran 6 tests in 6.3s (1 jobs, 16 at a time; slowest: OwnMapDriver 2s; cpu 2.5 s) / OK [ran] [tree 0c5ad7eb136a] [world c30dcdb9a4] (2026-11-23T04:48:58Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot -k OwnMapDriver` → exit 0 · Ran 6 tests in 3.7s (1 jobs, 16 at a time; slowest: OwnMapDriver 2s; cpu 2.3 s) / OK [ran] [tree 0c5ad7eb136a] [world c30dcdb9a4] (2026-11-23T04:50:18Z)
- `python3 plugin/tests/run.py test_lanepilot -k OwnMapDriver` → ✗ exit 1 · Ran 6 tests in 6.5s (1 jobs, 16 at a time; slowest: OwnMapDriver 1s; cpu 5.9 s) / FAILED (1 classes: test_lanepilot.OwnMapDriver) (start tree + this task's tests) [ran] [tree 0c5ad7eb136a] [world c30dcdb9a4] (2026-11-23T04:50:29Z)
- `python3 plugin/tests/run.py test_lanepilot -k OwnMapDriver` → exit 0 · Ran 6 tests in 2.0s (1 jobs, 16 at a time; slowest: OwnMapDriver 1s; cpu 1.6 s) / OK [ran] [tree 0c5ad7eb136a] [world c30dcdb9a4] (2026-11-23T04:50:29Z)
- (audit intent) `read the diff: _driver_problem exempts merge.sampo-map.driver only when every non-command-line value equals mapmerge.command(); OwnMapDriver 6 tests` → matches the criterion; the -c override driver_args adds is skipped by origin, not by value [tree 0c5ad7eb136a] (2026-11-23T04:52:21Z)
- (audit adversary) `tried: a planted config.worktree or include value for the same key (mismatch adds the driver back, refuses); a Sampo-Map case variant (different subsection, counted as a defined driver); GIT_CONFIG_PARAMETERS (pilot env, not lane-controlled); a failed listing (refuses)` → no bypass found; fails closed on a git origin-text change [tree 0c5ad7eb136a] (2026-11-23T04:52:21Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k OwnMapDriver` → exit 0 · Ran 6 tests in 1.9s (1 jobs, 16 at a time; slowest: OwnMapDriver 1s; cpu 1.5 s) / OK [ran] [tree d1f4b6af459a] [world c30dcdb9a4] (2026-11-23T05:04:30Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b64193822)` → as recorded before the merge, after lane tip b64193822 [tree d1f4b6af459a] (2026-11-23T05:04:30Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b64193822)` → as recorded before the merge, after lane tip b64193822 [tree d1f4b6af459a] (2026-11-23T05:04:30Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b64193822)` → as recorded before the merge, after lane tip b64193822 [tree d1f4b6af459a] (2026-11-23T05:04:30Z)
## Log
- 2026-11-23T04:40:14Z created
- 2026-11-23T04:40:23Z set priority=urgent
- 2026-11-23T04:40:38Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6178.builder.md
- 2026-11-23T04:40:55Z focused
- 2026-11-23T04:40:55Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-23T04:51:14Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-23T04:51:16Z lane pilot: a git attributes file names a driver: .gitattributes sets merge=sampo-map, which the git config defines (git would run it in the pilot's own calls)
- 2026-11-23T05:04:18Z merged worktree-agent-a404a7390b4881d5f in merge train
- 2026-11-23T05:04:33Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T05:04:36Z done
- 2026-11-23T05:04:36Z land: close commit pending
- 2026-11-23T05:04:46Z committed 9c2f15cc9 (1 file)
- 2026-11-23T05:04:47Z land: close committed
- 2026-11-23T05:04:47Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a404a7390b4881d5f
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5889 [SECURITY M, active, 4 steps] Headless pilot runs can't edit any file in this repo: claude -p runs with --permission-mode acceptEdits, and the whole repo lives un…
- T-6102 [FEATURE M, done, 2 steps] The land resolves its own parked conflicts with no lead turn: a lane parked for a code… — lesson: A parked lane the land can resolve co…
- T-5771 [FEATURE M, planned, 3 steps] The no-lead drill. Each night, one real queued S task runs end to end with the lead's…
- decision 2026-11-23: Re-architecture brainstorm slate (T-6036): build T-6042 verdict-loss alarms, T-6043 typed reviewer replies, T-6044 lens map + verdict cache, T-6045 …
- similar past tasks were M: consider --tier M
## Close fields
CHANGELOG: The lane pilot's driver check exempts Sampo's own sampo-map merge driver when it is mapmerge.command() exactly, so lanes are no longer refused (T-6178).
TITLE: The driver check exempts Sampo's own sampo-map driver at mapmerge.command() (T-6178)
LESSON: A hardened git listing shows its own -c overrides; read a value the check exempts from the listing's origin, not its value.
NUMBERS: lanes refused by the driver check: 35 returns ended in exception since 21:25 → 0 expected (not measured live: the OwnMapDriver tests show the own driver passes and the other cases still refuse)
DOCS: docs/map/ops-1.md (the driver check's exemption), the _driver_problem docstring
WHY-NOT-CAUGHT: the driver check had no test for Sampo's own merge driver, so the test that passes an own driver at mapmerge.command() was missing; OwnMapDriver now holds it.
## Measurements
lanes refused by the driver check: 35 returns ended in exception since 21:25 → 0 expected (not measured live: the OwnMapDriver tests show the own driver passes and the other cases still refuse)
## Why not caught
the driver check had no test for Sampo's own merge driver, so the test that passes an own driver at mapmerge.command() was missing; OwnMapDriver now holds it.
## Lessons
- A hardened git listing shows its own -c overrides; read a value the check exempts from the listing's origin, not its value.
## Plan gaps
- failed first: step 1 test-first: OwnMapDriver red on trunk (own driver passes; other command, other driver, nested repo …
- failed first: step 2 lanepilot._driver_problem: drop merge.sampo-map from the defined set only when its driver value equ…
## Files touched
- plugin/tests/test_lanepilot.py
- plugin/lib/sampo/lanepilot.py
- docs/map/ops-1.md
