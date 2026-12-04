---
id: T-8072
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py]
depends_on: []
source: discovered
created: 2026-11-29T16:14:44Z
updated: 2026-11-29T17:52:02Z
asked: derived
base: f97fe0b015b65da696266c9d02b412be54f0039a
base_tree: 40dbbca00c5c45970b87b212d822531f9d002467
reviewed_tip: 0d4ca01661c31dc6e20858e8fb31f3e413430dc8
ptier: normal
ptier_why: claimed M; 142 changed lines
accepted_tip: 0d4ca01661c31dc6e20858e8fb31f3e413430dc8
accepted_at: 1795970670.6
lane_stop: merged 2026-11-29T17:17:28Z
verified: strong
---
# A lane blocked at RESUME_CAP with finished work sits forever: nothing escalates it (28…
## Raw request
> FIX: a lane blocked at RESUME_CAP with finished work sits forever: nothing escalates it (28 lanes blocked 2026-11-29); escalate to a sonnet fixer or a builder by block reason, then a human-free close
## Interpretation
Reading 1: no command takes up a blocked lane with no builder stamp (fm lane fixes points at fm lane resume, which refuses). Reading 2: the runner should escalate past RESUME_CAP. Choice: Reading 1 now, the takeover path; runner escalation is a follow-up.
## Assumptions (confidence)
## Acceptance criteria
- [x] a blocked lane with no builder on record and no process in it is taken back by fm lane resume: work kept on its branch, a builder brief carrying its open findings — verify with `python3 plugin/tests/run.py test_lanes.ResumeUnowned test_lanes.ResumeCarriesFindings`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: fm lane resume takes back an unowned blocked lane; refuses one a process stands in
## Resume here
## Docs impact
none: the lane's commits change no docs file (drafted by the land)
## Verification evidence
- `python3 plugin/tests/run.py test_lanes.ResumeUnowned` → ✗ exit 1 · run.py: no test matches test_lanes.ResumeUnowned (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 16ca0724500b] [world c30dcdb9a4] (2026-11-29T16:27:06Z)
- `python3 plugin/tests/run.py test_lanes.ResumeUnowned` → ✗ exit 1 · Ran 3 tests in 34.4s (1 jobs, 16 at a time; slowest: ResumeUnowned 1s; cpu 7.9 s) / FAILED (1 classes: test_lanes.ResumeUnowned) [ran] [tree 16ca0724500b] [world c30dcdb9a4] (2026-11-29T16:27:06Z)
- `python3 plugin/tests/run.py test_lanes.ResumeUnowned` → ✗ exit 1 · Ran 3 tests in 20.7s (1 jobs, 16 at a time; slowest: ResumeUnowned 1s; cpu 19.3 s) / FAILED (1 classes: test_lanes.ResumeUnowned) (start tree + this task's tests) [ran] [tree a05bc37c9cdb] [world c30dcdb9a4] (2026-11-29T16:29:06Z)
- `python3 plugin/tests/run.py test_lanes.ResumeUnowned` → exit 0 · Ran 3 tests in 20.6s (1 jobs, 16 at a time; slowest: ResumeUnowned 1s; cpu 17.8 s) / OK [ran] [tree a05bc37c9cdb] [world c30dcdb9a4] (2026-11-29T16:29:06Z)
- (step 1) `python3 plugin/tests/run.py test_lanes.ResumeUnowned test_lanes.ResumeCarriesFindings` → exit 0 · Ran 2 tests in 45.8s (1 jobs, 16 at a time; slowest: ResumeCarriesFindings 3s; cpu 20.6 s); 3 more green in the cache / OK [ran] [tree a05bc37c9cdb] [world c30dcdb9a4] (2026-11-29T16:32:26Z)
- `python3 plugin/tests/run.py test_lanes.ResumeUnowned` → ✗ exit 1 · Ran 7 tests in 19.4s (1 jobs, 16 at a time; slowest: ResumeUnowned 2s; cpu 18.1 s) / FAILED (1 classes: test_lanes.ResumeUnowned) (start tree + this task's tests) [ran] [tree 9d7426e01339] [world c30dcdb9a4] (2026-11-29T16:43:32Z)
- `python3 plugin/tests/run.py test_lanes.ResumeUnowned` → exit 0 · Ran 0 tests in 10.1s (0 jobs, 16 at a time; slowest: ; cpu 9.6 s); 7 more green in the cache / OK [ran] [tree 9d7426e01339] [world c30dcdb9a4] (2026-11-29T16:43:32Z)
- (step 1) `python3 plugin/tests/run.py test_lanes.ResumeUnowned test_lanes.ResumeCarriesFindings test_lanes.LaneRecovery test_lanes.RecoverAfterStop test_lanes.ReturnedUnheld test_lanes.RecoverPastBacklog test_lanes.Lanes` → exit 0 · Ran 0 tests in 22.4s (0 jobs, 16 at a time; slowest: ; cpu 21.9 s); 261 more green in the cache / OK [ran] [tree 9d7426e01339] [world c30dcdb9a4] (2026-11-29T16:44:01Z)
- (audit adversary) `round 2 of the fm-reviewer adversary findings on resume's unowned take-back: each verified and fixed test-first (a person's block or a later person block refused by _capped; guard park refused; cwds re-read before worktree unlock, in-process PolicyError test); the other-uid /proc read finding declined (same read as orphaned/_lane_left; only root writes another's lane) and captured as T-8090` → 7 ResumeUnowned tests red on the start tree, green now (fm task prove); 261 tests across ResumeUnowned, ResumeCarriesFindings, LaneRecovery, RecoverAfterStop, ReturnedUnheld, RecoverPastBacklog, Lanes green [tree 9d7426e01339] (2026-11-29T16:44:27Z)
- (audit intent) `read the diff against the brief: a capped lane with builder=None and nothing in it is taken back by fm lane resume with its commits on the branch and its pilot findings carried into the new builder brief; active, person-blocked, guard-parked and occupied lanes are refused and kept` → matches the criterion: the dead end (fixes/resume/brief all refusing a capped lane) is gone for machine-capped lanes only; ResumeUnowned's taken-back test reads the new brief's findings section [tree 9d7426e01339] (2026-11-29T16:44:28Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes.ResumeUnowned test_lanes.ResumeCarriesFindings` → exit 0 · Ran 9 tests in 44.9s (2 jobs, 16 at a time; slowest: ResumeUnowned 5s, ResumeCarriesFindings 3s; cpu 24.6 s) / OK [ran] [tree 1afc4ba22362] [world c30dcdb9a4] (2026-11-29T17:18:55Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0d4ca01661)` → as recorded before the merge, after lane tip 0d4ca01661 [tree 1afc4ba22362] (2026-11-29T17:18:55Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0d4ca01661)` → as recorded before the merge, after lane tip 0d4ca01661 [tree 1afc4ba22362] (2026-11-29T17:18:55Z)
## Log
- 2026-11-29T16:14:44Z created
- 2026-11-29T16:22:56Z lane: ~/.claude/foreman.lanes/T-8072 on foreman/T-8072
- 2026-11-29T16:23:11Z planned: it has criteria and steps
- 2026-11-29T16:25:30Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanes.py']
- 2026-11-29T17:17:28Z merged foreman/T-8072 in merge train
- 2026-11-29T17:19:08Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-29T17:19:17Z done
- 2026-11-29T17:19:17Z land: close commit pending
- 2026-11-29T17:52:00Z committed 6210503bf3 (1 file)
- 2026-11-29T17:52:01Z land: close committed
- 2026-11-29T17:52:02Z lane removed: ~/.claude/foreman.lanes/T-8072
## Follow-ups captured
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
none: not given by the lane's builder (drafted by the land; no catch-it-earlier follow-up is filed)
## Lessons
- none: not given by the lane's builder (drafted by the land; its code is on trunk)
## Files touched
- plugin/lib/sampo/lanes.py
- plugin/tests/test_lanes.py
