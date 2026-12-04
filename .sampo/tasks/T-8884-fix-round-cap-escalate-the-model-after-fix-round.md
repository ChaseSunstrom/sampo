---
id: T-8884
type: FEATURE
tier: M
status: planned
priority: urgent
scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/serve.py, plugin/tests/test_lanepilot.py]
depends_on: []
source: user
created: 2026-11-30T16:16:45Z
updated: 2026-12-03T06:50:39Z
asked: verbatim
batched_in: T-9032
lane_branch: worktree-agent-a3cdee18c54ccf572
base: dfe59735822638da9781011d03427b4004c86a9d
base_tree: 4459ba1620d30bcc8f1504f3b6bc316edf2e12ca
predict_minutes: 35
predict_attempts: 1
plan0_at: 2026-11-30T21:02:51Z
plan0_scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/serve.py, plugin/tests/test_lanepilot.py]
base_note: Calibration: this plan states Choice 75% where FEATURE M closes (940) held on the first finish 96% of the time: 21 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
paused_tree: 4459ba1620d30bcc8f1504f3b6bc316edf2e12ca
pilot_for: 2026-11-30T23:54:46Z
review_tree: 5c018b4068a7
pilot_reason: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
pilot_done_at: 2026-12-03T05:35:31Z
pilot_exc_tip: 42b4961dbfe424c6efd05eb927de6f3aecb8d18e
pilot_exc_tries: 1
pilot_exc_code: 689ba8f5e534
pilot_exc_at: 2026-12-03T05:35:31Z
builder_returned: 2026-11-30T23:54:46Z
returned_tip: 2c542c4a571da966ff5460cdeabd893fb0925814
pilot_done_for: 2026-11-30T23:54:46Z
pilot_done_tip: 42b4961dbfe424c6efd05eb927de6f3aecb8d18e
pilot_outcome: exception
builder: 2026-12-03T06:50:39Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# Fix-round cap: escalate the model after fix round 2 and block with a written diagnosis…
## Raw request
> FEATURE!: Fix-round cap: escalate the model after fix round 2 and block with a written diagnosis after round 4, instead of looping
> CONTEXT: The user, 2026-11-30: "you've said probably 30x the fixes that are landing are going to solve the throughput problem, but they never do". Measured over 7 days for T-8877: returned lanes that land take a median 1.2 h from builder done to trunk; the land is busy only 39% of the time with a median of 1 lane per train, so the land is not the constraint. 69 of 108 returned lanes have not landed, and most have no owner. Earlier fixes sped up the land, which was already idle.
> CONTEXT: Landed lanes over 7 days: fix rounds median 2, p90 14; changes rounds median 2, p90 9; first review to last accept median 0.95 h but p90 65 h. serve.py _resume_model escalates only at RECOVERIES_MAX and _block_capped blocks at RESUME_CAP; routing rule is Haiku first, Sonnet after a red.
> DONE-WHEN: a lane's third fix round runs on the escalated model and its fifth is refused with a block that names the diagnosis :: python3 plugin/tests/run.py test_lanepilot -k fix_round_cap
## Interpretation
Reading 1 (chosen): count fix rounds per lane (pilot_fix events since builder done); round 3 and later run on the escalated model (Sonnet after Haiku, per the routing rule), and round 5 is refused: the lane blocks with a written diagnosis (the findings that kept coming back, what each round changed) instead of a sixth session. Reading 2 (ruled out): lower RESUME_CAP or RECOVERIES_MAX. Those count resumes and recoveries, not fix rounds, and the p90 of 14 fix rounds passed under them.
## Assumptions (confidence)
## Acceptance criteria
- [ ] Fix-round cap: a lane's third fix round runs on the escalated model and its fifth is refused with a block that names the diagnosis — verify with `python3 plugin/tests/run.py test_lanepilot -k fix_round_cap`
- [ ] A no-shell fix round that made no commit, or left an ANDON.md, no longer stops at pilot_escalated for the lead: the lane resumes its builder session (it has a shell under the guard) with the findings and the andon text in its brief, on the escalated model; a grant-asking andon is left for T-9007's rule — verify with `python3 plugin/tests/run.py test_lanepilot -k fix_round_cap`
## Non-goals
## Approach (options → choice → why)
1) use what exists: _resume_model already escalates at RECOVERIES_MAX; feed it the fix-round count too — likely outcome: rounds 3 and 4 escalate in about 20 lines, but nothing stops round 14. 2) do less: only the block after round 4 — fails if: rounds 3 and 4 repeat on the model that already failed twice, so the block fires more often than needed. 3) both, with the diagnosis written from the rounds' repeated findings into the block reason and the brief — likely outcome: p90 fix rounds falls from 14 to 5 or fewer, about 80 lines plus tests. Choice 3 (75%): it is what the ask names, and the diagnosis is what lets a later session or the user unstick the lane.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_serve.py, plugin/tests/test_lanepilot_fix.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, CHANGELOG.md; past FIXes T-6188, T-6239, T-6399, T-6409, T-6412.
## Execution prompt
## Steps
1. [ ] Red: test_lanepilot fix_round_cap (rounds 1-2 on the base model, 3-4 escalated, the fifth refused with a block naming the repeated findings); sampo task prove red  <- CURRENT
2. [ ] Count fix rounds from the ledger; route rounds 3 and later through _resume_model's escalation; block at round 5 through _block_capped with the diagnosis
3. [ ] Green: the test, then test_lanepilot and test_serve whole
4. [ ] A no-commit or andon fix round resumes the lane's builder (shell, guard) with the findings and andon text, escalated model, instead of pilot_escalated waiting on the lead; test in fix_round_cap
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k fix_round_cap` → exit 0 · Ran 3 tests in 1.9s (1 jobs, 16 at a time; slowest: FixRoundCap 1s; cpu 1.6 s) / OK [ran] [tree 58db41cb929e87c3297b24acf7e208c47dcf423d] [world c30dcdb9a4] (2026-11-30T21:12:03Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k fix_round_cap` → exit 0 · Ran 3 tests in 1.4s (1 jobs, 16 at a time; slowest: FixRoundCap 1s; cpu 1.3 s) / OK [ran] [tree 58db41cb929e87c3297b24acf7e208c47dcf423d] [world c30dcdb9a4] (2026-11-30T21:12:03Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 58db41cb929e] (2026-11-30T21:13:08Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k fix_round_cap` → exit 0 · Ran 6 tests in 11.4s (5 jobs, 14 at a time; slowest: FixRoundRelayAndon 7s, FixRoundRelay 7s, FixRoundCap.test_fix_round_cap_the_env_asks_for_at_most_four_rounds 1s; cpu 6.9 s; waited 8 s of 11 s wall for a slot (68%), 22 s summed over jobs) / OK [ran] [tree e2b0979a325c53378be35d5d85e746e49da8f307] [world c30dcdb9a4] (2026-11-30T23:16:45Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k fix_round_cap` → exit 0 · Ran 6 tests in 9.8s (5 jobs, 14 at a time; slowest: FixRoundRelayAndon 6s, FixRoundRelay 6s, FixRoundCap.test_fix_round_cap_rounds_1_and_2_run_on_haiku_and_3_and_4_on_sonnet 2s; cpu 6.8 s; waited 6 s of 10 s wall for a slot (60%), 12 s summed over jobs) / OK [ran] [tree e2b0979a325c53378be35d5d85e746e49da8f307] [world c30dcdb9a4] (2026-11-30T23:16:45Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k fix_round_cap` → exit 0 · Ran 6 tests in 3.0s (5 jobs, 14 at a time; slowest: FixRoundRelayAndon 2s, FixRoundRelay 1s, FixRoundCap.test_fix_round_cap_the_last_round_blocks_with_a_diagnosis_naming_the_repeated_findings 0s; cpu 5.4 s) / OK [ran] [tree 5c018b4068a79e043264aa58c650620cb5159396] [world c30dcdb9a4] (2026-12-01T00:26:14Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k fix_round_cap` → exit 0 · Ran 6 tests in 2.9s (5 jobs, 14 at a time; slowest: FixRoundRelayAndon 2s, FixRoundRelay 2s, FixRoundCap.test_fix_round_cap_rounds_1_and_2_run_on_haiku_and_3_and_4_on_sonnet 1s; cpu 5.8 s) / OK [ran] [tree 5c018b4068a79e043264aa58c650620cb5159396] [world c30dcdb9a4] (2026-12-01T00:26:14Z)
## Log
- 2026-11-30T16:16:45Z created
- 2026-11-30T16:28:47Z set scope=['plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/serve.py', 'plugin/tests/test_lanepilot.py']
- 2026-11-30T18:54:25Z steer: the rework loop in the live run: the pilot asks for changes after 1 fix round, the runner resumes the lane (lanes.resume_cause), the builder ends again with 'changes needed: intent after 1 fix round', until RESUME_CAP blocks it; seen on T-6849, T-6711, T-7852, T-7619 on 2026-11-30. Escalation must break this cycle, not only cap it
- 2026-11-30T19:18:22Z steer (lead, 2026-11-30 13:2x): folded the no-shell class in. FIX_TOOLS has no Bash by design (round 2 security: a Bash allow list still runs code the session edits), so a fix round cannot run tests; findings that need a behaviour change plus a red run end as a no-commit round (pilot_escalated, read only by sampo next, 2 at a time) or an ANDON (T-6650: 'I have no shell, so I cannot run the suites'; T-8561: 'I can't run tests here'). Under full autonomy nobody reads either, so the lane sits. Keep the no-shell fixer; route its no-commit or andon outcome to a builder resume in the lane.
- 2026-11-30T19:45:14Z batched into T-9032
- 2026-11-30T21:02:51Z focused
- 2026-11-30T21:02:51Z predicted from its closes: 35 min, 1 attempt(s)
- 2026-11-30T21:03:02Z focused
- 2026-11-30T21:03:08Z paused: focus moved to T-8882
- 2026-11-30T21:17:17Z lane pilot: tip moved during review (lane was at 064d5e10116d, now 064d5e10116d); nothing accepted, rerun the pilot
- 2026-11-30T23:30:38Z lane pilot: tip moved during review (lane was at 48830b8583a2, now f7f6bcf7a3fa); nothing accepted, rerun the pilot
- 2026-11-30T23:55:13Z lane pilot: pilot could not run: exit 3: sampo: lock busy: ~/.claude/foreman/state/projects/foreman-4a056f (last known holder: pid 2901391, took it 3.6 s ago: fm friction --failures) (another sampo or hook is writing; retry) Next: sampo lane pilot T-8884 --json
- 2026-12-01T00:26:17Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-01T00:27:42Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-01T00:31:12Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-01T00:32:25Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-01T00:33:38Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-01T01:30:03Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-01T02:20:59Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-01T03:21:45Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-01T05:10:08Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-01T06:47:01Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-01T09:33:11Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-01T10:14:53Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-01T12:52:01Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-01T16:06:41Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-01T16:39:48Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-01T20:01:05Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-01T22:54:09Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-01T23:23:48Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-02T00:13:48Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-02T00:23:48Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-02T00:28:18Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-02T00:37:10Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-02T02:33:56Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-02T04:27:23Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-02T05:44:31Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-02T06:44:18Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-02T10:58:39Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-02T13:54:27Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-02T15:01:43Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-02T16:23:37Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-02T17:10:15Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-02T19:27:50Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-02T19:53:26Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-02T22:24:24Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-02T23:24:39Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-03T00:23:32Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-03T01:30:37Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-03T03:44:48Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-03T04:10:57Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-03T05:35:31Z lane pilot: the guard refuses .sampo/archive/2026-09/T-0009-can-you-make-it-so-stuff-can-get-done-easier-for.md (state-direct)
- 2026-12-03T06:44:01Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a3cdee18c54ccf572 (branch worktree-agent-a3cdee18c54ccf572 kept: not merged)
- 2026-12-03T06:50:39Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8884.builder.md
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-9032 [FIX M, active, 24 steps] Pipeline speed batch: runner fills every slot, dead-end and changes-asked lanes resume, pilot fix rounds and andons dec…
- T-8882 [FIX M, planned, 3 steps] Dormant lanes: a resumed lane session that commits a fix and stops is never re-reviewed,…
- T-8697 [FIX L, active, 3 steps] Returned-and-stuck lanes: record why builders stop, measure the backlog honestly — lesson: A read cap that ends the start search must not…
- decision 2026-11-25: T-6303 resume runs on Haiku, not the routed Sonnet
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_baseline_close.py, plugin/tests/test_batch_T6632.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py, plugin/tests/test_s…
## Preflight
Changed in scope since this was planned (2026-11-30): plugin/lib/sampo/serve.py; re-ground the plan against them before editing
