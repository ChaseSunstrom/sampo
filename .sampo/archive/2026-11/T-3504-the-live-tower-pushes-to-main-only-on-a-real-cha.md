---
id: T-3504
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-06T19:06:00Z
updated: 2026-11-08T20:21:21Z
base: ceffd4d9a649d5af88684f81c1edb22787d2a303
base_tree: 693d8553f965dd946d372b98f280f5c864db0bdb
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-06T19:08:41Z
plan0_scope: []
lane_stop: merged 2026-11-08T08:44:26Z
lane_verified: e724d274a4533d5b0a7a6194c9947569984fa370
verified: ok
unproven: [perf-typed]
---
# The live tower pushes to main only on a real change and at most hourly: 738 tower-update commits so far, 103 of the last 228, each a Pages deploy
## Raw request
> The live tower pushes to main only on a real change and at most hourly: 738 tower-update commits so far, 103 of the last 228, each a Pages deploy
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the live tower's push to main skips a change that is only timestamps, commit ids or counters and pushes at most once an hour, and its commit message says sampo — verify with `python3 plugin/tests/run.py test_genesis`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] real-change test and hourly floor in rune.py's push, test-first
## Resume here
## Docs impact
none: the diff changed only rune.py, run.py and test_genesis.py; no docs file.
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_genesis` → exit 0 · Ran 226 tests in 14.5s (25 jobs, 16 at a time; slowest: GenerationReview 14s, ProofBeforePresentation 14s, GenesisRead 8s) / OK [ran] [tree 2cdfc1d12dbe] [world 2f1906870a] (2026-11-06T19:10:54Z)
- (audit self) `read git diff e724d274a^1 e724d274a (rune.publish: _real_change/_lines normalisation, TOWER_GAP hourly throttle via last 'tower update' commit time, skip recording; run.py OPERATOR_SWITCHES TOWER_GAP; test_genesis +29); ran nice test_genesis (456-test group OK)` → clean: timestamp/sha/counter-only diffs skip; a real change within an hour of the last tower-update commit is throttled and keeps its old digest (None) so the next kick retries; a timestamp-only skip records the digest; daily stats/cards still commit; no dest copy while skipped. Tradeoff: digits normalised to 0, so a change in only a number (a count 5 to 6) is treated as not real, as the brief intends [tree 2e10ced241f2] (2026-11-08T15:41:12Z)
- (audit self) `Read merge e724d274 diff: rune.py TOWER_GAP/_lines/_real_change and publish() skip path, test_genesis additions. Checked: digits and hex ids normalized via Counter so only-timestamp change is skipped; missing file in dest counts as real change; site/genesis holds only text so utf-8 read is safe; throttled skip keeps old digest so next kick retries; commit message says sampo` → no issues [tree 5c36e2e359fd] (2026-11-08T17:55:03Z)
- (ac 1) `python3 plugin/tests/run.py test_genesis` → exit 0 · Ran 43 tests in 11.5s (5 jobs, 16 at a time; slowest: GenerationReview 9s, ProofBeforePresentation 9s, GenesisSweep 7s; cpu 27.5 s); 190 more green in the cache / OK [ran] [tree 2be5b9640fbc] [world 3c28630d6b] (2026-11-08T20:20:27Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 918f25eb8)` → as recorded before the merge, after lane tip 918f25eb8 [tree 2be5b9640fbc] (2026-11-08T20:20:27Z)
## Log
- 2026-11-06T19:06:00Z created
- 2026-11-06T19:06:17Z lane: ~/.claude/foreman.lanes/T-3504 on foreman/T-3504
- 2026-11-06T19:08:40Z focused
- 2026-11-06T19:08:41Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-08T04:37:34Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 404 affected test module(s), failing test_run.EnvClassified; blamed: bisection, 2 probe(s) of only test_run.EnvClassified
    
    - ['TOWER_GAP']
    + [] : 
      TOWER_GAP: add 'TOWER_GAP' to run.OPERATOR_SWITCHES in plugin/tests/run.py (if it changes behaviour under test) or to HARNESS_ENV in plugin/tests/test_run.py (a path, setting or identity tests may inherit)
    
    ----------------------------------------------------------------------
    Ran 1 test in 0.047s
    
    FAILED (failures=1)
    
      failed class: test_run.EnvClassified
    
    Ran 6151 tests in 346.5s (3122 jobs, 16 at a time; slowest: Rendered 123s, LeanKindGateHookDelay 67s, LeanKindGateRules 61s); 1603 more green in the cache
    
    FAILED (1 classes: test_run.EnvClassified)
- 2026-11-08T06:09:32Z land: parked: its merge turns the gates red: python3 plugin/tests/run.py on 404 affected test module(s), failing test_run.EnvClassified; blamed: bisection, 2 probe(s) of only test_run.EnvClassified
    
    - ['TOWER_GAP']
    + [] : 
      TOWER_GAP: add 'TOWER_GAP' to run.OPERATOR_SWITCHES in plugin/tests/run.…
- 2026-11-08T06:51:43Z focused
- 2026-11-08T08:44:26Z merged foreman/T-3504 in merge train
- 2026-11-08T08:50:29Z verified: the full suite is green on ff58bfa51, which contains e724d274a
- 2026-11-08T17:59:01Z close-prep: self audit recorded
- 2026-11-08T20:21:14Z done
- 2026-11-08T20:21:21Z lane removed: ~/.claude/foreman.lanes/T-3504
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2555 [FEATURE S, done, 2 steps] fm ship retries its push when main moved between the last check and the push, through the same re-pick check, up to 3 tries — lesson: a…
- T-2955 [FIX M, done, 2 steps] fm ship can't ship a branch that touched a file fm genesis live keeps publishing to main: the tower's commits make the replay fall back to …
- decision 2026-10-30: [outward] Turn on fm genesis live for the Foreman repo: tower changes push site/genesis data to origin main automatically
- T-2527 [FEATURE M, done, 2 steps] fm ci-watch --last-ship watches the main commit the newest fm ship pushed — lesson: a falsy test on an optional CLI value turns a faile…
- similar finished tasks took 2–2 steps
## Close fields
CHANGELOG: The live tower now pushes to main only when something really changed (not just timestamps, commit ids or counters) and at most once an hour, so it no longer floods main with a Pages deploy per update. (T-3504)
TITLE: Live tower pushes only on a real change, at most hourly (T-3504)
DOCS: none: the diff changed only rune.py, run.py and test_genesis.py; no docs file.
NUMBERS: none: no before/after was measured; the task's own figure is the starting point (738 tower-update commits, 103 of the last 228), and the new tests prove the skip and the hourly floor.
## Measurements
none: no before/after was measured; the task's own figure is the starting point (738 tower-update commits, 103 of the last 228), and the new tests prove the skip and the hourly floor.
## Files touched
- plugin/tests/test_genesis.py
