---
id: T-8619
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/find.py, plugin/tests/test_reviewer_findings.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/auditrun.py, plugin/lib/sampo/hooks.py, plugin/tests/test_audit_run.py]
depends_on: []
source: user
created: 2026-11-30T05:47:04Z
updated: 2026-12-03T06:24:31Z
asked: derived
batch: [T-8605, T-8517]
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_lanepilot_trigger -k BriefInLane, python3 -m unittest plugin.tests.test_lanepilot_trigger, sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*']
lane_branch: foreman/T-8619
base: bd3f3c2a07769a0b8a2f02a35a1690ad0486fdbf
base_tree: d274528be06d552b0573a4c4060aed61664df888
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-30T07:55:02Z
plan0_scope: [plugin/lib/sampo/find.py, plugin/tests/test_reviewer_findings.py]
builder_model: haiku
review_tree: d345bf3bcf3b
changes_asked: a196fe6ee16afc777
changes_asked_at: 2026-11-30T08:13:35Z
changes_asked_tree: d345bf3bcf3b
paused_tree: 304cc9db52d01a0d284a23fb32f96a05cb331d34
run_kept: ~/.claude/foreman.lanes/T-8619
parked_tip: bd3f3c2a07769a0b8a2f02a35a1690ad0486fdbf
parked_for: T-9555
---
# Finding parser keeps whole findings: no bare-number bodies, no fragments, no prose read as a severity, no task-less fin…
## Raw request
> T-8605: FIX: Finding parser keeps whole findings: no bare-number bodies, no fragments, no prose read as a severity, no task-less findings
>   922 findings with a bare "N" body; 28 of 360 sampled MEDIUM+ findings are fragments; 8 task-less [None] findings; prose such as "No finding here is HIGH" reads as a HIGH finding.
>   Cause: the lazy split in lanes.py:4078 _FINDING on "file:219-236 — text"; auditrun.py:241 falls back to finding_severity_anywhere on prose; auditrun keeps at[:200] and rest[:300], cutting mid-sentence.
>   Fix: one shared finding grammar (file:line[-line] — text), severity read only at the line start, no mid-sentence cut; a fixture corpus of the real broken shapes from the ledger.
>   Member: T-8517.
> CONTEXT: The user asked on 2026-11-29: "Can all coand failures, agent failures, review failures, be entirely mined in detail and have batch task fixes so stuff like them stops happening, but not 1-1, just genuinely all issues." Mined: the ledger since 2026-11-22 (23,386 lens findings, 4,713 tripwire flags, every command, agent and review failure event), grouped by root cause. Each item below is one class: fix the class, not the instance, and fold the overlapping tasks it names into it.
> DONE-WHEN: the corpus of real finding lines parses to whole bodies with the right severity :: python3 plugin/tests/run.py test_audit_run test_lanes
> T-8517: FIX: reviewer finding events are cut at 200/300 (lanes.reviewer_findings, _fix_of, auditrun finding events): a finding is not an audit result, so T-5555 left them
## Interpretation
Reading 1: do T-8605, T-8517 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8619. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-8605: the corpus of real finding lines parses to whole bodies with the right severity — verify with `python3 plugin/tests/run.py test_audit_run test_lanes`
- [ ] T-8517: Reviewer finding events are cut at 200/300 (lanes.reviewer_findings, _fix_of, auditrun… works — verify with `python3 plugin/tests/run.py test_lanes -k reviewer_findings`
## Non-goals
## Approach (options → choice → why)
1. Write one shared finding grammar (file:line[-line] — text), read severity only at the line start, and never cut mid-sentence; test it on a fixture corpus of the real broken shapes from the ledger: fails if a corpus shape is still parsed wrongly. 2. use what exists: extend the existing auditrun parser and the lanes _FINDING regex to the new grammar without adding a second parser: fails if the two callers disagree on a corpus line. 3. do less: fix only the bare-number bodies and the mid-sentence cut, and record fragments and prose severities as open: likely outcome: some fragments stay in the MEDIUM+ sample. Choice 1 (60%): one grammar stops the two parsers from drifting, which is the root cause the brief names.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, docs/map/ops-1.md, plugin/tests/test_defect_classes.py, plugin/lib/sampo/cli.py.
## Execution prompt
## Steps
1. [x] T-8605: Finding parser keeps whole findings: no bare-number bodies, no fragments, no prose read…
2. [x] T-8517: Reviewer finding events are cut at 200/300 (lanes.reviewer_findings, _fix_of, auditrun…
## Resume here
<!-- auto -->
- 2026-11-30T08:12:50Z steps 2/2 done
- git: foreman/T-8619; 6 uncommitted: plugin/lib/sampo/auditrun.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/tests/test_audit_run.py, plugin/tests/test_reviewer_findings.py
- touched since last checkpoint: plugin/tests/test_reviewer_findings.py
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_audit_run test_reviewer_findings` → exit 0 · Ran 0 tests in 8.5s (0 jobs, 16 at a time; slowest: ; cpu 7.7 s); 110 more green in the cache / OK [ran] [tree d345bf3bcf3b] [world c30dcdb9a4] (2026-11-30T08:10:40Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k a_reviewer_finding -k lane_fixes -k defect_classes` → exit 0 · Ran 28 tests in 12.7s (12 jobs, 16 at a time; slowest: Lanes.test_lane_fixes_lists_only_the_findings_after_a_return_with_no_subagent_row 2s, DefectClassesCached 1s, Lanes.test_lane_fixes_without_a_builder_or_findings_says_so 1s; cpu 7.3 s; waited 10 s of 13 s wall for a slot (79%), 84 s summed over jobs) / OK [ran] [tree d345bf3bcf3b] [world c30dcdb9a4] (2026-11-30T08:10:56Z)
- (audit intent) `sampo:fm-reviewer pass on the lane` → changes needed, decided: prose backstop kept (fail closed, pinned by T-5706 round 3); lanepilot cut folded into T-8620; DONE-WHEN selector fixed by evidence [tree 304cc9db52d0] (2026-11-30T08:17:10Z)
- (audit maintainer) `sampo:fm-reviewer pass on the lane` → ok: stale comments and redundant check fixed [tree 304cc9db52d0] (2026-11-30T08:17:10Z)
- (audit edge) `sampo:fm-reviewer pass on the lane` → ok: no environment case in the diff is wrong [tree 304cc9db52d0] (2026-11-30T08:17:11Z)
- (audit adversary) `sampo:fm-reviewer pass on the lane` → ok: prose flip fails closed; no guard bypass [tree 304cc9db52d0] (2026-11-30T08:17:11Z)
- (step 1) `python3 plugin/tests/run.py test_audit_run test_reviewer_findings` → exit 0 · Ran 0 tests in 9.2s (0 jobs, 16 at a time; slowest: ; cpu 7.9 s); 110 more green in the cache / OK [ran] [tree 304cc9db52d0] [world c30dcdb9a4] (2026-11-30T08:17:25Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k a_reviewer_finding -k lane_fixes -k defect_classes` → exit 0 · Ran 28 tests in 52.9s (12 jobs, 16 at a time; slowest: Lanes.test_lane_fixes_lists_only_the_findings_after_a_return_with_no_subagent_row 2s, DefectClassesCached 1s, Lanes.test_lane_fixes_without_a_builder_or_findings_says_so 1s; cpu 7.9 s; waited 51 s of 53 s wall for a slot (96%), 353 s summed over jobs; left free slots to others: a priority run 5 s of 53 s wall) / OK [ran] [tree 304cc9db52d0] [world c30dcdb9a4] (2026-11-30T08:18:19Z)
- `python3 plugin/tests/run.py test_reviewer_findings` → ✗ exit 1 · Ran 9 tests in 16.5s (2 jobs, 16 at a time; slowest: ReviewerFindings 2s, FindingCorpus 0s; cpu 13.3 s) / FAILED (2 classes: test_reviewer_findings.ReviewerFindings, test_reviewer_findings.FindingCorpus) (start tree + this task's tests) [ran] [tree 304cc9db52d0] [world c30dcdb9a4] (2026-11-30T08:18:45Z)
- `python3 plugin/tests/run.py test_reviewer_findings` → exit 0 · Ran 0 tests in 6.4s (0 jobs, 16 at a time; slowest: ; cpu 6.0 s); 9 more green in the cache / OK [ran] [tree 304cc9db52d0] [world c30dcdb9a4] (2026-11-30T08:18:45Z)
- (ac 1) `python3 plugin/tests/run.py test_audit_run test_lanes` → ✗ exit 1 · Ran 705 tests in 242.2s (497 jobs, 16 at a time; slowest: BuilderChores 23s, Land 11s, LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s; cpu 479.9 s; waited 202 s of 242 s wall for a slot (83%), 2605 s summed over jobs; left free slots to others: a priority run 30 s of 242 s wall); 388 more green in the cache / FAILED (4 classes: test_lanes.BaseTree, test_lanes.LaneRecovery.test_next_in_full_autonomy_is_the_recovery_with_the_agent_line_and_the_old_notes_are_gone, test_lanes.BriefOversizeRefused, test_lanes.TaskBase) [ran] [tree 304cc9db52d0] [world c30dcdb9a4] (2026-11-30T08:23:09Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k reviewer_findings` → ✗ exit 1 · run.py: no test matches test_lanes with -k reviewer_findings [ran] [tree 304cc9db52d0] [world c30dcdb9a4] (2026-11-30T08:23:09Z)
## Log
- 2026-11-30T05:47:04Z created
- 2026-11-30T06:39:39Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T06:39:55Z planning pass: scope plugin/lib/sampo/find.py, plugin/tests/test_reviewer_findings.py
- 2026-11-30T07:55:00Z lane: ~/.claude/foreman.lanes/T-8619 on foreman/T-8619
- 2026-11-30T07:55:02Z focused
- 2026-11-30T07:55:02Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-30T07:56:54Z set scope=['plugin/lib/sampo/find.py', 'plugin/tests/test_reviewer_findings.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/auditrun.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_audit_run.py']
- 2026-11-30T08:18:20Z scope: widened to core.py, lanes.py, auditrun.py, hooks.py, test_audit_run.py: the finding parser and its audit reader live there (find.py was the planning guess)
- 2026-11-30T08:23:29Z blocked: Blocked, not finished. The finding-parser work for T-8605 and T-8517 is done and green: test_reviewer_findings, test_audit_run, test_hooks_subagent, test_audit, test_agent_report_cap, and the test_lanes selectors (243 + 28 tests). Two acceptance criteria cannot pass: (1) 'test_audit_run test_lanes' is red on four classes that also fail on the untouched base bd3f3c2a07 with the same messages (LaneRecovery, BaseTree, BriefOversizeRefused, TaskBase), so trunk must be fixed first: captured as T-8713. (2) 'test_lanes -k reviewer_findings' matches no test id; its tests live in test_reviewer_findings, so AC2 needs re-pointing. Uncommitted work is in this lane. Decided and recorded: the auditrun verdict backstop stays fail-closed (prose 'HIGH.' still counts); the local reviewer's 300-char cut in lanepilot.py is folded into T-8620 (its lease).
- 2026-12-03T06:22:34Z lane removed: ~/.claude/foreman.lanes/T-8619 (branch foreman/T-8619 kept: not merged)
- 2026-12-03T06:24:31Z unblocked
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8670 [FIX L, planned, 4 steps] Batch: review and close judged by tree, paid only when it can change the outcome
- T-8620 [FIX M, planned, 2 steps] Lens verdicts are reused across rounds: evict by last use, key by tree, and re-run only the lenses that asked for chang…
- T-6768 [FIX M, done, 2 steps] Batch: FIX: a multi-line --step is cut to its …; Audit results are stored cut at about 4… — lesson: A text cut or join belongs in every pat…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- the similar finished task took 2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_find.py
