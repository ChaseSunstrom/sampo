---
id: T-8835
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T13:45:17Z
updated: 2026-12-03T05:20:30Z
asked: derived
base: 649455a6fe3227effb9a0ab35267707cd14f0b94
base_tree: fd731e8b02854f9c338980e51b1e6b9f4f13c7f7
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-30T13:45:22Z
plan0_scope: []
ptier: small
ptier_why: claimed S
verified: ok
review_tree: f549ca87a1fb
deferred_to: T-8862
deferred_tree: f549ca87a1fb
reviewed_tip: 80eb6c090920eb866bb1573bc8fd5cbdf682e4fc
accepted_tip: 80eb6c090920eb866bb1573bc8fd5cbdf682e4fc
accepted_at: 1796050355.7
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-30T17:03:12Z
---
# FIX: T-6650 round 3 review: the SAMPO_ env guard misses a concatenated read, and two pops remove names mirror_env already moved
## Raw request
> FIX: T-6650 round 3 review: the SAMPO_ env guard misses a concatenated read, and two pops remove names mirror_env already moved
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the guard flags a SAMPO_ + name read and the release/train pops are gone — verify with `python3 plugin/tests/run.py test_core -k SAMPO_env`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] tighten the guard, drop the dead SAMPO_ pops
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_core -k SAMPO_env` → exit 0 · Ran 1 tests in 2.3s (1 jobs, 16 at a time; slowest: SampoEnvNames 1s; cpu 2.0 s) / OK [ran] [tree 0a9ceb0ffe14] [world c30dcdb9a4] (2026-11-30T13:50:29Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k SAMPO_env` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T13:50:29Z [ran] [tree 0a9ceb0ffe14] [world c30dcdb9a4] (2026-11-30T13:50:47Z)
- (audit self) `reviewer pass (intent, maintainer, edge, operator, adversary) on T-6650 round 2: two LOW findings, both fixed here; the scrub pops stay because a name set after import is not mirrored` → no findings [tree 0a9ceb0ffe14] (2026-11-30T13:50:47Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 0a9ceb0ffe14] (2026-11-30T14:45:13Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 0a9ceb0ffe14] (2026-11-30T14:45:13Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 0a9ceb0ffe14] (2026-11-30T14:45:14Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree f549ca87a1fb] (2026-11-30T14:52:31Z)
- (audit intent) `fm audit run (findings deferred to T-8862)` → ok [tree f549ca87a1fb] (2026-11-30T14:52:31Z)
- (audit adversary) `fm audit run (findings deferred to T-8862)` → ok [tree f549ca87a1fb] (2026-11-30T14:52:32Z)
- (audit edge) `fm audit run (findings deferred to T-8862)` → ok [tree f549ca87a1fb] (2026-11-30T14:52:32Z)
- (audit maintainer) `fm audit run (findings deferred to T-8862)` → ok [tree f549ca87a1fb] (2026-11-30T14:52:33Z)
## Log
- 2026-11-30T13:45:17Z created
- 2026-11-30T13:45:22Z focused
- 2026-11-30T13:45:22Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-30T13:45:30Z focused
- 2026-11-30T13:51:00Z done
- 2026-11-30T14:57:15Z merged foreman/T-6650 in merge train
- 2026-11-30T17:03:12Z merged foreman/T-6650 in merge train
- 2026-12-03T05:20:30Z lane removed: ~/.claude/foreman.lanes/T-6650
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8155 [SECURITY M, blocked, 2 steps] SECURITY: the state guard misses a state variable set inside a relative script run after…
- decision 2026-11-30: Dead SAMPO_ pops in release.py and the spawn read got their FOREMAN_ twin
- research T-7045-review: T-7045 review (sampo:fm-reviewer, round 1), verified findings and disposition
- T-7540 [FIX S, blocked, 1 steps] FIX: guard review round: env long-option prefixes, FIFO-safe gitdir read, one folder parser, CHANGELOG accuracy (T-5379)
## Regression test
none: the guard now also catches a built SAMPO_ + name read, which no current line has, so the start tree is green too; the match was checked directly (it flags the concatenated read and not an in-test string)
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Files touched
- plugin/tests/test_core.py
- plugin/lib/sampo/release.py
- plugin/lib/sampo/train.py
