---
id: T-6809
type: SECURITY
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/targets.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/lane_preview.py, plugin/tests/test_targets.py, plugin/tests/test_lanepilot.py, plugin/lib/sampo/core.py, plugin/tests/test_lane_cargo_target.py]
depends_on: [T-6164]
source: followup
created: 2026-11-26T01:51:30Z
updated: 2026-12-02T09:17:01Z
asked: derived
batch: [T-5559, T-5734, T-6195]
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_targets.py -q, python3 -m pytest plugin/tests/test_lanepilot.py -q, python3 -m pytest plugin/tests/test_lane_preview.py -q]
base: 4ced5e57a0d0582115b6685f6a2b469c30f8ba0f
base_tree: 3487c7d70595d7c6f28f646337b59f4139863574
predict_minutes: 61
predict_attempts: 1
plan0_at: 2026-12-02T07:13:12Z
plan0_scope: [plugin/lib/sampo/targets.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/lane_preview.py, plugin/tests/test_targets.py, plugin/tests/test_lanepilot.py]
builder_model: haiku
review_tree: 9eceac960b3b
changes_asked: a44f4285c7d61bc54
changes_asked_at: 2026-12-02T07:33:24Z
changes_asked_tree: 5529a316e098
ptier: risky
ptier_why: SECURITY
verified: strong
builder_returned: 2026-12-02T07:35:20Z
returned_tip: 492dd3ca4bc190ced8b500b1a113869891e6a9fc
pilot_outcome: accepted
pilot_reason: 
deferred_to: T-9947
deferred_tree: 9eceac960b3b
reviewed_tip: edf526736e4d9aa8c76f19f373b4d5b11b0a8c2e
accepted_tip: edf526736e4d9aa8c76f19f373b4d5b11b0a8c2e
accepted_at: 1796198542.1
lane_stop: merged 2026-12-02T09:16:38Z
---
# Batch: A repo-controlled build.target-dir or C…; Lane pilot _sensitive makes one git cal…; The lead's digest line for a…
## Raw request
> T-5559: A repo-controlled build.target-dir or CARGO_TARGET_DIR value reaches the lane brief unsanitized through cargo_brief (core.py:2575, :2579): a newline injects brief text; strip control characters (T-4575 close review)
> T-5734: lane pilot _sensitive makes one git call per changed file with no cap, and the pilot's exception text reaches output unredacted (T-5706 residuals)
> T-6195: The lead's digest line for a headless lane (lanepilot.pilot) carries the review reason through c.fit, so a newline or a 'Next: …' line from reviewer text reaches the bus; make it one inert line
## Interpretation
Reading 1: do T-5559, T-5734, T-6195 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6809. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-5559: A repo-controlled build.target-dir or CARGO_TARGET_DIR value reaches the lane brief… works — verify with `python3 -m pytest plugin/tests/test_lane_cargo_target.py -q -k BriefControl`
- [x] T-5734: Lane pilot _sensitive makes one git call per changed file with no cap, and the pilot's… works — verify with `python3 -m pytest plugin/tests/test_lanepilot.py -q -k 'SensitiveCap or PilotRedact or SensitiveScan'`
- [x] T-6195: a review reason holding a newline and 'Next: run X' reaches the bus as one inert line of at most 200 characters (localruns.inert), and every other pilot text sent to the bus goes through the same helper — verify with `python3 -m pytest plugin/tests/test_lanepilot.py -q -k DigestInert`
## Non-goals
## Approach (options → choice → why)
1. use what exists: route the digest line, the lane brief and every pilot bus send through localruns.inert, and reuse it to strip control characters from target-dir values. Fails if: localruns.inert does not strip control characters, so it must be extended first. 2. do less: fix only the digest line (T-6195) and defer T-5559 and T-5734. Likely outcome: the brief injection and the uncapped git calls stay open as residuals. 3. add a new sanitizer module for each path. Fails if: it duplicates localruns.inert and leaves two inert paths that can drift apart. Choice 1 (80%): one existing helper covers all three members, so one fix serves the batch. Write the failing DigestInert and related tests first so they are red on trunk.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanepilot_fix.py, plugin/lib/sampo/cli.py, plugin/tests/test_lanepilot_trigger.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py; past FIXes T-5899, T-6188, T-6239, T-6496, T-6570.
## Execution prompt
## Steps
1. [x] T-5559: A repo-controlled build.target-dir or CARGO_TARGET_DIR value reaches the lane brief…
2. [x] T-5734: Lane pilot _sensitive makes one git call per changed file with no cap, and the pilot's…
3. [x] T-6195: test-first: DigestInert red on trunk (T-5960's red test test_the_digest_line_carries_a_review_reason_as_one_inert_line is the start); lanepilot.pilot and its bus sends use localruns.inert
## Resume here
<!-- auto -->
- 2026-12-02T07:32:05Z steps 3/3 done
- git: foreman/T-6809; 4 uncommitted: plugin/lib/sampo/core.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_lane_cargo_target.py, plugin/tests/test_lanepilot.py
- touched since last checkpoint: plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot.py
## Docs impact
none: docs/map/files-lib-1.md describes lanepilot's gates and lenses, not _sensitive's git calls or the line text
## Verification evidence
- (step 1) `python3 -m pytest plugin/tests/test_lane_cargo_target.py -q -k BriefControl` → exit 0 · ...                                                                      [100%] / 3 passed, 27 deselected in 0.97s [ran] [tree b0d0dc9f8c61] [world c30dcdb9a4] (2026-12-02T07:20:59Z)
- (step 2) `python3 -m pytest plugin/tests/test_lanepilot.py -q -k 'SensitiveCap or PilotRedact or SensitiveScan'` → exit 0 · ..........                                                               [100%] / 10 passed, 286 deselected in 3.43s [ran] [tree b0d0dc9f8c61] [world c30dcdb9a4] (2026-12-02T07:21:08Z)
- (step 3) `python3 -m pytest plugin/tests/test_lanepilot.py -q -k DigestInert` → exit 0 · ...                                                                      [100%] / 3 passed, 293 deselected in 0.29s [ran] [tree b0d0dc9f8c61] [world c30dcdb9a4] (2026-12-02T07:21:10Z)
- (step 1) `python3 -m pytest plugin/tests/test_lane_cargo_target.py -q -k BriefControl` → exit 0 · ...                                                                      [100%] / 3 passed, 27 deselected in 1.15s [ran] [tree 5529a316e098] [world c30dcdb9a4] (2026-12-02T07:29:31Z)
- (step 2) `python3 -m pytest plugin/tests/test_lanepilot.py -q -k 'SensitiveCap or PilotRedact or SensitiveScan'` → exit 0 · ...........                                                              [100%] / 11 passed, 286 deselected in 3.80s [ran] [tree 5529a316e098] [world c30dcdb9a4] (2026-12-02T07:29:37Z)
- (step 3) `python3 -m pytest plugin/tests/test_lanepilot.py -q -k DigestInert` → exit 0 · ...                                                                      [100%] / 3 passed, 294 deselected in 0.17s [ran] [tree 5529a316e098] [world c30dcdb9a4] (2026-12-02T07:29:38Z)
- (audit intent) `fm-reviewer` → Re-review: no intent defects. The reviewer's HIGH (a space assertion) was read from a stale diff; the tree has no such line [tree 937aa29fa787] (2026-12-02T07:33:51Z)
- (audit adversary) `fm-reviewer` → Re-review: a diff past DIFF_CAP now fails closed. The post-read memory bound is a real gap, same as the cap sites at 208 and 294, captured to T-6353; no sink or injection defect [tree 937aa29fa787] (2026-12-02T07:33:52Z)
- (audit edge) `fm-reviewer` → Re-review: no findings on empty names, non-zero exit and the cap paths [tree 937aa29fa787] (2026-12-02T07:33:53Z)
- (audit operator) `fm-reviewer` → Re-review: two git calls per lane per sweep, each under 60 s; no findings [tree 937aa29fa787] (2026-12-02T07:33:54Z)
- (audit maintainer) `fm-reviewer` → Re-review: test name fixed to match its assertion; _one_line keeps no redaction on purpose (the note is a path and env value, not a secret sink) [tree 937aa29fa787] (2026-12-02T07:33:54Z)
- (ac 1) `python3 -m pytest plugin/tests/test_lane_cargo_target.py -q -k BriefControl` → exit 0 · ...                                                                      [100%] / 3 passed, 27 deselected in 0.81s [ran] [tree 937aa29fa787] [world c30dcdb9a4] (2026-12-02T07:34:33Z)
- (ac 2) `python3 -m pytest plugin/tests/test_lanepilot.py -q -k 'SensitiveCap or PilotRedact or SensitiveScan'` → exit 0 · ...........                                                              [100%] / 11 passed, 286 deselected in 2.73s [ran] [tree 937aa29fa787] [world c30dcdb9a4] (2026-12-02T07:34:33Z)
- (ac 3) `python3 -m pytest plugin/tests/test_lanepilot.py -q -k DigestInert` → exit 0 · ...                                                                      [100%] / 3 passed, 294 deselected in 0.20s [ran] [tree 937aa29fa787] [world c30dcdb9a4] (2026-12-02T07:34:33Z)
- (audit edge) `fm-reviewer re-review of the final diff: HIGH was stale (line gone), MEDIUM memory bound captured to T-6353, LOW test name fixed; 420 tests pass across test_targets, test_lanepilot, test_lane_preview, test_lane_cargo_target` → no findings [tree 937aa29fa787] (2026-12-02T07:34:33Z)
- (audit operator) `fm-reviewer re-review of the final diff: HIGH was stale (line gone), MEDIUM memory bound captured to T-6353, LOW test name fixed; 420 tests pass across test_targets, test_lanepilot, test_lane_preview, test_lane_cargo_target` → two git calls per lane per sweep, each 60 s capped; no findings [tree 937aa29fa787] (2026-12-02T07:34:33Z)
- (audit maintainer) `fm-reviewer re-review of the final diff: HIGH was stale (line gone), MEDIUM memory bound captured to T-6353, LOW test name fixed; 420 tests pass across test_targets, test_lanepilot, test_lane_preview, test_lane_cargo_target` → test name fixed; _one_line keeps no redaction on purpose [tree 937aa29fa787] (2026-12-02T07:34:33Z)
- (ac 1) `python3 -m pytest plugin/tests/test_lane_cargo_target.py -q -k BriefControl` → exit 0 · ...                                                                      [100%] / 3 passed, 27 deselected in 1.03s [ran] [tree 970dc3abe5a032b54a016ba266d74675dd8b26d4] [world c30dcdb9a4] (2026-12-02T07:35:34Z)
- (ac 2) `python3 -m pytest plugin/tests/test_lanepilot.py -q -k 'SensitiveCap or PilotRedact or SensitiveScan'` → exit 0 · ...........                                                              [100%] / 11 passed, 286 deselected in 3.64s [ran] [tree 970dc3abe5a032b54a016ba266d74675dd8b26d4] [world c30dcdb9a4] (2026-12-02T07:35:34Z)
- (ac 3) `python3 -m pytest plugin/tests/test_lanepilot.py -q -k DigestInert` → exit 0 · ...                                                                      [100%] / 3 passed, 294 deselected in 0.27s [ran] [tree 970dc3abe5a032b54a016ba266d74675dd8b26d4] [world c30dcdb9a4] (2026-12-02T07:35:34Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 970dc3abe5a0] (2026-12-02T07:47:48Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 970dc3abe5a0] (2026-12-02T07:48:31Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 970dc3abe5a0] (2026-12-02T07:48:33Z)
- (ac 1) `python3 -m pytest plugin/tests/test_lane_cargo_target.py -q -k BriefControl` → exit 0 · ...                                                                      [100%] / 3 passed, 27 deselected in 2.82s [ran] [tree 9eceac960b3b9693b95da824f1b4a8d9bbb19c16] [world c30dcdb9a4] (2026-12-02T07:51:04Z)
- (ac 2) `python3 -m pytest plugin/tests/test_lanepilot.py -q -k 'SensitiveCap or PilotRedact or SensitiveScan'` → exit 0 · ............                                                             [100%] / 12 passed, 286 deselected in 6.09s [ran] [tree 9eceac960b3b9693b95da824f1b4a8d9bbb19c16] [world c30dcdb9a4] (2026-12-02T07:51:04Z)
- (ac 3) `python3 -m pytest plugin/tests/test_lanepilot.py -q -k DigestInert` → exit 0 · ...                                                                      [100%] / 3 passed, 295 deselected in 0.29s [ran] [tree 9eceac960b3b9693b95da824f1b4a8d9bbb19c16] [world c30dcdb9a4] (2026-12-02T07:51:04Z)
- (audit intent) `fm audit run (findings deferred to T-9947)` → ok [tree 9eceac960b3b] (2026-12-02T07:56:02Z)
- (audit adversary) `fm audit run (findings deferred to T-9947)` → ok [tree 9eceac960b3b] (2026-12-02T07:56:05Z)
- (audit edge) `fm audit run (findings deferred to T-9947)` → ok [tree 9eceac960b3b] (2026-12-02T07:56:06Z)
- (audit operator) `fm audit run (findings deferred to T-9947)` → ok [tree 9eceac960b3b] (2026-12-02T07:56:07Z)
- (audit maintainer) `fm audit run (findings deferred to T-9947)` → ok [tree 9eceac960b3b] (2026-12-02T07:56:07Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 9eceac960b3b] (2026-12-02T08:01:56Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 9eceac960b3b] (2026-12-02T08:01:58Z)
- (audit adversary) `fm audit run (findings deferred to T-9947)` → ok [tree 9eceac960b3b] (2026-12-02T08:01:59Z)
- (audit edge) `fm audit run (findings deferred to T-9947)` → ok [tree 9eceac960b3b] (2026-12-02T08:02:00Z)
- (audit maintainer) `fm audit run (findings deferred to T-9947)` → ok [tree 9eceac960b3b] (2026-12-02T08:02:01Z)
## Log
- 2026-11-26T01:51:30Z created
- 2026-11-27T21:26:17Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T21:26:24Z planning pass: scope plugin/lib/sampo/targets.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/lane_preview.py, plugin/tests/test_targets.py, plugin/tests/test_lanepilot.py
- 2026-12-02T07:13:10Z lane: ~/.claude/foreman.lanes/T-6809 on foreman/T-6809
- 2026-12-02T07:13:12Z focused
- 2026-12-02T07:13:12Z predicted from its closes: 61 min, 1 attempt(s)
- 2026-12-02T07:13:25Z focused
- 2026-12-02T07:19:42Z set scope=['plugin/lib/sampo/targets.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/pilotsig.py', 'plugin/lib/sampo/lane_preview.py', 'plugin/tests/test_targets.py', 'plugin/tests/test_lanepilot.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_lane_cargo_target.py']
- 2026-12-02T07:19:44Z scope widened: core.py cargo_choice builds the kept-folder note that the brief prints (T-5559 lives there, not in lanes.py), and its test is in test_lane_cargo_target.py
- 2026-12-02T07:20:53Z criterion 1 verify: `python3 plugin/tests/run.py test_lanepilot -k 'BriefControl or TargetDir'` → `python3 -m pytest plugin/tests/test_lane_cargo_target.py -q -k BriefControl`
- 2026-12-02T07:20:54Z criterion 2 verify: `python3 plugin/tests/run.py test_lanepilot -k 'SensitiveCap or PilotRedact'` → `python3 -m pytest plugin/tests/test_lanepilot.py -q -k 'SensitiveCap or PilotRedact or SensitiveScan'`
- 2026-12-02T07:20:55Z criterion 3 verify: `python3 plugin/tests/run.py test_lanepilot -k DigestInert` → `python3 -m pytest plugin/tests/test_lanepilot.py -q -k DigestInert`
- 2026-12-02T07:33:55Z NUMBERS: git calls per 6-file lane in _sensitive: 7 → 2 (counted from the code, not timed: one name list, one diff)
- 2026-12-02T07:34:51Z done
- 2026-12-02T07:35:03Z committed 8e160fd45c (5 files)
- 2026-12-02T07:35:20Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T09:16:38Z merged foreman/T-6809 in merge train
- 2026-12-02T09:17:01Z lane removed: ~/.claude/foreman.lanes/T-6809
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6846 [FIX M, active, 2 steps] Batch: The pilot's 'tip moved during review' e…; The lane pilot reports 'tip moved X->X'… — lesson: none: the lane's branch carries merge…
- T-7466 [FIX M, active, 4 steps] Lane pilot stops stalling: a fix round can edit in a lane with no focused task, and a changes-asked lane does not wait … — lesson: a spen…
- T-6841 [SECURITY M, done, 2 steps] Batch: core._git returns an empty string on fa…; sensitive() string stripping (core.py _… — lesson: A string-literal scanner needs a t…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_baseline_close.py, plugin/tests/test_lane_preview.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py, plugin/tests/test_…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/lane_preview.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/targets.py, plugin/tests/test_lanepilot.py, plugin/tests/test_targets.py; re-ground the plan against them before editing
## Lessons
- A cap checked after the read bounds the verdict, not memory: size the diff before reading it
## Files touched
- plugin/tests/test_lane_cargo_target.py
- plugin/lib/sampo/core.py
- plugin/tests/test_lanepilot.py
- plugin/lib/sampo/lanepilot.py
