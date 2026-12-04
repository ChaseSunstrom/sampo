---
id: T-9571
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/eco.py, plugin/lib/sampo/night.py, plugin/tests/test_cli.py, plugin/tests/test_night.py]
depends_on: []
source: discovered
created: 2026-12-01T16:08:38Z
updated: 2026-12-01T22:08:11Z
asked: derived
builder_model: local
builder_local: jarvis
base: f7ed2c48978da708756b8ec9bebe9fa1134c80ed
base_tree: b4658b41df5f3f38365b564ddd18bedc97a4afce
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-12-01T16:19:14Z
plan0_scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/eco.py, plugin/lib/sampo/night.py, plugin/tests/test_cli.py, plugin/tests/test_night.py]
pilot_for: 2026-12-01T16:43:58Z
review_tree: 777eae9f5282
pilot_tip: fd556e2308a24f699ac14c232139be0707848856
pilot_inputs: 2fbb8089bebb968c270479006ef6561acca8a83e7d3216f727e49b073298b4cf
pilot_code: b7b3e25f864d
pilot_ok: [adversary:fd556e2308a24f699ac14c232139be0707848856]
pilot_escalated: 1 fix round made no commit: intent
pilot_outcome: exception
pilot_reason: sampo: refused: T-9571 not accepted, nothing recorded: the close would refuse this lane: edited outside scope [plugin/lib/sampo/cli.py, plugin/lib/sampo/eco.py, plugin/lib/sampo/night.py, plugin/tests/test_cli.py, plugin/tests/test_night.py]: ANDON.md; widen it (sampo task set T-9571 scope=…) or say
pilot_done_for: 2026-12-01T16:43:58Z
pilot_done_tip: 4babe4a7bad4578c0c7167ebc30cc4a6047a3c28
pilot_done_at: 2026-12-01T16:45:59Z
pilot_exc_tip: 4babe4a7bad4578c0c7167ebc30cc4a6047a3c28
pilot_exc_tries: 1
pilot_exc_code: b7b3e25f864d
pilot_exc_at: 2026-12-01T16:45:59Z
builder_returned: 2026-12-01T16:43:58Z
returned_tip: 4b9ed12fbbf8455c4867125edeb134da10895634
verify_gaps: []
lane_stop: merged 2026-12-01T20:45:30Z
ptier: small
ptier_why: claimed S
verified: strong
pilot_gate_key: 4b9ed12fbbf8455c4867125edeb134da10895634|2fbb8089bebb968c270479006ef6561acca8a83e7d3216f727e49b073298b4cf
---
# Two trunk reds outside T-9301: test_cli.ParserOnce (task escalate registered outside _build_parser) and test_night.NightTick issue polling captures again with ISSUES_EVERY=0
## Raw request
> Two trunk reds outside T-9301: test_cli.ParserOnce (task escalate registered outside _build_parser) and test_night.NightTick issue polling captures again with ISSUES_EVERY=0
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the partial task parser has escalate — verify with `python3 plugin/tests/run.py test_cli -k ParserOnce`
- [x] a second issue poll with ISSUES_EVERY=0 captures nothing new — verify with `python3 plugin/tests/run.py test_night -k test_issues_are_polled_only_for_a_repo_the_user_said_yes_to`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] register task escalate inside _build_parser's task branch (decision 2026-12-01 for T-9063)
2. [x] find why capture_once no longer dedupes the polled issue and fix the cause
## Resume here
## Docs impact
none: not stated by the builder
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_cli -k ParserOnce` → ✗ exit 1 · Ran 2 tests in 18.3s (1 jobs, 14 at a time; slowest: ParserOnce 1s; cpu 7.6 s) / FAILED (1 classes: test_cli.ParserOnce) [ran] [world c30dcdb9a4] (2026-12-01T16:09:28Z)
- (ac 2) `python3 plugin/tests/run.py test_night -k test_issues_are_polled_only_for_a_repo_the_user_said_yes_to` → ✗ exit 1 · Ran 1 tests in 5.5s (1 jobs, 14 at a time; slowest: NightTick 1s; cpu 1.8 s) / FAILED (1 classes: test_night.NightTick) [ran] [world c30dcdb9a4] (2026-12-01T16:09:28Z)
- (ac 2) `python3 plugin/tests/run.py test_night -k test_issues_are_polled_only_for_a_repo_the_user_said_yes_to` → exit 0 · Ran 1 tests in 7.6s (1 jobs, 14 at a time; slowest: NightTick 1s; cpu 1.5 s; waited 5 s of 8 s wall for a slot (69%), 5 s summed over jobs) / OK [ran] [tree cddea4555fcd] [world c30dcdb9a4] (2026-12-01T16:20:04Z)
- (step 1) `python3 plugin/tests/run.py test_night -k test_issues_are_polled_only_for_a_repo_the_user_said_yes_to` → exit 0 · Ran 1 tests in 7.6s (1 jobs, 14 at a time; slowest: NightTick 1s; cpu 1.5 s; waited 5 s of 8 s wall for a slot (69%), 5 s summed over jobs) / OK [ran] [tree cddea4555fcd] [world c30dcdb9a4] (2026-12-01T16:20:04Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 7034afcd149e] (2026-12-01T16:29:44Z)
- (ac 1) `python3 plugin/tests/run.py test_cli -k ParserOnce` → exit 0 · Ran 2 tests in 10.1s (1 jobs, 14 at a time; slowest: ParserOnce 1s; cpu 6.9 s) / OK [ran] [tree 777eae9f5282] [world c30dcdb9a4] (2026-12-01T16:41:39Z)
- (step 2) `python3 plugin/tests/run.py test_cli -k ParserOnce` → exit 0 · Ran 2 tests in 10.1s (1 jobs, 14 at a time; slowest: ParserOnce 1s; cpu 6.9 s) / OK [ran] [tree 777eae9f5282] [world c30dcdb9a4] (2026-12-01T16:41:39Z)
- (ac 2) `python3 plugin/tests/run.py test_night -k test_issues_are_polled_only_for_a_repo_the_user_said_yes_to` → exit 0 · Ran 1 tests in 2.6s (1 jobs, 14 at a time; slowest: NightTick 1s; cpu 1.6 s) / OK [ran] [tree 777eae9f5282] [world c30dcdb9a4] (2026-12-01T16:41:43Z)
- (ac 1) `python3 plugin/tests/run.py test_cli -k ParserOnce` → exit 0 · Ran 2 tests in 3.0s (1 jobs, 14 at a time; slowest: ParserOnce 1s; cpu 1.7 s) / OK [ran] [tree 777eae9f52820c523dbe8eff5e36c27c17702fd5] [world c30dcdb9a4] (2026-12-01T16:44:10Z)
- (ac 2) `python3 plugin/tests/run.py test_night -k test_issues_are_polled_only_for_a_repo_the_user_said_yes_to` → exit 0 · Ran 1 tests in 3.5s (1 jobs, 14 at a time; slowest: NightTick 1s; cpu 1.6 s) / OK [ran] [tree 777eae9f52820c523dbe8eff5e36c27c17702fd5] [world c30dcdb9a4] (2026-12-01T16:44:10Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 777eae9f5282] (2026-12-01T16:45:44Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 777eae9f5282] (2026-12-01T16:45:45Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 777eae9f5282] (2026-12-01T20:27:07Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 777eae9f5282] (2026-12-01T20:27:08Z)
- (ac 1) `python3 plugin/tests/run.py test_cli -k ParserOnce` → exit 0 · Ran 2 tests in 6.5s (1 jobs, 14 at a time; slowest: ParserOnce 1s; cpu 2.3 s) / OK [ran] [tree 8dd5dc7461f5] [world c30dcdb9a4] (2026-12-01T20:46:04Z)
- (ac 2) `python3 plugin/tests/run.py test_night -k test_issues_are_polled_only_for_a_repo_the_user_said_yes_to` → exit 0 · Ran 1 tests in 4.2s (1 jobs, 14 at a time; slowest: NightTick 1s; cpu 2.0 s) / OK [ran] [tree 8dd5dc7461f5] [world c30dcdb9a4] (2026-12-01T20:46:04Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4b9ed12fbb)` → as recorded before the merge, after lane tip 4b9ed12fbb [tree 8dd5dc7461f5] (2026-12-01T20:46:04Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4b9ed12fbb)` → as recorded before the merge, after lane tip 4b9ed12fbb [tree 8dd5dc7461f5] (2026-12-01T20:46:04Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4b9ed12fbb)` → as recorded before the merge, after lane tip 4b9ed12fbb [tree 8dd5dc7461f5] (2026-12-01T20:46:04Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4b9ed12fbb)` → as recorded before the merge, after lane tip 4b9ed12fbb [tree 6ea60e8e57e8] (2026-12-01T20:46:48Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4b9ed12fbb)` → as recorded before the merge, after lane tip 4b9ed12fbb [tree 6ea60e8e57e8] (2026-12-01T20:46:48Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 4b9ed12fbb)` → as recorded before the merge, after lane tip 4b9ed12fbb [tree 6ea60e8e57e8] (2026-12-01T20:46:48Z)
## Log
- 2026-12-01T16:08:38Z created
- 2026-12-01T16:09:49Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9571.builder.md
- 2026-12-01T16:19:14Z focused
- 2026-12-01T16:19:14Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-12-01T16:19:25Z focused
- 2026-12-01T16:30:57Z lane pilot: changes needed: intent after 1 fix round (the fix session made no commit (it changed nothing): I made no edits, so the reviewer's MEDIUM finding is still open. I could not find the cause of the missed dedupe by reading alone, and I have no shell to run the tests.What I checked:- `capture_once` (plug
- 2026-12-01T16:45:59Z lane pilot: sampo: refused: T-9571 not accepted, nothing recorded: the close would refuse this lane: edited outside scope [plugin/lib/sampo/cli.py, plugin/lib/sampo/eco.py, plugin/lib/sampo/night.py, plugin/tests/test_cli.py, plugin/tests/test_night.py]: ANDON.md; widen it (sampo task set T-9571 scope=…) or say
- 2026-12-01T20:45:30Z merged worktree-agent-afe67bc7f9e973b28 in merge train
- 2026-12-01T20:45:37Z scope: widened by the lane diff reviewed and merged at tip 4b9ed12fbb (land)
- 2026-12-01T20:46:34Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-12-01T20:46:57Z done
- 2026-12-01T20:46:57Z land: close commit pending
- 2026-12-01T21:16:57Z committed 6f0db4a2f5 (1 file)
- 2026-12-01T21:16:59Z land: close committed
- 2026-12-01T21:17:01Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-afe67bc7f9e973b28
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3339 [FEATURE M, active, 2 steps] Landscape scan: weekly, four fixed tracks (what users want or miss; models, APIs and MCP servers; Codex/Cursor/Gemini CLI/opencode/Ai…
- T-9049 [FIX M, blocked, 9 steps] Bottlenecks round 2: union-file leases, merged-not-done closes, L briefs, andon brief check, trunk-red auto-fixer, ando… — lesson: A rat…
- T-6659 [FIX L, active, 9 steps] Batch: An active task's focus dropped without …; Merge train probes run each lane on the…; T-4487 follow-ups: a securit… — lesson: a fix …
- decision 2026-12-01: [revisit: when plugin/lib/sampo/cli.py changes @275156a63f7a] T-9063: register task escalate in a helper beside _build_parser (build_parser and _par…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_baseline_close.py, plugin/test…
## Measurements
none: not measured by the builder
## Lessons
- none: not stated by the builder
## Files touched
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/eco.py
- ANDON.md
- .fm-scratch/wait_lease.sh
