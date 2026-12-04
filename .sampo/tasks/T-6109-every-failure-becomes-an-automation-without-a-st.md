---
id: T-6109
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-23T03:02:05Z
updated: 2026-11-23T03:44:14Z
asked: verbatim
builder_model: haiku
base: 42585efe355a055d6c2a74f10a26c22c8630a395
base_tree: 5c317a44a446c8f78eae75bcf55a39b19e9add58
predict_minutes: 42
predict_attempts: 1
plan0_at: 2026-11-23T03:13:39Z
plan0_scope: []
base_note: Calibration: this plan states Choice 70% where FEATURE M closes (855) held on the first finish 96% of the time: 26 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
pilot_for: 2026-11-23T03:24:58Z
review_tree: b61121e242d0
pilot_done_for: 2026-11-23T03:24:58Z
pilot_done_tip: 43d6fdd0eae4113683b35876b7acee9f61e70928
pilot_outcome: changes
builder_returned: 2026-11-23T03:24:58Z
pilot_tip: 43d6fdd0eae4113683b35876b7acee9f61e70928
pilot_ok: [adversary:43d6fdd0eae4113683b35876b7acee9f61e70928, edge:43d6fdd0eae4113683b35876b7acee9f61e70928]
reviewed_tip: 43d6fdd0eae4113683b35876b7acee9f61e70928
ptier: normal
ptier_why: claimed M; 7 files; 334 changed lines; no linked test for plugin/lib/sampo/callcards.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/friction.py, 2 left out
accepted_tip: 43d6fdd0eae4113683b35876b7acee9f61e70928
accepted_at: 1795404553.4
lane_stop: merged 2026-11-23T03:40:08Z
verified: strong
---
# Every failure becomes an automation without a steer: at each land end and nightly, the…
## Raw request
> FEATURE: Every failure becomes an automation without a steer: at each land end and nightly, the local model classifies the new failure lines (parked, red, refused, timed out, stopped, report refused, recover refused) from land.log, ship.log and the local-*.log files, dedupes them against open tasks, and files one task per class seen twice with its instances (source self); the friction pass runs this way headless instead of waiting as a "due" lead step.
> CONTEXT: the user (2026-11-22 21:0x): "try to use haiku for everything instead of sonnet, so we can get more done with the little usage we have left, and for every single failure/possible failure, have automations or something in place so stuff like that doesn't happen again, and cost is saved, and performance, and its faster".
> CONTEXT: failures seen this evening, each needing a lead turn: T-6090 parked on a lanes.py conflict twice, T-5707 and T-6061 parked (lanepilot.py, test_child_launch.py, lanes.py); T-6048 and T-6062 each grew a docs/map line past 2000 chars (test_docs.MapShards red at land); sampo lane recover refused T-6090 "builder's process is alive" after its agent had returned; sampo lane brief refused T-6089 "waits on T-6044: still building" after T-6044's merge 0ec3dc293 was in foreman/build; four builders lost a turn when the harness refused their .fm-scratch/report.md write ("Subagents should return findings as text"); T-6088's local run spent its output budget thinking 3 times and hit the deadline before step 1; sampo task prove refuses a test-only repair of a trunk red.
> DONE-WHEN: two stub land logs with the same parked class file one task naming both instances, and a third instance appends to it :: python3 plugin/tests/run.py test_friction -k FailureClasses
## Interpretation
Reading 1 (chosen): a headless classifier inside the friction pass, not a new verb. friction.py already reads the ledger and decides when a pass is due (digest at 213, due at 433, classes at 469). The failure lines are already written: the land's refusals to land.log (train.py 3953-3959), the ship output to ship.log (train.py 3247-3251), and the local runs' logs (lanes._local_log_size at 5871 names a run's log). A new function in friction.py reads the lines added since its last pass (an offset kept on the project meta, as rsi_at is), matches each line against a fixed class table (parked, red, refused, timed out, stopped, report refused, recover refused), asks the local structured model for a label only when no row matches (the workset._local pattern, workset.py 184), and dedupes against open tasks by class named in the title (c.load_briefs). A class seen twice files one self task (cmd_capture with args.self_, cli.py 390) that names its instances, and a later instance appends to that task. The land end (train.land, 3963) and the nightly routine call it, and it answers the lead's 'due' step (friction.due, core.py 8810-8812). Reading 2: send the raw log text to a Claude model: ruled out, because the local-first rule covers it and the logs carry command output that must be redacted before any model reads it.
## Assumptions (confidence)
## Acceptance criteria
- [x] two stub land logs with the same parked class file one task naming both instances, and a third instance appends to it — verify with `python3 plugin/tests/run.py test_friction -k FailureClasses`
- [x] the friction pass runs this way headless instead of waiting as a due lead step: the nightly run files the classes and the due line clears — verify with `python3 plugin/tests/run.py test_friction -k FailureClasses`
## Non-goals
## Approach (options → choice → why)
1) Reuse friction.py (digest, due, classes), workset._local for the local label, c.load_briefs for dedupe, cmd_capture for the self task, and the existing land end. fails if: a log line carries a secret or a home path into a task body or a model prompt: every line is redacted (c.redact) before either. 2) Classifier table only, no model. fails if: a new failure text matches no row, so nothing files until a lead edits the table, the cost the task removes. 3) A new module failures.py with its own fm shim, MASTER.md bullet and docs/map line (the rule for a new module, lanes.py 3574). fails if: it costs a shim and two map lines for one function. Choice 1 (70%). Security: adversary review (the land end and the log text are untrusted input that becomes task text and model prompts). Never let a stubbed Popen's pid reach os.kill/os.killpg; never write real home paths, user names or hosts into tests or commits. 4) Do less: run today's friction pass nightly unchanged. fails if: it still waits for a lead step and never reads the land, ship and local logs.
## Risks and rollback
Blast radius (sampo graph blast): co-changes docs/map/files-lib-4.md, plugin/lib/sampo/cli.py, docs/map/files-lib-2.md, plugin/lib/sampo/hooks.py, docs/map/files-lib-1.md; past FIXes T-5470, T-5472, T-5845.
## Execution prompt
## Steps
1. [x] test-first: FailureClasses red on trunk (two stub land logs with the same parked class file one self task naming both instances; a third instance appends to that task rather than filing another; a line that matches no row, with the local model down, files nothing; a line with a home path is redacted in the task body)
2. [x] implementation in friction.py (a class table and an offset read of land.log, ship.log and the local logs), called from the land end (train.land 3963) and the nightly routine; no docs/map line unless a new module is added
## Resume here
<!-- auto -->
- 2026-11-23T03:17:43Z step 1/2: test-first: FailureClasses red on trunk (two stub land logs with the same parked class file one self task naming both instances; a third instance appends to that task rather than filing another; a line that matches no row, with the local model down, files nothing; a line with a home path is redacted in the task body)
- git: worktree-agent-af350a796364f1a46; 1 uncommitted: plugin/tests/test_friction.py
- touched since last checkpoint: plugin/tests/test_friction.py
## Docs impact
none: no new module or flag; the detached start is in the _scan_failures docstring
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_friction -k FailureClasses` → ✗ exit 1 · Ran 4 tests in 4.3s (1 jobs, 16 at a time; slowest: FailureClasses 1s; cpu 4.0 s) / FAILED (1 classes: test_friction.FailureClasses) [ran] [tree d8cda3b22258] [world c30dcdb9a4] (2026-11-23T03:16:54Z)
- (ac 1) `python3 plugin/tests/run.py test_friction -k FailureClasses` → exit 0 · Ran 4 tests in 2.4s (1 jobs, 16 at a time; slowest: FailureClasses 1s; cpu 2.0 s) / OK [ran] [tree 94daa1fa5c94] [world c30dcdb9a4] (2026-11-23T03:20:06Z)
- (ac 2) `python3 plugin/tests/run.py test_friction -k FailureClasses` → exit 0 · Ran 4 tests in 2.4s (1 jobs, 16 at a time; slowest: FailureClasses 1s; cpu 2.0 s) / OK [ran] [tree 94daa1fa5c94] [world c30dcdb9a4] (2026-11-23T03:20:06Z)
- (step 2) `python3 plugin/tests/run.py test_friction -k FailureClasses` → exit 0 · Ran 4 tests in 2.4s (1 jobs, 16 at a time; slowest: FailureClasses 1s; cpu 2.0 s) / OK [ran] [tree 94daa1fa5c94] [world c30dcdb9a4] (2026-11-23T03:20:06Z)
- (step 2) `python3 plugin/tests/run.py test_friction -k FailureClasses` → exit 0 · Ran 4 tests in 2.0s (1 jobs, 16 at a time; slowest: FailureClasses 1s; cpu 1.7 s) / OK [ran] [tree 94daa1fa5c94] [world c30dcdb9a4] (2026-11-23T03:20:10Z)
- (ac 1) `python3 plugin/tests/run.py test_friction -k FailureClasses` → exit 0 · Ran 4 tests in 2.8s (1 jobs, 16 at a time; slowest: FailureClasses 1s; cpu 1.9 s) / OK [ran] [tree 0f778ee5a485] [world c30dcdb9a4] (2026-11-23T03:21:46Z)
- (ac 2) `python3 plugin/tests/run.py test_friction -k FailureClasses` → exit 0 · Ran 4 tests in 2.8s (1 jobs, 16 at a time; slowest: FailureClasses 1s; cpu 1.9 s) / OK [ran] [tree 0f778ee5a485] [world c30dcdb9a4] (2026-11-23T03:21:46Z)
- (ac 1) `python3 plugin/tests/run.py test_friction -k FailureClasses` → exit 0 · Ran 4 tests in 2.9s (1 jobs, 16 at a time; slowest: FailureClasses 1s; cpu 1.9 s) / OK [ran] [tree 00e1b6110683] [world c30dcdb9a4] (2026-11-23T03:21:58Z)
- (ac 2) `python3 plugin/tests/run.py test_friction -k FailureClasses` → exit 0 · Ran 4 tests in 2.9s (1 jobs, 16 at a time; slowest: FailureClasses 1s; cpu 1.9 s) / OK [ran] [tree 00e1b6110683] [world c30dcdb9a4] (2026-11-23T03:21:58Z)
- (ac 1) `python3 plugin/tests/run.py test_friction -k FailureClasses` → exit 0 · Ran 8 tests in 2.8s (1 jobs, 16 at a time; slowest: FailureClasses 2s; cpu 1.5 s) / OK [ran] [tree b61121e242d0] [world c30dcdb9a4] (2026-11-23T03:23:44Z)
- (ac 2) `python3 plugin/tests/run.py test_friction -k FailureClasses` → exit 0 · Ran 8 tests in 2.8s (1 jobs, 16 at a time; slowest: FailureClasses 2s; cpu 1.5 s) / OK [ran] [tree b61121e242d0] [world c30dcdb9a4] (2026-11-23T03:23:44Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree b61121e242d0] (2026-11-23T03:25:44Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree b61121e242d0] (2026-11-23T03:25:44Z)
- (audit intent) `read the round-2 diff: land() wraps _land_checked and starts a detached fm friction --failures in finally; night job added; ship.log shapes added; _ask takes a budget` → matches the request clause (every failure becomes a class headless, land end and nightly) and round-1 findings (no wait, hard timeout, ship shapes) [tree b61121e242d0] (2026-11-23T03:29:11Z)
- (audit edge) `lock_held exists (core.py:2324); the scan's own lock with timeout=1 stops doubled passes; Popen failure suppressed; FOREMAN_NO_BACKGROUND skips it in tests; budget<=0 clamps to 0` → no unhandled path found; a missing fm binary is swallowed, not a land failure [tree b61121e242d0] (2026-11-23T03:29:12Z)
- (audit operator) `output goes to friction-failures.log, start_new_session so a land exit does not kill it; one more child per land times ~20 lands a day` → cheap: rows match first, the local model only names unmatched lines within ASK_BUDGET_S [tree b61121e242d0] (2026-11-23T03:29:12Z)
- (ac 1) `python3 plugin/tests/run.py test_friction -k FailureClasses` → exit 0 · Ran 8 tests in 2.8s (1 jobs, 16 at a time; slowest: FailureClasses 2s; cpu 1.5 s) / OK [ran] [tree ed86bbc8c60a] [world c30dcdb9a4] (2026-11-23T03:40:22Z)
- (ac 2) `python3 plugin/tests/run.py test_friction -k FailureClasses` → exit 0 · Ran 8 tests in 2.8s (1 jobs, 16 at a time; slowest: FailureClasses 2s; cpu 1.5 s) / OK [ran] [tree ed86bbc8c60a] [world c30dcdb9a4] (2026-11-23T03:40:22Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 43d6fdd0e)` → as recorded before the merge, after lane tip 43d6fdd0e [tree ed86bbc8c60a] (2026-11-23T03:40:22Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 43d6fdd0e)` → as recorded before the merge, after lane tip 43d6fdd0e [tree ed86bbc8c60a] (2026-11-23T03:40:22Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 43d6fdd0e)` → as recorded before the merge, after lane tip 43d6fdd0e [tree ed86bbc8c60a] (2026-11-23T03:40:22Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 43d6fdd0e)` → as recorded before the merge, after lane tip 43d6fdd0e [tree ed86bbc8c60a] (2026-11-23T03:40:22Z)
## Log
- 2026-11-23T03:02:05Z created
- 2026-11-23T03:13:08Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6109.builder.md
- 2026-11-23T03:13:39Z focused
- 2026-11-23T03:13:39Z predicted from its closes: 42 min, 1 attempt(s)
- 2026-11-23T03:23:23Z lane pilot: tip moved during review (lane was at 08e85401f7d4, now 08e85401f7d4); nothing accepted, rerun the pilot
- 2026-11-23T03:24:58Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-23T03:40:08Z merged worktree-agent-af350a796364f1a46 in merge train
- 2026-11-23T03:40:32Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T03:40:35Z done
- 2026-11-23T03:40:35Z land: close commit pending
- 2026-11-23T03:44:13Z committed 2c8775f2b (1 file)
- 2026-11-23T03:44:14Z land: close committed
- 2026-11-23T03:44:14Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-af350a796364f1a46
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6102 [FEATURE M, active, 2 steps] The land resolves its own parked conflicts with no lead turn: a lane parked for a code…
- T-6103 [FIX M, planned, 2 steps] A builder returns a lane that would pass the land's repo-shape gate: its finish check…
- T-6107 [FIX M, active, 2 steps] A local builder run whose model spends its whole output budget thinking (no text) twice…
- decision 2026-11-01: [cites: user steer 2026-11-01: decision on the cold-read rule: keep it, make it reliable (Haiku first, Sonnet decides on FAIL; a FAIL quotes the lin…
## Close fields
CHANGELOG: The land end starts its failure-class scan as a detached child, so a land never waits on it, and its model calls are cut at a 20 s budget (T-6109).
TITLE: The land end starts its failure scan detached, model calls take the budget left, ship.log lines get classes (T-6109)
LESSON: A background observer hung on a land must start detached and bound each call by the budget left, not by the server's cap.
NUMBERS: none: the scan runs detached at the land end; its model calls are capped at 20 s per scan
DOCS: none: no new module or flag; the detached start is in the _scan_failures docstring
## Measurements
none: the scan runs detached at the land end; its model calls are capped at 20 s per scan
## Lessons
- A background observer hung on a land must start detached and bound each call by the budget left, not by the server's cap.
## Plan gaps
- failed first: step 1 test-first: FailureClasses red on trunk (two stub land logs with the same parked class file one sel…
## Files touched
- plugin/tests/test_friction.py
- plugin/lib/sampo/friction.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/night.py
- plugin/lib/sampo/train.py
- plugin/tests/test_night.py
- plugin/lib/sampo/callcards.py
