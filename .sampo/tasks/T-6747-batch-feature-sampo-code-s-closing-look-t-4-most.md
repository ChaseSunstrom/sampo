---
id: T-6747
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/ledger.py, plugin/lib/sampo/gatemap.py, plugin/lib/sampo/auditrun.py, plugin/lib/sampo/outcomes.py, plugin/commands/looks.md, plugin/lib/looks.html, plugin/lib/sampo/smith.py, plugin/lib/sampo/funcreview.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/tests/test_closing_untested.py, plugin/tests/test_gates.py, plugin/tests/test_outcomes.py, plugin/tests/test_cli_help_kinds.py]
depends_on: []
source: followup
created: 2026-11-26T01:50:56Z
updated: 2026-12-03T06:17:16Z
asked: derived
batch: [T-4392, T-6215, T-6448, T-6450, T-6462, T-6491, T-6511]
planned_by: run-plan
plan_verify: [python3 -m pytest -q plugin/tests/test_gate_ledger.py plugin/tests/test_looks_gallery.py, python3 -m pytest -q plugin/tests/test_gatemap.py plugin/tests/test_ledger_chain.py, python3 plugin/tests/run.py]
lane_branch: foreman/T-6747
base: 32c1da36af21e5f92166ebb1e2faad3346a0f516
base_tree: c060e1daa473021fd006576d9601fcc5f7cdf846
predict_minutes: 25
predict_attempts: 1
plan0_at: 2026-11-28T05:46:11Z
plan0_scope: [plugin/lib/sampo/ledger.py, plugin/lib/sampo/gatemap.py, plugin/lib/sampo/auditrun.py, plugin/lib/sampo/outcomes.py, plugin/commands/looks.md, plugin/lib/looks.html]
base_note: Calibration: this plan states Choice 70% where FEATURE M closes (909) held on the first finish 96% of the time: 26 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
builder_model: haiku
run_kept: ~/.claude/foreman.lanes/T-6747
resume_why: its builder stopped with nothing running in its lane for 0.8 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
review_tree: 083a7e478962
changes_asked: a967c6ddebe5efd08
changes_asked_at: 2026-11-28T07:03:44Z
changes_asked_tree: 083a7e478962
ptier: normal
ptier_why: claimed M; 11 files; 410 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/funcreview.py, 2 left out
paused_tree: b4553110b3b1cce9a796c7403f7a1acba4c47fa5
parked_tip: 32c1da36af21e5f92166ebb1e2faad3346a0f516
parked_for: T-9510
---
# Batch: FEATURE: sampo code's closing look (T-4…; Most machine findings (auditrun, hooks,…; Gate ledger: gates that refu…
## Raw request
> T-4392: FEATURE: sampo code's closing look (T-4295) uses the per-function review of T-4388 as a source of gaps: at close, the functions the run changed or left untouched are read again one by one, and a claim no criterion covered becomes a gap for the follow-up task (after T-4295 and T-4388 land; one untested-list helper for both instead of two)
> T-6215: Most machine findings (auditrun, hooks, tripwire) are logged as 'reported' and never triaged, so T-5716's gate ledger shows them untriaged for good: give them a triage path (auto-settle on the task's close, or a sampo outcomes --triage verb)
> T-6448: Gate ledger: gates that refuse log refusals only, so runs equal catches and the skip flag can never fire; log the passing runs too (T-5716 review finding 1)
> T-6450: Gate ledger: an audit gate with reported-but-unjudged findings can read as a skip candidate; decide whether a reported finding blocks the skip flag, given judged verdicts never clear the reported event (T-5716 review round 2)
> T-6462: cli.py help text says 29 kinds of mechanism; the panel kit now has 30 with the load kind (T-5147)
> (a follow-up captured on T-5147)
> T-6491: Gate ledger: cli.py:2556 counts a covered close with exit 0 as a run when res[by] is falsy; verify and fix (T-5716 review lead, unverified)
> (a follow-up captured on T-5066)
> T-6511: sampo outcomes --gates crashes on a corrupt ledger line: a gate event whose task is a JSON list/object raises TypeError in tier() (outcomes.py ~333/346, outside the try), and a NaN/Infinity close_steps time prints 'seconds nan' (~358). Skip unhashable task ids and non-finite numbers like the non-dict data guard does (T-5716 review).
> (a follow-up captured on T-5239)
## Interpretation
Reading 1: do T-4392, T-6215, T-6448, T-6450, T-6462, T-6491, T-6511 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6747. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-4392: FEATURE: sampo code's closing look (T-4295) uses the per-function review of T-4388 as a… works — verify with `python3 plugin/tests/run.py test_closing -k untested`
- [x] T-6215: Most machine findings (auditrun, hooks, tripwire) are logged as 'reported' and never… works — verify with `python3 plugin/tests/run.py test_gates -k triage`
- [x] T-6448: Gate ledger: gates that refuse log refusals only, so runs equal catches and the skip… works — verify with `python3 plugin/tests/run.py test_gates -k passing_runs`
- [x] T-6450: Gate ledger: an audit gate with reported-but-unjudged findings can read as a skip… works — verify with `python3 plugin/tests/run.py test_gates -k reported_unjudged`
- [x] T-6462: cli.py help text says 29 kinds of mechanism; the panel kit now has 30 with the load kind… works — verify with `python3 plugin/tests/run.py test_cli -k mechanism_kinds`
- [x] T-6491: Gate ledger: cli.py:2556 counts a covered close with exit 0 as a run when res[by] is… works — verify with `python3 plugin/tests/run.py test_gates -k covered_exit_zero`
- [x] T-6511: Sampo outcomes --gates crashes on a corrupt ledger line: a gate event whose task is a… works — verify with `python3 plugin/tests/run.py test_outcomes -k corrupt_ledger`
## Non-goals
## Approach (options → choice → why)
Approach: 1. use what exists: extend the existing gate ledger, triage and outcomes code in place, reusing the current event writer and tier logic; fails if: the ledger schema cannot record a passing run or a triage verdict without a migration. 2. do less: fix only the crash and count bugs (T-6491, T-6511) and defer the triage path (T-6215) and the closing look (T-4392); likely outcome: the two bug fixes close and the other five criteria stay open as follow-ups. 3. separate modules: a new untested-list helper for T-4392 and a new ledger module for T-6215 and T-6448; fails if: the helper and ledger duplicate event parsing, which T-4392 requires to be a single helper. Choice 1 (70%): option 1 touches the fewest files and keeps one event format, so the batch's single gate run covers everything, but the schema check must be confirmed before any edit.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_audit_run.py, plugin/tests/test_lanepilot.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/lanepilot.py, docs/map/ops-5.md; past FIXes T-7418.
## Execution prompt
## Steps
1. [x] T-4392: FEATURE: sampo code's closing look (T-4295) uses the per-function review of T-4388 as a…
2. [x] T-6215: Most machine findings (auditrun, hooks, tripwire) are logged as 'reported' and never…
3. [x] T-6448: Gate ledger: gates that refuse log refusals only, so runs equal catches and the skip…
4. [x] T-6450: Gate ledger: an audit gate with reported-but-unjudged findings can read as a skip…
5. [x] T-6462: cli.py help text says 29 kinds of mechanism; the panel kit now has 30 with the load kind…
6. [x] T-6491: Gate ledger: cli.py:2556 counts a covered close with exit 0 as a run when res[by] is…
7. [x] T-6511: Sampo outcomes --gates crashes on a corrupt ledger line: a gate event whose task is a…
## Resume here
<!-- auto -->
- 2026-11-28T07:02:53Z steps 7/7 done
- git: foreman/T-6747; 9 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/funcreview.py, plugin/lib/sampo/outcomes.py, plugin/lib/sampo/smith.py, plugin/tests/test_outcomes.py, plugin/tests/test_cli_help_kinds.py, plugin/tests/test_closing_untested.py, plugin/tests/test_gates.py
- touched since last checkpoint: plugin/lib/sampo/smith.py, plugin/lib/sampo/outcomes.py, plugin/tests/test_outcomes.py, plugin/tests/test_closing_untested.py
## Docs impact
none: the kind count appears only in cli.py help and tests; no doc names it
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_closing_untested` → exit 0 · Ran 0 tests in 3.9s (0 jobs, 16 at a time; slowest: ; cpu 3.6 s); 3 more green in the cache / OK [ran] [tree ccbb2ff1a9ff] [world c30dcdb9a4] (2026-11-28T05:50:38Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_closing_untested test_smith_look test_funcreview` → exit 0 · Ran 52 tests in 16.8s (45 jobs, 16 at a time; slowest: Bound.test_bound_three_looks_at_most_then_the_loop_stops 9s, Bound.test_bound_a_gap_named_again_is_tried_twice_then_the_loop_ends 7s, Planted.test_planted_at_most_three_gaps_become_the_task 7s; cpu 84.5 s; waited 13 s of 17 s wall for a slot (75%), 77 s summed over jobs) / OK [ran] [tree ccbb2ff1a9ff] [world c30dcdb9a4] (2026-11-28T05:52:07Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_gate_ledger_fixes test_gate_ledger` → exit 0 · Ran 23 tests in 3.0s (3 jobs, 16 at a time; slowest: GateLedger 2s, SettleReportedFindings 1s, ShortAuditGateEvent 0s; cpu 3.8 s) / OK [ran] [tree bea3360cc91c] [world c30dcdb9a4] (2026-11-28T05:53:31Z)
- (step 3) `python3 plugin/tests/run.py test_gates -k passing_runs` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: GatePassedIsARun 0s; cpu 1.3 s) / OK [ran] [tree fca1f62cb212] [world c30dcdb9a4] (2026-11-28T06:47:19Z)
- (step 4) `python3 plugin/tests/run.py test_gates -k reported_unjudged` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: UnjudgedReportBlocksSkip 0s; cpu 1.4 s) / OK [ran] [tree f8961e377296] [world c30dcdb9a4] (2026-11-28T06:48:05Z)
- (step 5) `python3 plugin/tests/run.py test_cli -k mechanism_kinds` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: HelpKinds 0s; cpu 1.4 s) / OK [ran] [tree 2eba00989f19] [world c30dcdb9a4] (2026-11-28T06:49:17Z)
- (step 6) `python3 plugin/tests/run.py test_gates -k covered_exit_zero` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: CoveredCloseIsNoRun 0s; cpu 1.4 s) / OK [ran] [tree 2ee0a0bf471d] [world c30dcdb9a4] (2026-11-28T06:49:56Z)
- (step 7) `python3 plugin/tests/run.py test_outcomes -k corrupt_ledger` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: CorruptLedgerLines 0s; cpu 1.4 s) / OK [ran] [tree f831ae8df155] [world c30dcdb9a4] (2026-11-28T06:50:45Z)
- (step 2) `python3 plugin/tests/run.py test_gates -k triage` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: SettleReportedFindings 0s; cpu 1.3 s) / OK [ran] [tree f831ae8df155] [world c30dcdb9a4] (2026-11-28T06:50:47Z)
- (step 1) `python3 plugin/tests/run.py test_closing -k untested` → exit 0 · Ran 3 tests in 1.7s (1 jobs, 16 at a time; slowest: ClosingLookUntested 0s; cpu 1.3 s) / OK [ran] [tree f831ae8df155] [world c30dcdb9a4] (2026-11-28T06:50:52Z)
- (audit intent) `read the seven criteria against the diff; the test_panels docstring 29 -> 30 fixed (LOW)` → ok: all seven criteria met by reading and by their tests [tree b4553110b3b1] (2026-11-28T07:05:20Z)
- (audit edge) `fm-reviewer pass on the review brief; tripwire reports all collided on (None,None) so settle_findings settled one: fixed with test_every_tripwire_report_on_a_task_is_settled_not_only_the_first; fail-open gate passes captured as T-7610; NUMBERS: none: the new work is one ledger append per close or focus, no loop` → fixed: tripwire key; captured: T-7610; the rest ok [tree b4553110b3b1] (2026-11-28T07:05:20Z)
- (audit adversary) `fm-reviewer adversary lens: no untrusted input sink in the new code; finding text still passes c.redact` → ok [tree b4553110b3b1] (2026-11-28T07:05:21Z)
- (ac 1) `python3 plugin/tests/run.py test_closing -k untested` → exit 0 · Ran 3 tests in 1.2s (1 jobs, 16 at a time; slowest: ClosingLookUntested 0s; cpu 1.0 s) / OK [ran] [tree b4553110b3b1] [world c30dcdb9a4] (2026-11-28T07:06:20Z)
- (ac 2) `python3 plugin/tests/run.py test_gates -k triage` → exit 0 · Ran 1 tests in 1.2s (1 jobs, 16 at a time; slowest: SettleReportedFindings 0s; cpu 1.0 s) / OK [ran] [tree b4553110b3b1] [world c30dcdb9a4] (2026-11-28T07:06:20Z)
- (ac 3) `python3 plugin/tests/run.py test_gates -k passing_runs` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: GatePassedIsARun 0s; cpu 1.1 s) / OK [ran] [tree b4553110b3b1] [world c30dcdb9a4] (2026-11-28T07:06:20Z)
- (ac 4) `python3 plugin/tests/run.py test_gates -k reported_unjudged` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: UnjudgedReportBlocksSkip 0s; cpu 1.1 s) / OK [ran] [tree b4553110b3b1] [world c30dcdb9a4] (2026-11-28T07:06:20Z)
- (ac 5) `python3 plugin/tests/run.py test_cli -k mechanism_kinds` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: HelpKinds 0s; cpu 1.1 s) / OK [ran] [tree b4553110b3b1] [world c30dcdb9a4] (2026-11-28T07:06:20Z)
- (ac 6) `python3 plugin/tests/run.py test_gates -k covered_exit_zero` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: CoveredCloseIsNoRun 0s; cpu 1.1 s) / OK [ran] [tree b4553110b3b1] [world c30dcdb9a4] (2026-11-28T07:06:20Z)
- (ac 7) `python3 plugin/tests/run.py test_outcomes -k corrupt_ledger` → exit 0 · Ran 1 tests in 1.2s (1 jobs, 16 at a time; slowest: CorruptLedgerLines 0s; cpu 1.1 s) / OK [ran] [tree b4553110b3b1] [world c30dcdb9a4] (2026-11-28T07:06:20Z)
- (audit intent) `intent + edge + adversary recorded; fm-reviewer pass: tripwire key fixed (test added), LOW docstring fixed, fail-open gate passes captured as T-7610; batch test modules exit 0 (test_gates test_outcomes test_closing_untested test_cli_help_kinds test_closing test_panels); PostMergeProof and test_smith survey/small fail identically on clean HEAD (pre-existing)` → all seven criteria met by their tests [tree b4553110b3b1] (2026-11-28T07:06:20Z)
- (audit edge) `intent + edge + adversary recorded; fm-reviewer pass: tripwire key fixed (test added), LOW docstring fixed, fail-open gate passes captured as T-7610; batch test modules exit 0 (test_gates test_outcomes test_closing_untested test_cli_help_kinds test_closing test_panels); PostMergeProof and test_smith survey/small fail identically on clean HEAD (pre-existing)` → tripwire settle collision fixed; fail-open captured as T-7610 [tree b4553110b3b1] (2026-11-28T07:06:20Z)
- (audit adversary) `intent + edge + adversary recorded; fm-reviewer pass: tripwire key fixed (test added), LOW docstring fixed, fail-open gate passes captured as T-7610; batch test modules exit 0 (test_gates test_outcomes test_closing_untested test_cli_help_kinds test_closing test_panels); PostMergeProof and test_smith survey/small fail identically on clean HEAD (pre-existing)` → no untrusted input sink; finding text passes c.redact [tree b4553110b3b1] (2026-11-28T07:06:20Z)
## Log
- 2026-11-26T01:50:56Z created
- 2026-11-27T14:21:00Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T14:21:13Z planning pass: scope plugin/lib/sampo/ledger.py, plugin/lib/sampo/gatemap.py, plugin/lib/sampo/auditrun.py, plugin/lib/sampo/outcomes.py, plugin/commands/looks.md, plugin/lib/looks.html
- 2026-11-28T05:46:09Z lane: ~/.claude/foreman.lanes/T-6747 on foreman/T-6747
- 2026-11-28T05:46:11Z focused
- 2026-11-28T05:46:11Z predicted from its closes: 25 min, 1 attempt(s)
- 2026-11-28T05:46:22Z focused
- 2026-11-28T05:48:46Z set scope=['plugin/lib/sampo/ledger.py', 'plugin/lib/sampo/gatemap.py', 'plugin/lib/sampo/auditrun.py', 'plugin/lib/sampo/outcomes.py', 'plugin/commands/looks.md', 'plugin/lib/looks.html', 'plugin/lib/sampo/smith.py', 'plugin/lib/sampo/funcreview.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_closing_untested.py', 'plugin/tests/test_gate_ledger_fixes.py', 'plugin/tests/test_cli_help_kinds.py']
- 2026-11-28T05:48:46Z widened scope: smith.py (T-4392 closing look helper), funcreview.py, cli.py (close/focus writers, help kinds), core.py (gate event helper), new tests: the batch members' failing tests were not in the scope list
- 2026-11-28T06:47:13Z set scope=['plugin/lib/sampo/ledger.py', 'plugin/lib/sampo/gatemap.py', 'plugin/lib/sampo/auditrun.py', 'plugin/lib/sampo/outcomes.py', 'plugin/commands/looks.md', 'plugin/lib/looks.html', 'plugin/lib/sampo/smith.py', 'plugin/lib/sampo/funcreview.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_closing_untested.py', 'plugin/tests/test_gates.py', 'plugin/tests/test_cli_help_kinds.py']
- 2026-11-28T06:47:14Z scope: renamed plugin/tests/test_gate_ledger_fixes.py to test_gates.py so the batch's criteria (test_gates -k <name>) resolve to real tests; scope list updated to match
- 2026-11-28T06:50:36Z set scope=['plugin/lib/sampo/ledger.py', 'plugin/lib/sampo/gatemap.py', 'plugin/lib/sampo/auditrun.py', 'plugin/lib/sampo/outcomes.py', 'plugin/commands/looks.md', 'plugin/lib/looks.html', 'plugin/lib/sampo/smith.py', 'plugin/lib/sampo/funcreview.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_closing_untested.py', 'plugin/tests/test_gates.py', 'plugin/tests/test_outcomes.py', 'plugin/tests/test_cli_help_kinds.py']
- 2026-11-28T07:04:15Z scope: test_panels.py docstring says 29 kinds, now 30 (T-6462 help-text fix)
- 2026-11-28T07:05:56Z scope: test_gate_ledger_fixes.py was renamed to test_gates.py in this batch; the old name no longer exists
- 2026-11-28T07:05:57Z scope: test_panels.py docstring 29 -> 30 (T-6462), logged after its edit
- 2026-11-28T07:05:57Z surface waived: this batch edits no looks.html or looks.md; the closing look's list is checked by test_closing_untested on real funcreview output, and this lane has no URL or browser
- 2026-11-28T07:06:53Z blocked: close refused: the affected set is 637 of 752 test files (94% of recorded time), so the close needs a full gate run; the run-worker may not run sampo check, and I did not waive it with --skip-affected. The batch is uncommitted in this lane. Next: after the next train's full gate covers this tree, run sampo task finish T-6747 with the same --audit, --lens, --docs, --lesson, --changelog and --commit as the last attempt. Module runs: test_gates, test_outcomes, test_closing_untested, test_cli_help_kinds, test_closing, test_panels all exit 0. PostMergeProof and test_smith survey/small fail identically on clean HEAD.
- 2026-12-03T06:15:57Z lane removed: ~/.claude/foreman.lanes/T-6747 (branch foreman/T-6747 kept: not merged)
- 2026-12-03T06:17:16Z unblocked
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5716 [PERFORMANCE M, done, 3 steps] Gate ledger: each gate's cost and catches by process tier — lesson: A ledger reader must count every writer's event, not only the j…
- T-6831 [PERFORMANCE M, done, 3 steps] Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while … — lesson: …
- T-6707 [FIX M, active, 8 steps] Batch: FIX: a builder's empty worktree is remo…; The Stop hook nags about missing verifi…; FIX: a land run never retrie…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- similar finished tasks took 3–3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_backlog.py, plugin/tests/test_board.py, plugin/tests/test_cost.py, plugin/tests/test_docexamples.py, plugin/tests/test_docs.py, plugin/tests…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/auditrun.py; re-ground the plan against them before editing
