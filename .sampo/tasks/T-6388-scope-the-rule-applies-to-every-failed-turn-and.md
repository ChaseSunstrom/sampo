---
id: T-6388
type: FEATURE
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/repeats.py, plugin/tests/test_repeats.py]
depends_on: []
source: steer
created: 2026-11-25T12:35:48Z
updated: 2026-11-28T08:03:47Z
asked: derived
steer_method_rate: 0.218
plan_verify: [python3 -m pytest plugin/tests/test_repeats.py -q, python3 plugin/tests/run.py]
base: 52631d5aa4f5881bc1b97617564808f62687f8d8
base_tree: 655eb931d55c480515fb1fc27e1192ce3c1aaaeb
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-11-28T05:45:42Z
plan0_scope: [plugin/lib/sampo/repeats.py, plugin/tests/test_repeats.py]
builder_model: haiku
resume_why: its builder stopped with nothing running in its lane for 0.8 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
recoveries: [run_unfinished@2026-11-28T06:43:20Z]
ptier: small
ptier_why: claimed S
verified: strong
unproven: [meaning]
builder_returned: 2026-11-28T06:49:29Z
returned_tip: 04f34865b0092beb2fd92518dcd1de885063a6c1
pilot_for: 2026-11-28T06:49:29Z
review_tree: 57770cff977d
deferred_to: T-7612
deferred_tree: 57770cff977d
reviewed_tip: 7196eecbd722d1a897653c0795b3a59fb9f7e212
accepted_tip: 7196eecbd722d1a897653c0795b3a59fb9f7e212
accepted_at: 1795852063.6
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: 2026-11-28T06:49:29Z
pilot_done_tip: 04f34865b0092beb2fd92518dcd1de885063a6c1
pilot_done_at: 2026-11-28T07:47:44Z
lane_stop: merged 2026-11-28T08:02:47Z
---
# Scope: the rule applies to every failed turn and every failed command in the entire…
## Raw request
> and for the multichain/step sequence, calling cards, automations, etc. on every single turn and command that has failed, or whatever on your entire session history, and kith, and parlor, and jarvis, and volt, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
Reading 1 (chosen): every failed tool call and turn, and every repeated multi-call sequence, across all of this machine's Claude Code sessions (every project: the lead, builders and pilots here, kith, parlor, jarvis, volt and the rest) becomes Sampo's own input: a recurring miner groups them into classes, files one task per class seen in 2+ sessions, and sends card-able sequences to the card writers, so no session re-learns a failure or repeats a chain by hand. Reading 2 (ruled out): re-run or repair each past failure one by one; the user asked for automations, verbs and cards from the history, and past runs' side effects can't be replayed safely.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo repeats --all-projects --json reports, from fixture transcript folders of two projects with subagent files, the failure classes (tool shape, normalized error, count, sessions, retried, projects), interrupted and API-error turns per project, and the 3-5 call sequences repeated across sessions, with home paths, user names and hosts redacted — verify with `python3 plugin/tests/run.py test_repeats -k AllProjects`
- [x] sampo repeats --all-projects --file files one task per failure class or sequence seen in 2+ sessions, skips a class an open task or a dismissal already covers, sends each sequence of 3+ calls to cardmine as a tool_sequence request, a second run files nothing new, and sampo night runs it — verify with `python3 plugin/tests/run.py test_repeats -k FilesClasses`
## Non-goals
## Approach (options → choice → why)
1. Extend sampo repeats: --all-projects walks every transcript folder (main sessions and subagents) with a byte prefilter (only lines naming tool_use, is_error, API errors or interrupts are parsed), adds failure classes (tool shape | normalized error line, sessions, retried within 2 calls, projects) beside the sequences, and --file turns classes and sequences into tasks and cardmine requests; sampo night runs it; likely outcome: one verb, one nightly job, reuses cost._entries, shape and cardmine. 2. A new sampo mine verb; fails if: a third miner beside repeats and friction, overlapping both. 3. Extend friction --failures to read transcripts; fails if: friction digests Sampo's own events per project, with no sequence model and no cross-project walk. 4. Keep a hand script in the ops folder; fails if: a hand chore outside Sampo, for no other user or repo. Choice 1 (80%): repeats already owns sequences, forge and draft; a one-pass reference miner over 5,769 files (11 GB) shows the shape.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Red tests in plugin/tests/test_repeats.py, classes AllProjects and FilesClasses, over fixture folders: two projects, a subagent file, an is_error Bash result retried, a hook refusal, an interrupted turn, a repeated 3-call chain; a second run idempotent; no home path in any output
2. [x] repeats.py: the all-projects walk (every folder under the transcripts root, subagents included, byte prefilter, newest first under a byte cap) and failure classes beside sequences; error normalization shared with friction._failed
3. [x] --file: one task per class via capture --source discovered keyed by class (deduped against open tasks and dismissals); sequences to cardmine tool_sequence requests (the T-5633 path); a sampo night entry; MASTER.md repeats row
## Resume here
<!-- auto -->
- 2026-11-28T05:49:22Z step 1/3: Red tests in plugin/tests/test_repeats.py, classes AllProjects and FilesClasses, over fixture folders: two projects, a subagent file, an is_error Bash result retried, a hook refusal, an interrupted turn, a repeated 3-call chain; a second run idempotent; no home path in any output
- git: foreman/T-6388; 1 uncommitted: plugin/tests/test_repeats.py
- touched since last checkpoint: plugin/tests/test_repeats.py
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_repeats -k AllProjects` → ✗ exit 1 · run.py: no test matches test_repeats with -k AllProjects [ran] [world c30dcdb9a4] (2026-11-25T12:41:52Z)
- (ac 2) `python3 plugin/tests/run.py test_repeats -k FilesClasses` → ✗ exit 1 · run.py: no test matches test_repeats with -k FilesClasses [ran] [world c30dcdb9a4] (2026-11-25T12:41:52Z)
- (step 1) `python3 plugin/tests/run.py test_repeats -k AllProjects -k FilesClasses` → ✗ exit 1 · Ran 7 tests in 3.1s (2 jobs, 16 at a time; slowest: FilesClasses 1s, AllProjects 0s; cpu 2.0 s) / FAILED (2 classes: test_repeats.FilesClasses, test_repeats.AllProjects) [ran] [tree 3c1fbec76864] [world c30dcdb9a4] (2026-11-28T05:48:20Z)
- (step 1) `python3 plugin/tests/run.py test_repeats -k AllProjects -k FilesClasses` → ✗ exit 1 · Ran 7 tests in 3.1s (2 jobs, 16 at a time; slowest: FilesClasses 1s, AllProjects 0s; cpu 2.0 s) / FAILED (2 classes: test_repeats.FilesClasses, test_repeats.AllProjects) [ran] [tree 724788ea0879] [world c30dcdb9a4] (2026-11-28T05:50:09Z)
- (ac 1) `python3 plugin/tests/run.py test_repeats -k AllProjects 2>&1 | tail -60` → exit 0 · Ran 3 tests in 1.3s (1 jobs, 16 at a time; slowest: AllProjects 0s; cpu 1.1 s) / OK [ran] [tree 5750b84d8a6b] [world c30dcdb9a4] (2026-11-28T05:53:50Z)
- (step 2) `python3 plugin/tests/run.py test_repeats -k AllProjects 2>&1 | tail -60` → exit 0 · Ran 3 tests in 1.3s (1 jobs, 16 at a time; slowest: AllProjects 0s; cpu 1.1 s) / OK [ran] [tree 5750b84d8a6b] [world c30dcdb9a4] (2026-11-28T05:53:50Z)
- (step 2) `python3 plugin/tests/run.py test_repeats -k AllProjects` → exit 0 · Ran 3 tests in 1.2s (1 jobs, 16 at a time; slowest: AllProjects 0s; cpu 1.1 s) / OK [ran] [tree 5750b84d8a6b] [world c30dcdb9a4] (2026-11-28T05:54:14Z)
- (step 3) `python3 plugin/tests/run.py test_repeats -k FilesClasses` → exit 0 · Ran 4 tests in 1.3s (1 jobs, 16 at a time; slowest: FilesClasses 0s; cpu 1.2 s) / OK [ran] [tree 5750b84d8a6b] [world c30dcdb9a4] (2026-11-28T05:54:16Z)
- (ac 1) `python3 plugin/tests/run.py test_repeats -k AllProjects` → exit 0 · Ran 3 tests in 2.0s (1 jobs, 16 at a time; slowest: AllProjects 1s; cpu 1.6 s) / OK [ran] [tree f7abc334f695] [world c30dcdb9a4] (2026-11-28T06:47:58Z)
- (ac 2) `python3 plugin/tests/run.py test_repeats -k FilesClasses` → exit 0 · Ran 4 tests in 2.2s (1 jobs, 16 at a time; slowest: FilesClasses 1s; cpu 1.8 s) / OK [ran] [tree f7abc334f695] [world c30dcdb9a4] (2026-11-28T06:47:58Z)
- (step 1) `python3 plugin/tests/run.py test_repeats -k AllProjects -k FilesClasses` → exit 0 · Ran 7 tests in 2.6s (2 jobs, 16 at a time; slowest: FilesClasses 1s, AllProjects 0s; cpu 2.2 s) / OK [ran] [tree f7abc334f695] [world c30dcdb9a4] (2026-11-28T06:47:58Z)
- (audit self) `resumed from the prior session's uncommitted work; test_repeats AllProjects and FilesClasses green via sampo quiet; test_repeats + test_night + test_cli_ergonomics green (night job list in test_night updated for the new repeats job); test_cli + test_cli_speed + test_rename_cli green; spot-checked subagent fixture and cardmine tool_sequence assertion` → no findings [tree f7abc334f695] (2026-11-28T06:47:58Z)
- (audit self) `resumed from the prior session's uncommitted work; test_repeats AllProjects and FilesClasses green via sampo quiet; test_repeats + test_night + test_cli_ergonomics green (night job list in test_night updated for the new repeats job); test_cli + test_cli_speed + test_rename_cli green; spot-checked subagent fixture and cardmine tool_sequence assertion` → no findings [tree f7abc334f695] (2026-11-28T06:48:32Z)
- (ac 1) `python3 plugin/tests/run.py test_repeats -k AllProjects` → exit 0 · Ran 3 tests in 2.0s (1 jobs, 16 at a time; slowest: AllProjects 0s; cpu 1.5 s) / OK [ran] [tree 70361962b319a4a554da8ed6bd725ab26e27650a] [world c30dcdb9a4] (2026-11-28T06:49:36Z)
- (ac 2) `python3 plugin/tests/run.py test_repeats -k FilesClasses` → exit 0 · Ran 4 tests in 2.2s (1 jobs, 16 at a time; slowest: FilesClasses 1s; cpu 1.8 s) / OK [ran] [tree 70361962b319a4a554da8ed6bd725ab26e27650a] [world c30dcdb9a4] (2026-11-28T06:49:36Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 70361962b319] (2026-11-28T07:43:01Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 57770cff977d] (2026-11-28T07:47:39Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 57770cff977d] (2026-11-28T07:47:40Z)
- (audit edge) `fm audit run (findings deferred to T-7612)` → ok [tree 57770cff977d] (2026-11-28T07:47:40Z)
## Log
- 2026-11-25T12:35:48Z created
- 2026-11-25T12:50:23Z steer: reference run 5,771 transcripts, 11.5 GB, 105 s (one pass, byte prefilter). Rank a sequence only when it holds a Bash or sampo call (its top 14 were Read/Grep/Edit runs, nothing to automate); key a traceback class on its exception line, not 'Traceback'; keep each class's first and last date so a fixed class stops being filed. Filed from this run: evidence-traceback T-6391, lane-no-task T-6392, foreign-runner T-5093, cards-git-grep T-6161, lens-children-tools T-6161, park-fix-titles T-6187, design-lens-shots T-6187, headless-confinement T-6393; held as covered: rewrite ~T-3869, absent-tools ~T-5885, edit-hook-timeout ~T-4343, report-files ~T-5825, task-wait ~T-5230.
- 2026-11-27T12:29:50Z planning pass: scope plugin/lib/sampo/repeats.py, plugin/tests/test_repeats.py
- 2026-11-28T05:45:40Z lane: ~/.claude/foreman.lanes/T-6388 on foreman/T-6388
- 2026-11-28T05:45:42Z focused
- 2026-11-28T05:45:42Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-11-28T05:45:56Z focused
- 2026-11-28T05:53:39Z scope: night.py gets the repeats night job (fm repeats --all-projects --file); cli.py gets its two flags (lease held by T-6692, to apply after)
- 2026-11-28T06:45:01Z scope: plugin/tests/test_night.py gets the new repeats job in its exact night job list (the job the night.py change adds; the test pins the list)
- 2026-11-28T06:48:49Z affected tests waived: a sampo run worker may not run the full sampo check (T-6441): the land's gate run covers this tree; the touched modules passed here (test_repeats, test_night, test_cli_ergonomics, test_cli, test_cli_s
- 2026-11-28T06:48:53Z done
- 2026-11-28T06:49:01Z committed 5f5806559 (6 files)
- 2026-11-28T06:49:29Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T08:02:47Z merged foreman/T-6388 in merge train
- 2026-11-28T08:03:47Z lane removed: ~/.claude/foreman.lanes/T-6388
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6607 [FEATURE M, blocked, 8 steps] Batch: Build on what already exists. Before ma…; Treat the framework itself (its catalog…; After finishing a task, don'…
- T-6599 [FEATURE M, blocked, 8 steps] Batch: **Gate on small models first.** Before …; Treat the smaller local models as a sta…; Treat local-model evaluation…
- T-5584 [FEATURE M, blocked, 5 steps] **Claude gate:** Run no benchmark, eval, or comparison that calls a Claude model until…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_rename_scan.py, plugin/tests/test_repeats.py
## Plan gaps
- failed first: step 1 Red tests in plugin/tests/test_repeats.py, classes AllProjects and FilesClasses, over fixture folde…
## Files touched
- plugin/tests/test_repeats.py
- plugin/lib/sampo/repeats.py
- plugin/lib/sampo/night.py
- plugin/lib/sampo/cli.py
- plugin/tests/test_night.py
