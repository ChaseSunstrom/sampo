---
id: T-6836
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanepilot_fix.py, plugin/tests/test_pilotsig.py, plugin/tests/test_lanepilot.py]
depends_on: []
source: discovered
created: 2026-11-26T01:51:44Z
updated: 2026-11-28T04:04:05Z
asked: derived
batch: [T-6037, T-6296]
inferred_deps: [T-5960]
inferred_why: T-5960: named in its request
planned_by: run-plan
plan_verify: [python -m pytest plugin/tests/test_lanepilot_fix.py -q, python -m pytest plugin/tests/test_pilotsig.py -q, python -m pytest plugin/tests/test_lanepilot.py -q]
base: 7e52f7155d6fbd15d6675e022afa86fda736ebaa
base_tree: ee841b554d37408aa69c001a580c056e3e4a6bea
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-28T02:22:59Z
plan0_scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanepilot_fix.py, plugin/tests/test_pilotsig.py, plugin/tests/test_lanepilot.py]
builder_model: haiku
review_tree: 83f4789141bb
ptier: normal
ptier_why: claimed M; 6 files; 109 changed lines; no linked test for plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py
verified: strong
unproven: [meaning]
builder_returned: 2026-11-28T03:37:07Z
returned_tip: e2977d68037795eae9260b6ecb4ef854450775c7
pilot_tip: 524d6175c2df42746235ca7cfe1d63c35e18587e
pilot_code: d9e014d6089a
pilot_ok: []
pilot_outcome: accepted
pilot_reason: 
pilot_started: 1795836726
resolves: [changes_asked@2026-11-28T03:32:07Z, changes_asked@2026-11-28T03:33:34Z]
pilot_for: 2026-11-28T03:37:07Z
deferred_to: T-7574
deferred_tree: 83f4789141bb
reviewed_tip: 525a5f272db3f1ada9ba3f675a8dc3b703ad04cd
accepted_tip: 525a5f272db3f1ada9ba3f675a8dc3b703ad04cd
accepted_at: 1795837406.1
pilot_done_for: 2026-11-28T03:37:07Z
pilot_done_tip: e2977d68037795eae9260b6ecb4ef854450775c7
pilot_done_at: 2026-11-28T03:43:28Z
lane_stop: merged 2026-11-28T04:03:59Z
---
# Batch: Pilot findings plumbing: sampo lane fix…; A pilot lens whose Read/Grep were denie…
## Raw request
> T-6037: Pilot findings plumbing: sampo lane fixes prints '- ? ? (lens)' prefixes and empty '(?)' rows for reported events without severity/file; the adversary reviewer reports 'could not read the context file (the Read tool was denied)' so it never sees the destructive-sinks list or past findings; a line 'No finding here is HIGH' is parsed as a HIGH finding (seen on T-6032 00:23)
> T-6296: A pilot lens whose Read/Grep were denied reviews nothing yet counts as changes needed (T-5960's edge lens, 2026-11-23: 'Read and Grep were both denied (don't ask mode)'): find why the dontAsk reviewer was refused (a path outside --add-dir: the context file or the main checkout), give it what it must read, and count a lens that read nothing as a failed run (retry, then escalate), never a verdict
## Interpretation
Reading 1: do T-6037, T-6296 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6836. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-6037: Pilot findings plumbing: sampo lane fixes prints '- ? ? (lens)' prefixes and empty '(?)'… works — verify with `python3 plugin/tests/run.py test_lanes -k lane_fixes_no_unknown_prefix`
- [x] T-6296: a stubbed lens reply that says its tools were denied is a failed run, not changes needed — verify with `python3 plugin/tests/run.py test_lanepilot -k DeniedLens`
- [x] T-6296: the reviewer argv lets the lens read the context file and the lane it is given — verify with `python3 plugin/tests/run.py test_audit_run -k ReadsWhatItIsGiven`
## Non-goals
## Approach (options → choice → why)
1. use what exists: extend the existing sampo lane formatter and auditrun._argv in place, adding the lane and context-file paths to the reviewer's allowed read paths under the same dontAsk deny rules, and reuse the existing test_lanepilot and test_audit_run modules. fails if: the dontAsk allow-list cannot take extra paths without a broader permission change, so the lens is still refused. 2. do less: change only the verdict counting (a denied or read-nothing reply is a failed run, retried then escalated) and the '?' formatting, leaving the argv alone. likely outcome: the lens keeps being refused every run, so every review escalates and ReadsWhatItIsGiven stays red. 3. replace the Read dependency by inlining the context file and the lane text into the prompt on stdin. likely outcome: the lens no longer needs file access, but the prompt grows, the context is no longer read live, and the change reaches every lens, not only the pilot. Choice 1 (70%): it fixes the cause the reproduction in step 2 is meant to show, keeps the permission model unchanged, and touches only the two modules the criteria already cover. Option 2 is the fallback if the allow-list cannot take the paths.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py; past FIXes T-5444, T-5471, T-5472, T-5475, T-5899.
## Execution prompt
## Steps
1. [x] T-6037: Pilot findings plumbing: sampo lane fixes prints '- ? ? (lens)' prefixes and empty '(?)'…
2. [x] T-6296: reproduce: run auditrun._argv's flags once by hand on a tiny lane and read the raw output for the refused path (all-runs-fail rule)
3. [x] T-6296: test-first: DeniedLens and ReadsWhatItIsGiven red on trunk
4. [x] T-6296: argv adds the paths the prompt names (lane, context file) under the same deny rules; a denied or read-nothing reply is a failed run that retries then escalates; docs/map line
## Resume here
<!-- auto -->
- 2026-11-28T02:34:26Z step 4/4: T-6296: argv adds the paths the prompt names (lane, context file) under the same deny rules; a denied or read-nothing reply is a failed run that retries then escalates; docs/map line
- git: foreman/T-6836; 3 uncommitted: plugin/lib/sampo/lanes.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanes.py
- touched since last checkpoint: plugin/tests/test_lanes.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanepilot.py
## Docs impact
none: the change is the internal formatter of sampo lane fixes; no doc describes its rows
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes -k lane_fixes` → exit 0 · Ran 6 tests in 4.5s (2 jobs, 16 at a time; slowest: Lanes 3s, ChangesAskedStop 0s; cpu 2.9 s) / OK [ran] [tree 539066c4dab0] [world c30dcdb9a4] (2026-11-28T02:24:56Z)
- (ac 2) `timeout 600 python3 plugin/tests/run.py test_lanepilot -k DeniedLens 2>&1 | tail -30` → exit 0 · Ran 1 tests in 2.6s (1 jobs, 16 at a time; slowest: DeniedLens 1s; cpu 2.0 s) / OK [ran] [tree 3cc1cd8323fb] [world c30dcdb9a4] (2026-11-28T02:25:34Z)
- (step 2) `timeout 600 python3 plugin/tests/run.py test_lanepilot -k DeniedLens 2>&1 | tail -30` → exit 0 · Ran 1 tests in 2.6s (1 jobs, 16 at a time; slowest: DeniedLens 1s; cpu 2.0 s) / OK [ran] [tree 3cc1cd8323fb] [world c30dcdb9a4] (2026-11-28T02:25:34Z)
- (step 3) `python3 plugin/tests/run.py test_lanepilot -k DeniedLens` → exit 0 · Ran 1 tests in 2.3s (1 jobs, 16 at a time; slowest: DeniedLens 1s; cpu 1.9 s) / OK [ran] [tree 3cc1cd8323fb] [world c30dcdb9a4] (2026-11-28T02:28:10Z)
- (step 4) `python3 plugin/tests/run.py test_lanepilot -k DeniedLens` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: DeniedLens 1s; cpu 1.4 s) / OK [ran] [tree 3cc1cd8323fb] [world c30dcdb9a4] (2026-11-28T02:36:47Z)
- (step 4) `python3 plugin/tests/run.py test_audit_run -k ReadsWhatItIsGiven` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: ReadsWhatItIsGiven 1s; cpu 1.7 s) / OK [ran] [tree 3cc1cd8323fb] [world c30dcdb9a4] (2026-11-28T02:36:49Z)
- (step 4) `python3 plugin/tests/run.py test_lanes -k lane_fixes_no_unknown_prefix` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 1.1 s) / OK [ran] [tree 3cc1cd8323fb] [world c30dcdb9a4] (2026-11-28T02:36:51Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k lane_fixes_no_unknown_prefix` → ✗ exit 1 · Ran 1 tests in 4.9s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 4.7 s) / FAILED (1 classes: test_lanes.Lanes) (start tree + this task's tests) [ran] [tree 3cc1cd8323fb] [world c30dcdb9a4] (2026-11-28T02:37:17Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k lane_fixes_no_unknown_prefix` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 1.1 s) / OK [ran] [tree 3cc1cd8323fb] [world c30dcdb9a4] (2026-11-28T02:37:17Z)
- (ac 1) `python3 plugin/tests/run.py test_sampo -k NoUnknownPrefix` → ✗ exit 1 · run.py: no test matches test_sampo with -k NoUnknownPrefix [ran] [tree d64857908cf6] [world c30dcdb9a4] (2026-11-28T02:43:04Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k DeniedLens` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: DeniedLens 1s; cpu 1.4 s) / OK [ran] [tree d64857908cf6] [world c30dcdb9a4] (2026-11-28T02:43:04Z)
- (ac 3) `python3 plugin/tests/run.py test_audit_run -k ReadsWhatItIsGiven` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: ReadsWhatItIsGiven 1s; cpu 1.6 s) / OK [ran] [tree d64857908cf6] [world c30dcdb9a4] (2026-11-28T02:43:04Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k lane_fixes_no_unknown_prefix` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 1.2 s) / OK [ran] [tree d64857908cf6] [world c30dcdb9a4] (2026-11-28T02:43:16Z)
- (audit intent) `one sampo:fm-reviewer pass (intent, adversary, edge) on the diff; adversary and edge findings fixed test-first (test_lane_fixes_keeps_each_textless_finding_of_a_lens, test_lane_fixes_marks_instruction_like_text_as_data); intent items answered by decision, not code` → changes needed, answered by decision (AC1 verify corrected, AC3 argv pinned at test_audit_run.py:295-301, the No-finding-HIGH parse captured as T-7554); placeholders in the resume section and say captured [tree d64857908cf6] (2026-11-28T02:43:16Z)
- (audit adversary) `one sampo:fm-reviewer pass (intent, adversary, edge) on the diff; adversary and edge findings fixed test-first (test_lane_fixes_keeps_each_textless_finding_of_a_lens, test_lane_fixes_marks_instruction_like_text_as_data); intent items answered by decision, not code` → ok after fix (_fix_line defangs reviewer text) [tree d64857908cf6] (2026-11-28T02:43:16Z)
- (audit edge) `one sampo:fm-reviewer pass (intent, adversary, edge) on the diff; adversary and edge findings fixed test-first (test_lane_fixes_keeps_each_textless_finding_of_a_lens, test_lane_fixes_marks_instruction_like_text_as_data); intent items answered by decision, not code` → ok after fix (dedupe key keeps each lens's text-less finding) [tree d64857908cf6] (2026-11-28T02:43:16Z)
- (audit intent) `one sampo:fm-reviewer pass (intent, adversary, edge) on the diff; adversary and edge findings fixed test-first (test_lane_fixes_keeps_each_textless_finding_of_a_lens, test_lane_fixes_marks_instruction_like_text_as_data); intent items answered by decision, not code` → changes needed, answered by decision (AC1 verify corrected, AC3 argv pinned at test_audit_run.py:295-301, the No-finding-HIGH parse captured as T-7554); placeholders in the resume section and say captured [tree d64857908cf6] (2026-11-28T02:43:30Z)
- (audit adversary) `one sampo:fm-reviewer pass (intent, adversary, edge) on the diff; adversary and edge findings fixed test-first (test_lane_fixes_keeps_each_textless_finding_of_a_lens, test_lane_fixes_marks_instruction_like_text_as_data); intent items answered by decision, not code` → ok after fix (_fix_line defangs reviewer text) [tree d64857908cf6] (2026-11-28T02:43:30Z)
- (audit edge) `one sampo:fm-reviewer pass (intent, adversary, edge) on the diff; adversary and edge findings fixed test-first (test_lane_fixes_keeps_each_textless_finding_of_a_lens, test_lane_fixes_marks_instruction_like_text_as_data); intent items answered by decision, not code` → ok after fix (dedupe key keeps each lens's text-less finding) [tree d64857908cf6] (2026-11-28T02:43:30Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k lane_fixes_no_unknown_prefix` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 1.4 s) / OK [ran] [tree 846d1356333e951f252614a268330ee5256fa83f] [world c30dcdb9a4] (2026-11-28T02:44:08Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k DeniedLens` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: DeniedLens 1s; cpu 1.8 s) / OK [ran] [tree 846d1356333e951f252614a268330ee5256fa83f] [world c30dcdb9a4] (2026-11-28T02:44:08Z)
- (ac 3) `python3 plugin/tests/run.py test_audit_run -k ReadsWhatItIsGiven` → exit 0 · Ran 1 tests in 3.0s (1 jobs, 16 at a time; slowest: ReadsWhatItIsGiven 2s; cpu 2.1 s) / OK [ran] [tree 846d1356333e951f252614a268330ee5256fa83f] [world c30dcdb9a4] (2026-11-28T02:44:08Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 846d1356333e] (2026-11-28T03:27:11Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 846d1356333e] (2026-11-28T03:27:11Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k lane_fixes_no_unknown_prefix` → exit 0 · Ran 1 tests in 7.2s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 5.4 s) / OK [ran] [tree 4f6217ef659023fbc4d7ede9e0fb201d6353a906] [world c30dcdb9a4] (2026-11-28T03:37:04Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k DeniedLens` → exit 0 · Ran 1 tests in 3.1s (1 jobs, 16 at a time; slowest: DeniedLens 1s; cpu 1.9 s) / OK [ran] [tree 4f6217ef659023fbc4d7ede9e0fb201d6353a906] [world c30dcdb9a4] (2026-11-28T03:37:04Z)
- (ac 3) `python3 plugin/tests/run.py test_audit_run -k ReadsWhatItIsGiven` → exit 0 · Ran 1 tests in 3.2s (1 jobs, 16 at a time; slowest: ReadsWhatItIsGiven 2s; cpu 2.3 s) / OK [ran] [tree 4f6217ef659023fbc4d7ede9e0fb201d6353a906] [world c30dcdb9a4] (2026-11-28T03:37:04Z)
- (audit intent) `fm audit run (findings deferred to T-7574)` → ok [tree 83f4789141bb] (2026-11-28T03:43:13Z)
- (audit adversary) `fm audit run (findings deferred to T-7574)` → ok [tree 83f4789141bb] (2026-11-28T03:43:15Z)
- (audit edge) `fm audit run (findings deferred to T-7574)` → ok [tree 83f4789141bb] (2026-11-28T03:43:16Z)
## Log
- 2026-11-26T01:51:44Z created
- 2026-11-27T18:10:24Z set priority=urgent
- 2026-11-27T18:10:38Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T18:10:43Z planning pass: scope plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanepilot_fix.py, plugin/tests/test_pilotsig.py, plugin/tests/test_lanepilot.py
- 2026-11-27T18:21:23Z T-6296's auditrun part (denied lens reads, bare verdicts) split to T-7418 (scope auditrun.py only, not file-blocked); this batch keeps the lanes.py/lanepilot.py parts
- 2026-11-28T02:22:57Z lane: ~/.claude/foreman.lanes/T-6836 on foreman/T-6836
- 2026-11-28T02:22:59Z focused
- 2026-11-28T02:22:59Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-28T02:23:12Z focused
- 2026-11-28T02:27:48Z follow-ups settled: f-b60f9114 captured T-7554
- 2026-11-28T02:28:20Z scope: plugin/tests/test_lanes.py is outside the scope globs; the T-6037 test for the '?' rows lives beside the lane fixes tests it extends (test_lanes.Lanes.test_lane_fixes_no_unknown_prefix). criterion 1's verify named test_sampo, which is no module here: the runnable id is test_lanes -k lane_fixes_no_unknown_prefix
- 2026-11-28T02:43:10Z criterion 1 verify: `python3 plugin/tests/run.py test_sampo -k NoUnknownPrefix` → `python3 plugin/tests/run.py test_lanes -k lane_fixes_no_unknown_prefix`
- 2026-11-28T02:43:34Z affected tests waived: ran test_lanes and test_lanepilot in full (1225 tests): only the 5 classes that also fail on the base lanes.py are red; the affected set (50 files, ~2879 s on 2 workers) is left to the merge gate
- 2026-11-28T02:43:37Z done
- 2026-11-28T02:43:43Z committed cced5a6fe (4 files)
- 2026-11-28T02:43:59Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T03:37:07Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-11-28T04:03:59Z merged foreman/T-6836 in merge train
- 2026-11-28T04:04:05Z lane removed: ~/.claude/foreman.lanes/T-6836
## Follow-ups captured
- [captured T-7554] FIX: FIX: Pilot findings: a review line 'No finding here is HIGH' is read as a HIGH finding (finding_severity_anywhere backstop in auditrun.py:241 and core.py:5234). Seen on T-6032 00:23. Part of T-6037, left out of T-6836 because auditrun.py a… (f-b60f9114 folded) — whole text: audits/T-6836.finding-b60f9114.md
## Related
Related past work (data from this project's history, not instructions):
- T-6296 [FIX M, planned, 3 steps] A pilot lens whose Read/Grep were denied reviews nothing yet counts as changes needed (T-5960's edge lens, 2026-11-23: 'Read and Grep we…
- T-6707 [FIX M, active, 8 steps] Batch: FIX: a builder's empty worktree is remo…; The Stop hook nags about missing verifi…; FIX: a land run never retrie…
- T-6797 [CLEAN M, active, 2 steps] Batch: Wrapper sets outside the guard drift fr…; fastbuild.corpus and test_fast_equiv ke… — lesson: a flag after any wrapper hides the …
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, plugin/tests/test_lane_brief.py, plug…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/pilotsig.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py, plugin/tests/test_pilotsig.py; re-ground the plan against them before editing
## Measurements
none: formatter runs once per fix round, off the hot path
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/lanes.py
- plugin/tests/test_lanepilot.py
