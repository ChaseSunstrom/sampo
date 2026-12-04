---
id: T-8560
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/outcomes.py, plugin/tests/test_lanepilot_trigger.py, plugin/tests/test_lanepilot.py, plugin/tests/test_pilotsig.py, CHANGELOG.md]
depends_on: []
source: user
created: 2026-11-30T03:55:35Z
updated: 2026-12-02T15:00:44Z
asked: verbatim
plan_verify: [python3 -m unittest plugin.tests.test_lanepilot_trigger]
base: 9060bbf7f5d04f0af64d9ccab69dbfabacc4f519
base_tree: ccf71c3514cf2c810fcd308ed11cda1b755f2307
predict_minutes: 48
predict_attempts: 1
plan0_at: 2026-12-02T06:22:49Z
plan0_scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/outcomes.py, plugin/tests/test_lanepilot_trigger.py]
builder_model: haiku
review_tree: 4efca74e6982
ptier: normal
ptier_why: claimed M; 4 files; no linked test for plugin/lib/sampo/lanepilot.py
verified: strong
reviewed_tip: d399de56059abd73cd8e1a1c34f7cc2fb11c3444
accepted_tip: d399de56059abd73cd8e1a1c34f7cc2fb11c3444
accepted_at: 1796218996.0
pilot_outcome: accepted
pilot_reason: 
lane_stop_tip: e3212e1a98cc2a7f9319420a2be00fa4e2abb6d6
run_kept: ~/.claude/foreman.lanes/T-8560
lane_stop: merged 2026-12-02T14:59:47Z
---
# The pilot records "Next: sampo next" as its outcome reason (26 times in two days): the…
## Raw request
> FIX: the pilot records "Next: sampo next" as its outcome reason (26 times in two days): the reason parser takes the last line of a verb's output, which is the Next footer. It reads the verb's real refusal line, or the JSON reason, and never the footer.
> CONTEXT: the user, 2026-11-29: "How can we make it so fix rounds dont need as much, and everything gets one shot more, etc. and how can we have more builders running? Etc." Ledger since 2026-11-22: 558 lanes landed, 59% in one shot; 605 of 691 pilot fix rounds were followed by another changes request (88%); 835 of 930 fix answers said "no shell, nothing run"; 68 lanes that took 3+ review rounds cost USD 185 in review against USD 43 for 380 one-shot lanes; review spend about USD 187 a day.
> DONE-WHEN: a test feeds the parser output that ends with a Next footer and gets the refusal line as the reason.
## Interpretation
Reading 1: the pilot's reason parser takes the verb output's last line, which is the Next footer; read the refusal line or JSON reason instead. Reading 2: change every verb to print its reason last: ruled out because it touches every verb for one parser's sake.
## Assumptions (confidence)
## Acceptance criteria
- [x] the parser fed output that ends with a Next footer returns the refusal line — verify with `python3 plugin/tests/run.py test_pilotsig -k ReasonNotFooter`
- [x] the pilot tests stay green — verify with `python3 plugin/tests/run.py test_pilotsig test_lanepilot_trigger`
## Non-goals
## Approach (options → choice → why)
1) do less: drop lines starting with 'Next:' before taking the last line; fails if other footers (Changed, warnings) leak in. 2) use what exists: verbs already print a --json reason and a 'sampo:' refusal line; prefer the JSON reason, else the first refusal line, skipping footer lines; likely outcome: the 26 footer reasons become real reasons. 3) make each verb print the reason last; breaks the shared footer contract across verbs. Choice 2 (85%): one parser change.
## Risks and rollback
## Execution prompt
## Steps
1. [x] make the reason parser skip footer lines and prefer the JSON reason, test first
## Resume here
<!-- auto -->
- 2026-12-02T06:50:03Z steps 1/1 done
- git: foreman/T-8560; 4 uncommitted: plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_trigger.py, plugin/tests/test_pilotsig.py
- touched since last checkpoint: plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot_trigger.py, plugin/tests/test_pilotsig.py
## Docs impact
none: not stated by the builder
## Verification evidence
- (step 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 133 tests in 30.2s (87 jobs, 14 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, LanePilot.test_Resolve_give_up_names_the_conflict_shape_where_it_is_known 2s, ChangesAskedRelay 2s; cpu 54.0 s; waited 8 s of 30 s wall for a slot (27%), 54 s summed over jobs) / OK [ran] [tree 94f1e12db4fb] [world c30dcdb9a4] (2026-12-02T06:41:50Z)
- `python3 -m unittest plugin.tests.test_lanepilot_trigger.ReasonNotFooter` → ✗ exit 1 · Ran 4 tests in 12.5s (1 jobs, 14 at a time; slowest: ReasonNotFooter 0s; cpu 11.6 s) / FAILED (1 classes: test_lanepilot_trigger.ReasonNotFooter) (start tree + this task's tests) [ran] [tree 94f1e12db4fb] [world c30dcdb9a4] (2026-12-02T06:42:24Z)
- `python3 -m unittest plugin.tests.test_lanepilot_trigger.ReasonNotFooter` → exit 0 · Ran 0 tests in 11.2s (0 jobs, 14 at a time; slowest: ; cpu 10.0 s); 4 more green in the cache / OK [ran] [tree 94f1e12db4fb] [world c30dcdb9a4] (2026-12-02T06:42:24Z)
- (step 1) `python3 plugin/tests/run.py test_pilotsig test_lanepilot_trigger` → exit 0 · Ran 1 tests in 18.8s (1 jobs, 14 at a time; slowest: SweepExceptionBound 1s; cpu 13.4 s); 187 more green in the cache / OK [ran] [tree 761461890998] [world c30dcdb9a4] (2026-12-02T06:46:59Z)
- (ac 1) `python3 plugin/tests/run.py test_pilotsig -k ReasonNotFooter` → exit 0 · Ran 3 tests in 2.1s (1 jobs, 14 at a time; slowest: ReasonNotFooter 0s; cpu 1.3 s) / OK [ran] [tree 761461890998] [world c30dcdb9a4] (2026-12-02T06:47:02Z)
- (ac 2) `python3 plugin/tests/run.py test_pilotsig test_lanepilot_trigger` → exit 0 · Ran 1 tests in 18.8s (1 jobs, 14 at a time; slowest: SweepExceptionBound 1s; cpu 13.4 s); 187 more green in the cache / OK [ran] [tree 761461890998] [world c30dcdb9a4] (2026-12-02T06:47:22Z)
- (audit intent) `sampo:fm-reviewer a2e01b9e25c4b48aa` → approve with nits, 1 finding [tree 761461890998] (2026-12-02T06:51:20Z)
- (audit adversary) `sampo:fm-reviewer a2e01b9e25c4b48aa` → approve with nits, 1 finding [tree 761461890998] (2026-12-02T06:51:20Z)
- (audit edge) `sampo:fm-reviewer a2e01b9e25c4b48aa` → approve with nits, 1 finding [tree 761461890998] (2026-12-02T06:51:20Z)
- (step 1) `python3 plugin/tests/run.py test_pilotsig test_lanepilot_trigger test_lanepilot test_lanepilot_fix` → exit 0 · Ran 614 tests in 255.2s (461 jobs, 14 at a time; slowest: HeadlessEdit.test_no_lane_named_refuses_every_write_even_inside_the_lane 9s, SweepExceptionBound 8s, LastLineReaders.test_every_last_line_reader_is_named_with_its_proof 7s; cpu 521.5 s; waited 231 s of 255 s wall for a slot (90%), 2420 s summed over jobs; left free slots to others: a priority run 11 s of 255 s wall); 35 more green in the cache / OK [ran] [tree 2115006b7c39] [world c30dcdb9a4] (2026-12-02T06:55:50Z)
- (ac 1) `python3 plugin/tests/run.py test_pilotsig -k ReasonNotFooter` → exit 0 · Ran 4 tests in 1.5s (1 jobs, 14 at a time; slowest: ReasonNotFooter 0s; cpu 1.2 s) / OK [ran] [tree 2115006b7c39] [world c30dcdb9a4] (2026-12-02T06:55:53Z)
- (ac 2) `python3 plugin/tests/run.py test_pilotsig test_lanepilot_trigger` → exit 0 · Ran 0 tests in 13.8s (0 jobs, 14 at a time; slowest: ; cpu 12.2 s); 202 more green in the cache / OK [ran] [tree 2115006b7c39] [world c30dcdb9a4] (2026-12-02T06:56:08Z)
- (audit intent) `fm-reviewer pass on audits/T-8560.review.md` → approve with nits: AC1 names test_pilotsig and the class is there; the T-6966 fixture branch is in scope because AC2 needs it green; the footer comment corrected [tree 2115006b7c39] (2026-12-02T06:56:15Z)
- (audit edge) `fm-reviewer pass on audits/T-8560.review.md` → rc 0 with footer-only output now reads 'accept printed no line' (not 'exited 0'); the not-accepted line wins over an earlier error-like line (tested) [tree 2115006b7c39] (2026-12-02T06:56:16Z)
- (ac 1) `python3 plugin/tests/run.py test_pilotsig -k ReasonNotFooter` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T06:55:53Z [ran] [tree 2115006b7c39] [world c30dcdb9a4] (2026-12-02T06:56:30Z)
- (ac 2) `python3 plugin/tests/run.py test_pilotsig test_lanepilot_trigger` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T06:56:08Z [ran] [tree 2115006b7c39] [world c30dcdb9a4] (2026-12-02T06:56:30Z)
- (ac 1) `python3 plugin/tests/run.py test_pilotsig -k ReasonNotFooter` → exit 0 · Ran 4 tests in 1.9s (1 jobs, 14 at a time; slowest: ReasonNotFooter 0s; cpu 1.3 s) / OK [ran] [tree 4efca74e69823ae29947b976c850a9352338201d] [world c30dcdb9a4] (2026-12-02T06:58:39Z)
- (ac 2) `python3 plugin/tests/run.py test_pilotsig test_lanepilot_trigger` → exit 0 · Ran 24 tests in 28.6s (24 jobs, 14 at a time; slowest: HeadlessEdit.test_no_lane_named_refuses_every_write_even_inside_the_lane 9s, HeadlessEdit.test_the_run_is_confined_from_a_nested_git_repo_it_made_under_the_lane 2s, HeadlessEdit.test_the_run_is_confined_from_the_trunk_checkout_as_its_cwd 2s; cpu 31.9 s); 165 more green in the cache / OK [ran] [tree 4efca74e69823ae29947b976c850a9352338201d] [world c30dcdb9a4] (2026-12-02T06:58:39Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 4efca74e6982] (2026-12-02T07:00:22Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 4efca74e6982] (2026-12-02T07:00:24Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 4efca74e6982] (2026-12-02T07:00:24Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 4efca74e6982] (2026-12-02T07:00:50Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 4efca74e6982] (2026-12-02T07:00:50Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 4efca74e6982] (2026-12-02T07:00:51Z)
- (step 1) `python3 plugin/tests/run.py test_pilotsig test_lanepilot_trigger` → exit 0 · Ran 153 tests in 177.8s (110 jobs, 14 at a time; slowest: HeadlessEdit.test_no_lane_named_refuses_every_write_even_inside_the_lane 11s, LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 6s, LanePilot.test_Resolve_give_up_names_the_conflict_shape_where_it_is_known 3s; cpu 71.2 s; waited 149 s of 178 s wall for a slot (84%), 1259 s summed over jobs; left free slots to others: a priority run 3 s of 178 s wall); 36 more green in the cache / OK [ran] [tree 4efca74e6982] [world c30dcdb9a4] (2026-12-02T08:35:25Z)
- (audit intent) `reran test_pilotsig and test_lanepilot_trigger on merged tip d399de5605; the conflict kept trunk's pinned lane_tip fixture (T-6966) over the lane's branch fixture` → 154 tests green, no finding [tree 13b5e5a36686] (2026-12-02T13:43:07Z)
- (audit edge) `read _accept in e3212e1a98: footer-only output, a zero exit with no line, a refusal with an 'e.g.' hint after its 'not accepted' line, a nonzero exit with no reason` → each case gives a named reason (accept printed no line / exited N with no reason line / the not-accepted line first); none returns a Next footer [tree 13b5e5a36686] (2026-12-02T13:43:07Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d399de5605)` → as recorded before the merge, after lane tip d399de5605 [tree aa5dd7662552] (2026-12-02T15:00:08Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d399de5605)` → as recorded before the merge, after lane tip d399de5605 [tree aa5dd7662552] (2026-12-02T15:00:08Z)
## Log
- 2026-11-30T03:55:35Z created
- 2026-11-30T05:26:03Z planning pass: scope plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/outcomes.py, plugin/tests/test_lanepilot_trigger.py
- 2026-12-02T06:22:44Z lane: ~/.claude/foreman.lanes/T-8560 on foreman/T-8560
- 2026-12-02T06:22:49Z focused
- 2026-12-02T06:22:49Z predicted from its closes: 48 min, 1 attempt(s)
- 2026-12-02T06:41:58Z scope: plugin/tests/test_lanepilot.py: AcceptLine's footer-only test asserted the old footer reason; it now asserts the exit note (the same contract)
- 2026-12-02T06:47:31Z NUMBERS: none: the change is a line scan of a verb's output after the subprocess.run that already takes seconds; no loop or hot path
- 2026-12-02T06:56:42Z done
- 2026-12-02T06:56:52Z committed 8eebbeee2e (5 files)
- 2026-12-02T06:58:04Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T07:36:30Z land: parked: its change lands in plugin/tests/test_lanepilot_trigger.py::setUp (task T-7740 (session 9764ff2a)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-02T08:36:36Z set scope=['plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/outcomes.py', 'plugin/tests/test_lanepilot_trigger.py', 'plugin/tests/test_lanepilot.py', 'plugin/tests/test_pilotsig.py', 'CHANGELOG.md']
- 2026-12-02T08:38:23Z blocked: fix committed at e3212e1a98 and all criteria pass (ReasonNotFooter 4 OK; pilot pair 153 OK; trigger 129 OK), but the close is refused: the newest full sampo check (fm doctor) FAILs on an unrelated item, 'steer checks': a 2026-12-01 decision on lane file sizes has no --check. Closing needs a user-steer citation I cannot supply from this lane: fix it with sampo decide ... --cites ... --check CMD, then sampo task finish T-8560
- 2026-12-02T10:59:11Z land: parked: conflicts with foreman/build: plugin/tests/test_lanepilot_trigger.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-12-02T13:42:36Z unblocked
- 2026-12-02T14:59:47Z merged foreman/T-8560 in merge train
- 2026-12-02T15:00:17Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-12-02T15:00:23Z done
- 2026-12-02T15:00:23Z land: close commit pending
- 2026-12-02T15:00:43Z land: close committed
- 2026-12-02T15:00:44Z lane removed: ~/.claude/foreman.lanes/T-8560
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8557 [FIX M, blocked, 1 steps] The intent reviewer gets no verdict because its Read or Grep is refused (40 pilot…
- T-8558 [FIX M, blocked, 2 steps] "no start commit on record" stops 19 pilot runs in two days: a lane whose brief has no…
- T-8556 [FIX M, planned, 2 steps] The lane pilot stops re-running a lane that has not changed, and reviews only a settled…
- decision 2026-11-25: [revisit: when plugin/lib/sampo/bus.py changes @b58ced158291] T-6238 lease rule: a builder's return drops only builder-made leases (tags scope, edit…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_baseline_close.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py, plugin/tests/test_outcomes.py
## Preflight
Changed in scope since this was planned (2026-11-30): plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/outcomes.py, plugin/tests/test_lanepilot_trigger.py; re-ground the plan against them before editing
## Why not caught
a parser test fed only the happy refusal line; footer-only output (the 26 cases) had no test until now
## Lessons
- a reason parser needs a test per output shape: refusal plus footer, footer only, clean exit; the old footer-only test had pinned the bug
- none: not stated by the builder
## Files touched
- CHANGELOG.md
- plugin/lib/sampo/lanepilot.py
- plugin/tests/test_lanepilot.py
- plugin/tests/test_lanepilot_trigger.py
- plugin/tests/test_pilotsig.py
## Measurements
none: not measured by the builder
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
