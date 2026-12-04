---
id: T-6843
type: FEATURE
tier: M
status: active
priority: urgent
scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/night.py, plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/train.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py, plugin/tests/test_pilotsig.py]
depends_on: []
source: discovered
created: 2026-11-26T01:51:48Z
updated: 2026-12-03T20:54:23Z
asked: derived
batch: [T-6143, T-6191, T-6220, T-6222, T-6228, T-6233, T-6235]
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_lanepilot.py plugin/tests/test_lanepilot_fix.py -q, python3 -m pytest plugin/tests/test_pilotsig.py -q]
lane_branch: worktree-wf_ad56f92a-023-85
base: 6cb83238f2204ea6dea7cc00345ed47f287f7c07
base_tree: 9381bab070d3d04095d05110147c9a544f58992e
predict_minutes: 38
predict_attempts: 1
plan0_at: 2026-12-02T04:14:49Z
plan0_scope: [plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py, plugin/lib/sampo/pilotsig.py]
builder_model: haiku
recoveries: [run_unfinished@2026-12-02T05:14:56Z, run_unfinished@2026-12-02T17:14:51Z]
review_tree: 5c19697ba3e7
ptier: normal
ptier_why: claimed M; 10 files; 826 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanepilot.py, 4 left out
verified: strong
unproven: [meaning]
deferred_to: T-10139
deferred_tree: 5c19697ba3e7
pilot_tip: 12ddab708a0e6b8f834c7b6bc74fa16f616e46a6
pilot_inputs: 8ba76dbc3d74642dbdacbf3756a1219fece1900fce01fbe06e6426967e240a28
pilot_code: cf4e55ae907b
pilot_ok: [edge:12ddab708a0e6b8f834c7b6bc74fa16f616e46a6, operator:12ddab708a0e6b8f834c7b6bc74fa16f616e46a6]
pilot_reason: reviewed at 12ddab708a0e, changes needed: waiting for the builder's next commit
builder_returned: 2026-12-02T06:17:13Z
returned_tip: 1271b2d730cb9c0f6695ff21c605c64dbe893c77
dead_ask_said: 12ddab708a0e6b8f834c7b6bc74fa16f616e46a6
run_kept: ~/.claude/foreman.lanes/T-6843
resume_why: the lane pilot asked for changes (intent, adversary, edge, maintainer after 1 fix round) and nothing took them up; open findings: +14 more findings (sampo task show T-6843); its andon: # ANDON: T-6235 all-LOW deferral at round 0 (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pilot's findings: changes needed: intent, adversary, edge, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
pilot_for: 2026-12-02T06:17:13Z
resume_model: sonnet
pilot_escalated: after one builder relaunch, still red: intent, adversary, edge, operator, maintainer (3 fix rounds): sampo: refused: T-6843 not accepted, nothing recorded: the close would refuse this lane: an open andon in the lane's ANDON.md: # ANDON: T-6235 all-LOW deferral at round 0 (answer it with sampo lane an
pilot_done_at: 2026-12-03T03:44:38Z
pilot_exc_tip: 12ddab708a0e6b8f834c7b6bc74fa16f616e46a6
pilot_exc_tries: 3
pilot_exc_code: 689ba8f5e534
pilot_exc_at: 2026-12-03T03:44:38Z
builder: 2026-12-03T04:59:38Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/wf_ad56f92a-023-85
base_note: Calibration: this plan states Choice 65% where FEATURE M closes (969) held on the first finish 96% of the time: 31 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
lane_started: 2026-12-03T06:15:37Z
pilot_pid: 58259
lane_passed: {"tree": "a30205ccb04770a87339f3dabf8d787916014ea9", "cmds": ["python3 plugin/tests/run.py test_lanepilot -k LocalMediumFixRound"]}
reviewed_tip: 957f73cf76dccb9a4a9c5ec057951cb559d78e22
accepted_tip: 957f73cf76dccb9a4a9c5ec057951cb559d78e22
accepted_at: 1796331263.9
---
# Batch: Test gap in the lane pilot: no test dri…; Pilot findings are checked before a pai…; A pilot that ends 'not await…
## Raw request
> T-6143: test gap in the lane pilot: no test drives a lens the local model settled with a MEDIUM finding through a headless fix round and the accept (local-first reviews plus fix rounds merged together). DONE-WHEN: a stub lane whose local intent lens returns MEDIUM runs one fix round, re-reads that lens, and accepts only after it clears :: python3 plugin/tests/run.py test_lanepilot -k LocalMediumFixRound
> (a follow-up captured on T-5107)
> T-6191: Pilot findings are checked before a paid fix round: a finding the fixer turns down (no commit, 'changed nothing') counts as a false positive per lens and model, and a lens whose precision falls under 70% on a model gets a cheap skeptic pass before its next fix round
> T-6220: A pilot that ends 'not awaiting a merge' only because the lane's last commit is inside the quiet window (a resolver's commit, T-6164 at 05:34) is never retried: the lane sits resolved, accepted-at-old-tip and unreviewed until the lead runs the pilot by hand; pilotsig re-spawns the pilot once the quiet window ends when that was the only reason
> T-6222: T-6221 part 2: near the weekly cap (the launch cutoff is on), sampo next and the drive offer in-flight lanes first (returned, held, parked, changes asked) before any planned task, and say why
> T-6228: T-6226 part 2: a merge that changes the pilot module starts the pilot sweep over every returned lane once the land ends, so lanes held by an older pilot's bug are retried without the lead
> T-6233: Pilot holds a lane on a lens verdict 'changes needed' that carries no finding text (T-6229 06:55: intent changes, sampo lane fixes lists '? ? (?):' only), so nothing can be fixed and the lead must hand-accept: a changes verdict with zero parsed findings counts as unparsed (retried once, then escalated per the two-failure rule), never as changes_asked
> T-6235: Pilot review rounds contradict each other and never converge: T-6227 round 3 asked to stop counting terminal processes, round 4 asked to count them; T-6229 intent re-asked a point the lead had answered. Each review round gets the earlier rounds' findings with the builder's or lead's ruling on each (fixed / declined with why), told not to reopen a ruled point without new evidence; a lane past 2 rounds whose findings are all LOW is accepted with the LOWs filed as one follow-up (cost: 4-5 paid rounds per lane tonight)
## Interpretation
Reading 1: do T-6143, T-6191, T-6220, T-6222, T-6228, T-6233, T-6235 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6843. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-6143: Test gap in the lane pilot: no test drives a lens the local model settled with a MEDIUM… works — verify with `python3 plugin/tests/run.py test_lanepilot -k LocalMediumFixRound`
- [x] T-6191: each fix round records acted (a commit touching the finding's file) or declined (no commit); a lens under 70% precision over its last 20 findings on a model runs one Haiku skeptic per finding before the fixer, and a refuted finding is logged, not fixed; sampo lane pilot --stats prints precision by lens and model — verify with `python3 plugin/tests/run.py test_lanepilot -k FindingPrecision`
- [x] T-6220: A pilot that ends 'not awaiting a merge' only because the lane's last commit is inside… works — verify with `python3 plugin/tests/run.py test_pilotsig -k NotAwaitingRetry`
- [x] T-6222: T-6221 part 2: near the weekly cap (the launch cutoff is on), sampo next and the drive… works — verify with `python3 plugin/tests/run.py test_lanepilot -k WeeklyCapInFlight`
- [x] T-6228: T-6226 part 2: a merge that changes the pilot module starts the pilot sweep over every… works — verify with `python3 plugin/tests/run.py test_lanepilot -k PilotModuleSweep`
- [x] T-6233: Pilot holds a lane on a lens verdict 'changes needed' that carries no finding text… works — verify with `python3 plugin/tests/run.py test_lanepilot -k UnparsedChangesVerdict`
- [x] T-6235: Pilot review rounds contradict each other and never converge: T-6227 round 3 asked to… works — verify with `python3 plugin/tests/run.py test_lanepilot -k RulingCarryForward`
## Non-goals
## Approach (options → choice → why)
1. use what exists: extend plugin/tests/test_lanepilot.py with one stub lane whose local intent lens returns MEDIUM, reusing the existing headless fix-round fixture; fails if: the fixture cannot inject a lens verdict without a live model. 2. do less: add only the T-6143 LocalMediumFixRound test and defer the precision work; likely outcome: five of seven members stay unbuilt and the batch cannot close. 3. one shared change set in lanepilot.py with one failing test per member written first, then one gate run and one review; likely outcome: one reviewable diff, but a regression in any member blocks all seven. 4. one branch per member merged in sequence; fails if: lanepilot.py merge conflicts and the one-review rule breaks. Choice 3 (65%): the members touch the same pilot module and share one fixture, so one diff with per-member red tests is cheapest and still closes each member on its own criterion.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanepilot_trigger.py, CHANGELOG.md, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/lib/sampo/train.py; past FIXes T-5899, T-6188, T-6239, T-6496, T-6570.
## Execution prompt
## Steps
1. [x] T-6143: Test gap in the lane pilot: no test drives a lens the local model settled with a MEDIUM…
2. [x] T-6191: test-first: FindingPrecision red on trunk (T-6160's intent finding paid a fix round that changed nothing)
3. [x] T-6191: lanepilot.py: record acted/declined per finding, the skeptic gate by precision, --stats; NUMBERS: fix rounds per accepted lane and pilot USD per lane before and after on the last 50 pilot runs
4. [x] T-6220: A pilot that ends 'not awaiting a merge' only because the lane's last commit is inside…
5. [x] T-6222: T-6221 part 2: near the weekly cap (the launch cutoff is on), sampo next and the drive…
6. [x] T-6228: T-6226 part 2: a merge that changes the pilot module starts the pilot sweep over every…
7. [x] T-6233: Pilot holds a lane on a lens verdict 'changes needed' that carries no finding text…
8. [x] T-6235: Pilot review rounds contradict each other and never converge: T-6227 round 3 asked to…
## Resume here
<!-- auto -->
- 2026-12-03T06:22:14Z steps 8/8 done
- git: worktree-wf_ad56f92a-023-85; 0 uncommitted
- touched since last checkpoint: plugin/lib/sampo/core.py, plugin/tests/test_pilotsig.py, plugin/lib/sampo/lanepilot.py
## Docs impact
none: the pilot is internal; --stats is the pilot's own help text, no docs page covers the pilot
## Verification evidence
- (step 1) `python3 -m pytest plugin/tests/test_lanepilot.py -q -k LocalMediumFixRound` → exit 0 · .                                                                        [100%] / 1 passed, 288 deselected in 2.21s [ran] [tree cd24d3a7edbd] [world c30dcdb9a4] (2026-12-02T04:24:28Z)
- (step 2) `python3 -m pytest plugin/tests/test_lanepilot.py -q -k FindingPrecision` → ✗ exit 1 · FAILED plugin/tests/test_lanepilot.py::FindingPrecision::test_the_precision_is_per_lens_and_model_over_the_last_twenty / 5 failed, 3 passed, 290 deselected in 20.74s [ran] [tree 1629263d5ebe] [world c30dcdb9a4] (2026-12-02T04:28:31Z)
- (step 3) `python3 -m pytest plugin/tests/test_lanepilot.py -q -k 'FindingPrecision or FindingDeclined'` → exit 0 · .........                                                                [100%] / 9 passed, 289 deselected in 14.13s [ran] [tree 9a858df986ad] [world c30dcdb9a4] (2026-12-02T04:44:05Z)
- (step 4) `python3 -m pytest plugin/tests/test_pilotsig.py -q -k NotAwaitingRetry` → exit 0 · .....                                                                    [100%] / 5 passed, 55 deselected in 1.04s [ran] [tree bf28faf5ea0b] [world c30dcdb9a4] (2026-12-02T04:46:53Z)
- (step 5) `python3 -m pytest plugin/tests/test_lanepilot.py plugin/tests/test_lanes.py -q -k 'WeeklyCapInFlight or UsageCutoff'` → exit 0 · .............                                                            [100%] / 13 passed, 1324 deselected in 3.04s [ran] [tree 0e3f814cb25a] [world c30dcdb9a4] (2026-12-02T04:49:43Z)
- (step 6) `python3 -m pytest plugin/tests/test_lanepilot_fix.py plugin/tests/test_recover.py -q -k 'PilotModuleSweep or land or sweep or recover'` → exit 0 · ...                                                                      [100%] / 75 passed, 163 deselected in 22.09s [ran] [tree d746632959a0] [world c30dcdb9a4] (2026-12-02T04:53:24Z)
- (step 7) `python3 -m pytest plugin/tests/test_lanepilot.py -q -k 'UnparsedChangesVerdict or Unparsed or PilotHaiku'` → exit 0 · ...............................                                          [100%] / 31 passed, 278 deselected in 31.61s [ran] [tree ff53a8a4c98c] [world c30dcdb9a4] (2026-12-02T05:14:38Z)
- (step 8) `python3 -m pytest plugin/tests/test_lanepilot_fix.py -q -k 'RulingCarryForward or LowOnly or Rereview'` → exit 0 · ..........                                                               [100%] / 10 passed, 173 deselected in 13.13s [ran] [tree ff53a8a4c98c] [world c30dcdb9a4] (2026-12-02T05:14:56Z)
- (step 2) `python3 -m pytest plugin/tests/test_lanepilot.py -q -k FindingPrecision` → exit 0 · ........                                                                 [100%] / 8 passed, 301 deselected in 14.13s [ran] [tree ff53a8a4c98c] [world c30dcdb9a4] (2026-12-02T05:23:30Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k LocalMediumFixRound` → exit 0 · Ran 1 tests in 11.3s (1 jobs, 14 at a time; slowest: LocalMediumFixRound 3s; cpu 6.2 s) / OK [ran] [tree d150472cfc58] [world c30dcdb9a4] (2026-12-02T05:51:22Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k FindingPrecision` → exit 0 · Ran 10 tests in 23.7s (1 jobs, 14 at a time; slowest: FindingPrecision 22s; cpu 14.3 s) / OK [ran] [tree d150472cfc58] [world c30dcdb9a4] (2026-12-02T05:51:22Z)
- (ac 3) `python3 plugin/tests/run.py test_lanepilot -k NotAwaitingRetry` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k NotAwaitingRetry [ran] [tree d150472cfc58] [world c30dcdb9a4] (2026-12-02T05:51:22Z)
- (ac 4) `python3 plugin/tests/run.py test_lanepilot -k WeeklyCapInFlight` → exit 0 · Ran 5 tests in 4.2s (1 jobs, 14 at a time; slowest: WeeklyCapInFlight 2s; cpu 2.1 s) / OK [ran] [tree d150472cfc58] [world c30dcdb9a4] (2026-12-02T05:51:22Z)
- (ac 5) `python3 plugin/tests/run.py test_lanepilot -k PilotModuleSweep` → exit 0 · Ran 7 tests in 6.4s (1 jobs, 14 at a time; slowest: PilotModuleSweep 4s; cpu 3.0 s) / OK [ran] [tree d150472cfc58] [world c30dcdb9a4] (2026-12-02T05:51:22Z)
- (ac 6) `python3 plugin/tests/run.py test_lanepilot -k UnparsedChangesVerdict` → exit 0 · Ran 8 tests in 7.0s (1 jobs, 14 at a time; slowest: UnparsedChangesVerdict 5s; cpu 3.4 s) / OK [ran] [tree d150472cfc58] [world c30dcdb9a4] (2026-12-02T05:51:22Z)
- (ac 7) `python3 plugin/tests/run.py test_lanepilot -k RulingCarryForward` → exit 0 · Ran 5 tests in 8.4s (1 jobs, 14 at a time; slowest: RulingCarryForward 6s; cpu 4.4 s) / OK [ran] [tree d150472cfc58] [world c30dcdb9a4] (2026-12-02T05:51:22Z)
- (ac 3) `python3 plugin/tests/run.py test_pilotsig -k NotAwaitingRetry` → exit 0 · Ran 5 tests in 3.2s (1 jobs, 14 at a time; slowest: NotAwaitingRetry 1s; cpu 1.8 s) / OK [ran] [tree d150472cfc58] [world c30dcdb9a4] (2026-12-02T05:51:53Z)
- (audit intent) `Two reviewer passes (sampo:fm-reviewer, intent/adversary/edge) on the diff, then the two findings of round 2 and two of round 3 fixed test-first (4 new tests, each red before its fix); round 3 was not re-reviewed (review-round cap). Criterion 3's verify pointed at test_lanepilot; NotAwaitingRetry lives in test_pilotsig, so its verify now names that file` → round 1: the T-6233 empty-finding and T-6191 skeptic gate match their tasks; round 2 found a blank-text HIGH finding and a placeholder skeptic reply, both fixed and tested; no open finding [tree d150472cfc58] (2026-12-02T05:51:53Z)
- (audit adversary) `Two reviewer passes (sampo:fm-reviewer, intent/adversary/edge) on the diff, then the two findings of round 2 and two of round 3 fixed test-first (4 new tests, each red before its fix); round 3 was not re-reviewed (review-round cap). Criterion 3's verify pointed at test_lanepilot; NotAwaitingRetry lives in test_pilotsig, so its verify now names that file` → round 1: every kill goes through killsafe; round 2 found echoed and placeholder skeptic verdicts, fixed to one verdict line with a non-template reason; no open finding; the same-UID race in _retry/_unstamp is pre-existing and accepted [tree d150472cfc58] (2026-12-02T05:51:53Z)
- (audit edge) `Two reviewer passes (sampo:fm-reviewer, intent/adversary/edge) on the diff, then the two findings of round 2 and two of round 3 fixed test-first (4 new tests, each red before its fix); round 3 was not re-reviewed (review-round cap). Criterion 3's verify pointed at test_lanepilot; NotAwaitingRetry lives in test_pilotsig, so its verify now names that file` → round 1: no test for a rerun-marker race in train.py; captured as follow-up (appended to T-5068); not claimed as covered [tree d150472cfc58] (2026-12-02T05:51:53Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 85f63537d257] (2026-12-02T06:05:58Z)
- (audit intent) `fm audit run (findings deferred to T-9932)` → ok [tree b77c48b93831] (2026-12-02T06:16:39Z)
- (audit adversary) `fm audit run (findings deferred to T-9932)` → ok [tree b77c48b93831] (2026-12-02T06:16:40Z)
- (audit edge) `fm audit run (findings deferred to T-9932)` → ok [tree b77c48b93831] (2026-12-02T06:16:41Z)
- (audit operator) `fm audit run (findings deferred to T-9932)` → ok [tree b77c48b93831] (2026-12-02T06:16:42Z)
- (audit maintainer) `fm audit run (findings deferred to T-9932)` → ok [tree b77c48b93831] (2026-12-02T06:16:43Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k LocalMediumFixRound` → exit 0 · Ran 1 tests in 11.0s (1 jobs, 14 at a time; slowest: LocalMediumFixRound 3s; cpu 7.3 s) / OK [ran] [tree b77c48b93831d85d97732c437fef82c8d0a60a13] [world c30dcdb9a4] (2026-12-02T06:18:14Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k FindingPrecision` → exit 0 · Ran 11 tests in 17.7s (1 jobs, 14 at a time; slowest: FindingPrecision 16s; cpu 15.2 s) / OK [ran] [tree b77c48b93831d85d97732c437fef82c8d0a60a13] [world c30dcdb9a4] (2026-12-02T06:18:14Z)
- (ac 3) `python3 plugin/tests/run.py test_pilotsig -k NotAwaitingRetry` → exit 0 · Ran 5 tests in 2.3s (1 jobs, 14 at a time; slowest: NotAwaitingRetry 1s; cpu 1.8 s) / OK [ran] [tree b77c48b93831d85d97732c437fef82c8d0a60a13] [world c30dcdb9a4] (2026-12-02T06:18:14Z)
- (ac 4) `python3 plugin/tests/run.py test_lanepilot -k WeeklyCapInFlight` → exit 0 · Ran 5 tests in 3.6s (1 jobs, 14 at a time; slowest: WeeklyCapInFlight 2s; cpu 2.2 s) / OK [ran] [tree b77c48b93831d85d97732c437fef82c8d0a60a13] [world c30dcdb9a4] (2026-12-02T06:18:14Z)
- (ac 5) `python3 plugin/tests/run.py test_lanepilot -k PilotModuleSweep` → exit 0 · Ran 7 tests in 5.2s (1 jobs, 14 at a time; slowest: PilotModuleSweep 3s; cpu 3.0 s) / OK [ran] [tree b77c48b93831d85d97732c437fef82c8d0a60a13] [world c30dcdb9a4] (2026-12-02T06:18:14Z)
- (ac 6) `python3 plugin/tests/run.py test_lanepilot -k UnparsedChangesVerdict` → exit 0 · Ran 8 tests in 4.8s (1 jobs, 14 at a time; slowest: UnparsedChangesVerdict 3s; cpu 3.3 s) / OK [ran] [tree b77c48b93831d85d97732c437fef82c8d0a60a13] [world c30dcdb9a4] (2026-12-02T06:18:14Z)
- (ac 7) `python3 plugin/tests/run.py test_lanepilot -k RulingCarryForward` → exit 0 · Ran 5 tests in 6.3s (1 jobs, 14 at a time; slowest: RulingCarryForward 4s; cpu 4.4 s) / OK [ran] [tree b77c48b93831d85d97732c437fef82c8d0a60a13] [world c30dcdb9a4] (2026-12-02T06:18:14Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 5c19697ba3e7] (2026-12-02T06:29:49Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k LocalMediumFixRound` → exit 0 · Ran 1 tests in 18.5s (1 jobs, 14 at a time; slowest: LocalMediumFixRound 4s; cpu 8.4 s) / OK [ran] [tree 5c19697ba3e7107debde6b00a8fa364eb25a549f] [world c30dcdb9a4] (2026-12-02T06:32:26Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k FindingPrecision` → exit 0 · Ran 13 tests in 28.4s (1 jobs, 14 at a time; slowest: FindingPrecision 26s; cpu 16.7 s) / OK [ran] [tree 5c19697ba3e7107debde6b00a8fa364eb25a549f] [world c30dcdb9a4] (2026-12-02T06:32:26Z)
- (ac 3) `python3 plugin/tests/run.py test_pilotsig -k NotAwaitingRetry` → exit 0 · Ran 5 tests in 1.9s (1 jobs, 14 at a time; slowest: NotAwaitingRetry 1s; cpu 1.6 s) / OK [ran] [tree 5c19697ba3e7107debde6b00a8fa364eb25a549f] [world c30dcdb9a4] (2026-12-02T06:32:26Z)
- (ac 4) `python3 plugin/tests/run.py test_lanepilot -k WeeklyCapInFlight` → exit 0 · Ran 5 tests in 3.3s (1 jobs, 14 at a time; slowest: WeeklyCapInFlight 2s; cpu 2.0 s) / OK [ran] [tree 5c19697ba3e7107debde6b00a8fa364eb25a549f] [world c30dcdb9a4] (2026-12-02T06:32:26Z)
- (ac 5) `python3 plugin/tests/run.py test_lanepilot -k PilotModuleSweep` → exit 0 · Ran 7 tests in 6.1s (1 jobs, 14 at a time; slowest: PilotModuleSweep 4s; cpu 3.0 s) / OK [ran] [tree 5c19697ba3e7107debde6b00a8fa364eb25a549f] [world c30dcdb9a4] (2026-12-02T06:32:26Z)
- (ac 6) `python3 plugin/tests/run.py test_lanepilot -k UnparsedChangesVerdict` → exit 0 · Ran 8 tests in 9.2s (1 jobs, 14 at a time; slowest: UnparsedChangesVerdict 7s; cpu 3.5 s) / OK [ran] [tree 5c19697ba3e7107debde6b00a8fa364eb25a549f] [world c30dcdb9a4] (2026-12-02T06:32:26Z)
- (ac 7) `python3 plugin/tests/run.py test_lanepilot -k RulingCarryForward` → exit 0 · Ran 5 tests in 10.4s (1 jobs, 14 at a time; slowest: RulingCarryForward 8s; cpu 4.6 s) / OK [ran] [tree 5c19697ba3e7107debde6b00a8fa364eb25a549f] [world c30dcdb9a4] (2026-12-02T06:32:26Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 5c19697ba3e7] (2026-12-02T17:24:15Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 5c19697ba3e7] (2026-12-02T17:24:16Z)
- (audit intent) `fm audit run (findings deferred to T-10139)` → ok [tree 5c19697ba3e7] (2026-12-02T17:24:17Z)
- (audit adversary) `fm audit run (findings deferred to T-10139)` → ok [tree 5c19697ba3e7] (2026-12-02T17:24:20Z)
- (audit maintainer) `fm audit run (findings deferred to T-10139)` → ok [tree 5c19697ba3e7] (2026-12-02T17:24:20Z)
- (audit intent) `builder self-review at tip fc431e49b3; lead check: trunk merged (dd00dbda17), the seven criteria re-run in the lane` → test_lanepilot LocalMediumFixRound 1, FindingPrecision 13, WeeklyCapInFlight 10, PilotModuleSweep 7, UnparsedChangesVerdict 8, RulingCarryForward 5; test_pilotsig NotAwaitingRetry 5: all OK [tree a3df2b32ad30] (2026-12-03T13:39:25Z)
- (audit adversary) `builder self-review at tip fc431e49b3; lead check: diff of hooks.py and lanepilot.py read as adversary` → hooks.py adds a read-only near-cap drive push (budget read failure returns empty, no injection); rulings are defanged, redacted, JSON-quoted and capped; no guard code touched; secfindings T-6843 MEDIUM (a no-file finding counts acted on any commit) still at tip: a precision heuristic with a stated reason, not a bypass or leak, so left as a follow-up [tree a3df2b32ad30] (2026-12-03T13:39:25Z)
- (audit edge) `builder self-review at tip fc431e49b3; lead check: trunk merged, criteria re-run in the lane` → unparsed verdict, empty-ruling, no-file and no-commit paths covered by the passing classes [tree a3df2b32ad30] (2026-12-03T13:39:26Z)
- (audit intent) `builder self-review at tip 957f73cf76; lead check: trunk merged, criteria and repo-shape re-run in the lane` → test_lanepilot+test_lanepilot_fix 587 passed, test_pilotsig 64 passed, LocalMediumFixRound OK; test_docs test_left_out test_fast_equiv OK (199 tests) [tree 523506e67327] (2026-12-03T20:54:15Z)
- (audit adversary) `builder self-review at tip 957f73cf76; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read lanepilot rulings/_outcomes and hooks near-cap offer: the no-file ruling secfinding is a reviewer hint, rulings are quoted data and the judge re-reads the tip; no guard code touched; no hole [tree 523506e67327] (2026-12-03T20:54:16Z)
- (audit edge) `builder self-review at tip 957f73cf76; lead check: trunk merged, criteria and repo-shape re-run in the lane` → criteria 587+64 tests passed at merged tip; merge of trunk was clean (CHANGELOG only) [tree 523506e67327] (2026-12-03T20:54:16Z)
## Log
- 2026-11-26T01:51:48Z created
- 2026-11-27T14:22:28Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T14:22:38Z planning pass: scope plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py, plugin/lib/sampo/pilotsig.py
- 2026-11-30T20:43:24Z set priority=urgent
- 2026-11-30T20:43:25Z steer (user, 2026-11-30): one-shot review, fewest send-backs and turns; urgent next after T-9032 lands (lanepilot.py). Measured: 1.3-2.6 send-backs and 9-21 lens runs per accepted lane since 2026-11-23, vs 0.1 on 11-22
- 2026-12-02T04:14:47Z lane: ~/.claude/foreman.lanes/T-6843 on foreman/T-6843
- 2026-12-02T04:14:49Z focused
- 2026-12-02T04:14:49Z predicted from its closes: 38 min, 1 attempt(s)
- 2026-12-02T04:30:33Z scope: plugin/lib/sampo/cli.py is widened in for the pilot --stats flag (T-6191 step 3); the flag is one argparse line
- 2026-12-02T04:45:47Z scope: plugin/tests/test_pilotsig.py (T-6220 NotAwaitingRetry tests) and plugin/lib/sampo/night.py (the hourly tick runs pilotsig.retry_due) are widened in for step 4
- 2026-12-02T04:49:38Z scope widened: lanes.py (cutoff_projection; builder_brief uses it) and core.py next_for (near-cap in-flight lead), step 5 T-6222
- 2026-12-02T04:53:00Z scope widened: train.py (_start_pilot_sweep rerun marker; land passes rerun=True) and lanepilot.py (_rerun_after, cmd --all finally), step 6 T-6228
- 2026-12-02T05:49:39Z scope: the pilot's own wiring: cli.py (pilot --stats flag), core.py (next_for near the weekly cap, T-6222), lanes.py (cutoff_projection, T-6222), night.py (rerun hook, T-6228), train.py (_start_pilot_sweep rerun marker, T-6228); each is read by a criterion's test
- 2026-12-02T05:49:41Z set scope=['plugin/lib/sampo/cli.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/night.py', 'plugin/lib/sampo/pilotsig.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_lanepilot.py', 'plugin/tests/test_lanepilot_fix.py', 'plugin/tests/test_pilotsig.py']
- 2026-12-02T05:51:40Z criterion 3 verify: `python3 plugin/tests/run.py test_lanepilot -k NotAwaitingRetry` → `python3 plugin/tests/run.py test_pilotsig -k NotAwaitingRetry`
- 2026-12-02T05:52:34Z done
- 2026-12-02T05:52:56Z committed 8ac5430a58 (11 files)
- 2026-12-02T06:17:13Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T17:24:33Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 3 fix rounds (sampo: refused: T-6843 not accepted, nothing recorded: the close would refuse this lane: an open andon in the lane's ANDON.md: # ANDON: T-6235 all-LOW deferral at round 0 (answer it with sampo lane andon). Accept again
- 2026-12-02T19:27:43Z lane pilot: reviewed at 12ddab708a0e, changes needed: waiting for the builder's next commit
- 2026-12-02T21:03:00Z lane pilot: reviewed at 12ddab708a0e, changes needed: waiting for the builder's next commit
- 2026-12-02T22:24:20Z lane pilot: reviewed at 12ddab708a0e, changes needed: waiting for the builder's next commit
- 2026-12-02T23:24:31Z lane pilot: reviewed at 12ddab708a0e, changes needed: waiting for the builder's next commit
- 2026-12-03T00:23:29Z lane pilot: reviewed at 12ddab708a0e, changes needed: waiting for the builder's next commit
- 2026-12-03T01:30:30Z lane pilot: reviewed at 12ddab708a0e, changes needed: waiting for the builder's next commit
- 2026-12-03T03:44:38Z lane pilot: reviewed at 12ddab708a0e, changes needed: waiting for the builder's next commit
- 2026-12-03T04:58:45Z lane removed: ~/.claude/foreman.lanes/T-6843 (branch foreman/T-6843 kept: not merged)
- 2026-12-03T04:59:38Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6843.builder.md
- 2026-12-03T06:14:56Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_ad56f92a-023-85: its start point is now this checkout's (was 905de0c0a); work done in the other is not in this diff
- 2026-12-03T06:14:56Z focused
- 2026-12-03T06:15:24Z focused
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8299 [PERFORMANCE M, active, 7 steps] Batch: PERF: a lane's audits are voided by a m…; Hidden automations: every chore Sampo d…; A task closed inside its lan… — lesson…
- T-8419 [FIX M, done, 3 steps] Batch: Lanes past RECOVERIES_MAX or blocked ge…; train.EXCEPTION_TRIES dead-ends a lane …; A verify command that matche… — lesson: Full tes…
- T-8407 [FIX M, done, 5 steps] Batch: Review findings left on T-7047 after it…; Review findings left on T-7279 after it…; A lane stacked on a blocked … — lesson: a reset …
- decision 2026-12-01: T-7373: a spent fix round with blocking findings is escalated (pilot_escalated), not changes_asked; the settle reads its tree (pilot_spent_tree)
- similar finished tasks took 3–5 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_baseline_close.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py, plugin/tests/test_pilotsig.py
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/night.py, plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/train.py, plugin…; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- A verdict read from model text must be a line of its own, unambiguous, and not the prompt's template; a value the schema allows (empty text) is still no value.
## Plan gaps
- failed first: step 2 T-6191: test-first: FindingPrecision red on trunk (T-6160's intent finding paid a fix round that ch…
## Files touched
- plugin/tests/test_lanepilot.py
- plugin/lib/sampo/lanepilot.py
- plugin/lib/sampo/cli.py
- plugin/tests/test_pilotsig.py
- plugin/lib/sampo/pilotsig.py
- plugin/lib/sampo/night.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/core.py
- plugin/tests/test_lanepilot_fix.py
- plugin/lib/sampo/train.py
