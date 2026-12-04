---
id: T-4113
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-10T14:22:47Z
updated: 2026-11-11T08:56:35Z
base: 5511e7864cc92f56afca2dc43ece4c0232cfeff7
verified: strong
unproven: [meaning]
base_tree: 80e9840c6abff352d568690322d8df0011789d72
lane_stop: merged 2026-11-10T14:50:39Z
lane_verified: 809607151cc1119ed097ac67159dc9f908473e4a
---
# FIX: sampo task ac add accepts a verify command naming a test module that doesn't exist…
## Raw request
> FIX: sampo task ac add accepts a verify command naming a test module that doesn't exist (test_louhi_loo for T-4111) with the same soft warning it gives a test not yet written; the typo surfaced only at finish, which then refused and an evidenced criterion can't be edited. A missing module (no plugin/tests/<name>.py in the tree or the lane) should be refused at add, a missing -k test only warned
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a criterion whose own verify command only ever matched no test can be edited, even when other commands' runs were recorded under it — verify with `python3 plugin/tests/run.py test_bookkeeping -k measured_nothing`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
none: the refusal's own rule
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_bookkeeping -k measured_nothing` → red as expected (exit 1) · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: FinishGaps 0s; cpu 0.5 s) / FAILED (1 classes: test_bookkeeping.FinishGaps) [ran] [tree 3617a6432a17] [world c30dcdb9a4] (2026-11-10T14:24:07Z)
- (step 2) `python3 plugin/tests/run.py test_bookkeeping` → exit 0 · Ran 0 tests in 1.4s (0 jobs, 16 at a time; slowest: ; cpu 1.3 s); 24 more green in the cache / OK [ran] [tree 3dd7eae636ec] [world c30dcdb9a4] (2026-11-10T14:24:39Z)
- (ac 1) `python3 plugin/tests/run.py test_bookkeeping -k measured_nothing` → exit 0 · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: FinishGaps 0s; cpu 0.5 s) / OK [ran] [tree 3dd7eae636ec] [world c30dcdb9a4] (2026-11-10T14:24:40Z)
- `python3 plugin/tests/run.py test_bookkeeping -k measured_nothing` → ✗ exit 1 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: FinishGaps 0s; cpu 2.0 s) / FAILED (1 classes: test_bookkeeping.FinishGaps) (start tree + this task's tests) [ran] [tree 3dd7eae636ec] [world c30dcdb9a4] (2026-11-10T14:24:44Z)
- `python3 plugin/tests/run.py test_bookkeeping -k measured_nothing` → exit 0 · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: FinishGaps 0s; cpu 0.5 s) / OK [ran] [tree 3dd7eae636ec] [world c30dcdb9a4] (2026-11-10T14:24:44Z)
- (ac 1) `python3 plugin/tests/run.py test_bookkeeping -k measured_nothing` → exit 0 · reused: the same command passed on this tree and world at 2026-11-10T14:24:44Z [ran] [tree 3dd7eae636ec] [world c30dcdb9a4] (2026-11-10T14:24:46Z)
- (audit intent) `self: read the diff: edit_ac splits the criterion's runs into its own command's and others'; editable when its own runs all measured nothing (or, with none of its own, every run did, as before) and, while other commands ran under it, the new check is one of them; the T-2606 test (a real failure stays locked) and the new one (typo + passing right check: 'true' refused, the right check accepted) both pass; test_bookkeeping green` → the T-4111 deadlock (edit refused, rm refused) has a way out that cannot weaken a check: only a command already run under the criterion can replace a typo [tree 3dd7eae636ec] (2026-11-10T14:24:46Z)
- (audit edge) `self: read the diff: edit_ac splits the criterion's runs into its own command's and others'; editable when its own runs all measured nothing (or, with none of its own, every run did, as before) and, while other commands ran under it, the new check is one of them; the T-2606 test (a real failure stays locked) and the new one (typo + passing right check: 'true' refused, the right check accepted) both pass; test_bookkeeping green` → a criterion whose own command failed for real stays locked whatever else ran; one with no runs of its own keeps the old all-lines rule; a run recorded with another command that failed can still be swapped in, which only makes the gate stricter, and fm task finish reruns the criterion's own command either way [tree 3dd7eae636ec] (2026-11-10T14:24:46Z)
- (audit self) `self: read the diff: edit_ac splits the criterion's runs into its own command's and others'; editable when its own runs all measured nothing (or, with none of its own, every run did, as before) and, while other commands ran under it, the new check is one of them; the T-2606 test (a real failure stays locked) and the new one (typo + passing right check: 'true' refused, the right check accepted) both pass; test_bookkeeping green` → no findings [tree 3dd7eae636ec] (2026-11-10T14:24:46Z)
## Log
- 2026-11-10T14:22:47Z created
- 2026-11-10T14:23:32Z premise corrected: refusing a missing module at add would block test-first criteria for modules not written yet (T-4109's test_steward); the real defect is edit_ac: T-2606 lets a criterion whose runs measured nothing be edited, but it also counted runs of a different command recorded under the same criterion (T-4111: the correct command's passes), so the typo can never be fixed. Fix: judge only the runs of the criterion's own verify command
- 2026-11-10T14:23:33Z lane: ~/.claude/foreman.lanes/T-4113 on foreman/T-4113
- 2026-11-10T14:24:00Z criterion 1 verify: `python3 plugin/tests/run.py test_core -k measured_nothing` → `python3 plugin/tests/run.py test_bookkeeping -k measured_nothing`
- 2026-11-10T14:24:07Z start point recorded late (no focus had kept one): its diff starts at 5511e78
- 2026-11-10T14:33:10Z done
- 2026-11-10T14:33:19Z committed 11c08a5d2 (1 file)
- 2026-11-10T14:50:39Z merged foreman/T-4113 in merge train
- 2026-11-10T15:00:01Z verified: the full suite is green on b624d8f91, which contains 809607151
- 2026-11-11T08:56:35Z lane removed: ~/.claude/foreman.lanes/T-4113
## Follow-ups captured
## Close fields
CHANGELOG: fm task ac edit judges a criterion on runs of its own verify command: one that only ever matched no test can now take the right check even after that check's runs were recorded under it (only a check already run there may be swapped in) (T-4113)
TITLE: a mistyped criterion can be fixed after the right check ran (T-4113)
LESSON: a 'nothing was measured' exemption has to read the runs of the thing it exempts; reading every run under the same number let unrelated passes lock a typo in for good
NUMBERS: T-4111's close refused 3 times on a criterion naming a module that doesn't exist
DOCS: none: the refusal's own rule
## Measurements
T-4111's close refused 3 times on a criterion naming a module that doesn't exist
## Why not caught
T-2606's test recorded only the typo's own runs; no test recorded a second command under the same criterion, which every finish script that passes --ac N --run does
## Lessons
- a 'nothing was measured' exemption has to read the runs of the thing it exempts; reading every run under the same number let unrelated passes lock a typo in for good
## Files touched
- plugin/lib/sampo/core.py
- plugin/tests/test_bookkeeping.py
