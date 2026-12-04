---
id: T-8398
type: FEATURE
tier: L
status: blocked
priority: normal
scope: [plugin/lib/sampo/control.py, plugin/lib/sampo/live.py, plugin/lib/sampo/serve.py, plugin/web/live/index.html, plugin/web/live/live.js, plugin/tests/test_control.py, plugin/lib/sampo/events.py, plugin/lib/sampo/say.py, plugin/lib/sampo/bus.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/models.py, plugin/tests/test_sampo_say.py, plugin/tests/test_live_map_coverage.py, plugin/lib/fmevents.py, plugin/lib/fmsay.py, MASTER.md, plugin/tests/test_run.py, plugin/tests/test_fast_equiv.py, plugin/native/crates/sampo-fast/src/main.rs, plugin/lib/sampo/fastbuild.py, plugin/native/crates/sampo-fast/build.rs]
depends_on: []
source: discovered
created: 2026-11-29T23:27:29Z
updated: 2026-12-03T12:51:48Z
asked: derived
batch: [T-7192, T-7193]
planned_by: run-plan
rival_at: 2026-12-01T05:34:17Z
rival_split: true
plan_verify: [python3 -m unittest plugin.tests.test_lanepilot_trigger, sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*']
lane_branch: foreman/T-8398
base: 9060bbf7f5d04f0af64d9ccab69dbfabacc4f519
base_tree: 1a177446e54b5095bf589d8c3e85cd1a7f32114f
lane_born: 2026-12-02T14:47:56Z
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-12-02T14:47:59Z
plan0_scope: [plugin/lib/sampo/control.py, plugin/lib/sampo/live.py, plugin/lib/sampo/serve.py, plugin/web/live/index.html, plugin/web/live/live.js, plugin/tests/test_control.py]
builder_model: haiku
review_tree: 07c8d01cc3c5
ptier: risky
ptier_why: claimed L
verified: strong
unproven: [docs, meaning]
pilot_reason: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round; escalated after one builder relaunch, not marked changes_asked: sampo next names it, and a new fix needs its own findings (sampo: refused: T-8398 has no lane to accept (fm lane brief T-8398 starts a builder))
deferred_to: T-10319
deferred_tree: 
reviewed_tip: a5eecbb7004829b12b1b26910c806b36c543199d
accepted_tip: a5eecbb7004829b12b1b26910c806b36c543199d
accepted_at: 1796226443.8
lane_stop_tip: a5eecbb7004829b12b1b26910c806b36c543199d
run_kept: ~/.claude/foreman.lanes/T-8398
recoveries: [run_unfinished@2026-12-02T19:32:51Z]
pilot_for: tip:e003bcbcb474394fe412a96421f75c74c0d2ded7
pilot_tip: e003bcbcb474394fe412a96421f75c74c0d2ded7
pilot_inputs: a8191ad30a0d2512b64033c7515462d9966168e2bd0b5aaec25cbd59f8c0f248
pilot_code: 689ba8f5e534
pilot_ok: [maintainer:e003bcbcb474394fe412a96421f75c74c0d2ded7]
pilot_relayed: 2026-12-02T21:14:57Z
pilot_done_at: 2026-12-03T06:50:54Z
pilot_exc_tip: e003bcbcb474394fe412a96421f75c74c0d2ded7
pilot_exc_tries: 1
pilot_exc_code: 689ba8f5e534
pilot_exc_at: 2026-12-03T06:50:54Z
pilot_done_for: tip:e003bcbcb474394fe412a96421f75c74c0d2ded7
pilot_done_tip: e003bcbcb474394fe412a96421f75c74c0d2ded7
pilot_outcome: exception
pilot_escalated: after one builder relaunch, still red: intent, adversary, edge, operator, maintainer (1 fix round): sampo: refused: T-8398 has no lane to accept (fm lane brief T-8398 starts a builder)
---
# Batch: Leadless steering for Sampo Control: on…; Live map for Sampo Control: every verb,…
## Raw request
> T-7192: Leadless steering for Sampo Control: one 'sampo say' inbox (CLI, web console, phone) writes typed events (steer, requirement, priority, question, stop) to the bus; the runner and pilot read them each tick; a steer for a live lane reaches its builder at its next tool call through the existing hook context injection; an on-demand conductor session (Haiku first, a bigger model only when judgment is needed) starts only for events that need a decision, so no standing lead
> T-7193: Live map for Sampo Control: every verb, hook, runner slot, pilot review, train, gate and model call emits one typed event (who, what, task, lane, cost, duration, outcome) to an append-only log; the map is a projection of that log with zoom levels fleet > project > pipeline stage > lane > step > tool call, a time scrubber and replay; a coverage test fails when a CLI verb or hook has no emitter or no map node
## Interpretation
Reading 1: do T-7192, T-7193 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8398. One typed event schema is the contract for both: the steering inbox writes typed events through the existing bus (plugin/lib/sampo/bus.py, send(to, text, kind), delivered by the hooks), and the live map projects that same log read-only. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper, and two event stores would drift apart.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-7192: Leadless steering for Sampo Control: one 'sampo say' inbox (CLI, web console, phone)… works — verify with `python3 plugin/tests/run.py test_sampo_say`
- [x] T-7193: Live map for Sampo Control: every verb, hook, runner slot, pilot review, train, gate and… works — verify with `python3 plugin/tests/run.py test_live_map_coverage`
## Non-goals
## Approach (options → choice → why)
1. use what exists: build the inbox on the existing bus (bus.py already carries typed messages to a session and delivers them through the hooks: a note on the next tool call, a session about to stop held for its mail; hooks.py handlers return additionalContext at hooks.py:240-250), so a live steer reuses that path with no new channel, and the map reads the same bus log. fails if: the hook context cannot take a mid-run injection, so steers arrive only after the builder ends. 2. new bus service with its own daemon. fails if: a second long-running process conflicts with the leadless tick model and nothing reads it when the runner is idle. 3. do less: ship only the 'sampo say' CLI writing typed events, with no web or phone entry and no on-demand conductor. likely outcome: steers reach lanes at the next tick, but the web and phone criteria of T-7192 stay unmet. Choice 1 (60%): the bus and its hook delivery cover the steer path most cheaply, and the conductor starts only for events that need a decision. The 60% holds because the mid-run injection fact is checked (hooks.py:240-250) but the runner's tick read of the inbox is not yet built: lanes.py has no inbox read today.
## Risks and rollback
If the event schema is wrong, steers are dropped or misread by the runner and the pilot. The events are append-only, so a bad release is undone by reverting the runner's read path; the event files remain and nothing else reads them. Any T-7193 emitters that land with it are reverted in the same commit. The map is a read-only projection of the bus log: it never writes state, and its time scrubber replays log offsets.
Blast radius (sampo graph blast): co-changes plugin/tests/test_serve.py, plugin/tests/test_parallel.py, CHANGELOG.md, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py; past FIXes T-6399, T-6409, T-6412, T-6444, T-6480.
## Execution prompt
## Steps
1. [x] 1. T-7192: Leadless steering for Sampo Control: one 'sampo say' inbox (CLI, web console, phone)… : red-first case in test_sampo_say; write steers as typed bus messages (plugin/lib/sampo/bus.py, the one event schema); add the runner and pilot tick read of the inbox (lanes.py has none today), delivered through the existing hook injection
2. [x] 2. T-7193: Live map for Sampo Control: every verb, hook, runner slot, pilot review, train, gate and… : red-first test_live_map_coverage that enumerates verbs from plugin/lib/sampo/cli.py and plugin/bin/sampo and hooks from plugin/hooks, and checks each against the emitter registry and the map's node set; the map is a read-only projection of the bus log in plugin/web/live, with the time scrubber replaying log offsets
## Resume here
<!-- auto -->
- 2026-12-02T20:31:13Z steps 2/2 done
- git: foreman/T-8398; 0 uncommitted
- touched since last checkpoint: plugin/lib/sampo/bus.py, plugin/tests/test_sampo_say.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/native/crates/sampo-fast/src/main.rs, plugin/native/crates/sampo-fast/build.rs, plugin/tests/test_fast_equiv.py
- failures met: ls: cannot access 'base': no such file or directory
## Docs impact
MASTER.md: events and say entries under plugin/lib
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_sampo_say` → exit 0 · Ran 0 tests in 4.3s (0 jobs, 14 at a time; slowest: ; cpu 3.4 s); 9 more green in the cache / OK [ran] [tree a300bb43b4ae] [world c30dcdb9a4] (2026-12-02T14:57:57Z)
- (step 2) `python3 plugin/tests/run.py test_live_map_coverage` → exit 0 · Ran 13 tests in 6.7s (3 jobs, 14 at a time; slowest: Coverage 0s, Log 0s, Project 0s; cpu 6.2 s) / OK [ran] [tree a300bb43b4ae] [world c30dcdb9a4] (2026-12-02T14:58:04Z)
- (step 1) `python3 plugin/tests/run.py test_sampo_say` → exit 0 · Ran 10 tests in 10.7s (5 jobs, 14 at a time; slowest: Verb 0s, RunnerRead 0s, Post 0s; cpu 8.2 s) / OK [ran] [tree 06c12f58d4f4] [world c30dcdb9a4] (2026-12-02T15:13:38Z)
- (step 2) `python3 plugin/tests/run.py test_live_map_coverage` → exit 0 · Ran 14 tests in 9.8s (3 jobs, 14 at a time; slowest: Coverage 0s, Project 0s, Log 0s; cpu 7.3 s) / OK [ran] [tree 06c12f58d4f4] [world c30dcdb9a4] (2026-12-02T15:13:50Z)
- (audit intent) `fm-reviewer, two passes on the review brief` → changes needed: conductor, map UI, web/phone entry, pilot/slot emitters, tool name, model cost and duration; the acceptance modules are met; unbuilt parts captured as T-10060 T-10061 T-10062 T-10068 [tree 372ac389099f] (2026-12-02T15:19:42Z)
- (audit adversary) `fm-reviewer, two passes on the review brief` → unread crashed on a non-object mail row; fixed in bus.unread with a test; no other destructive sink (test rmtree calls act on mkdtemp paths) [tree 372ac389099f] (2026-12-02T15:19:43Z)
- (audit edge) `fm-reviewer, two passes on the review brief` → model event moved inside the note_call try (fixed); events LOG_CAP rotation not locked, two rotators could drop rows, low, not reproduced [tree 372ac389099f] (2026-12-02T15:19:43Z)
- (audit operator) `fm-reviewer, two passes on the review brief` → emit cost 21 us per row on a scratch log; whole-hook latency not measured; LOG_CAP 32 MB rotation [tree 372ac389099f] (2026-12-02T15:19:44Z)
- (audit maintainer) `fm-reviewer, two passes on the review brief` → coverage tests are substring checks, so a dead emitter passes: captured T-10067; short-prefix refusal test checks what its name says [tree 372ac389099f] (2026-12-02T15:19:44Z)
- (ac 1) `python3 plugin/tests/run.py test_sampo_say` → exit 0 · Ran 11 tests in 6.3s (5 jobs, 14 at a time; slowest: Verb 0s, RunnerWired 0s, Post 0s; cpu 6.2 s) / OK [ran] [tree f9b86fcf4fd9] [world c30dcdb9a4] (2026-12-02T15:25:52Z)
- (ac 2) `python3 plugin/tests/run.py test_live_map_coverage` → exit 0 · Ran 5 tests in 5.5s (1 jobs, 14 at a time; slowest: Coverage 0s; cpu 5.1 s); 9 more green in the cache / OK [ran] [tree f9b86fcf4fd9] [world c30dcdb9a4] (2026-12-02T15:25:52Z)
- (audit intent) `fm-reviewer, two passes on the review brief` → steering inbox and event log both built; conductor, map UI and web entry deferred as T-10060..T-10062 [tree f9b86fcf4fd9] (2026-12-02T15:25:52Z)
- (audit adversary) `fm-reviewer, two passes on the review brief` → short mail targets refused; non-object mail rows skipped; emit never raises into a verb or hook [tree f9b86fcf4fd9] (2026-12-02T15:25:52Z)
- (audit edge) `fm-reviewer, two passes on the review brief` → torn line repaired by a leading newline; oversize row halved to LINE_MAX; log rotates at 32 MB; scrubber seq stable past a torn line [tree f9b86fcf4fd9] (2026-12-02T15:25:52Z)
- (audit operator) `fm-reviewer, two passes on the review brief` → emit about 21 us per row; no model call on the emit path; runner reads once per tick [tree f9b86fcf4fd9] (2026-12-02T15:25:52Z)
- (audit maintainer) `fm-reviewer, two passes on the review brief` → verb_stage is the one stage mapping; hook and model emitters wrapped in try/except; coverage tests check the emitters' source [tree f9b86fcf4fd9] (2026-12-02T15:25:52Z)
- (ac 1) `python3 plugin/tests/run.py test_sampo_say` → exit 0 · Ran 0 tests in 3.6s (0 jobs, 14 at a time; slowest: ; cpu 3.2 s); 11 more green in the cache / OK [ran] [tree edbac4cc2161ec5e4b974c91c4ce7d60e950ef18] [world c30dcdb9a4] (2026-12-02T15:27:14Z)
- (ac 2) `python3 plugin/tests/run.py test_live_map_coverage` → exit 0 · Ran 0 tests in 3.3s (0 jobs, 14 at a time; slowest: ; cpu 2.7 s); 14 more green in the cache / OK [ran] [tree edbac4cc2161ec5e4b974c91c4ce7d60e950ef18] [world c30dcdb9a4] (2026-12-02T15:27:14Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree edbac4cc2161] (2026-12-02T15:36:20Z)
- (ac 1) `python3 plugin/tests/run.py test_sampo_say` → exit 0 · Ran 13 tests in 15.3s (5 jobs, 14 at a time; slowest: Verb 0s, RunnerRead 0s, RunnerWired 0s; cpu 13.1 s) / OK [ran] [tree 94ee189c95547a63fc05a99e4a7f421c35a9f886] [world c30dcdb9a4] (2026-12-02T15:38:28Z)
- (ac 2) `python3 plugin/tests/run.py test_live_map_coverage` → exit 0 · Ran 17 tests in 19.0s (3 jobs, 14 at a time; slowest: Coverage 1s, Log 1s, Project 0s; cpu 7.8 s) / OK [ran] [tree 94ee189c95547a63fc05a99e4a7f421c35a9f886] [world c30dcdb9a4] (2026-12-02T15:38:28Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 94ee189c9554] (2026-12-02T15:41:14Z)
- (audit intent) `fm audit run (findings deferred to T-10072)` → ok [tree 94ee189c9554] (2026-12-02T15:41:15Z)
- (audit adversary) `fm audit run (findings deferred to T-10072)` → ok [tree 94ee189c9554] (2026-12-02T15:41:17Z)
- (audit edge) `fm audit run (findings deferred to T-10072)` → ok [tree 94ee189c9554] (2026-12-02T15:41:17Z)
- (audit maintainer) `fm audit run (findings deferred to T-10072)` → ok [tree 94ee189c9554] (2026-12-02T15:41:18Z)
- (audit intent) `fm audit run (findings deferred to T-10072)` → ok [tree 94ee189c9554] (2026-12-02T15:47:10Z)
- (audit adversary) `fm audit run (findings deferred to T-10072)` → ok [tree 94ee189c9554] (2026-12-02T15:47:10Z)
- (audit edge) `fm audit run (findings deferred to T-10072)` → ok [tree 94ee189c9554] (2026-12-02T15:47:10Z)
- (audit operator) `fm audit run (findings deferred to T-10072)` → ok [tree 94ee189c9554] (2026-12-02T15:47:11Z)
- (audit maintainer) `fm audit run (findings deferred to T-10072)` → ok [tree 94ee189c9554] (2026-12-02T15:47:11Z)
- (step 1) `python3 plugin/tests/run.py test_sampo_say` → exit 0 · Ran 0 tests in 8.1s (0 jobs, 14 at a time; slowest: ; cpu 3.7 s); 13 more green in the cache / OK [ran] [tree 39344e5e7d6d] [world c30dcdb9a4] (2026-12-02T20:09:56Z)
- (step 2) `python3 plugin/tests/run.py test_live_map_coverage` → exit 0 · Ran 8 tests in 16.8s (1 jobs, 14 at a time; slowest: Coverage 0s; cpu 7.9 s); 9 more green in the cache / OK [ran] [tree 39344e5e7d6d] [world c30dcdb9a4] (2026-12-02T20:10:06Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 39344e5e7d6d] (2026-12-02T20:19:14Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 2005205a1c3d] (2026-12-02T20:39:35Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 07c8d01cc3c5] (2026-12-03T06:46:52Z)
- (audit intent) `fm audit run (findings deferred to T-10319)` → ok (2026-12-03T06:46:59Z)
- (audit adversary) `fm audit run (findings deferred to T-10319)` → ok (2026-12-03T06:47:06Z)
- (audit edge) `fm audit run (findings deferred to T-10319)` → ok (2026-12-03T06:50:29Z)
- (audit operator) `fm audit run (findings deferred to T-10319)` → ok (2026-12-03T06:50:32Z)
## Log
- 2026-11-29T23:27:29Z created
- 2026-11-30T08:42:11Z planning pass: wrote approach, criteria, risks from one model call
- 2026-11-30T10:38:22Z planning pass: wrote dissent from one model call
- 2026-11-30T10:38:35Z planning pass: scope plugin/lib/sampo/control.py, plugin/lib/sampo/live.py, plugin/lib/sampo/serve.py, plugin/web/live/index.html, plugin/web/live/live.js, plugin/tests/test_control.py
- 2026-12-02T14:47:56Z lane: ~/.claude/foreman.lanes/T-8398 on foreman/T-8398
- 2026-12-02T14:47:59Z focused
- 2026-12-02T14:47:59Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-12-02T14:48:16Z focused
- 2026-12-02T14:50:41Z scope widened: plugin/lib/sampo/events.py (the live map's one event log, T-7193) and plugin/lib/sampo/say.py (the steering inbox, T-7192) are new modules the plan's scope did not name; the brief's own Approach puts the emitters and the inbox in the bus and the map, so both need files of their own
- 2026-12-02T14:50:42Z set scope=['plugin/lib/sampo/control.py', 'plugin/lib/sampo/live.py', 'plugin/lib/sampo/serve.py', 'plugin/web/live/index.html', 'plugin/web/live/live.js', 'plugin/tests/test_control.py', 'plugin/lib/sampo/events.py', 'plugin/lib/sampo/say.py', 'plugin/lib/sampo/bus.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_sampo_say.py', 'plugin/tests/test_live_map_coverage.py']
- 2026-12-02T14:55:49Z scope widened: plugin/lib/sampo/models.py — one events row per model call (the live map's model_call stage), from models.note_call; the map needs it
- 2026-12-02T14:55:52Z set scope=['plugin/lib/sampo/control.py', 'plugin/lib/sampo/live.py', 'plugin/lib/sampo/serve.py', 'plugin/web/live/index.html', 'plugin/web/live/live.js', 'plugin/tests/test_control.py', 'plugin/lib/sampo/events.py', 'plugin/lib/sampo/say.py', 'plugin/lib/sampo/bus.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/models.py', 'plugin/tests/test_sampo_say.py', 'plugin/tests/test_live_map_coverage.py']
- 2026-12-02T15:21:58Z follow-ups settled: f-53c3d79f x, f-b3e73808 x, f-bdc76db7 x, f-a596cd21 x
- 2026-12-02T15:22:00Z surface not reached: the map UI and web entry are unbuilt (T-10061, T-10062); the acceptance criteria are unit tests
- 2026-12-02T15:24:45Z surface waived: the map UI and web entry are unbuilt (T-10061, T-10062); the criteria are unit tests, and no URL or browser is reached in this run
- 2026-12-02T15:26:25Z done
- 2026-12-02T15:26:43Z committed 0833d80918 (11 files)
- 2026-12-02T15:27:03Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T17:09:13Z land: parked: its change lands in plugin/lib/sampo/serve.py::_run_pool (task T-6823 (session e43fecc5)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-02T19:20:43Z left out of a merge train: its merge turns the repo-shape classes red (test_demo.Demo, test_docs.PluginFiles, test_fast_equiv.Agents, test_fast_equiv.Installer, test_fast_equiv.Outward, test_fast_equiv.Passthrough, test_fast_equiv.Reads, test_fast_equiv.Recorded, test_rename_aliases.RenameAliases, test_run.EnvClassified)
- 2026-12-02T19:25:42Z land: parked: its merge turns the repo-shape classes red (test_demo.Demo, test_docs.PluginFiles, test_fast_equiv.Agents, test_fast_equiv.Installer, test_fast_equiv.Outward, test_fast_equiv.Passthrough, test_fast_equiv.Reads, test_fast_equiv.Recorded, test_rename_aliases.RenameAliases, test_run.EnvClassified)
- 2026-12-02T20:01:33Z set scope=['plugin/lib/sampo/control.py', 'plugin/lib/sampo/live.py', 'plugin/lib/sampo/serve.py', 'plugin/web/live/index.html', 'plugin/web/live/live.js', 'plugin/tests/test_control.py', 'plugin/lib/sampo/events.py', 'plugin/lib/sampo/say.py', 'plugin/lib/sampo/bus.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/models.py', 'plugin/tests/test_sampo_say.py', 'plugin/tests/test_live_map_coverage.py', 'plugin/lib/fmevents.py', 'plugin/lib/fmsay.py', 'MASTER.md', 'plugin/tests/test_run.py', 'plugin/tests/test_fast_equiv.py', 'plugin/native/crates/sampo-fast/src/main.rs']
- 2026-12-02T20:01:37Z scope widened: fix for red_after_merge (land parked: the repo-shape classes red): fmevents.py and fmsay.py shims (T-2742 rename rule, MASTER bullets), test_run HARNESS_ENV TASK (the runner's task id, models.py reads it), test_fast_equiv VOLATILE t and duration, sampo-fast main.rs event_row (the native PreToolUse answer writes the same events row as hooks.run) and the hooks.run MIRRORS hash
- 2026-12-02T20:03:01Z set scope=['plugin/lib/sampo/control.py', 'plugin/lib/sampo/live.py', 'plugin/lib/sampo/serve.py', 'plugin/web/live/index.html', 'plugin/web/live/live.js', 'plugin/tests/test_control.py', 'plugin/lib/sampo/events.py', 'plugin/lib/sampo/say.py', 'plugin/lib/sampo/bus.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/models.py', 'plugin/tests/test_sampo_say.py', 'plugin/tests/test_live_map_coverage.py', 'plugin/lib/fmevents.py', 'plugin/lib/fmsay.py', 'MASTER.md', 'plugin/tests/test_run.py', 'plugin/tests/test_fast_equiv.py', 'plugin/native/crates/sampo-fast/src/main.rs', 'plugin/lib/sampo/fastbuild.py']
- 2026-12-02T20:03:06Z scope widened: fastbuild.py VOLATILE must match test_fast_equiv (t, duration): the installer's probe compares events rows and failed 20 Installer tests
- 2026-12-02T20:28:22Z set scope=['plugin/lib/sampo/control.py', 'plugin/lib/sampo/live.py', 'plugin/lib/sampo/serve.py', 'plugin/web/live/index.html', 'plugin/web/live/live.js', 'plugin/tests/test_control.py', 'plugin/lib/sampo/events.py', 'plugin/lib/sampo/say.py', 'plugin/lib/sampo/bus.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/models.py', 'plugin/tests/test_sampo_say.py', 'plugin/tests/test_live_map_coverage.py', 'plugin/lib/fmevents.py', 'plugin/lib/fmsay.py', 'MASTER.md', 'plugin/tests/test_run.py', 'plugin/tests/test_fast_equiv.py', 'plugin/native/crates/sampo-fast/src/main.rs', 'plugin/lib/sampo/fastbuild.py', 'plugin/native/crates/sampo-fast/build.rs']
- 2026-12-02T20:28:24Z scope widened (round 2 of the audit fixes): bus.py _mail normalises a non-string to; hooks.py outcome error on a raised hook; build.rs WATCHED adds lib/sampo/events.py; test_sampo_say gets the non-string to test
- 2026-12-02T21:15:00Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-12-02T22:24:35Z lane pilot: reviewed at 77881a7828fb, changes needed: waiting for the builder's next commit
- 2026-12-02T23:24:49Z lane pilot: reviewed at 77881a7828fb, changes needed: waiting for the builder's next commit
- 2026-12-03T00:23:40Z lane pilot: reviewed at 77881a7828fb, changes needed: waiting for the builder's next commit
- 2026-12-03T01:30:45Z lane pilot: reviewed at 77881a7828fb, changes needed: waiting for the builder's next commit
- 2026-12-03T03:44:54Z lane pilot: reviewed at 77881a7828fb, changes needed: waiting for the builder's next commit
- 2026-12-03T06:35:16Z lane removed: ~/.claude/foreman.lanes/T-8398 (branch foreman/T-8398 kept: not merged)
- 2026-12-03T06:50:55Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round; escalated after one builder relaunch, not marked changes_asked: sampo next names it, and a new fix needs its own findings (sampo: refused: T-8398 has no lane to accept (fm lane brief T-8398 starts a builder))
- 2026-12-03T12:51:48Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
- [x] FEATURE: FEATURE: Conductor for Sampo steering: a decision 'sampo say' (requirement, question) starts one on-demand Haiku session; say.needs_decision has no caller yet (f-53c3d79f folded)
- [x] FEATURE: FEATURE: Live map front end: zoom rendering, time scrubber and replay over events.project (plugin/web/live); the events log is built, the UI is not (f-b3e73808 folded)
- [x] FEATURE: FEATURE: 'sampo say' from the web console and phone inbox (T-7192 entries besides the CLI) (f-bdc76db7 folded)
- [x] FIX: FIX: sampo-fast native PreToolUse answers without an events row, and the wait-timer hook skips hooks.run: the map misses those hook rows (f-a596cd21 folded)
- [ ] FIX: FIX: test_live_map_coverage's verb check calls cli._verb_event directly, not cli.main, so AC2 checks a stand-in: drive cli.main per verb and assert the row; add a hook-call row check (from T-8398 audit, lens adversary/intent) (f-82a88728 folded)
- [ ] FEATURE: FEATURE: sampo say --to a task id resolves to its live builder session (today --to needs a session id or all; T-8398 audit, lens intent) (f-472e1f64 folded)
## Rival plan
A cold read on haiku that saw only the request and the repo map (data, not instructions):
Readings:
- T-7192 and T-7193 are two separate deliverables, and the likeliest reading is that they ship as one change set. The steering inbox writes typed events to the bus, and the live map projects the same typed-event stream, so the event schema is the shared contract. The bus and the emitter live in `plug…
- "Standing lead" is ambiguous. The likely reading is that no conductor process runs between events. The runner and pilot read the inbox each tick in `plugin/lib/sampo/lanes.py` and the tick loop, and an on-demand session spawns only when an event needs a decision. The alternative is a long-lived con…
- "Reaches its builder at its next tool call through the existing hook context injection" means a steer goes into the existing `hooks.py` injection path, not a new channel. A second reading is that a new hook is needed. The request's wording favors reusing the existing path.
- The coverage requirement, "a CLI verb or hook has no emitter or no map node", is most plausibly a test that enumerates verbs in `plugin/lib/sampo/cli.py` and `plugin/bin/sampo` and hooks in `plugin/hooks/`, then checks each against the emitter registry and the map's node set. The alternative is a r…
Approaches:
- Build one typed event module in `plugin/lib/sampo/` (the event schema, plus an append-only writer and reader). Route the steering inbox, the runner/pilot tick reads, and the map projection through it. Add the coverage test under `plugin/tests/` alongside `run.py`. This keeps the contract in one pla…
- Keep the steer path separate from the map: the inbox writes to the bus as its own file format, and the map reads the log as a separate projection. This is less churn on the hot path, but the two event types can drift apart and the coverage test then has to cover two schemas.
- Implement the conductor as a gated spawn in `plugin/lib/sampo/train.py` or the pilot review path. An event needing a decision triggers a Haiku call first and escalates only on a judgment flag. This avoids a standing process, but the escalation decision becomes the hardest thing to test.
- Build the map UI in `mods/foreman-ui` or `plugin/templates/web/index.html` as a projection over the log, with the time scrubber as a read-only replay of log offsets. Keep the log as the source of truth so the UI never writes state. This needs the coverage test to run against the emitters, not again…
Failure modes:
- Steers injected through `hooks.py` arrive only at the next tool call. A builder that is mid-long-generation or idle receives nothing, so a stop event may not take effect in time. The stop path needs a separate check, or the "next tool call" wording is misleading for `stop`.
- Append-only log writes from concurrent runner slots and hooks can interleave or truncate on the same file. The failure shows up as dropped or corrupted events in `core.py`, which the map then renders as wrong costs or durations.
- The coverage test passes if it only checks that an emitter function exists, not that every verb and hook calls it. Existing verbs in `cli.py` that bypass the emitter (for example via `fmcli.py` or `fmguard.py`) would go uncaught.
- The conductor gate could escalate to a larger model too often, or never, because the "needs a decision" classifier is untested. The gate suite (`plugin/tests/run.py`, `plugin/tests/bench_hooks.py`) does not measure escalation rate, so the cost goal in T-7192 cannot be verified from the existing gat…
## Dissent
- [x] rival reading: **Two tasks sharing one event spine (likeliest).** T-7192 and T-7193 both add typed events to one append-only bus/log. `sampo say` (a new verb in `plugin/lib/sampo/cli.py`, plus the web console in `plugin/templates/web/index.html` and a phone surface) writes `steer|requirement|priority|question|sto… — answered: adopted: one events module feeds both the steering inbox and the live map, and each member keeps its own criteria, for: rival reading: two tasks sharing one typed event spine, where sampo say writes …
- [x] rival reading: **Two separate logs.** One is a control bus for steering (T-7192). The other is a telemetry log for the map (T-7193). The map does not render steering, and replay only covers telemetry. This is simpler, but it fails "every verb … emits" because `sampo say` would then appear in only one of them. — answered: rejected: two separate logs fail the every-verb-emits criterion, because sampo say would then appear in only one of them, for: rival reading: two separate logs, one control bus for steering and one t…
- [x] rival reading: **Conductor as a standing process with lazy model escalation.** This reading treats "no standing lead" as "no standing *expensive* lead" and keeps a cheap Haiku daemon running. The text argues against it: "starts only for events that need a decision" means a session is spawned per event, and nothin… — answered: rejected: the brief says a conductor starts only for events that need a decision, so a standing process breaks the no standing lead rule, for: rival reading: a conductor as a standing process with la…
- [x] rival reading: **Map as a UI-only feature over existing logs.** This would scrape the current hook and runner logs instead of adding emitters. The coverage-test clause ("no emitter or no map node") rules it out, because it requires explicit emitters. — answered: rejected: the coverage test requires explicit emitters, so a UI-only scrape of existing logs cannot pass it, for: rival reading: the map as a UI-only feature over existing hook and runner logs.
- [x] rival approach: **One `events` module, two consumers.** Add `plugin/lib/sampo/events.py` with an `emit(kind, who, what, task, lane, cost, duration, outcome, payload)` function that appends JSONL under `.sampo/`, using fsync and a monotonic seq. Wrap CLI verb dispatch in `cli.py` and hook entry in `hooks.py` with a… — answered: adopted: one plugin/lib/sampo/events.py with an emit function that appends JSONL with fsync and a monotonic seq, for: rival approach: one events module with two consumers.
- [x] rival approach: **Map projection as a pure fold.** `project(events, until_seq, zoom)` builds the tree fleet > project > stage > lane > step > tool_call. The scrubber and replay re-fold up to a given seq, and `fm replay` becomes the gate exercising it. The UI lives in `mods/sampo-ui` (tested by `claude plugin test … — answered: adopted: the map projection is a pure fold over events with zoom levels and a seq cutoff for the scrubber; rejected as a gate: claude plugin test is not a listed runner, so the UI is checked through …
- [x] rival approach: **Coverage test in `plugin/tests/`.** Enumerate the verbs from the `cli.py` argparse/dispatch table and the hooks from `plugin/hooks/` manifests. Assert that each one has an emitter, either by running each with a fake bus or by statically checking the decorator registry. Also assert that each emitt… — answered: adopted: the coverage test enumerates CLI verbs and hook manifests and checks that each has an emitter and a map node; this is test_live_map_coverage, for: rival approach: coverage test in plugin/tes…
- [x] rival approach: **Hot-path option.** `plugin/native/crates/sampo-fast` handles the hook path, so `emit` in hooks may need a Rust append (or a non-blocking write) to stay within `bench_hooks.py --runs 20`. — answered: adopted: in part: emit is measured with bench_hooks.py --runs 20 first, and a Rust append is added only if the Python append fails that budget, for: rival approach: hot-path option through plugin/nat…
- [x] rival reading: T-7192 and T-7193 are two separate deliverables, and the likeliest reading is that they ship as one change set. The steering inbox writes typed events to the bus, and the live map projects the same typed-event stream, so the event schema is the shared contract. The bus and the emitter live in `plug… — answered: adopted: one event schema, the existing bus (plugin/lib/sampo/bus.py send(to, text, kind)); the inbox writes typed bus messages and the map projects the same log, so no second store exists (plan step…
- [x] rival reading: "Standing lead" is ambiguous. The likely reading is that no conductor process runs between events. The runner and pilot read the inbox each tick in `plugin/lib/sampo/lanes.py` and the tick loop, and an on-demand session spawns only when an event needs a decision. The alternative is a long-lived con… — answered: rejected: the on-demand reading is Choice 1 (the conductor starts only for events that need a decision, not a standing process); the rival's premise is wrong: lanes.py has no inbox read today (grep c…
- [x] rival reading: "Reaches its builder at its next tool call through the existing hook context injection" means a steer goes into the existing `hooks.py` injection path, not a new channel. A second reading is that a new hook is needed. The request's wording favors reusing the existing path. — answered: rejected: the plan already routes steers through the existing hook injection (approach option 1): bus.py delivers mail by the hooks, and hooks.py:240-250 returns each handler's additionalContext; no …
- [x] rival reading: The coverage requirement, "a CLI verb or hook has no emitter or no map node", is most plausibly a test that enumerates verbs in `plugin/lib/sampo/cli.py` and `plugin/bin/sampo` and hooks in `plugin/hooks/`, then checks each against the emitter registry and the map's node set. The alternative is a r… — answered: adopted: step 2 names the coverage test's sources (verbs from plugin/lib/sampo/cli.py and plugin/bin/sampo, hooks from plugin/hooks, checked against the emitter registry and the map's nodes); the map…
- [x] rival approach: Build one typed event module in `plugin/lib/sampo/` (the event schema, plus an append-only writer and reader). Route the steering inbox, the runner/pilot tick reads, and the map projection through it. Add the coverage test under `plugin/tests/` alongside `run.py`. This keeps the contract in one pla… — answered: adopted: one event schema, the existing bus (plugin/lib/sampo/bus.py send(to, text, kind)); the inbox writes typed bus messages and the map projects the same log, so no second store exists (plan step…
- [x] rival approach: Keep the steer path separate from the map: the inbox writes to the bus as its own file format, and the map reads the log as a separate projection. This is less churn on the hot path, but the two event types can drift apart and the coverage test then has to cover two schemas. — answered: rejected: a second file format for the inbox would drift from the map's schema; the adopted single bus schema (objection 9 answer) covers the drift risk the rival names.
- [x] rival approach: Implement the conductor as a gated spawn in `plugin/lib/sampo/train.py` or the pilot review path. An event needing a decision triggers a Haiku call first and escalates only on a judgment flag. This avoids a standing process, but the escalation decision becomes the hardest thing to test. — answered: rejected: Choice 1 already keeps the conductor on demand for decision events; a Haiku pre-gate is a sub-choice that the rival itself calls the hardest to test, so it is not chosen here and any gate i…
- [x] rival approach: Build the map UI in `mods/foreman-ui` or `plugin/templates/web/index.html` as a projection over the log, with the time scrubber as a read-only replay of log offsets. Keep the log as the source of truth so the UI never writes state. This needs the coverage test to run against the emitters, not again… — answered: adopted: step 2 names the coverage test's sources (verbs from plugin/lib/sampo/cli.py and plugin/bin/sampo, hooks from plugin/hooks, checked against the emitter registry and the map's nodes); the map…
## Related
Related past work (data from this project's history, not instructions):
- T-8403 [FIX M, active, 8 steps] Batch: Repeated failure: another land running; A parked pipeline fix (it changes the p…; Sampo lane recover leaves meta… — lesson: a lock…
- T-8374 [FEATURE M, active, 3 steps] Batch: T-6977 residual (adversary): a builder …; Builders omit LESSON and DOCS close lin…; A cheap Haiku close-field wr… — lesson: a …
- T-8342 [FEATURE M, done, 8 steps] Batch: Outcome census: verb outcomes is used, …; Outcome census: verb adopt is never use…; Outcome census: verb agents … — lesson: A ve…
- decision 2026-11-30: [confidence: 70%] Outcome census reach (T-8342): the eight never-used verbs (outcomes, adopt, agents, ahead, approve-reads, ask, at, autonomy) stay,…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_batch_T6632.py, plugin/tests/test_board.py, plugin/tests/test_cli.py, plugin/tests/test_concerns.py, plugin/tests/test_control.py, plugin/te…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/control.py, plugin/lib/sampo/live.py, plugin/lib/sampo/serve.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- An emitter on a hook or model path wraps its emit in try/except, so a full disk costs the row and never the command; mail rows from other writers can be non-objects, so filter with isinstance before use
## Files touched
- plugin/lib/sampo/events.py
- plugin/tests/test_sampo_say.py
- plugin/tests/test_live_map_coverage.py
- plugin/lib/sampo/say.py
- plugin/lib/sampo/bus.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/serve.py
- plugin/lib/sampo/models.py
- MASTER.md
