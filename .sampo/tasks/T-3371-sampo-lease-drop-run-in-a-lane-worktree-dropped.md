---
id: T-3371
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-06T06:20:48Z
updated: 2026-11-18T11:38:25Z
base_note: 
base: b3a6f450dbaf518f159e30396e09f61330310d82
base_tree: 0200ff70c8ef605015f89f1ee5e4dece548ea0ba
predict_minutes: 8
predict_attempts: 1
plan0_at: 2026-11-06T06:28:16Z
plan0_scope: []
builder_returned: 2026-11-06T07:07:04Z
lane_stop: merged 2026-11-18T10:02:07Z
lane_verified: 56d6c903e7e9bca648a3dabd2a4cfc25ff5ecf03
verified: ok
unproven: [typed]
---
# Sampo lease drop run in a lane worktree dropped leases it never claimed (claims.py,…
## Raw request
> FIX: sampo lease drop run in a lane worktree dropped leases it never claimed (claims.py, mandate.py, sync.py, cli.py held by other lanes; T-3266 builder report 2026-11-06): drop must only release the caller's own session/lane leases
## Interpretation
Reading 1: identity is session+active task plus lane-<id> pre-claims. Reading 2: identity is the whole session, ruled out because lanes share the main session id (T-1216).
## Assumptions (confidence)
## Acceptance criteria
- [x] lease drop releases only caller's leases and its lane pre-claims — verify with `python3 plugin/tests/run.py test_claims`
## Non-goals
## Approach (options → choice → why)
1) mine() keyed session+task, add lane pre-claims and unseen-task guard; likely outcome: exact drops. 2) use what exists: the lease's own session/task fields already identify the holder, which is option 1's base; fails if tasks are unseen. 3) do less: refuse bare drop in lanes; fails because lanes lose cleanup. Choice 1 (90%): smallest change in the shared predicate.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test then fix mine() in bus.py
## Resume here
## Docs impact
none beyond the lane's test and help text
## Verification evidence
- (ac 1) `python3 -m unittest plugin/tests/test_claims.py 2>&1 | tail -30` → ✗ exit 1 (never ran: the test module test_claims couldn't import) · Ran 1 test in 0.000s / FAILED (errors=1) (ran] (tree 0f4f85918c56] (world 2f1906870a] (2026-11-06T06:28:42Z)
- (step 1) `python3 -m unittest discover -s plugin/tests -t plugin/tests -p test_claims.py` → exit 0 · Ran 20 tests in 11.813s / OK (ran] (tree ccc3ef9fbb1c] (world 2f1906870a] (2026-11-06T06:30:00Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_bus test_claims test_cli test_doctor test_kalevala test_left_out test_louhi_models test_mint test_models test_rename_scan test_verify_alias && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · Ran 539 tests in 541.9s (135 jobs, 16 at a time; slowest: AffectedPairs 257s, TaskLifecycle 20s, LouhiModels 13s) / FAILED (3 classes: test_bus.Lease, test_cli.AffectedPairs, test_left_out.LeftOut) (ran] (tree ccc3ef9fbb1c] (world 2f1906870a] (2026-11-06T06:39:05Z)
- (step 1) `python3 plugin/tests/run.py test_bus.Lease test_claims` → exit 0 · Ran 29 tests in 58.1s (16 jobs, 16 at a time; slowest: ClaimsReview 3s, Lease 3s, Stop 2s) / OK (ran] (tree 1d3d61d6de50] (world 2f1906870a] (2026-11-06T06:48:21Z)
- (step 1) `python3 plugin/tests/run.py test_claims test_lanes.Lanes.test_a_lanes_bare_drop_releases_its_own_leases_and_pre_claim_only` → exit 0 · Ran 24 tests in 19.9s (16 jobs, 16 at a time; slowest: ClaimsReview 3s, Stop 2s, Claims.test_a_bare_drop_with_no_active_task_frees_only_closed_or_taskless_leases 1s) / OK (ran] (tree 9a0d4f5e0ff5] (world 2f1906870a] (2026-11-06T07:06:57Z)
- (audit intent) `reviewer read cmd_lease and mine() against the criteria and test` → a bare drop releases only the caller's leases and its lane pre-claim; another holder's needs --force, logged and mailed [tree ef59db617ca2] (2026-11-18T04:04:21Z)
- (audit adversary) `reviewer checked id sanitising, --force validation, redaction` → ok [tree ef59db617ca2] (2026-11-18T04:04:21Z)
- (audit maintainer) `reviewer read the merge diff and counted tests` → both sides' tests kept (267 vs 266) [tree ef59db617ca2] (2026-11-18T04:04:21Z)
- `python3 plugin/tests/run.py test_claims` → ✗ exit 1 · Ran 23 tests in 9.9s (5 jobs, 8 at a time; slowest: Claims 3s, ClaimsReview 2s, Stop.test_claims_about_other_steps_or_tasks_do_not_trip_the_gate 1s; cpu 12.1 s); 15 more green in the cache / FAILED (1 classes: test_claims.Claims) (start tree + this task's tests) [ran] [tree ef59db617ca2] [world c30dcdb9a4] (2026-11-18T10:16:22Z)
- `python3 plugin/tests/run.py test_claims` → exit 0 · Ran 38 tests in 7.8s (5 jobs, 8 at a time; slowest: Claims 3s, ClaimsReview 1s, Stop 1s; cpu 11.0 s) / OK [ran] [tree ef59db617ca2] [world c30dcdb9a4] (2026-11-18T10:16:22Z)
- (audit intent) `cmd_lease and mine() against the criteria and test at the lane tip (no change since the reviewer pass)` → met: a bare drop releases only the caller's leases and its lane pre-claim; another holder's needs --force, logged and mailed [tree ef59db617ca2] (2026-11-18T10:20:56Z)
- (audit adversary) `id sanitising, --force validation, redaction` → held [tree ef59db617ca2] (2026-11-18T10:20:56Z)
- (ac 1) `python3 plugin/tests/run.py test_claims` → exit 0 · Ran 21 tests in 6.5s (5 jobs, 8 at a time; slowest: ClaimsReview 2s, Take 1s, Stop.test_claims_about_other_steps_or_tasks_do_not_trip_the_gate 1s; cpu 8.6 s); 17 more green in the cache / OK [ran] [tree 61c0de0a4b5a] [world c30dcdb9a4] (2026-11-18T11:30:49Z)
- (audit intent) `a reviewer pass per lens on the lane diff before train 2 (recorded on the task), re-read at the lane tip; landed through train 2's gate` → met; a bare lease drop releases only the caller's leases and its lane pre-claim, another holder's needs --force [tree 61c0de0a4b5a] (2026-11-18T11:30:49Z)
- (audit adversary) `a reviewer pass per lens on the lane diff before train 2 (recorded on the task), re-read at the lane tip; landed through train 2's gate` → id sanitising, --force validation and redaction checked; held [tree 61c0de0a4b5a] (2026-11-18T11:30:49Z)
## Log
- 2026-11-06T06:20:48Z created
- 2026-11-06T06:22:41Z also (T-3352 builder): sampo lease drop with no args reported 'Dropped 0' while the lane held three leases; the lane-vs-session identity of drop is inconsistent both ways
- 2026-11-06T06:27:51Z planned: it has criteria and steps
- 2026-11-06T06:28:14Z focused
- 2026-11-06T06:28:16Z predicted from its closes: 8 min, 1 attempt(s)
- 2026-11-06T07:00:26Z focused
- 2026-11-06T07:02:08Z focused
- 2026-11-06T07:06:17Z focused
- 2026-11-06T09:43:39Z criterion 1 verify: `python3 -m unittest plugin/tests/test_claims.py` → `python3 plugin/tests/run.py test_claims`
- 2026-11-06T09:43:39Z criterion 1 verify moved from a bare 'python3 -m unittest' form (fails from the repo root, where lane merge runs it) to plugin/tests/run.py (T-3411 makes this automatic)
- 2026-11-08T06:09:32Z land: parked: conflicts with foreman/build: plugin/tests/test_lanes.py
- 2026-11-18T03:26:17Z focused
- 2026-11-18T03:26:30Z focused
- 2026-11-18T04:04:22Z check started on 1fcae97b5 (pid 1188333, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-3371.log)
- 2026-11-18T04:19:04Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-18T10:02:07Z merged worktree-agent-a8f347513a4f6aa2c in merge train
- 2026-11-18T10:06:28Z land: close refused: T-3371 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-3371 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3371 --run "<test cmd>", both times), or say why there is none (sampo task set T-3371 --section "Regression test" --text "none: <why>"); its lane … @ 5516e4bb033d 1fcae97b5 2b4e6afe56d6
- 2026-11-18T10:07:38Z verified: the full suite is green on 598919ed6, which contains 56d6c903e
- 2026-11-18T10:12:51Z land --merged: left active: T-3371 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-3371 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3371 --run "<test cmd>", both times), or say w…
- 2026-11-18T11:30:55Z done
- 2026-11-18T11:38:25Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a8f347513a4f6aa2c
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2870 [FIX S, done, 1 steps] Sampo lease drop run from a builder lane drops every lease the session holds (16 at once…
- T-3321 [FEATURE M, active, 3 steps] Fleet part 1: claims on git refs: take, renew, release and list claims under refs/sampo/<slug>/claim/<key> by atomic compare-and-swap…
- T-3283 [FIX S, done, 2 steps] A builder's lease take isn't refused by another lane's brief pre-claim (advisory since T-1138 for edits, still refusing in fm lease take) —…
- decision 2026-10-16: T-1032 plan: automatic failure→fix pairing in the hooks, recall across projects, pre-run warning, feedback counts, fm fix CLI, git transport via fm …
- similar finished tasks took 1–2 steps
## Close fields
CHANGELOG: sampo lease drop releases exactly the caller's own leases and its lane's pre-claims; dropping another's needs --force, which is logged and mailed (T-3371).
TITLE: Lease drop releases only the caller's own leases (T-3371)
LESSON: A release verb's default scope is the caller's own claims; reaching another holder's is a separate, logged act, and its test seeds two holders.
DOCS: none beyond the lane's test and help text
WHY-NOT-CAUGHT: no test held two sessions' leases when one dropped; test_lease's two-holder case now pins it.
## Why not caught
no test held two sessions' leases when one dropped; test_lease's two-holder case now pins it.
## Lessons
- A release verb's default scope is the caller's own claims; reaching another holder's is a separate, logged act, and its test seeds two holders.
## Files touched
- plugin/tests/test_claims.py
- plugin/tests/test_lanes.py
