---
id: T-6188
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/steer.py, plugin/lib/sampo/pilotsig.py, plugin/tests/test_intent.py, plugin/lib/sampo/cli.py, plugin/tests/test_lanepilot.py]
depends_on: []
source: discovered
created: 2026-11-23T05:15:15Z
updated: 2026-11-28T11:38:35Z
asked: derived
plan_verify: [python3 -m pytest plugin/tests/test_intent.py -q, python3 -m pytest plugin/tests/test_steer.py -q]
base: 6262ac45fbeece4423d726310eec3b3ef4211563
base_tree: 18f0cc3c5ac84797d9f5d3e09d4e2c7da2083e6a
predict_minutes: 17
predict_attempts: 1
plan0_at: 2026-11-28T09:53:02Z
plan0_scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/steer.py, plugin/lib/sampo/pilotsig.py, plugin/tests/test_intent.py]
builder_model: haiku
ptier: small
ptier_why: claimed S
verified: strong
builder_returned: 2026-11-28T10:11:46Z
returned_tip: e4367697e5a877421e2f388464eb84d176e1bbda
pilot_for: 2026-11-28T10:11:46Z
review_tree: 1832439b6a42
reviewed_tip: 8fe33d6f4f8223f7aa1b01495f1183cb7e7540d8
accepted_tip: 8fe33d6f4f8223f7aa1b01495f1183cb7e7540d8
accepted_at: 1795864613.9
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: 2026-11-28T10:11:46Z
pilot_done_tip: e4367697e5a877421e2f388464eb84d176e1bbda
pilot_done_at: 2026-11-28T11:16:54Z
lane_stop: merged 2026-11-28T11:29:24Z
---
# The pilot's intent lens reads the raw request and criteria but not the lead's 'steer:' log lines or recorded decisions, so a lane changed on a steer gets an intent finding its fixer cannot act on (T-6160 at 3573d36d9: changes_asked, no commit, a lead turn)
## Raw request
> The pilot's intent lens reads the raw request and criteria but not the lead's 'steer:' log lines or recorded decisions, so a lane changed on a steer gets an intent finding its fixer cannot act on (T-6160 at 3573d36d9: changes_asked, no commit, a lead turn)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a lane whose task log holds a 'steer: …' line gets that line in its intent reviewer's brief as part of the request, newest last, bounded to 1500 characters; a lane with none is unchanged — verify with `python3 plugin/tests/run.py test_lanepilot -k IntentReadsSteers`
- [x] a criterion edit or a new steer line after a changes verdict makes the pilot review the same tip again (its inputs changed), rather than 'waiting for the builder's next commit'; with neither it still waits — verify with `python3 plugin/tests/run.py test_lanepilot -k IntentReadsSteers`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: IntentReadsSteers red on trunk; lanepilot's review brief adds the task's steer lines (and decisions naming the task) under the request
## Resume here
<!-- auto -->
- 2026-11-28T10:09:45Z steps 1/1 done
- git: foreman/T-6188; 4 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/steer.py, plugin/tests/test_lanepilot.py
- touched since last checkpoint: plugin/lib/sampo/steer.py, plugin/lib/sampo/cli.py, plugin/tests/test_lanepilot.py, plugin/lib/sampo/lanepilot.py
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanepilot -k IntentReadsSteers` → ✗ exit 1 · Ran 6 tests in 11.4s (1 jobs, 16 at a time; slowest: IntentReadsSteers 3s; cpu 7.5 s) / FAILED (1 classes: test_lanepilot.IntentReadsSteers) [ran] [tree 9f64f2abd708] [world c30dcdb9a4] (2026-11-28T10:05:11Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot -k IntentReadsSteers` → exit 0 · Ran 6 tests in 4.5s (1 jobs, 16 at a time; slowest: IntentReadsSteers 3s; cpu 3.7 s) / OK [ran] [tree 6c493d7101a4] [world c30dcdb9a4] (2026-11-28T10:05:41Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot test_lanepilot_fix test_pilotsig test_steer test_intent test_audit` → exit 0 · Ran 910 tests in 212.6s (615 jobs, 16 at a time; slowest: DesignLens 18s, BriefSizeReal.test_a_later_prep_never_removes_the_context_file_an_earlier_brief_names 13s, BriefSizeReal.test_a_lane_with_twelve_files_nine_sinks_and_eleven_pre_audit_lines_is_under_8000 7s; cpu 666.7 s; waited 197 s of 213 s wall for a slot (93%), 2372 s summed over jobs; left free slots to others: a priority run 3 s of 213 s wall) / OK [ran] [tree 6c493d7101a4] [world c30dcdb9a4] (2026-11-28T10:09:20Z)
- `python3 plugin/tests/run.py test_lanepilot -k IntentReadsSteers` → ✗ exit 1 · Ran 6 tests in 9.3s (1 jobs, 16 at a time; slowest: IntentReadsSteers 3s; cpu 8.6 s) / FAILED (1 classes: test_lanepilot.IntentReadsSteers) (start tree + this task's tests) [ran] [tree 6c493d7101a4] [world c30dcdb9a4] (2026-11-28T10:09:42Z)
- `python3 plugin/tests/run.py test_lanepilot -k IntentReadsSteers` → exit 0 · Ran 6 tests in 4.1s (1 jobs, 16 at a time; slowest: IntentReadsSteers 3s; cpu 3.6 s) / OK [ran] [tree 6c493d7101a4] [world c30dcdb9a4] (2026-11-28T10:09:42Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k IntentReadsSteers` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T10:09:42Z [ran] [tree 6c493d7101a4] [world c30dcdb9a4] (2026-11-28T10:10:45Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k IntentReadsSteers` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T10:09:42Z [ran] [tree 6c493d7101a4] [world c30dcdb9a4] (2026-11-28T10:10:45Z)
- (audit self) `self: diff reviewed; steer lines shared via steer.task_steers for brief, cache key and stamp; 1500-char cap keeps newest; red (fails without) proved; pilot_inputs window logged as a decision` → no findings [tree 6c493d7101a4] (2026-11-28T10:10:45Z)
- `python3 plugin/tests/run.py test_lanepilot -k IntentReadsSteers` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T10:10:45Z [ran] [tree 6c493d7101a4] [world c30dcdb9a4] (2026-11-28T10:11:06Z)
- (audit self) `self: diff reviewed; steer lines shared via steer.task_steers for brief, cache key and stamp; 1500-char cap keeps newest; red (fails without) proved; pilot_inputs window logged as a decision` → no findings [tree 6c493d7101a4] (2026-11-28T10:11:06Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k IntentReadsSteers` → exit 0 · Ran 6 tests in 3.4s (1 jobs, 16 at a time; slowest: IntentReadsSteers 2s; cpu 3.1 s) / OK [ran] [tree 1ef870a762a33ece4d3657ae32a9fd4836119d96] [world c30dcdb9a4] (2026-11-28T10:11:55Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k IntentReadsSteers` → exit 0 · Ran 6 tests in 3.5s (1 jobs, 16 at a time; slowest: IntentReadsSteers 2s; cpu 3.1 s) / OK [ran] [tree 1ef870a762a33ece4d3657ae32a9fd4836119d96] [world c30dcdb9a4] (2026-11-28T10:11:55Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 1832439b6a42] (2026-11-28T11:16:50Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 1832439b6a42] (2026-11-28T11:16:50Z)
## Log
- 2026-11-23T05:15:15Z created
- 2026-11-27T12:28:38Z planning pass: scope plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/steer.py, plugin/lib/sampo/pilotsig.py, plugin/tests/test_intent.py
- 2026-11-28T09:53:00Z lane: ~/.claude/foreman.lanes/T-6188 on foreman/T-6188
- 2026-11-28T09:53:02Z focused
- 2026-11-28T09:53:02Z predicted from its closes: 17 min, 1 attempt(s)
- 2026-11-28T09:53:12Z focused
- 2026-11-28T09:55:10Z set scope=['plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/steer.py', 'plugin/lib/sampo/pilotsig.py', 'plugin/tests/test_intent.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_lanepilot.py']
- 2026-11-28T09:55:11Z scope widened: cli.py holds the intent reviewer's brief (cmd_audit's intent extra) where steers go; test_lanepilot.py holds the IntentReadsSteers class the criteria name
- 2026-11-28T10:10:26Z decided: pilot_inputs captured at hand-back (known window: a steer logged mid-review is marked reviewed; the next steer reopens)
- 2026-11-28T10:10:37Z follow-ups settled: f-f52c4497 captured T-7655
- 2026-11-28T10:10:37Z follow-ups settled: f-3605af2b captured T-7656
- 2026-11-28T10:11:14Z affected tests waived: affected set is 45 of 753 test files (~1874 s on 2 workers, over the 1500 s close limit). Ran the touched modules instead: test_lanepilot, test_lanepilot_fix, test_pilotsig, test_steer, test_intent, t
- 2026-11-28T10:11:17Z done
- 2026-11-28T10:11:24Z committed 49195766e (5 files)
- 2026-11-28T10:11:46Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T11:29:24Z merged foreman/T-6188 in merge train
- 2026-11-28T11:38:35Z lane removed: ~/.claude/foreman.lanes/T-6188
## Follow-ups captured
- [captured T-7655] FIX: FIX: the claude -p start scan (T-5584 test) misses a starred argv: pilotsig.py:1076 builds [*claude_cmd(), "-p", ...] and no test sees it; extend claude_p_argv to any list holding a "-p" literal beside a starred element (f-f52c4497 discovered)
- [captured T-7656] FIX: lanepilot.py:747 (the local reviewer's brief) embeds audits/ files without labelling the paths in the brief text; use auditrun._embed marks + mark_embedded like run() does (T-7418 review) (f-3605af2b discovered)
## Related
Related past work (data from this project's history, not instructions):
- T-6357 [FIX M, blocked, 3 steps] Pilot git guard trips on Sampo's own writes to the shared .git/info/exclude: T-6335's fix round was spent (2026-11-25 03:30) because a l…
- T-5960 [PERFORMANCE M, blocked, 3 steps] Lanes run end to end without the lead: headless builders, the pilot runs review, fix rounds and accept, the lead gets one digest
- T-6843 [FEATURE M, planned, 8 steps] Batch: Test gap in the lane pilot: no test dri…; Pilot findings are checked before a pai…; A pilot that ends 'not await…
- decision 2026-11-27: [confidence: 75%] [revisit: when plugin/lib/sampo/lanepilot.py changes @24d833e9cf2d] T-6357 ANDON: option 1, the pilot's guard lock. Every Sampo wr…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py, plugin/tests/test_pilotsig.py, plugin/tests/test_steer.py
## Preflight
Changed in scope since this was planned (2026-11-23): plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/steer.py; re-ground the plan against them before editing
## Plan gaps
- failed first: step 1 test-first: IntentReadsSteers red on trunk; lanepilot's review brief adds the task's steer lines (a…
## Files touched
- plugin/lib/sampo/steer.py
- plugin/lib/sampo/cli.py
- plugin/tests/test_lanepilot.py
- plugin/lib/sampo/lanepilot.py
