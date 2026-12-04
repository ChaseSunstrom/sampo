---
id: T-6722
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/miss.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_land_why_not_caught.py]
depends_on: []
source: discovered
created: 2026-11-26T01:50:43Z
updated: 2026-12-03T13:41:38Z
asked: derived
batch: [T-4194, T-4250, T-6173, T-6174, T-6175, T-6176, T-6177, T-6193]
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_lane_train -k shape_run, sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*', ! grep -q '^<<<<<<<' MASTER.md && test "$(git rev-list --parents -n1 HEAD | wc -w)" -eq 3]
lane_branch: foreman/T-6722
base: 3c306c3d5599af885b838c2a7373261cba2a4616
base_tree: 54fccb7e75a5d362606698b8c9ff0eb71ba50784
predict_minutes: 25
predict_attempts: 1
plan0_at: 2026-11-30T02:49:24Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/miss.py, plugin/tests/test_close_fields_why.py]
builder_model: haiku
run_kept: ~/.claude/foreman.lanes/T-6722
pilot_for: tip:3c306c3d5599af885b838c2a7373261cba2a4616
review_tree: 54fccb7e75a5
pilot_tip: 3c306c3d5599af885b838c2a7373261cba2a4616
pilot_inputs: baa7ee5b810c30161c1b5db28130248e36dbe770f00207aefead312525d53e86
pilot_code: 953cd67d7267
pilot_ok: [adversary:3c306c3d5599af885b838c2a7373261cba2a4616, edge:3c306c3d5599af885b838c2a7373261cba2a4616]
changes_asked: lane-pilot
changes_asked_at: 2026-12-02T02:51:32Z
changes_asked_tree: 54fccb7e75a5
pilot_reason: its lane worktree is gone
pilot_done_at: 2026-12-03T05:12:52Z
pilot_exc_tip: 3c306c3d5599af885b838c2a7373261cba2a4616
pilot_exc_tries: 1
pilot_exc_code: 689ba8f5e534
pilot_exc_at: 2026-12-03T05:12:52Z
parked_tip: 3c306c3d5599af885b838c2a7373261cba2a4616
parked_for: T-9507
dead_ask_said: 1f5929c7218a6f4304ae79efbe9fbc189167f2b8
pilot_done_for: tip:3c306c3d5599af885b838c2a7373261cba2a4616
pilot_done_tip: 3c306c3d5599af885b838c2a7373261cba2a4616
pilot_outcome: exception
lane_born: 2026-12-03T05:13:03Z
paused_tree: 4c1ba1447b54a71efb405adfbb89685291dd097f
---
# Batch: FIX: the land's close-field check asks …; Close fields take a WHY-NOT-CAUGHT line…; Repeated failure: refused; R…
## Raw request
> T-4194: FIX: the land's close-field check asks for why-not-caught in words that point at a flag: an M/L FIX lane with a WHY-NOT-CAUGHT line in its Close fields is still told 'why-not-caught missing' at every accept and land (T-4138, T-4175, 2026-11-11), because close_fields has no such key and the close reads the brief's 'Why not caught' section; accept the line in Close fields and name the section in the refusal
> T-4250: Close fields take a WHY-NOT-CAUGHT line: an M or L FIX lane's land close is refused for it today unless the session sets the brief's 'Why not caught' section by hand; the builder contract asks for the line and close_fields reads it into that section
> T-6173: Repeated failure: refused
> 
> The same class of failure, in the land, ship and local logs (the instances are the lines the logs wrote):
> - sampo lane land: T-4138 lands but its close will be refused: why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up (add the lines to its Close fiel…
> - sampo lane land: T-4175 lands but its close will be refused: no CHANGELOG line in its Close fields (add the lines to its Close fields before its train ends)
> 
> Next: name the change that removes this class; its later instances are appended to this task.
> T-6174: Repeated failure: red
> 
> The same class of failure, in the land, ship and local logs (the instances are the lines the logs wrote):
> - parked T-4267: its merge turns the gates red: fm doctor; blamed: the failure output names docs/map/ops-1.md
> - parked T-4359: its merge turns the gates red: python3 plugin/tests/run.py on 401 affected test module(s), failing test_selfcheck.SelfCheck; blamed: the failure output names docs/map/files-lib-1.md
> 
> Next: name the change that removes this class; its later instances are appended to this task.
> T-6175: Repeated failure: ship testing refused
> 
> The same class of failure, in the land, ship and local logs (the instances are the lines the logs wrote):
> - 00:10:56 Ship (T-3429's grant): refused: testing 3 commits on origin main, a snapshot of the head at fab22bb48 (a later head is never in it): python3 plugin/tests/run.py -j 6; testing the 59 affected test file(s) first; test_cli_speed.Fork…
> - 01:14:35 Ship (T-3429's grant): refused: testing 6 commits on origin main, a snapshot of the head at 814512d0b (a later head is never in it): python3 plugin/tests/run.py -j 6; testing the 83 affected test file(s) first; sampo ship: the loa…
> 
> Next: name the change that removes this class; its later instances are appended to this task.
> T-6176: Repeated failure: timed out
> 
> The same class of failure, in the land, ship and local logs (the instances are the lines the logs wrote):
> - 14:21:10 sampo lane land: left for a hand close T-4138: T-4138 not finished: the tests linked to its changes timed out (python3 plugin/tests/run.py test_affected_rules test_affected_symbols test_agents test_ambient test_approve_reads test_…
> - 14:21:11 sampo lane land: left for a hand close T-4375: T-4375 not finished: the tests linked to its changes timed out (python3 plugin/tests/run.py test_accept_check test_accept_harness test_affected_hubs test_affected_rules test_affected_…
> 
> Next: name the change that removes this class; its later instances are appended to this task.
> T-6177: Repeated failure: stopped
> 
> The same class of failure, in the land, ship and local logs (the instances are the lines the logs wrote):
> - 14:21:12   hand close T-4381: T-4381 not finished; failing (recorded):; ac 3: python3 plugin/tests/run.py test_smith_adversary test_code test_code_close_scaffold → ✗ exit 124 · not run class: test_code_tui.Columns / run.py: stopped at its …
> - sampo: refused: T-5907: the local builder stopped (1); the brief's Log says why
> 
> Next: name the change that removes this class; its later instances are appended to this task.
> T-6193: Repeated failure: ship timed out
> 
> The same class of failure, in the land, ship and local logs (the instances are the lines the logs wrote):
> - 22:39:49 subprocess.TimeoutExpired: Command '['sh', '-c', 'sleep 60; true', '20261028-090000-abcd']' timed out after 10 seconds
> - 22:39:49 subprocess.TimeoutExpired: Command '['~/.cache/sampo/run-py/9824630509ad78f4/bin/python3', '-c', 'import time\nwhile True: time.sleep(0.05)']' timed out after 15 seconds
> 
> Next: name the change that removes this class; its later instances are appended to this task.
## Interpretation
Reading 1: do T-4194, T-4250, T-6173, T-6174, T-6175, T-6176, T-6177, T-6193 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6722. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-4194: FIX: the land's close-field check asks for why-not-caught in words that point at a flag: an M/L FIX lane with a WHY-NOT-CAUGHT line in its Close fields is still told 'why-not-caught missing' at every accept and land works — verify with `python3 plugin/tests/run.py test_land -k why_not_caught_close_fields`
- [ ] T-4250: Close fields take a WHY-NOT-CAUGHT line: an M or L FIX lane's land close is refused for it today unless the session sets the brief's 'Why not caught' section by hand works — verify with `python3 plugin/tests/run.py test_land -k why_not_caught_section`
- [ ] T-6173: Repeated failure: refused works — verify with `python3 plugin/tests/run.py test_repeats -k refused_class`
- [ ] T-6174: Repeated failure: red works — verify with `python3 plugin/tests/run.py test_repeats -k red_class`
- [ ] T-6175: Repeated failure: ship testing refused works — verify with `python3 plugin/tests/run.py test_repeats -k ship_testing_class`
- [ ] T-6176: Repeated failure: timed out works — verify with `python3 plugin/tests/run.py test_repeats -k timed_out_class`
- [ ] T-6177: Repeated failure: stopped works — verify with `python3 plugin/tests/run.py test_repeats -k stopped_class`
- [ ] T-6193: Repeated failure: ship timed out works — verify with `python3 plugin/tests/run.py test_repeats -k ship_timed_out_class`
## Non-goals
## Approach (options → choice → why)
1. use what exists: the land close-field check and the brief's 'Why not caught' section, with the repeats log (fm repeats) as the source of the class; fails if: the refusal text names a flag that the close-field parser does not accept, so the same refusal returns. 2. do less: change only the close-field check for why-not-caught (T-4194, T-4250) and leave the repeated-failure entries open; likely outcome: the other six classes recur in the land and ship logs. 3. fix the close-field check, then add one test per repeated-failure class that names the change that removes it, and append later instances to the task as the brief asks; fails if: a class's cause lies in ship or the gate, not in the land check, so the test documents rather than fixes it. Choice 3 (70%): the two close-field members are the root of the land refusals, and the six repeated-failure members need their own named change. The brief does not name test modules, so test_land and test_repeats are the names this plan uses; the criteria fail until those tests exist.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/tests/test_recover.py, plugin/lib/sampo/core.py; past FIXes T-5471, T-5472, T-5475, T-5906, T-6332.
## Execution prompt
## Steps
1. [x] T-4194: FIX: the land's close-field check asks for why-not-caught in words that point at a flag:…
2. [x] T-4250: Close fields take a WHY-NOT-CAUGHT line: an M or L FIX lane's land close is refused for…
3. [x] T-6173: Repeated failure: refused
4. [ ] T-6174: Repeated failure: red  <- CURRENT
5. [ ] T-6175: Repeated failure: ship testing refused
6. [ ] T-6176: Repeated failure: timed out
7. [ ] T-6177: Repeated failure: stopped
8. [ ] T-6193: Repeated failure: ship timed out
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_land -k why_not_caught_close_fields` → exit 0 · Ran 3 tests in 2.5s (1 jobs, 16 at a time; slowest: WhyNotCaughtCloseFields 1s; cpu 2.2 s) / OK [ran] [tree 1ca13580af6c] [world c30dcdb9a4] (2026-11-30T02:52:23Z)
- (step 2) `python3 plugin/tests/run.py test_land -k why_not_caught_section` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: WhyNotCaughtSection 0s; cpu 1.5 s) / OK [ran] [tree 1ca13580af6c] [world c30dcdb9a4] (2026-11-30T02:52:26Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 1ca13580af6c] (2026-11-30T03:40:16Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 54fccb7e75a5] (2026-11-30T03:43:37Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 54fccb7e75a5] (2026-11-30T03:43:39Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 54fccb7e75a5] (2026-11-30T04:30:40Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 54fccb7e75a5] (2026-11-30T04:30:41Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 54fccb7e75a5] (2026-12-01T12:39:34Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 54fccb7e75a5] (2026-12-01T12:39:34Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 54fccb7e75a5] (2026-12-01T18:11:26Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 54fccb7e75a5] (2026-12-01T18:11:27Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 54fccb7e75a5] (2026-12-01T22:59:25Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 54fccb7e75a5] (2026-12-01T22:59:25Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 54fccb7e75a5] (2026-12-02T02:51:42Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 54fccb7e75a5] (2026-12-02T02:51:43Z)
- (ac 3) `timeout 600 python3 plugin/tests/run.py test_repeats -k refused_class 2>&1 | tail -15` → ✗ exit 1 · Ran 2 tests in 29.4s (1 jobs, 14 at a time; slowest: RepeatedFailureRefused 3s; cpu 1.9 s; waited 18 s of 29 s wall for a slot (60%), 18 s summed over jobs) / FAILED (1 classes: test_repeats.RepeatedFailureRefused) [ran] [tree aa3d028faa78] [world c30dcdb9a4] (2026-12-03T05:16:57Z)
- (ac 3) `timeout 600 python3 plugin/tests/run.py test_repeats -k refused_class 2>&1 | tail -12` → exit 0 · Ran 2 tests in 20.2s (1 jobs, 14 at a time; slowest: RepeatedFailureRefused 4s; cpu 2.2 s; waited 11 s of 20 s wall for a slot (56%), 11 s summed over jobs) / OK [ran] [tree 4c1ba1447b54] [world c30dcdb9a4] (2026-12-03T05:17:26Z)
- (step 3) `timeout 600 python3 plugin/tests/run.py test_repeats -k refused_class 2>&1 | tail -12` → exit 0 · Ran 2 tests in 20.2s (1 jobs, 14 at a time; slowest: RepeatedFailureRefused 4s; cpu 2.2 s; waited 11 s of 20 s wall for a slot (56%), 11 s summed over jobs) / OK [ran] [tree 4c1ba1447b54] [world c30dcdb9a4] (2026-12-03T05:17:26Z)
- (step 3) `python3 plugin/tests/run.py test_repeats -k refused_class` → exit 0 · Ran 2 tests in 22.5s (1 jobs, 14 at a time; slowest: RepeatedFailureRefused 3s; cpu 2.1 s; waited 14 s of 22 s wall for a slot (64%), 14 s summed over jobs) / OK [ran] [tree 4c1ba1447b54] [world c30dcdb9a4] (2026-12-03T05:17:54Z)
## Log
- 2026-11-26T01:50:43Z created
- 2026-11-30T02:48:33Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T02:48:53Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/lib/sampo/miss.py, plugin/tests/test_close_fields_why.py
- 2026-11-30T02:49:22Z lane: ~/.claude/foreman.lanes/T-6722 on foreman/T-6722
- 2026-11-30T02:49:24Z focused
- 2026-11-30T02:49:24Z predicted from its closes: 25 min, 1 attempt(s)
- 2026-11-30T02:51:35Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/miss.py', 'plugin/tests/test_close_fields_why.py', 'plugin/tests/test_land_why_not_caught.py']
- 2026-11-30T02:51:37Z scope: widened with plugin/tests/test_land_why_not_caught.py: T-4194/T-4250 pin tests take the test_land module name the batch's verify commands select; the existing test_close_fields_why.py is named for T-4515 and does not match them
- 2026-11-30T02:52:35Z blocked: Steps 1-2 done (T-4194, T-4250: the fix already landed as T-4515; pin tests in plugin/tests/test_land_why_not_caught.py pass, evidence recorded). Steps 3-8 (T-6173..T-6193, the repeated-failure classes refused, red, ship testing refused, timed out, stopped, ship timed out) are not done: each is a land/ship log class whose cause is not located in the current code. Each needs its own diagnosis (which current code path still produces the instance, e.g. the ship snapshot refusal, the timeout wall, the red merge blame) and a removing change; that is more than one unattended pass, so the batch is blocked here, with the lane's commit kept on foreman/T-6722.
- 2026-11-30T03:43:52Z lane pilot: changes needed: intent after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T04:30:45Z lane pilot: changes needed: intent after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T05:23:31Z lane pilot: reviewed at 3c306c3d5599, changes needed: waiting for the builder's next commit
- 2026-11-30T06:17:51Z lane pilot: reviewed at 3c306c3d5599, changes needed: waiting for the builder's next commit
- 2026-11-30T06:41:06Z overlap: T-8667 (in T-8672) builder reports carry edges and siblings swept (brainstorm T-8623)
- 2026-11-30T07:08:37Z lane pilot: reviewed at 3c306c3d5599, changes needed: waiting for the builder's next commit
- 2026-11-30T08:04:44Z lane pilot: reviewed at 3c306c3d5599, changes needed: waiting for the builder's next commit
- 2026-11-30T12:15:40Z lane pilot: reviewed at 3c306c3d5599, changes needed: waiting for the builder's next commit
- 2026-11-30T14:29:39Z lane pilot: reviewed at 3c306c3d5599, changes needed: waiting for the builder's next commit
- 2026-11-30T16:25:28Z lane pilot: reviewed at 3c306c3d5599, changes needed: waiting for the builder's next commit
- 2026-11-30T17:55:21Z lane pilot: reviewed at 3c306c3d5599, changes needed: waiting for the builder's next commit
- 2026-11-30T19:01:41Z lane pilot: reviewed at 3c306c3d5599, changes needed: waiting for the builder's next commit
- 2026-12-01T00:06:25Z lane pilot: reviewed at 3c306c3d5599, changes needed: waiting for the builder's next commit
- 2026-12-01T01:30:17Z lane pilot: reviewed at 3c306c3d5599, changes needed: waiting for the builder's next commit
- 2026-12-01T02:21:09Z lane pilot: reviewed at 3c306c3d5599, changes needed: waiting for the builder's next commit
- 2026-12-03T05:10:08Z lane removed: ~/.claude/foreman.lanes/T-6722 (branch foreman/T-6722 kept: not merged)
- 2026-12-03T05:11:39Z unblocked
- 2026-12-03T05:12:52Z lane pilot: its lane worktree is gone
- 2026-12-03T05:13:03Z lane: ~/.claude/foreman.lanes/T-6722 on foreman/T-6722
- 2026-12-03T05:13:06Z focused
- 2026-12-03T05:13:26Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6722.builder.md
- 2026-12-03T05:18:45Z blocked: Steps 1-3 done on foreman/T-6722: steps 1-2 pinned (bbda9eefe7; the why-not-caught fix T-4515 is on base); step 3 pinned in 1f5929c721 (test_repeats -k refused_class, 2 OK, passes on base: T-4515 and T-6524 already removed the why-not-caught and CHANGELOG close gaps). Steps 4-8 (red, ship testing refused, timed out, stopped, ship timed out) not started: each needs a root-cause change in code outside this lane's scope (docs/map files named on merge; ship's head snapshot; land test timeouts and CPU slots; builder stop handling; test_panic's runner.wait(timeout=10) whose TimeoutExpired reaches ship.log). Plan verify is not satisfiable as written: its last check needs HEAD to be a merge commit (parents=2 here), and the GIL and MASTER.md checks do not test this batch. Needs: split steps 4-8 into their own tasks with scope, and fix the plan verify.
- 2026-12-03T13:41:36Z lane removed: ~/.claude/foreman.lanes/T-6722 (branch foreman/T-6722 kept: not merged)
- 2026-12-03T13:41:38Z unblocked
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6707 [FIX M, active, 8 steps] Batch: FIX: a builder's empty worktree is remo…; The Stop hook nags about missing verifi…; FIX: a land run never retrie…
- T-6681 [FIX M, active, 9 steps] Batch: Train smart blame (T-3602) blamed T-365…; FIX: merge train 4 left T-3931 out on a…; test_left_out prints a Resou… — lesson: Mod te…
- T-6689 [FIX L, done, 10 steps] Batch: Failure recall: a JSONDecodeError trace…; Guard blocks become fixes where the fix…; `sampo outline` ends a Rust,… — lesson: a crite…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- similar past tasks were L: consider --tier L
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, plugin/tests/test_lane_brief.py, plug…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/lanes.py, plugin/tests/test_land_why_not_caught.py; re-ground the plan against them before editing
