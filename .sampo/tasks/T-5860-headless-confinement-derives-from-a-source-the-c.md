---
id: T-5860
type: SECURITY
tier: M
status: active
priority: urgent
scope: [plugin/lib/fmguard.py, plugin/lib/sampo/core.py, plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_guard.py, plugin/tests/test_pilotsig.py, docs/map/files-lib-2.md]
depends_on: []
source: discovered
created: 2026-11-22T14:35:15Z
updated: 2026-12-03T13:17:19Z
asked: derived
builder_model: haiku
base: 2b73589b7ccded85c4ea91da2528b7c7fd872afa
base_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
predict_minutes: 32
predict_attempts: 1
plan0_at: 2026-11-22T15:15:50Z
plan0_scope: []
pilot_for: tip:fd3418502bed3c58395d1d58a2d3c32a10f6246a
review_tree: 6330be9f8cf2
changes_asked: lane-pilot
changes_asked_at: 2026-11-29T19:58:24Z
changes_asked_tree: 6330be9f8cf2
inferred_deps: [T-5831]
inferred_why: T-5831: named in its request
plan_verify: [python3 plugin/tests/test_guard.py, python3 plugin/tests/test_pilotsig.py]
lane_branch: worktree-wf_ad56f92a-023-101
run_kept: ~/.claude/foreman.lanes/T-5860
pilot_started: 1795967002
resolves: [uncommitted@2026-11-29T15:43:23Z, uncommitted@2026-11-29T15:45:16Z]
resolve_causes: [no-commit, no-commit]
resolve_reported: cap
pilot_tip: fd3418502bed3c58395d1d58a2d3c32a10f6246a
pilot_inputs: d2859716e6b21f75213f382c8c07fa1d6e17cf3c32d11bf64c3dc7b36dd77e67
pilot_code: 726a5b58a5c8
pilot_ok: [intent:fd3418502bed3c58395d1d58a2d3c32a10f6246a, edge:fd3418502bed3c58395d1d58a2d3c32a10f6246a, maintainer:fd3418502bed3c58395d1d58a2d3c32a10f6246a]
pilot_reason: 
deferred_to: T-8574
deferred_tree: 6330be9f8cf2
reviewed_tip: c3ec988d64df08fe9fe4ddfe546c35f7c96368d3
ptier: risky
ptier_why: SECURITY
accepted_tip: c3ec988d64df08fe9fe4ddfe546c35f7c96368d3
accepted_at: 1796303839.2
pilot_done_at: 2026-11-30T04:26:52Z
pilot_exc_tip: fd3418502bed3c58395d1d58a2d3c32a10f6246a
pilot_exc_tries: 1
pilot_exc_code: 726a5b58a5c8
pilot_exc_at: 2026-11-30T04:26:52Z
pilot_done_for: tip:fd3418502bed3c58395d1d58a2d3c32a10f6246a
pilot_done_tip: fd3418502bed3c58395d1d58a2d3c32a10f6246a
pilot_outcome: accepted
resume_why: the land parked the lane: red_after_merge; its andon: # ANDON: fix round 1 could not edit plugin/lib/sampo/core.py (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane)
parked_tip: fd3418502bed3c58395d1d58a2d3c32a10f6246a
parked_for: T-9487
builder: 2026-12-03T05:14:24Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/wf_ad56f92a-023-101
lane_started: 2026-12-03T07:55:35Z
dead_ask_said: 1006fcaaad2f897479e4698f23e1b2d8a7bb34e8
---
# Headless confinement derives from a source the confined process cannot drop (a…
## Raw request
> Headless confinement derives from a source the confined process cannot drop (a pilot-written state file keyed by process ancestry) instead of the FOREMAN_PILOT_HEADLESS env marker, which a guard can only approximate (T-5831 review: arithmetic, printf -v, glob, interpreter forms)
## Interpretation
Reading 1 (chosen): every Sampo process started under the pilot's headless claude is confined as a builder, derived from facts that process cannot drop (its session id and ancestry, matched to the claude pid and start time the pilot records on the brief), so unsetting FOREMAN_PILOT_HEADLESS no longer lifts confinement; and the headless claude can only run the tools a resolver needs. Reading 2 (ruled out): only harden the guard's text rules further (T-5831 does that); each review round finds more shell forms, so it can't be the source of truth.
## Assumptions (confidence)
pilotsig._headless starts claude with start_new_session=True, so the claude's pid is the session id of every descendant, which reparenting (double fork, nohup, disown) does not change; only an explicit setsid, which fmguard already refuses before sampo, makes a new session (high). Linux /proc/<pid>/stat gives session id, ppid and start time (high). claude -p honours --allowedTools patterns like Bash(git merge:*) and --disallowedTools, and checks each part of a compound command (medium: verify with claude --help in the build, never by a live Claude run).
## Acceptance criteria
- [ ] 1. core.headless_pilot() is True for a process whose session id (or an ancestor pid) equals a live claude_pid recorded on an open brief with a matching start time, even with FOREMAN_PILOT_HEADLESS unset (test with a fake brief recording the test process's own sid and start time) :: python3 plugin/tests/run.py test_pilotsig -k Confined. 2. A recorded pid whose start time differs (pid reused), or a brief with no claude_pid, does not confine; a dead pid is ignored :: same. 3. pilotsig records claude_start next to claude_pid and clears both when the run ends :: same. 4. The headless argv no longer passes --allowedTools Bash bare: it allows Read, Edit, Write, Grep, Glob and Bash patterns for git (merge, add, commit, status, diff, log, checkout, rev-parse, merge-tree), the project test runner and sampo task evidence/log/prove, and passes --disallowedTools for sampo lane, sampo task finish/done/set, sampo ship, sampo pause and git push :: python3 plugin/tests/run.py test_pilotsig -k Argv. 5. Off Linux (no /proc) the check falls back to the env marker, documented in docs/map and the code — verify with `test_docs.`
## Non-goals
No OS sandbox (bubblewrap, seccomp) here; no change to the subagent-builder confinement path; no live Claude run in tests; the T-5831 guard rules stay as a second layer.
## Approach (options → choice → why)
1. Session-id and ancestry match against the claude pid and start time recorded on the brief (claude_pid is already recorded by _note_claude). Likely outcome: every descendant matches, since reparenting keeps the session id; failure mode: an explicit setsid makes a new session (fmguard refuses setsid before sampo) and macOS has no /proc (falls back to the env marker). 2. A systemd-run --user scope per resolver, checked through /proc/self/cgroup. Likely outcome: robust on systemd Linux; failure mode: absent off systemd, and a user can move its own processes between its cgroups. 3. Narrow the headless claude's tools with --allowedTools/--disallowedTools patterns. Likely outcome: most escape forms can't run at all; failure mode: too narrow a list makes resolvers fail visibly (park stays), too wide leaves holes. 4. A one-time token on an inherited fd. Likely outcome: little gain; failure mode: any child inherits or closes it. 5) do less: only option 3 (narrow tools), keeping the env marker as the confinement source. Likely outcome: most of the gain for a few lines; failure mode: an allowed command (the test runner, git hooks) can still start sampo without the marker. Choice 1+3 (80%): option 1 is a source the process can't drop short of setsid, option 3 removes most of the surface, both work wherever claude -p runs, and the env marker stays as the portable fallback.
## Risks and rollback
A false confinement of the lead session would refuse its own lane verbs: the match needs both pid and start time and an open brief's live claude, so a lead session never matches. Too narrow an allowlist makes resolvers fail: their outcome is visible in pilot.log and the park stays, so nothing lands wrongly. Rollback: revert the commit; the env marker path is unchanged.
Blast radius (sampo graph blast): co-changes plugin/tests/test_guard_sampo.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py, plugin/lib/sampo/hooks.py, plugin/tests/test_lanepilot_trigger.py; past FIXes T-3538, T-5899, T-6188, T-6239, T-6496.
## Execution prompt
## Steps
1. [x] Red tests: test_pilotsig Confined (sid match, ancestor match, reused pid, no claude_pid, env unset) and Argv (allow and deny lists). 2. core: headless_pilot() = env marker or _pilot_ancestry(): read /proc/self/stat session id and walk ppid to 1 (bounded at 64 hops), match against open briefs' claude_pid + claude_start; cache per process. 3. pilotsig._note_claude records claude_start (from /proc/<pid>/stat field 22) and clears it; _headless builds the narrowed argv. 4. docs/map entry and code comment for the macOS fallback; CHANGELOG line. 5. Run test_pilotsig, test_guard_sampo, test_hooks -k confine, test_left_out, test_docs.
## Resume here
<!-- auto -->
- 2026-11-29T15:56:27Z steps 1/1 done
- git: foreman/T-5860; 3 uncommitted: plugin/lib/sampo/core.py, plugin/lib/sampo/pilotsig.py, plugin/tests/test_pilotsig.py
- touched since last checkpoint: plugin/tests/test_pilotsig.py
- failures met: python0: can't open file 'run.py': [errno 0] no such file or directory; t-0: evidence recorded (✗ exit 0 · ran 0 tests in 0.0s (0 jobs, 0 at a time; slowest: scr…
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_pilotsig` → exit 0 · Ran 0 tests in 4.5s (0 jobs, 16 at a time; slowest: ; cpu 3.6 s); 14 more green in the cache / OK [ran] [tree 5609cd9afbda] [world c30dcdb9a4] [rewound] (2026-11-22T15:21:45Z)
- (step 5) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 27 tests in 17.4s (8 jobs, 16 at a time; slowest: DocsProof 3s, TaskLifecycle 1s, BoardClose 1s; cpu 16.3 s); 103 more green in the cache / OK [ran] [tree 5609cd9afbda] [world c30dcdb9a4] (2026-11-22T15:22:04Z)
- (step 2) `python3 plugin/tests/run.py test_pilotsig -k Confined` → exit 0 · Ran 12 tests in 1.4s (1 jobs, 16 at a time; slowest: Confined 1s; cpu 1.2 s) / OK [ran] [tree 5609cd9afbda] [world c30dcdb9a4] (2026-11-22T15:22:09Z)
- (step 3) `python3 plugin/tests/run.py test_pilotsig -k Argv` → exit 0 · Ran 2 tests in 1.0s (1 jobs, 16 at a time; slowest: Argv 0s; cpu 0.8 s) / OK [ran] [tree 5609cd9afbda] [world c30dcdb9a4] (2026-11-22T15:22:11Z)
- (audit intent) `builder: test_pilotsig -k Confined and -k Argv OK; test_lanepilot_trigger test_guard_sampo test_builder OK; test_left_out test_docs, EnvClassified OK` → pass: confinement from session id/ancestry matched to the recorded claude pid and start time, marker unset or not; resolver tools narrowed [tree 5609cd9afbda] (2026-11-22T15:29:19Z)
- (audit adversary) `sonnet fm-reviewer + automated security review` → pass with follow-ups: no fail-open reachable from the allowed Bash patterns; code run through the allowed test runner can still call Sampo verbs (T-5870 makes those verbs refuse under the pilot); note-claude fail-closed and session kill in T-5870 [tree 5609cd9afbda] (2026-11-22T15:29:19Z)
- (audit edge) `checked pid reuse, missing claude_pid/claude_start, dead pid, closed brief, cyclic table, no /proc` → pass: none confine falsely; no /proc falls back to the marker [tree 5609cd9afbda] (2026-11-22T15:29:20Z)
- (audit operator) `multiplied the ancestry scan per PreToolUse` → pass with follow-up: load_briefs per call without the marker is the cost active_brief_fast avoids; T-5869 reads the open index instead [tree 5609cd9afbda] (2026-11-22T15:29:20Z)
- (audit maintainer) `read headless_pilot, _pilot_ancestry, ALLOWED_TOOLS` → pass with follow-up: hard-coded run.py pattern only fits this repo; T-5871 derives it from the project [tree 5609cd9afbda] (2026-11-22T15:29:21Z)
- (step 1) `python3 plugin/tests/run.py test_pilotsig -k Confined` → exit 0 · Ran 12 tests in 3.0s (1 jobs, 16 at a time; slowest: Confined 2s; cpu 2.3 s) / OK [ran] [tree c47f881c2c51] [world c30dcdb9a4] (2026-11-29T14:45:45Z)
- (step 1) `python3 plugin/tests/run.py test_pilotsig -k Argv` → exit 0 · Ran 2 tests in 1.8s (1 jobs, 16 at a time; slowest: Argv 0s; cpu 1.5 s) / OK [ran] [tree c47f881c2c51] [world c30dcdb9a4] (2026-11-29T14:45:48Z)
- (step 1) `python3 plugin/tests/run.py test_pilotsig -k HeadlessEdit -k Argv -k Confined` → exit 0 · Ran 36 tests in 23.1s (24 jobs, 16 at a time; slowest: HeadlessEdit.test_no_lane_named_refuses_every_write_even_inside_the_lane 10s, Confined 3s, HeadlessEdit.test_the_run_is_confined_from_a_nested_git_repo_it_made_under_the_lane 3s; cpu 16.2 s; waited 11 s of 23 s wall for a slot (49%), 132 s summed over jobs) / OK [ran] [tree 193478ee0408] [world c30dcdb9a4] (2026-11-29T14:48:24Z)
- (step 1) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 87 tests in 49.7s (40 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 11s, DocsImpactResolve 4s, DocsProof 4s; cpu 42.7 s; waited 15 s of 50 s wall for a slot (29%), 184 s summed over jobs; left free slots to others: a priority run 2 s of 50 s wall); 68 more green in the cache / OK [ran] [tree 193478ee0408] [world c30dcdb9a4] (2026-11-29T14:49:15Z)
- (step 1) `python3 plugin/tests/run.py test_pilotsig -k Confined` → exit 0 · Ran 12 tests in 3.1s (1 jobs, 16 at a time; slowest: Confined 2s; cpu 2.2 s) / OK [ran] [tree 38b356e1a013] [world c30dcdb9a4] (2026-11-29T15:05:24Z)
- (step 1) `python3 plugin/tests/run.py test_pilotsig -k Argv` → exit 0 · Ran 3 tests in 2.0s (1 jobs, 16 at a time; slowest: Argv 1s; cpu 1.5 s) / OK [ran] [tree 38b356e1a013] [world c30dcdb9a4] (2026-11-29T15:05:27Z)
- (step 1) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 29 tests in 33.8s (10 jobs, 16 at a time; slowest: DocsProof 3s, TaskLifecycle 1s, BoardClose 1s; cpu 19.7 s; waited 16 s of 34 s wall for a slot (48%), 74 s summed over jobs; left free slots to others: a priority run 2 s of 34 s wall); 126 more green in the cache / OK [ran] [tree 38b356e1a013] [world c30dcdb9a4] (2026-11-29T15:06:01Z)
- (step 1) `python3 plugin/tests/run.py test_pilotsig -k Confined` → exit 0 · Ran 12 tests in 2.9s (1 jobs, 16 at a time; slowest: Confined 1s; cpu 2.3 s) / OK [ran] [tree daf6d5d8a5fd] [world c30dcdb9a4] (2026-11-29T15:28:53Z)
- (step 1) `python3 plugin/tests/run.py test_pilotsig -k Argv` → exit 0 · Ran 3 tests in 1.9s (1 jobs, 16 at a time; slowest: Argv 1s; cpu 1.6 s) / OK [ran] [tree daf6d5d8a5fd] [world c30dcdb9a4] (2026-11-29T15:28:56Z)
- (step 1) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 145 tests in 81.2s (48 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 10s, DocsProof 3s, Site 2s; cpu 47.1 s; waited 61 s of 81 s wall for a slot (75%), 407 s summed over jobs); 10 more green in the cache / OK [ran] [tree daf6d5d8a5fd] [world c30dcdb9a4] (2026-11-29T15:30:18Z)
- (step 1) `python3 plugin/tests/run.py test_pilotsig` → exit 0 · Ran 23 tests in 32.7s (23 jobs, 16 at a time; slowest: HeadlessEdit.test_no_lane_named_refuses_every_write_even_inside_the_lane 7s, HeadlessEdit.test_the_run_is_confined_from_the_trunk_checkout_as_its_cwd 1s, HeadlessEdit.test_the_run_is_confined_from_a_nested_git_repo_it_made_under_the_lane 1s; cpu 33.0 s; waited 14 s of 33 s wall for a slot (43%), 130 s summed over jobs); 47 more green in the cache / OK [ran] [tree daf6d5d8a5fd] [world c30dcdb9a4] (2026-11-29T15:30:55Z)
- (step 1) `python3 plugin/tests/run.py test_guard` → ✗ exit 1 · Ran 919 tests in 144.7s (311 jobs, 16 at a time; slowest: ScriptReadSpeed 27s, OptionInventory 25s, Oracle.test_the_allow_corpus_agrees 16s; cpu 459.3 s; waited 112 s of 145 s wall for a slot (77%), 1309 s summed over jobs) / FAILED (2 classes: test_guard.PluginChanges, test_guard.DataPythonAfter) [ran] [tree daf6d5d8a5fd] [world c30dcdb9a4] (2026-11-29T15:33:21Z)
- (step 1) `python3 plugin/tests/run.py test_pilotsig` → exit 0 · Ran 70 tests in 32.3s (31 jobs, 16 at a time; slowest: HeadlessEdit.test_no_lane_named_refuses_every_write_even_inside_the_lane 7s, StallRoot 3s, HeadlessEdit.test_the_run_is_confined_from_a_nested_git_repo_it_made_under_the_lane 2s; cpu 40.9 s; waited 11 s of 32 s wall for a slot (35%), 77 s summed over jobs) / OK [ran] [tree 1496d3ea5bb5] [world c30dcdb9a4] (2026-11-29T15:42:22Z)
- (step 1) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 99 tests in 47.0s (28 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 12s, DocsProof 6s, DocsImpactResolve 5s; cpu 44.9 s; waited 15 s of 47 s wall for a slot (31%), 119 s summed over jobs); 56 more green in the cache / OK [ran] [tree 1496d3ea5bb5] [world c30dcdb9a4] (2026-11-29T15:43:11Z)
- (step 1) `python3 plugin/tests/run.py test_pilotsig` → exit 0 · Ran 35 tests in 37.7s (24 jobs, 16 at a time; slowest: HeadlessEdit.test_no_lane_named_refuses_every_write_even_inside_the_lane 8s, HeadlessEdit.test_the_run_is_confined_from_a_nested_git_repo_it_made_under_the_lane 2s, Confined 2s; cpu 35.1 s; waited 17 s of 38 s wall for a slot (44%), 183 s summed over jobs); 35 more green in the cache / OK [ran] [tree 2f75bc8f46a8] [world c30dcdb9a4] (2026-11-29T15:46:20Z)
- (step 1) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 89 tests in 49.1s (41 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 16s, DocsImpactResolve 3s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 3s; cpu 47.8 s; waited 27 s of 49 s wall for a slot (54%), 308 s summed over jobs); 66 more green in the cache / OK [ran] [tree 2f75bc8f46a8] [world c30dcdb9a4] (2026-11-29T15:47:10Z)
- (step 1) `python3 plugin/tests/run.py test_pilotsig` → exit 0 · Ran 72 tests in 26.6s (31 jobs, 16 at a time; slowest: HeadlessEdit.test_no_lane_named_refuses_every_write_even_inside_the_lane 6s, StallRoot 2s, Confined 2s; cpu 38.0 s; waited 6 s of 27 s wall for a slot (23%), 61 s summed over jobs) / OK [ran] [tree f29ffc324d88] [world c30dcdb9a4] (2026-11-29T15:53:32Z)
- (step 1) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 99 tests in 19.0s (39 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 6s, DocsProof 3s, Site 2s; cpu 35.1 s); 56 more green in the cache / OK [ran] [tree f29ffc324d88] [world c30dcdb9a4] (2026-11-29T15:53:52Z)
- (step 1) `python3 plugin/tests/run.py test_pilotsig` → exit 0 · Ran 73 tests in 41.8s (31 jobs, 16 at a time; slowest: HeadlessEdit.test_no_lane_named_refuses_every_write_even_inside_the_lane 7s, StallRoot 3s, Confined 2s; cpu 40.3 s; waited 19 s of 42 s wall for a slot (46%), 164 s summed over jobs) / OK [ran] [tree 74e9b76a3c88] [world c30dcdb9a4] (2026-11-29T16:00:04Z)
- (step 1) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 90 tests in 39.7s (26 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 8s, DocsProof 3s, DocsImpactResolve 3s; cpu 41.4 s; waited 10 s of 40 s wall for a slot (25%), 96 s summed over jobs); 65 more green in the cache / OK [ran] [tree 74e9b76a3c88] [world c30dcdb9a4] (2026-11-29T16:00:46Z)
- (audit intent) `fm audit run (findings deferred to T-8144)` → ok [tree 73f0f62280fb] (2026-11-29T18:21:58Z)
- (audit adversary) `fm audit run (findings deferred to T-8144)` → ok [tree 73f0f62280fb] (2026-11-29T18:22:00Z)
- (audit edge) `fm audit run (findings deferred to T-8144)` → ok [tree 73f0f62280fb] (2026-11-29T18:22:01Z)
- (audit operator) `fm audit run (findings deferred to T-8144)` → ok [tree 73f0f62280fb] (2026-11-29T18:22:01Z)
- (audit maintainer) `fm audit run (findings deferred to T-8144)` → ok [tree 73f0f62280fb] (2026-11-29T18:22:02Z)
- (step 1) `python3 plugin/tests/run.py test_pilotsig -k Confined -k Argv` → exit 0 · Ran 22 tests in 6.5s (2 jobs, 16 at a time; slowest: Confined 2s, Argv 1s; cpu 3.3 s) / OK [ran] [tree d0d673ce747f] [world c30dcdb9a4] (2026-11-29T19:40:21Z)
- (step 1) `python3 plugin/tests/run.py test_pilotsig test_docs` → exit 0 · Ran 110 tests in 42.6s (46 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 8s, HeadlessEdit.test_no_lane_named_refuses_every_write_even_inside_the_lane 6s, DocsImpactResolve 3s; cpu 56.8 s; waited 18 s of 43 s wall for a slot (42%), 162 s summed over jobs); 122 more green in the cache / OK [ran] [tree 11f1f1415c0c] [world c30dcdb9a4] (2026-11-29T19:43:39Z)
- (step 1) `python3 plugin/tests/run.py test_pilotsig test_docs test_bus` → exit 0 · Ran 198 tests in 52.9s (113 jobs, 16 at a time; slowest: HeadlessEdit.test_no_lane_named_refuses_every_write_even_inside_the_lane 8s, Fences.test_a_panel_that_quits_or_hangs_never_passes 8s, Watch 5s; cpu 111.3 s; waited 18 s of 53 s wall for a slot (35%), 130 s summed over jobs); 132 more green in the cache / OK [ran] [tree 6330be9f8cf2] [world c30dcdb9a4] (2026-11-29T19:51:09Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 6330be9f8cf2] (2026-11-29T20:09:40Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 6330be9f8cf2] (2026-11-29T20:09:41Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 6330be9f8cf2] (2026-11-29T20:09:41Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 6330be9f8cf2] (2026-11-30T04:30:44Z)
- (audit adversary) `fm audit run (findings deferred to T-8574)` → ok [tree 6330be9f8cf2] (2026-11-30T04:30:45Z)
- (audit edge) `fm audit run (findings deferred to T-8574)` → ok [tree 6330be9f8cf2] (2026-11-30T04:30:46Z)
- (audit operator) `fm audit run (findings deferred to T-8574)` → ok [tree 6330be9f8cf2] (2026-11-30T04:30:47Z)
- (audit maintainer) `fm audit run (findings deferred to T-8574)` → ok [tree 6330be9f8cf2] (2026-11-30T04:30:47Z)
- (ac 1) `test_docs.` → ✗ exit 127 (never ran: command not found) · bash: line 1: test_docs.: command not found [ran] [world c30dcdb9a4] (2026-12-03T05:13:56Z)
- (audit intent) `builder self-review at tip c3ec988d64; lead check: trunk merged, criteria 1-4 re-run in the lane (Confined, Argv), criterion 5 map line present` → test_pilotsig -k Confined 18 OK, -k Argv 8 OK, whole test_pilotsig 86 OK; two red WIP tests finished with core._pilot_ancestry cwd fallback and pilotsig._lane_tools comma/paren rejection [tree 14cdb8cc3b6f] (2026-12-03T13:17:12Z)
- (audit adversary) `builder self-review at tip c3ec988d64; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read the full lib diff (core ancestry/_pilot_facts, pilotsig allow/deny lists, bus lease --force refusal, _note_claude recording): no fail-open added, deleted-cwd and comma-in-path holes closed; residual orphan+setsid escape documented and tracked (T-8060) [tree 14cdb8cc3b6f] (2026-12-03T13:17:12Z)
- (audit edge) `builder self-review at tip c3ec988d64; lead check: trunk merged, criteria and repo-shape re-run in the lane` → deleted cwd, comma/paren/newline lane path, reused pid, no claude_start, dead pid, cycle in table, no /proc all covered by test_pilotsig (86 OK) [tree 14cdb8cc3b6f] (2026-12-03T13:17:12Z)
## Log
- 2026-11-22T14:35:15Z created
- 2026-11-22T14:48:12Z also (automated security review of landed T-5766): pilotsig's headless resolver runs claude -p with --permission-mode acceptEdits --allowedTools Bash, confined only by Sampo's hooks via the env marker; the stronger fix here should also narrow its tools (git merge/add/commit, the test runner, Edit, Read) or run it in a sandbox (bubblewrap/landlock: lane read-write, rest read-only, no network)
- 2026-11-22T15:13:42Z set priority=urgent
- 2026-11-22T15:15:11Z planned: it has criteria and steps
- 2026-11-22T15:15:36Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5860.builder.md
- 2026-11-22T15:15:50Z focused
- 2026-11-22T15:15:50Z predicted from its closes: 32 min, 1 attempt(s)
- 2026-11-22T15:22:23Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T16:05:32Z left out of a merge train: its merge turns the repo-shape classes red (test_fast_equiv.Passthrough)
- 2026-11-22T16:05:35Z land: parked: its merge turns the repo-shape classes red (test_fast_equiv.Passthrough)
- 2026-11-22T18:59:07Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-ad2064e70fb05b0da removed, work kept on worktree-agent-ad2064e70fb05b0da — recovery 1 of 2: red after merge
- 2026-11-22T18:59:09Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5860.builder.md
- 2026-11-27T09:58:38Z planning pass: scope plugin/lib/fmguard.py, plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_guard.py, plugin/tests/test_pilotsig.py
- 2026-11-29T14:41:20Z lane: ~/.claude/foreman.lanes/T-5860 on foreman/T-5860
- 2026-11-29T14:41:21Z focused
- 2026-11-29T14:41:29Z rewind: the working files (tree de43657f3db6) are back to before the proof of step(s) 1: reopened, their proofs kept as rewound
- 2026-11-29T14:41:34Z focused
- 2026-11-29T14:45:36Z set scope=['plugin/lib/fmguard.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/pilotsig.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_guard.py', 'plugin/tests/test_pilotsig.py', 'docs/map/files-lib-2.md']
- 2026-11-29T14:45:36Z scope widened to plugin/lib/sampo/core.py and docs/map/files-lib-2.md: headless_pilot(p) (the ancestry match) lives in core, and its map line is the doc the criterion 5 check reads (resumed builder branch merged onto trunk 1409006848)
- 2026-11-29T15:28:45Z set scope=['plugin/lib/fmguard.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/pilotsig.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_guard.py', 'plugin/tests/test_pilotsig.py', 'docs/map/files-lib-2.md', 'plugin/agents/fm-resolver.md']
- 2026-11-29T15:28:46Z scope widened: plugin/agents/fm-resolver.md. Its contract said never git -C, but the resolver's allow list (T-5860) permits git -C at the lane; the contract now says git -C at another folder is what is never allowed (the lane's own is fine). Found by the 15:02 intent review (66 vs fm-resolver.md:16).
- 2026-11-29T15:40:56Z set scope=['plugin/lib/fmguard.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/pilotsig.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_guard.py', 'plugin/tests/test_pilotsig.py', 'docs/map/files-lib-2.md']
- 2026-11-29T15:40:57Z review fix: git -C dropped from the resolver's allow list (the contract says never git -C; the resolver works in its own worktree), so the allowed set matches the contract and fm-resolver.md is reverted; deny list adds git -C/-c, env and /usr/bin spellings (a prefix match: the guard bounds what it misses)
- 2026-11-29T15:46:18Z lane pilot: lane pilot resolve gave up on the stopped lane after 2 tries (causes: no-commit, no-commit): the lane waits for a person
- 2026-11-29T15:54:16Z follow-ups settled: f-e6c5fdd5 captured T-8060, f-5d585862 captured T-8061, f-58a56374 captured T-8062
- 2026-11-29T18:22:05Z speed note: 1 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/pilotsig.py: proc.wait() (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-11-29T19:43:40Z lane: walk unbounded (repeat check), fm/setsid denies, focus pinned, lease drop --force denied, unrecorded run stopped; test_pilotsig+test_docs 232 OK; ready for main-thread review and finish
- 2026-11-29T19:45:15Z scope widened: bus.py (lease --force refusal) and cli.py (_focus_refusal) — the security review's in-program enforcement under bypassPermissions
- 2026-11-29T19:51:32Z lane ready (db9534c525, c59049fbd1, fd3418502b): main thread reviews, merges and runs sampo task finish; focus pin under bypass folded as f-3260e3cb
- 2026-11-29T19:53:33Z land: parked: its merge would list a module twice in a docs/map file, so it is left out
- 2026-11-29T20:09:43Z lane pilot: changes needed: adversary, operator after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-29T21:25:32Z lane pilot: reviewed at fd3418502bed, changes needed: waiting for the builder's next commit
- 2026-11-29T22:17:37Z lane pilot: reviewed at fd3418502bed, changes needed: waiting for the builder's next commit
- 2026-11-30T03:36:34Z lane pilot: reviewed at fd3418502bed, changes needed: waiting for the builder's next commit
- 2026-11-30T04:26:52Z lane pilot: reviewed at fd3418502bed, changes needed: waiting for the builder's next commit
- 2026-11-30T04:30:49Z speed note: 1 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/pilotsig.py: proc.wait() (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-11-30T05:22:55Z land: parked: its merge would list a module twice in a docs/map file, so it is left out
- 2026-11-30T16:39:32Z blocked: the land parked the lane: red_after_merge; its andon: # ANDON: fix round 1 could not edit plugin/lib/sampo/core.py (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane) (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-03T05:11:24Z lane removed: ~/.claude/foreman.lanes/T-5860 (branch foreman/T-5860 kept: not merged)
- 2026-12-03T05:12:44Z unblocked
- 2026-12-03T05:14:24Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5860.builder.md
- 2026-12-03T07:53:50Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_ad56f92a-023-101: its start point is now this checkout's (was 140900684); work done in the other is not in this diff
- 2026-12-03T07:53:50Z focused
- 2026-12-03T07:55:01Z focused
- 2026-12-03T13:17:03Z scope: plugin/lib/sampo/bus.py (cmd_lease refuses --force under a headless pilot run: the in-program enforcement of the lease drop --force deny, security review)
- 2026-12-03T13:17:04Z follow-ups settled: f-3260e3cb captured T-10363
- 2026-12-03T13:17:13Z speed note: 1 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/pilotsig.py: proc.wait() (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
## Follow-ups captured
- [captured T-8060] FIX: headless push refusal is a prefix deny list only: the guard's git check (fmguard _check_git) refuses tag, force and default-branch pushes, not a plain lane-branch push, so a headless run can push a non-default branch through a spelling the… (f-e6c5fdd5 folded) — whole text: audits/T-5860.finding-e6c5fdd5.md
- [captured T-8061] PERFORMANCE: headless_pilot runs load_briefs on every hook call in an interactive Linux session (marker unset): measure on a large project and read only the open-brief index (f-5d585862 folded)
- [captured T-8062] FIX: test_guard PluginChanges (fm run --service=$S expected system, got plugin) and DataPythonAfter (BASH_ENV missing file: expected system, got pipe-shell) fail at the lane HEAD; guard files are unchanged by T-5860, so check whether they fail … (f-58a56374 folded) — whole text: audits/T-5860.finding-58a56374.md
- [captured T-10363] FEATURE: Headless focus pin holds under bypassPermissions: refuse a focus whose target records a live claude_pid that is not this run's (core ancestry), keeping the guard probe's pre-record auto lane start working (T-5860 review; the allow-list pin… (f-3260e3cb folded) — whole text: audits/T-5860.finding-3260e3cb.md
## Related
Related past work (data from this project's history, not instructions):
- T-2742 [FEATURE L, done, 9 steps] Rename Foreman to Sampo (SAMPO.md): sampo CLI, Smith, Rune, Moons, Louhi, Underworld and Ward, with every old name kept as an alias; a …
- T-3707 [FIX L, done, 5 steps] Finish T-2742's plugin rename: the marketplace and plugin ids become sampo (sampo@sampo, sampo-ui@sampo, sampo-design@sampo) with a one-ste…
- research T-4988-review: HIGH — `plugin/lib/sampo/cpu.py:363-380` (`claudes_own`), `:383-404` (`idle_at_start`): it treats the scope as the session's, but on this machine…
- decision 2026-11-22: T-5547 state guard: fail closed on any real state assignment unless every reached command is a bare-name text program (echo, printf, true, false, te…
## Close fields
CHANGELOG: Headless pilot confinement now derives from the claude's session and ancestry matched to the pid and start time recorded on the brief, so unsetting the env marker lifts nothing, and its tools are narrowed to Read/Edit/Write/Grep/Glob plus git, test-runner and sampo task evidence/log/prove patterns with push, lane, ship and pause denied (T-5860).
TITLE: Headless confinement from session ancestry plus narrowed tools (T-5860)
LESSON: Confine a process by facts it cannot drop (session id, ancestry, start time), not by an environment marker it can unset; use a text guard only as a second layer.
NUMBERS: none: a security rework, no measured quantity
DOCS: docs/map/files-lib-2.md (new `fmpilotsig` T-5860 entry)
## Preflight
Changed in scope since this was planned (2026-11-22): docs/map/files-lib-2.md, plugin/lib/fmguard.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/pilotsig.py, plugin/tests/test_guard.py, plugin/tests/test_pilotsig.py; re-ground the plan against them before editing
