---
id: T-7015
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-26T23:48:20Z
updated: 2026-11-27T00:12:55Z
asked: derived
builder_model: haiku
base: 2bf970b5705cd956080a8263d9a5d8a92d3505fc
base_tree: db542a344127a148e509f7e916aea852b47c0988
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-26T23:51:31Z
plan0_scope: []
builder_returned: 2026-11-26T23:56:07Z
returned_tip: b14d0cb1c226165da0e1d992d93230881fb41460
pilot_for: 2026-11-26T23:56:07Z
review_tree: 88670170c877
pilot_tip: f465d6d1f977e08dd118927816c32b91f5196171
pilot_code: a89836bd164a
pilot_ok: []
changes_asked: lane-pilot
changes_asked_at: 2026-11-26T23:58:32Z
changes_asked_tree: ac10e5597d08
pilot_done_at: 2026-11-26T23:59:13Z
pilot_exc_tip: f465d6d1f977e08dd118927816c32b91f5196171
pilot_exc_tries: 1
pilot_done_for: 2026-11-26T23:56:07Z
pilot_done_tip: f465d6d1f977e08dd118927816c32b91f5196171
pilot_outcome: exception
inferred_deps: [T-5733]
inferred_why: T-5733: named in its request
reviewed_tip: c029cf503a6c7462845600df1684a333be030af9
ptier: small
ptier_why: claimed S
accepted_tip: c029cf503a6c7462845600df1684a333be030af9
accepted_at: 1795737703.1
lane_stop: merged 2026-11-27T00:12:27Z
verified: strong
---
# Accept speed gate: getattr(os, "O_NOFOLLOW", 0) is read as a child process (T-5733 refused with no override)
## Raw request
> Accept speed gate: getattr(os, "O_NOFOLLOW", 0) is read as a child process (T-5733 refused with no override)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] An added getattr(os, "O_NOFOLLOW", 0) or getattr(subprocess, "DEVNULL") line passes the hook-path speed check; getattr(subprocess, "run")( and getattr(os, "system") still refuse — verify with `python3 plugin/tests/run.py test_lanes -k SpeedGetattr`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Red test class SpeedGetattr in plugin/tests/test_lanes.py: constant attributes pass, spawn attributes (run, Popen, system, spawn*, exec*, fork) refuse
2. [x] Narrow SPEED_SPAWN's getattr alternative in plugin/lib/sampo/lanes.py (~3445) to a spawn-word attribute name, as the module.attr( alternative already is
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k SpeedGetattr` → ✗ exit 1 · run.py: no test matches test_lanes with -k SpeedGetattr [ran] [world c30dcdb9a4] (2026-11-26T23:48:41Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k SpeedGetattr` → ✗ exit 1 · run.py: no test matches test_lanes with -k SpeedGetattr [ran] [world c30dcdb9a4] (2026-11-26T23:49:25Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k SpeedGetattr` → ✗ exit 1 · run.py: no test matches test_lanes with -k SpeedGetattr [ran] [world c30dcdb9a4] (2026-11-26T23:50:20Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k SpeedGetattr` → ✗ exit 1 · Ran 3 tests in 14.0s (1 jobs, 16 at a time; slowest: SpeedGetattr 4s; cpu 8.4 s) / FAILED (1 classes: test_lanes.SpeedGetattr) [ran] [tree 5f7bd8d23b8c] [world c30dcdb9a4] (2026-11-26T23:52:04Z)
- (audit intent) `lead read b14d0cb1c, the pilot fix round f465d6d1f and the comment fix; reran test_lanes -k Speed in the lane: OK` → getattr(os, 'O_NOFOLLOW', 0) and other ALL-CAPS constants no longer refuse on a hook path; T-5733's accept is unblocked [tree 6ee306b60017] (2026-11-27T00:01:40Z)
- (audit adversary) `lead read the narrowed SPEED_SPAWN alternative` → fails closed: only a quoted ALL-CAPS name passes; spawn words, startfile, dunder names, variables and conditionals still refuse; module aliases are covered by SPEED_IMPORT [tree 6ee306b60017] (2026-11-27T00:01:40Z)
- `python3 plugin/tests/run.py test_lanes -k Speed` → ✗ exit 1 · Ran 45 tests in 22.8s (32 jobs, 16 at a time; slowest: SpeedGetattr 4s, SpeedStandingAccept.test_each_blocking_call_on_a_hook_path_blocks_accept 2s, SpeedStandingAccept.test_the_other_ways_to_start_or_wait_a_child_block_too 2s; cpu 32.0 s; waited 11 s of 23 s wall for a slot (47%), 114 s summed over jobs) / FAILED (1 classes: test_lanes.SpeedGetattr) (start tree + this task's tests) [ran] [tree 6ee306b60017] [world c30dcdb9a4] (2026-11-27T00:04:13Z)
- `python3 plugin/tests/run.py test_lanes -k Speed` → exit 0 · Ran 45 tests in 13.2s (32 jobs, 16 at a time; slowest: SpeedGetattr 4s, SpeedStandingAccept.test_each_blocking_call_on_a_hook_path_blocks_accept 2s, SpeedStandingAccept.test_the_other_ways_to_start_or_wait_a_child_block_too 1s; cpu 25.9 s; waited 8 s of 13 s wall for a slot (62%), 81 s summed over jobs) / OK [ran] [tree 6ee306b60017] [world c30dcdb9a4] (2026-11-27T00:04:13Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k SpeedGetattr` → exit 0 · Ran 3 tests in 3.7s (1 jobs, 16 at a time; slowest: SpeedGetattr 3s; cpu 3.5 s) / OK [ran] [tree 93c5886069b6] [world c30dcdb9a4] (2026-11-27T00:12:38Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k SpeedGetattr` → exit 0 · Ran 3 tests in 3.7s (1 jobs, 16 at a time; slowest: SpeedGetattr 3s; cpu 3.5 s) / OK [ran] [tree 93c5886069b6] [world c30dcdb9a4] (2026-11-27T00:12:38Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k SpeedGetattr` → exit 0 · Ran 3 tests in 3.7s (1 jobs, 16 at a time; slowest: SpeedGetattr 3s; cpu 3.5 s) / OK [ran] [tree 93c5886069b6] [world c30dcdb9a4] (2026-11-27T00:12:38Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c029cf503)` → as recorded before the merge, after lane tip c029cf503 [tree 93c5886069b6] (2026-11-27T00:12:38Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c029cf503)` → as recorded before the merge, after lane tip c029cf503 [tree 93c5886069b6] (2026-11-27T00:12:38Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c029cf503)` → as recorded before the merge, after lane tip c029cf503 [tree 93c5886069b6] (2026-11-27T00:12:38Z)
## Log
- 2026-11-26T23:48:20Z created
- 2026-11-26T23:49:55Z set priority=urgent
- 2026-11-26T23:50:28Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-7015.builder.md
- 2026-11-26T23:51:31Z focused
- 2026-11-26T23:51:31Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-26T23:51:41Z focused
- 2026-11-26T23:58:33Z lane pilot: changes needed: intent, adversary, edge after 1 fix round (sampo audit prep needs a git repository); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-26T23:59:13Z lane pilot: reviewed at f465d6d1f977, changes needed: waiting for the builder's next commit
- 2026-11-27T00:12:27Z merged worktree-agent-a22808a7ab71476ad in merge train
- 2026-11-27T00:12:44Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-27T00:12:47Z done
- 2026-11-27T00:12:47Z land: close commit pending
- 2026-11-27T00:12:54Z committed 6475a2ce3 (1 file)
- 2026-11-27T00:12:55Z land: close committed
- 2026-11-27T00:12:55Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a22808a7ab71476ad
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5716 [PERFORMANCE M, done, 3 steps] Gate ledger: each gate's cost and catches by process tier — lesson: A ledger reader must count every writer's event, not only the j…
- T-6168 [FEATURE M, done, 3 steps] Speed is a standing criterion of every lane. (1) builder_brief names the hot path the… — lesson: A timing flag must compare like with l…
- T-6227 [SECURITY S, done, 2 steps] T-6194's clear pass deletes by path string (os.walk + os.unlink, scandir + unlink): a… — lesson: A delete that re-resolves a checked p…
- decision 2026-11-25: T-5716: a mistyped lane accept --audit that argparse itself refuses (arity) logs no gate event; the gate ledger counts only refusals that reach acce…
## Close fields
CHANGELOG: The accept speed gate no longer refuses a getattr that reads an ALL-CAPS constant such as os.O_NOFOLLOW on a hook path; any other getattr on a spawn module still refuses. (T-7015)
TITLE: Accept speed gate: a getattr of an ALL-CAPS constant is no spawn (T-7015)
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/lanes.py
- .fm-scratch/probe.py
- .fm-scratch/probe2.py
