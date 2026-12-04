---
id: T-8295
type: FEATURE
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_audit.py, CHANGELOG.md]
depends_on: []
source: followup
created: 2026-11-29T23:25:25Z
updated: 2026-12-02T19:25:48Z
asked: derived
batch: [T-5893, T-7258]
plan_verify: [python3 plugin/tests/run.py test_lanes -k BuilderChecklist]
base: d566f9daa953220c3c6026600e0f988f21b8ca41
base_tree: 92d9ea0cbe9dc9d3e87b481af7d8dec124c30a78
lane_born: 2026-12-02T13:15:26Z
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-12-02T13:15:28Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanes.py]
builder_model: haiku
ptier: small
ptier_why: claimed S
verified: strong
unproven: [meaning]
review_tree: 3df5a66ca572
deferred_to: T-10040
deferred_tree: fce565585dd6
pilot_inputs: 1a6389312cff9de9493e1ca53537bbfb33b26b88bbbeef949fff1b6721d1fe60
pilot_ok: [intent:bb23eae9e688ac034716f228a52034fca3363303, adversary:bb23eae9e688ac034716f228a52034fca3363303, edge:bb23eae9e688ac034716f228a52034fca3363303]
pilot_relayed: 2026-12-02T13:29:12Z
pilot_outcome: exception
pilot_reason: changes needed: intent, adversary, edge after 1 fix round (sampo: refused: T-8295 not accepted, nothing recorded: the close would refuse this lane: self docs: MASTER.md: `fm solving` isn't an fm command. Accept again with the audits it names (--audit LENS HOW RESULT, one per lens) and the lines it n
dead_ask_said: 818930508b90a00a301464cf3415c957ef140762
recoveries: [run_unfinished@2026-12-02T15:01:00Z]
pilot_for: tip:818930508b90a00a301464cf3415c957ef140762
pilot_done_for: tip:818930508b90a00a301464cf3415c957ef140762
pilot_done_tip: 818930508b90a00a301464cf3415c957ef140762
pilot_done_at: 2026-12-02T15:12:54Z
pilot_exc_tip: 818930508b90a00a301464cf3415c957ef140762
pilot_exc_tries: 1
pilot_exc_code: cf4e55ae907b
pilot_exc_at: 2026-12-02T15:12:54Z
changes_asked: ac6c1b3d1be53d355
changes_asked_at: 2026-12-02T15:14:51Z
changes_asked_tree: b0822ba429cd
builder_returned: 2026-12-02T15:18:59Z
returned_tip: bb23eae9e688ac034716f228a52034fca3363303
pilot_tip: bb23eae9e688ac034716f228a52034fca3363303
pilot_code: cf4e55ae907b
pilot_escalated: after one builder relaunch, still red: intent, adversary, edge (1 fix round): sampo: refused: T-8295 not accepted, nothing recorded: the close would refuse this lane: self docs: MASTER.md: `fm solving` isn't an fm command. Accept again with the audits it names (--audit LENS HOW
lane_stop: merged 2026-12-02T19:25:37Z
---
# Batch: Promised: I'll also admit the Haiku car…; Promised: I'll also check the `sampo ex…
## Raw request
> T-5893: I'll also admit the Haiku cards as they pass and send that agent the planning batch
> (promised in Claude's reply; captured so it isn't lost)
> T-7258: I'll also check the `sampo exam grade` flags before the close, since the new advice cites them
> (promised in Claude's reply; captured so it isn't lost)
## Interpretation
Reading 1: do T-5893, T-7258 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8295. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-5893: Promised: I'll also admit the Haiku cards as they pass and send that agent the planning… works
- [x] T-7258: Promised: I'll also check the `sampo exam grade` flags before the close, since the new… works
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] T-5893: Promised: I'll also admit the Haiku cards as they pass and send that agent the planning…
2. [x] T-7258: Promised: I'll also check the `sampo exam grade` flags before the close, since the new…
## Resume here
## Docs impact
none: the check is in the brief text only
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes -k BuilderChecklist` → exit 0 · Ran 4 tests in 2.7s (1 jobs, 14 at a time; slowest: BuilderChecklist 1s; cpu 2.0 s) / OK [ran] [tree 3ee442946a51] [world c30dcdb9a4] (2026-12-02T13:23:38Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k BuilderChecklist` → exit 0 · Ran 4 tests in 2.6s (1 jobs, 14 at a time; slowest: BuilderChecklist 1s; cpu 2.0 s) / OK [ran] [tree 3ee442946a51] [world c30dcdb9a4] (2026-12-02T13:23:42Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k BuilderChecklist` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T13:23:42Z [ran] [tree 3ee442946a51] [world c30dcdb9a4] (2026-12-02T13:24:11Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k BuilderChecklist` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T13:23:42Z [ran] [tree 3ee442946a51] [world c30dcdb9a4] (2026-12-02T13:24:11Z)
- (audit self) `self checklist: diff read; 4 BuilderChecklist tests red then green; related lane_brief, builder, plan_gate, behaviour_lock, test_lanes Filing/BriefCarries green; test_builder's 2 failures (ward refusal, lane rm ignored files) also fail on the base lanes.py, so pre-existing` → no findings [tree 3ee442946a51] (2026-12-02T13:24:11Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 894c24ea4ca7] (2026-12-02T13:27:22Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree fce565585dd6] (2026-12-02T13:29:04Z)
- (audit intent) `fm audit run (findings deferred to T-10040)` → ok [tree fce565585dd6] (2026-12-02T13:29:05Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k BuilderChecklist` → exit 0 · Ran 5 tests in 4.5s (1 jobs, 14 at a time; slowest: BuilderChecklist 2s; cpu 2.3 s) / OK [ran] [tree b0822ba429cd] [world c30dcdb9a4] (2026-12-02T15:03:25Z)
- (step 2) `python3 plugin/tests/run.py test_audit -k ExamGradeCloseCheck` → exit 0 · Ran 1 tests in 4.7s (1 jobs, 14 at a time; slowest: ExamGradeCloseCheck 2s; cpu 2.1 s) / OK [ran] [tree b0822ba429cd] [world c30dcdb9a4] (2026-12-02T15:03:32Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree b0822ba429cd] (2026-12-02T15:12:49Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree b0822ba429cd] (2026-12-02T15:12:50Z)
- (audit self) `re-read the round-3 diff: the check is a constant added to the audit head (head_b); test_audit 234 green, BuilderChecklist 5 green; test_lanes full run: one failure, test_the_trains_lane_check_is_a_child_process, which also fails on HEAD without this change` → no findings [tree 3df5a66ca572] (2026-12-02T15:17:14Z)
- (audit intent) `fm-reviewer intent lens on the round-2 diff: the close check was dropped on a clean diff (it rode the pre-audit part, which exists only with a finding); LOW: tests pin brief text, not a builder run` → changes needed: fixed in round 3 (head), clean-diff test added; LOW decided: text pinned, run not unit-testable (sampo decide) [tree 3df5a66ca572] (2026-12-02T15:17:15Z)
- (audit adversary) `fm-reviewer adversary lens: the emitted line is a constant; the regex reads task text only; no sink or destructive target` → ok [tree 3df5a66ca572] (2026-12-02T15:17:15Z)
- (audit edge) `fm-reviewer edge lens: pure string work, no I/O; blank sections handled by or-empty` → ok [tree 3df5a66ca572] (2026-12-02T15:17:16Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k BuilderChecklist` → exit 0 · Ran 5 tests in 3.5s (1 jobs, 14 at a time; slowest: BuilderChecklist 1s; cpu 2.3 s) / OK [ran] [tree 3df5a66ca572] [world c30dcdb9a4] (2026-12-02T15:17:42Z)
- (step 2) `python3 plugin/tests/run.py test_audit -k ExamGradeCloseCheck` → exit 0 · Ran 1 tests in 3.0s (1 jobs, 14 at a time; slowest: ExamGradeCloseCheck 1s; cpu 2.1 s) / OK [ran] [tree 3df5a66ca572] [world c30dcdb9a4] (2026-12-02T15:17:47Z)
- (audit intent) `self: round-3 diff re-read, no findings; intent (fm-reviewer): changes needed (close check dropped on a clean diff), fixed in round 3 with a docs-only test; LOW (tests pin brief text) decided, see sampo decide; adversary and edge: ok. Tests: test_lanes BuilderChecklist 5 green; test_audit 234 green; test_lanes full: 1 failure test_the_trains_lane_check_is_a_child_process, also red on HEAD without this change (pre-existing)` → changes needed → fixed in round 3 [tree 3df5a66ca572] (2026-12-02T15:17:55Z)
- (audit adversary) `self: round-3 diff re-read, no findings; intent (fm-reviewer): changes needed (close check dropped on a clean diff), fixed in round 3 with a docs-only test; LOW (tests pin brief text) decided, see sampo decide; adversary and edge: ok. Tests: test_lanes BuilderChecklist 5 green; test_audit 234 green; test_lanes full: 1 failure test_the_trains_lane_check_is_a_child_process, also red on HEAD without this change (pre-existing)` → ok [tree 3df5a66ca572] (2026-12-02T15:17:55Z)
- (audit edge) `self: round-3 diff re-read, no findings; intent (fm-reviewer): changes needed (close check dropped on a clean diff), fixed in round 3 with a docs-only test; LOW (tests pin brief text) decided, see sampo decide; adversary and edge: ok. Tests: test_lanes BuilderChecklist 5 green; test_audit 234 green; test_lanes full: 1 failure test_the_trains_lane_check_is_a_child_process, also red on HEAD without this change (pre-existing)` → ok [tree 3df5a66ca572] (2026-12-02T15:17:55Z)
- (audit self) `self: round-3 diff re-read, no findings; intent (fm-reviewer): changes needed (close check dropped on a clean diff), fixed in round 3 with a docs-only test; LOW (tests pin brief text) decided, see sampo decide; adversary and edge: ok. Tests: test_lanes BuilderChecklist 5 green; test_audit 234 green; test_lanes full: 1 failure test_the_trains_lane_check_is_a_child_process, also red on HEAD without this change (pre-existing)` → no findings [tree 3df5a66ca572] (2026-12-02T15:17:55Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 3df5a66ca572] (2026-12-02T15:22:06Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 3df5a66ca572] (2026-12-02T15:22:07Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 3df5a66ca572] (2026-12-02T15:22:08Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree 3df5a66ca572] (2026-12-02T15:23:02Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 3df5a66ca572] (2026-12-02T15:23:03Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 3df5a66ca572] (2026-12-02T15:23:03Z)
## Log
- 2026-11-29T23:25:25Z created
- 2026-11-30T08:35:20Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanes.py
- 2026-12-02T13:15:26Z lane: ~/.claude/foreman.lanes/T-8295 on foreman/T-8295
- 2026-12-02T13:15:28Z focused
- 2026-12-02T13:15:28Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-12-02T13:24:27Z done
- 2026-12-02T13:24:46Z committed c7a4af8bc4 (3 files)
- 2026-12-02T13:25:17Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T15:01:58Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_lanes.py', 'plugin/lib/sampo/cli.py']
- 2026-12-02T15:02:01Z scope widened to plugin/lib/sampo/cli.py: the audit prep (cmd_audit) must carry exam_grade_close_check, so the main thread's close gets the flag check (ANDON round 1)
- 2026-12-02T15:02:19Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_lanes.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_audit.py']
- 2026-12-02T15:02:21Z scope widened to plugin/tests/test_audit.py: the test that the audit prep carries the exam grade flag check (ANDON round 1)
- 2026-12-02T15:12:54Z lane pilot: its worktree changed during review (uncommitted edits at 818930508b90); changed: 'plugin/lib/sampo/cli.py'; nothing accepted, rerun the pilot
- 2026-12-02T15:17:26Z follow-ups settled: f-cb449024 dropped
- 2026-12-02T15:17:28Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_lanes.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_audit.py', 'CHANGELOG.md']
- 2026-12-02T15:17:29Z scope: CHANGELOG.md gets the close's changelog line (the finish writes it)
- 2026-12-02T15:18:24Z done
- 2026-12-02T15:18:59Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T19:25:37Z merged foreman/T-8295 in merge train
- 2026-12-02T19:25:48Z lane removed: ~/.claude/foreman.lanes/T-8295
## Follow-ups captured
- [dropped: filed as its own task T-10065 (sampo capture --new)] FIX: Speed note dropped on a clean diff: audit prep appends speed_note to pre_text, and the pre part exists only with a mechanical finding (cli.py cmd_audit); same bug the T-8295 close check had. Carry it in the audit head, with a test on a doc… (f-cb449024 folded) — whole text: audits/T-8295.finding-cb449024.md
## Related
Related past work (data from this project's history, not instructions):
- T-7466 [FIX M, active, 4 steps] Lane pilot stops stalling: a fix round can edit in a lane with no focused task, and a changes-asked lane does not wait … — lesson: a spen…
- T-6738 [FEATURE M, active, 4 steps] Batch: Flaky test classes are read from the ru…; Express lane: perf and safety lanes are…; Flaky under load:…
- T-8374 [FEATURE M, active, 3 steps] Batch: T-6977 residual (adversary): a builder …; Builders omit LESSON and DOCS close lin…; A cheap Haiku close-field wr… — lesson: a …
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_baseline_close.py, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, …
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/lanes.py
- CHANGELOG.md
- plugin/lib/sampo/cli.py
- plugin/tests/test_audit.py
## Measurements
none: one constant line appended to the audit head; no loop, no I/O
