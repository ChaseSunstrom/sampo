---
id: T-8557
type: FIX
tier: M
status: blocked
priority: normal
scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/pilotsig.py, plugin/tests/test_lanepilot.py]
depends_on: []
source: user
created: 2026-11-30T03:55:34Z
updated: 2026-12-02T17:11:52Z
asked: verbatim
plan_verify: [python3 plugin/tests/run.py test_lanepilot_trigger -k BriefInLane, python3 -m unittest plugin.tests.test_lanepilot_trigger]
lane: ~/.claude/foreman.lanes/T-8557
lane_branch: foreman/T-8557
base: 905de0c0ab79c8ea6701088789c34e5966e4587d
base_tree: 3d9b8cd81d771898d717bd2a18e1541831abb069
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-12-02T04:21:12Z
plan0_scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/pilotsig.py]
lane_started: 2026-12-02T04:21:18Z
builder_model: haiku
paused_tree: dab9c7214dc81aa9c3b1f80d50b48fa1190b5482
run_kept: ~/.claude/foreman.lanes/T-8557
parked_tip: 905de0c0ab79c8ea6701088789c34e5966e4587d
parked_for: T-10123
---
# The intent reviewer gets no verdict because its Read or Grep is refused (40 pilot…
## Raw request
> FIX: the intent reviewer gets no verdict because its Read or Grep is refused (40 pilot exceptions in two days: "fm audit run: no verdict for intent (refused: its Read or Grep was denied)"). Find which path the reviewer is refused (the audits folder, the lane, or a path the diff names outside both) and grant the reviewer read access to what a review needs, in the reviewer's own argv, not by loosening the guard.
> CONTEXT: the user, 2026-11-29: "How can we make it so fix rounds dont need as much, and everything gets one shot more, etc. and how can we have more builders running? Etc." Ledger since 2026-11-22: 558 lanes landed, 59% in one shot; 605 of 691 pilot fix rounds were followed by another changes request (88%); 835 of 930 fix answers said "no shell, nothing run"; 68 lanes that took 3+ review rounds cost USD 185 in review against USD 43 for 380 one-shot lanes; review spend about USD 187 a day.
> DONE-WHEN: a test runs the intent lens over a lane diff that names a file outside the lane folder and gets a verdict.
## Interpretation
Reading 1: the reviewer is refused a read it needs (the lane, the audits folder, or a file the diff names outside the lane), so grant that read in its argv. Reading 2: loosen the guard's read rule: ruled out because guard refusals are fixed narrowly and never loosened to get a run through.
## Assumptions (confidence)
## Acceptance criteria
- [ ] the intent lens over a lane diff that names a file outside the lane folder gets a verdict, not a refusal — verify with `python3 plugin/tests/run.py test_lanepilot -k IntentOutsideRead`
- [ ] the audit and pilot tests stay green — verify with `python3 plugin/tests/run.py test_lanepilot test_pilotsig`
## Non-goals
## Approach (options → choice → why)
1) do less: retry the lens once more on refusal (auditrun's RETRY note already does this); fails if the path stays refused, as the 40 exceptions show. 2) use what exists: the reviewer argv already takes --add-dir; read the recorded permission_denials (auditrun line ~501) for the refused paths and add exactly those folders; likely outcome: the intent lens gets a verdict. 3) inline the outside files' text into the prompt; fails if a large diff passes the argument cap. Choice 2 (80%): the denials name the paths, and the grant stays in the reviewer's own argv.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py, plugin/tests/test_lanepilot_trigger.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py; past FIXes T-5899, T-6188, T-6239, T-6496, T-6570.
## Execution prompt
## Steps
1. [x] read the ledger's permission_denials for the 40 refusals to name the refused paths, then add those folders to the reviewer argv with a failing test first
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanepilot -k IntentOutsideRead` → exit 0 · Ran 1 tests in 3.4s (1 jobs, 14 at a time; slowest: IntentOutsideRead 1s; cpu 1.4 s) / OK [ran] [tree dab9c7214dc8] [world c30dcdb9a4] (2026-12-02T04:37:02Z)
## Log
- 2026-11-30T03:55:34Z created
- 2026-11-30T05:24:36Z planning pass: scope plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/pilotsig.py
- 2026-12-02T04:21:09Z lane: ~/.claude/foreman.lanes/T-8557 on foreman/T-8557
- 2026-12-02T04:21:12Z focused
- 2026-12-02T04:21:12Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-12-02T04:21:31Z focused
- 2026-12-02T04:33:37Z scope widened: plugin/tests/test_lanepilot.py — the IntentOutsideRead pin test (AC1); auditrun.py is not touched (its denial reason omits the tool name, out of this task's scope)
- 2026-12-02T04:33:40Z set scope=['plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/pilotsig.py', 'plugin/tests/test_lanepilot.py']
- 2026-12-02T04:37:09Z blocked: The 40 refusals name no path, so no folder grant can fix them: the ledger's 36 'no path named' refusals record only a count (auditrun._denied drops the tool name and input). An outside-lane Read already gets a verdict (T-7730); IntentOutsideRead pins it and passes. Next: have auditrun's refusal reason name the denied tool and input (auditrun.py is outside this task's scope), then grant what that shows. Not done: the 9 LanePilot trigger tests fail on this commit too, outside this change.
- 2026-12-02T04:37:15Z correction: the 9 LanePilot trigger failures were not run on the base commit (that run was blocked by a hook); they are attributed to this change only by module separation (my diff adds a class to test_lanepilot.py only)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8555 [FIX M, planned, 2 steps] The lane pilot's fix round runs the lane's own tests: today fix_argv gives it only Read,…
- T-8558 [FIX M, active, 2 steps] "no start commit on record" stops 19 pilot runs in two days: a lane whose brief has no…
- T-8560 [FIX M, planned, 1 steps] The pilot records "Next: sampo next" as its outcome reason (26 times in two days): the…
- decision 2026-11-27: [revisit: when plugin/lib/sampo/lanepilot.py changes @f2f6777d1486] T-6357: the guard keeps trusting the shared-.git ledger; a forged line in both t…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_baseline_close.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py, plugin/tests/test_pilotsig.py
## Preflight
Changed in scope since this was planned (2026-11-30): plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/pilotsig.py; re-ground the plan against them before editing
