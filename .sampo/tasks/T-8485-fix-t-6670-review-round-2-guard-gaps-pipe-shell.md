---
id: T-8485
type: FIX
tier: S
status: blocked
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T00:58:48Z
updated: 2026-12-02T03:59:57Z
asked: derived
lane: ~/.claude/foreman.lanes/T-6670
lane_branch: foreman/T-6670
base: b182606853fcbd9e77d3fbfcbba04eac7f8575ae
base_tree: 8ac5a3a4a22211d62c0ed364d25490c1ab98f6f7
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-30T00:58:56Z
plan0_scope: []
lane_started: 2026-11-30T00:59:16Z
run_kept: ~/.claude/foreman.lanes/T-6670
recoveries: [run_unfinished@2026-11-30T04:19:38Z, run_unfinished@2026-11-30T16:40:04Z, run_unfinished@2026-11-30T21:21:46Z]
pilot_for: tip:b685421bf9af7bad179f0699c31166acb1a058ab
pilot_reason: changes needed: intent, adversary after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
pilot_done_at: 2026-12-02T00:28:54Z
pilot_exc_tip: b685421bf9af7bad179f0699c31166acb1a058ab
pilot_exc_tries: 3
pilot_exc_code: 5d33f6b018c3
pilot_exc_at: 2026-12-02T00:28:54Z
builder_model: sonnet
review_tree: 184a6c664d8e
pilot_tip: b685421bf9af7bad179f0699c31166acb1a058ab
pilot_inputs: abb1ece29d7c6185ed47507e56e4aaaa341f1fe27f7551093dadf47513909bc0
pilot_code: 953cd67d7267
pilot_ok: [edge:b685421bf9af7bad179f0699c31166acb1a058ab, operator:b685421bf9af7bad179f0699c31166acb1a058ab, maintainer:b685421bf9af7bad179f0699c31166acb1a058ab]
changes_asked: lane-pilot
changes_asked_at: 2026-12-02T03:47:02Z
changes_asked_tree: 184a6c664d8e
inferred_deps: [T-6670]
inferred_why: T-6670: named in its request
pilot_done_for: tip:b685421bf9af7bad179f0699c31166acb1a058ab
pilot_done_tip: b685421bf9af7bad179f0699c31166acb1a058ab
pilot_outcome: exception
resume_why: the lane pilot left it at 'changes needed: waiting for the builder's next commit'; the pilot's findings: reviewed at b685421bf9af, changes needed: waiting for the builder's next commit
parked_tip: b685421bf9af7bad179f0699c31166acb1a058ab
parked_for: T-9785
dead_ask_said: 17cc85030e336fbd095560ff5dda7c717ab0e5a2
---
# FIX: T-6670 review round 2: guard gaps (pipe-shell computed word, store flags, PowerShell var paths and option words, alias names, glob reach, cap) and lane brief red marks
## Raw request
> FIX: T-6670 review round 2: guard gaps (pipe-shell computed word, store flags, PowerShell var paths and option words, alias names, glob reach, cap) and lane brief red marks
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] the review findings are fixed and their tests pass — verify with `python3 plugin/tests/run.py test_guard -k PowerShellBypass`
- [ ] alias, pipe and glob rows pass — verify with `python3 plugin/tests/run.py test_guard -k AliasWrapperSubst`
- [ ] lane brief records red runs as red — verify with `python3 plugin/tests/run.py test_lane_brief -k AlreadyTrue`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] fix each finding in fmguard.py and lanes.py, with a red-then-green row per finding
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_guard -k PowerShellBypass AliasWrapperSubst` → ✗ exit 1 · run.py: no test matches AliasWrapperSubst with -k PowerShellBypass [ran] [tree 466f46728b59] [world c30dcdb9a4] (2026-11-30T22:22:11Z)
- (ac 1) `python3 plugin/tests/run.py test_guard -k PowerShellBypass` → exit 0 · Ran 6 tests in 22.3s (1 jobs, 16 at a time; slowest: PowerShellBypass 0s; cpu 1.5 s; waited 20 s of 22 s wall for a slot (91%), 20 s summed over jobs) / OK [ran] [tree 466f46728b59] [world c30dcdb9a4] (2026-11-30T22:22:38Z)
- (ac 2) `python3 plugin/tests/run.py test_guard -k AliasWrapperSubst` → exit 0 · Ran 4 tests in 6.8s (1 jobs, 16 at a time; slowest: AliasWrapperSubst 1s; cpu 1.8 s) / OK [ran] [tree 466f46728b59] [world c30dcdb9a4] (2026-11-30T22:22:46Z)
- (ac 3) `python3 plugin/tests/run.py test_lane_brief -k AlreadyTrue` → exit 0 · Ran 25 tests in 25.0s (25 jobs, 16 at a time; slowest: AlreadyTrue.test_an_all_green_task_past_the_size_cap_closes_and_is_never_size_checked 3s, AlreadyTrue.test_a_vacuous_verify_never_closes_a_task 2s, AlreadyTrue.test_a_timeout_is_red 2s; cpu 19.7 s; waited 20 s of 25 s wall for a slot (81%), 287 s summed over jobs) / OK [ran] [tree 466f46728b59] [world c30dcdb9a4] (2026-11-30T22:23:12Z)
- (step 1) `python3 plugin/tests/run.py test_guard -k AliasWrapperSubst` → exit 0 · Ran 4 tests in 2.8s (1 jobs, 16 at a time; slowest: AliasWrapperSubst 0s; cpu 1.6 s) / OK [ran] [tree 466f46728b59] [world c30dcdb9a4] (2026-11-30T22:23:16Z)
- `python3 plugin/tests/run.py test_guard -k AliasWrapperSubst` → ✗ exit 1 · Ran 4 tests in 22.6s (1 jobs, 16 at a time; slowest: AliasWrapperSubst 0s; cpu 7.0 s; waited 13 s of 23 s wall for a slot (59%), 13 s summed over jobs) / FAILED (1 classes: test_guard.AliasWrapperSubst) (start tree + this task's tests) [ran] [tree 466f46728b59] [world c30dcdb9a4] (2026-11-30T22:23:58Z)
- `python3 plugin/tests/run.py test_guard -k AliasWrapperSubst` → exit 0 · Ran 4 tests in 7.0s (1 jobs, 16 at a time; slowest: AliasWrapperSubst 0s; cpu 1.6 s) / OK [ran] [tree 466f46728b59] [world c30dcdb9a4] (2026-11-30T22:23:58Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 184a6c664d8e] (2026-11-30T23:31:09Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 184a6c664d8e] (2026-11-30T23:31:10Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 184a6c664d8e] (2026-12-02T03:59:54Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 184a6c664d8e] (2026-12-02T03:59:55Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 184a6c664d8e] (2026-12-02T03:59:56Z)
## Log
- 2026-11-30T00:58:48Z created
- 2026-11-30T00:58:56Z focused
- 2026-11-30T00:58:56Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-30T00:59:09Z focused
- 2026-11-30T18:32:53Z lane pilot: the self-change gate holds it: guard: python3 - <<'EOF' def edit(p, old, new): s=open(p).read(); assert s.count(old)==1, old[:60]; open(p…: base system, branch allow; guard: cd ~/.claude/foreman.lanes/T-8300 && python3 - <<'EOF' def edit(p, old, new): s=open(p).r…: base system, branch allo
- 2026-11-30T19:23:29Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-11-30T20:51:37Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-11-30T21:31:49Z resume: kept prior session's trunk merge resolution; fixed AliasWrapperSubst (computed sampo word read as each store flag, not only --run) and lane brief AlreadyTrue (brief-time red run that exits 0 recorded with a ✗); trunk merge makes both self-change-gate held commands agree (self-authorize / allow on both trees)
- 2026-11-30T23:31:11Z lane pilot: changes needed: intent, adversary, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T23:55:58Z lane pilot: the self-change gate holds it: guard: cd ~/.claude/foreman && grep -n "task set T-4267 --section\|sampo task ac \|task criteria…: base allow, branch error: UnboundLocalError
- 2026-12-01T01:30:03Z lane pilot: reviewed at b685421bf9af, changes needed: waiting for the builder's next commit
- 2026-12-01T02:20:59Z lane pilot: reviewed at b685421bf9af, changes needed: waiting for the builder's next commit
- 2026-12-01T12:52:01Z lane pilot: reviewed at b685421bf9af, changes needed: waiting for the builder's next commit
- 2026-12-01T16:06:39Z lane pilot: reviewed at b685421bf9af, changes needed: waiting for the builder's next commit
- 2026-12-01T16:59:37Z lane pilot: reviewed at b685421bf9af, changes needed: waiting for the builder's next commit
- 2026-12-01T20:01:04Z lane pilot: reviewed at b685421bf9af, changes needed: waiting for the builder's next commit
- 2026-12-01T22:54:08Z lane pilot: reviewed at b685421bf9af, changes needed: waiting for the builder's next commit
- 2026-12-01T23:43:47Z lane pilot: reviewed at b685421bf9af, changes needed: waiting for the builder's next commit
- 2026-12-02T00:28:54Z lane pilot: reviewed at b685421bf9af, changes needed: waiting for the builder's next commit
- 2026-12-02T00:30:16Z blocked: the lane pilot left it at 'changes needed: waiting for the builder's next commit'; the pilot's findings: reviewed at b685421bf9af, changes needed: waiting for the builder's next commit (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6670 [SECURITY L, done, 9 steps] Batch: SECURITY: guard gaps found in T-3600 be…; Ward's pipe-shell check doesn't see a p…; SECURITY: fmguard._fm_sandbo… — lesson: A w…
- T-6707 [FIX M, active, 8 steps] Batch: FIX: a builder's empty worktree is remo…; The Stop hook nags about missing verifi…; FIX: a land run never retrie…
- T-3719 [SECURITY M, done, 0 steps] Ward's pipe-shell check doesn't see a python named by a glob: curl -s URL |…
- decision 2026-11-29: T-6670: the reviewer's option-word bypass did not reproduce: 11 probes refuse the destructive payload on every verb and store flag, so no change
- similar past tasks were L: consider --tier L
- similar finished tasks took 0–9 steps
