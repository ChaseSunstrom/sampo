---
id: T-3812
type: SECURITY
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-08T03:17:05Z
updated: 2026-11-08T04:11:40Z
base: b69c1086fb634d0982f0ebb6a20c4364356188b2
base_tree: 2c45c4b1edf5f53976f6e37cf18bb92c89057481
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-08T03:17:23Z
plan0_scope: []
lane_stop: merged 2026-11-08T03:52:25Z
lane_verified: b50a2007ad3d3f54fa017cdddca0d47ef1deeb0c
verified: strong
---
# Risk budget: forgiveness of a guard block never covers credentials, system, self-authorize or confine, needs the same program as the block, and is capped at 3 a session a day
## Raw request
> Risk budget: forgiveness of a guard block never covers credentials, system, self-authorize or confine, needs the same program as the block, and is capped at 3 a session a day
## Interpretation
Reading 1 (taken): forgiveness exists for false refusals with an obvious rewrite (rm of an outside path rewritten to a relative one, a pipe split off); an agent probing the guard must not be able to clear its points by following each blocked attempt with a similar allowed call, so the categories where a block is rarely false (credentials, system, self-authorize, confine) are never forgiven, the rewrite must run the same program, and a session gets at most 3 forgivenesses a day. Reading 2 (ruled out): drop forgiveness: the false-refusal case T-3752 fixed would come back.
## Assumptions (confidence)
## Acceptance criteria
- [x] a credentials or system block stays spent after a similar allowed call; a rewrite with another program stays spent; the fourth forgiveness in a day for one session is refused — verify with `nice -n 10 python3 plugin/tests/run.py test_risk -k forgiv`
- [x] the risk suite stays green — verify with `nice -n 10 python3 plugin/tests/run.py test_risk`
## Non-goals
- Changing which calls the guard blocks.
## Approach (options → choice → why)
1) Narrow risk.forgive: a FORGIVABLE set, the same first word, a per-session daily count in the pending file. Likely outcome: the probing loop costs a point per attempt again; the rm rewrite still forgiven. Fails if: a false refusal in a never-forgiven category stays spent (acceptable: rare, and the user can lift the budget). 2) Do less: halve a forgiven point instead of zeroing it: still lets probing cost half. 3) Use what exists: only forgive after a user approval: no user is there in full auto, so every false refusal would spend.

Choice 1 (85%): the review's three narrowings in the one function.
## Risks and rollback
## Execution prompt
## Steps
1. [x] categories, same program and daily cap in risk.forgive; tests
## Resume here
## Docs impact
none: risk budget internals
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_risk -k forgiv` → ✗ exit 1 · Ran 1 tests in 9.8s (1 jobs, 16 at a time; slowest: RiskOff 0s) / FAILED (1 classes: test_risk.RiskOff) [ran] [tree 8eeb93cde160] [world 3c28630d6b] (2026-11-08T03:17:55Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_risk` → ✗ exit 1 · Ran 18 tests in 3.2s (2 jobs, 16 at a time; slowest: Risk 1s, RiskOff 1s) / FAILED (1 classes: test_risk.RiskOff) [ran] [tree 01e519278a68] [world 3c28630d6b] (2026-11-08T03:18:19Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_risk` → exit 0 · Ran 0 tests in 1.0s (0 jobs, 16 at a time; slowest: ); 18 more green in the cache / OK [ran] [tree bb2be6ab00a3] [world 3c28630d6b] (2026-11-08T03:19:29Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_risk -k forgiv` → exit 0 · Ran 1 tests in 0.9s (1 jobs, 16 at a time; slowest: RiskOff 0s) / OK [ran] [tree bb2be6ab00a3] [world 3c28630d6b] (2026-11-08T03:19:30Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py test_risk` → exit 0 · Ran 5 tests in 3.1s (1 jobs, 16 at a time; slowest: RiskOff 1s); 13 more green in the cache / OK [ran] [tree bb2be6ab00a3] [world 3c28630d6b] (2026-11-08T03:19:34Z)
- `python3 plugin/tests/run.py test_risk -k forgiveness_skips` → ✗ exit 1 · Ran 1 tests in 2.6s (1 jobs, 16 at a time; slowest: RiskOff 0s) / FAILED (1 classes: test_risk.RiskOff) (start tree + this task's tests) [ran] [tree bb2be6ab00a3] [world 3c28630d6b] (2026-11-08T03:19:38Z)
- `python3 plugin/tests/run.py test_risk -k forgiveness_skips` → exit 0 · Ran 1 tests in 0.9s (1 jobs, 16 at a time; slowest: RiskOff 0s) / OK [ran] [tree bb2be6ab00a3] [world 3c28630d6b] (2026-11-08T03:19:38Z)
- (audit adversary) `the automated review's three asks are in: no forgiveness for credentials, system, self-authorize, confine; the same first word; a per-session daily cap of 3 kept in the pending file (note_block now keeps the counts, which its expiry filter would have wiped); a probing loop on a sure category costs a point per attempt (test)` → no issues [tree bb2be6ab00a3] (2026-11-08T03:19:51Z)
- (audit intent) `T-3752's false-refusal case (an rm rewritten to a relative path) is still forgiven; the probing gap is closed` → no issues [tree bb2be6ab00a3] (2026-11-08T03:19:51Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_risk -k forgiv` → exit 0 · Ran 1 tests in 3.2s (1 jobs, 16 at a time; slowest: RiskOff 1s) / OK [ran] [tree 67c0298e6ed1] [world 3c28630d6b] (2026-11-08T04:08:19Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py test_risk` → exit 0 · Ran 13 tests in 5.2s (1 jobs, 16 at a time; slowest: Risk 2s); 5 more green in the cache / OK [ran] [tree 67c0298e6ed1] [world 3c28630d6b] (2026-11-08T04:08:19Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 76a634dad)` → as recorded before the merge, after lane tip 76a634dad [tree 67c0298e6ed1] (2026-11-08T04:08:19Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 76a634dad)` → as recorded before the merge, after lane tip 76a634dad [tree 67c0298e6ed1] (2026-11-08T04:08:19Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 76a634dad)` → as recorded before the merge, after lane tip 76a634dad [tree 67c0298e6ed1] (2026-11-08T04:08:19Z)
## Log
- 2026-11-08T03:17:05Z created
- 2026-11-08T03:17:17Z lane: ~/.claude/foreman.lanes/T-3812 on foreman/T-3812
- 2026-11-08T03:17:23Z focused
- 2026-11-08T03:17:23Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-08T03:52:25Z merged foreman/T-3812 in merge train
- 2026-11-08T04:02:48Z verified: the full suite is green on a676c0028, which contains b50a2007a
- 2026-11-08T04:11:34Z done
- 2026-11-08T04:11:38Z committed c3d7d0d58 (1 file)
- 2026-11-08T04:11:40Z lane removed: ~/.claude/foreman.lanes/T-3812
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3752 [FEATURE M, active, 4 steps] Risk budget off switch, global or per project, typed by the user: /fm-risk off|on [here] in the Claude Code mod (user-typed, like /fm…
- research T-1929-review: Changes needed. The three caps are now unliftable and `check()` ordering is sound. One refusal in the same class is still liftable, and the `unan…
- research T-1924-review: Verdict: changes needed.** One adversary finding is real and new. The relative-`cd` change lets a line pass that was refused before. I ran nothin…
- decision 2026-10-31: User's blanket approval (13:2xZ) applied: T-2246 (cold-read FAILs block only when they quote the clause they break), T-2247 (steer provenance) and T…
## Close fields
CHANGELOG: The risk budget forgives a guard block only when it was a likely false refusal: an rm outside the project, a destructive git call or a piped shell, rewritten with the same program; credentials, system, self-authorize and confine blocks always cost their point, and a session is forgiven at most three times a day, so an agent can't clear its points by following each blocked attempt with a similar allowed call (T-3812)
TITLE: Risk budget: narrower forgiveness of guard blocks (T-3812)
LESSON: Any rule that lets an agent's own later action cancel a penalty is a way to probe for free: limit it to the false refusals it was made for, tie it to the same program, and cap it.
NUMBERS: none: no metric moves
DOCS: none: risk budget internals
## Measurements
none: no metric moves
## Lessons
- Any rule that lets an agent's own later action cancel a penalty is a way to probe for free: limit it to the false refusals it was made for, tie it to the same program, and cap it.
## Plan gaps
- failed first: step 1 categories, same program and daily cap in risk.forgive; tests
## Files touched
- CHANGELOG.md
- plugin/lib/sampo/risk.py
- plugin/tests/test_risk.py
