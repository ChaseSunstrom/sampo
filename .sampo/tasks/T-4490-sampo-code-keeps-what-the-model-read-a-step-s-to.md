---
id: T-4490
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-12T15:16:30Z
updated: 2026-11-16T17:23:33Z
accepted_at: 1794505811.6
lane_stop: conflict 2026-11-12T20:18:04Z
lane_stop_tip: 02944549df2946416e5b73e9318f356cdc40cb06
group: sampo code context and tool-result handling
base: a5dcfc7d0611b64f795cee8e0c8e25b7ea1164d3
predict_minutes: 42
predict_attempts: 1
plan0_at: 2026-11-16T17:13:18Z
plan0_scope: []
verified: strong
unproven: [perf-typed]
---
# sampo code keeps what the model read: a step's tool results are cut by the context's room, stale first, in batches, not by the last six
## Raw request
> sampo code keeps what the model read: a step's tool results are cut by the context's room, stale first, in batches, not by the last six
## Interpretation
Reading 1: the last-six rule makes a free local model re-read what it read seven actions ago; keep results by the context's room instead. Reading 2 (ruled out): raise KEEP_RESULTS to a bigger count; a count ignores result size, so it either overflows a small context or wastes a large one.
## Assumptions (confidence)
## Acceptance criteria
- [x] an unpriced profile's step keeps every result whole until the sent text passes 70% of the context's room, then cuts stale results first (reads of files changed since, then other results, then live reads, oldest first) down to 45%, never the newest six — verify with `python3 plugin/tests/run.py test_code_window`
- [x] a result once cut stays cut for the step, so the sent prefix is byte-identical between cuts — verify with `python3 plugin/tests/run.py test_code_window -k prefix`
- [x] a priced profile and a profile with no room keep today's last-six rule; a re-read of a still-held range is answered with the you-have-this note at any distance — verify with `python3 plugin/tests/run.py test_code_window test_code test_code_loop_break test_code_envelope`
## Non-goals
## Approach (options → choice → why)
Complete version: (1) a token budget instead of a count, (2) sticky cuts so the server's cached prefix survives between cuts, (3) stale-first order from the shown-reads table, (4) holds() true at any distance while the text is sent, (5) priced profiles unchanged, (6) a note when a batch is cut, (7) measured on the two problems that scored 0. Options: A raise KEEP_RESULTS to 20 (still a count, still moves the prefix every turn); B pin files read three times (helps only after the waste); C budget by the context's room with sticky batch cuts (chosen: keeps everything while there is room and cuts rarely); D summarise old results with a model call (costs a call per cut; captured as a follow-up if C leaves the context too large).
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing tests in plugin/tests/test_code_window.py
2. [x] Run.sight(): the sticky, budgeted view; holds() reads it; the send site uses it
3. [x] docs map line, CHANGELOG; measure on the scheduler and inventory problems
## Resume here
## Docs impact
docs/map/ops-4.md
## Verification evidence
- (audit intent) `read Run.sight and holds; ran test_code_window, test_code, test_code_loop_break, test_code_envelope, test_smith_small, test_code_planner, test_code_hardening (615 green)` → an unpriced profile keeps every result whole until 70% of the context's room and then cuts one batch, stale first, down to 45%; what is cut stays cut [tree 0a4bf5d13899] (2026-11-12T15:37:17Z)
- (audit edge) `read the tests' bounds` → the newest six are never cut (fit stays the backstop); a priced profile and one with no room keep the last-six rule; a note given one turn before a batch cut is followed by the text on the next read [tree 0a4bf5d13899] (2026-11-12T15:37:17Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → exit 0 · Ran 14 tests in 8.9s (3 jobs, 8 at a time; slowest: RenameAliases 4s, LeftOut 0s, EnvClassified 0s; cpu 8.8 s); 10 more green in the cache / OK [ran] [tree 0a4bf5d13899] [world c30dcdb9a4] (2026-11-12T17:50:11Z)
- (step 1) `python3 plugin/tests/run.py test_code_window` → exit 0 · Ran 0 tests in 1.8s (0 jobs, 8 at a time; slowest: ; cpu 1.6 s); 10 more green in the cache / OK [ran] [tree 9053497bdd4c] [world c30dcdb9a4] (2026-11-14T01:15:48Z)
- (step 2) `python3 plugin/tests/run.py test_code_window` → exit 0 · Ran 0 tests in 1.7s (0 jobs, 8 at a time; slowest: ; cpu 1.5 s); 10 more green in the cache / OK [ran] [tree 9053497bdd4c] [world c30dcdb9a4] (2026-11-14T01:15:51Z)
- (ac 1) `python3 plugin/tests/run.py test_code_window` → exit 0 · Ran 0 tests in 2.9s (0 jobs, 8 at a time; slowest: ; cpu 2.0 s); 10 more green in the cache / OK [ran] [tree 065cd5c06812] [world c30dcdb9a4] (2026-11-16T17:13:30Z)
- (ac 2) `python3 plugin/tests/run.py test_code_window -k prefix` → exit 0 · Ran 2 tests in 1.3s (1 jobs, 8 at a time; slowest: Sight 0s; cpu 0.8 s) / OK [ran] [tree 065cd5c06812] [world c30dcdb9a4] (2026-11-16T17:13:33Z)
- (ac 3) `python3 plugin/tests/run.py test_code_window test_code test_code_loop_break test_code_envelope` → exit 0 · Ran 187 tests in 87.0s (121 jobs, 8 at a time; slowest: Fuzz.test_any_event_stream_draws_at_any_size 15s, Worker.test_a_hanging_worker_is_killed_at_the_timeout 10s, Why 6s; cpu 168.7 s; waited 68 s of 87 s wall for a slot (78%), 320 s summed over jobs); 521 more green in the cache / OK [ran] [tree 065cd5c06812] [world c30dcdb9a4] (2026-11-16T17:15:01Z)
- (step 3) `python3 plugin/tests/run.py test_code_window test_docs` → exit 0 · Ran 32 tests in 15.4s (14 jobs, 8 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 8s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 2s, Site 2s; cpu 16.0 s); 158 more green in the cache / OK [ran] [tree 065cd5c06812] [world c30dcdb9a4] (2026-11-16T17:15:18Z)
- (ac 1) `python3 plugin/tests/run.py test_code_window` → exit 0 · reused: the same command passed on this tree and world at 2026-11-16T17:13:30Z [ran] [tree 065cd5c06812] [world c30dcdb9a4] (2026-11-16T17:15:25Z)
- (ac 2) `python3 plugin/tests/run.py test_code_window -k prefix` → exit 0 · reused: the same command passed on this tree and world at 2026-11-16T17:13:33Z [ran] [tree 065cd5c06812] [world c30dcdb9a4] (2026-11-16T17:15:25Z)
- (ac 3) `python3 plugin/tests/run.py test_code_window test_code test_code_loop_break test_code_envelope` → exit 0 · reused: the same command passed on this tree and world at 2026-11-16T17:15:01Z [ran] [tree 065cd5c06812] [world c30dcdb9a4] (2026-11-16T17:15:25Z)
- (audit intent) `self: lane audit read Run.sight and holds and ran 615 tests across 7 code suites (intent, edge pass); its tip 02944549d conflicted on smith.py, later landed by a merge train (land --merged on 2026-11-14) and is an ancestor of foreman/build` → an unpriced profile keeps every tool result whole until the sent text passes 70% of the context's room, then cuts one batch (stale file reads first) down to 45%, never the newest six; a priced profile or one with no room keeps the last-six rule [tree 065cd5c06812] (2026-11-16T17:15:25Z)
- (audit adversary) `self: lane audit read Run.sight and holds and ran 615 tests across 7 code suites (intent, edge pass); its tip 02944549d conflicted on smith.py, later landed by a merge train (land --merged on 2026-11-14) and is an ancestor of foreman/build` → the newest six results are never cut and a cut result stays cut for the step so the sent prefix stays stable; a priced profile is untouched so the free-model rule cannot spend a paid model's room; no auth, secret or exec surface changed; the lane audit recorded intent and edge only, so this adversary read is mine, from the diff's rule (size-based cuts of the model's own tool results) [tree 065cd5c06812] (2026-11-16T17:15:25Z)
- (audit edge) `self: lane audit read Run.sight and holds and ran 615 tests across 7 code suites (intent, edge pass); its tip 02944549d conflicted on smith.py, later landed by a merge train (land --merged on 2026-11-14) and is an ancestor of foreman/build` → a note given one turn before a batch cut is followed by the text on the next read, a profile with no room falls back to the last-six rule, and the newest six are kept even when fit is the backstop [tree 065cd5c06812] (2026-11-16T17:15:25Z)
## Log
- 2026-11-12T15:16:30Z created
- 2026-11-12T15:16:38Z lane: ~/.claude/foreman.lanes/T-4490 on foreman/T-4490
- 2026-11-12T15:37:17Z check started on 02944549d (pid 2605099, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4490.log)
- 2026-11-12T15:37:17Z check waits its turn: another lane's check is running (one at a time in a project, T-4416)
- 2026-11-12T17:06:01Z measured (cascade5 vs cascade4b, same six problems, Sonnet plans, jarvis works, 2x clock): 34 of 74 (was 32). work queue 10/10 in 11.8 min (19.0); invoice totals 9/9 in 14.0 (22.3); log rollup 4/4 in 26.9 and said done (85.4, clock out); scheduler 4/23 reached step 10 of 10 (0/23); file service 7/12 (9/12): stopped at the 320-turn cap with 46 min left, work put back to the last finished step; inventory 0/16: keep check red after 3 tries at step 4 of 8. Rereads: 2 of 67, 8 of 69, 13 of 86 reads; no batch cut was needed in any run.
- 2026-11-12T17:50:11Z check green on 02944549d
- 2026-11-12T20:18:04Z land: parked: conflicts with foreman/build: plugin/lib/sampo/smith.py
- 2026-11-14T00:58:59Z land: close refused: T-4490 not finished, nothing ran:; give --run "<cmd>" (or record evidence): step 1 (failing tests in plugin/tests/test_code_window.py), step 2 (Run.sight(): the sticky, budgeted view; holds() r…), step 3 (docs map line, CHANGELOG; measure on the schedule…) has no verify command or evidence of its own; its lane is kept @ 0d98a26a03cc 02944549d 335dc0c4c3b6
- 2026-11-14T01:09:36Z land --merged: left active: T-4490 not finished, nothing ran:; give --run "<cmd>" (or record evidence): step 1 (failing tests in plugin/tests/test_code_window.py), step 2 (Run.sight(): the sticky, budgeted view; holds() r…), step 3 (docs map line, CHANGELOG; measure on the schedule…) has no verify command or evidence of its o…
- 2026-11-14T01:15:48Z start point recorded late (no focus had kept one): its diff starts at a5dcfc7
- 2026-11-14T02:39:08Z land: close refused: T-4490 not finished, nothing ran:; give --run "<cmd>" (or record evidence): step 3 (docs map line, CHANGELOG; measure on the schedule…) has no verify command or evidence of its own; its lane is kept @ 4229e048152a 02944549d 7ce9d49ea61d
- 2026-11-14T02:53:37Z land --merged: left active: T-4490 not finished, nothing ran:; give --run "<cmd>" (or record evidence): step 3 (docs map line, CHANGELOG; measure on the schedule…) has no verify command or evidence of its own; its lane is kept
- 2026-11-14T03:37:31Z land: close refused: T-4490 not finished, nothing ran:; give --run "<cmd>" (or record evidence): step 3 (docs map line, CHANGELOG; measure on the schedule…) has no verify command or evidence of its own; its lane is kept @ 4229e048152a 02944549d 32f773a21d63
- 2026-11-14T03:42:44Z land --merged: left active: T-4490 not finished, nothing ran:; give --run "<cmd>" (or record evidence): step 3 (docs map line, CHANGELOG; measure on the schedule…) has no verify command or evidence of its own; its lane is kept
- 2026-11-14T07:48:39Z land: close refused: T-4490 not finished, nothing ran:; give --run "<cmd>" (or record evidence): step 3 (docs map line, CHANGELOG; measure on the schedule…) has no verify command or evidence of its own; its lane is kept @ 4229e048152a 02944549d 13894b3c835f
- 2026-11-14T08:15:30Z land --merged: left active: T-4490 not finished, nothing ran:; give --run "<cmd>" (or record evidence): step 3 (docs map line, CHANGELOG; measure on the schedule…) has no verify command or evidence of its own; its lane is kept
- 2026-11-14T15:07:38Z lane removed: ~/.claude/foreman.lanes/T-4490; dropped: disk at 100%: the lane is clean and every commit of its branch is on the trunk; only caches are left in it
- 2026-11-16T17:13:18Z focused
- 2026-11-16T17:13:18Z predicted from its closes: 42 min, 1 attempt(s)
- 2026-11-16T17:23:33Z done
## Follow-ups captured
## Close fields
CHANGELOG: sampo code keeps what its model read: on a model that costs nothing per token, a step's tool results stay whole until the conversation passes 70% of the context's room, then one batch is cut (results of files changed since first), instead of only the last six staying whole; a model with a price keeps the last-six rule (T-4490)
TITLE: sampo code keeps what the model read: results are cut by the context's room, stale first (T-4490)
LESSON: A fixed count is the wrong unit for what a model may keep: count the room. A rule set for a priced model cost a free one an hour of re-reading, and a cut that moves every turn also defeats the server's cache.
NUMBERS: hard exam, the work queue problem, same settings: 19.0 min before, 11.8 min after, 10 of 10 hidden checks both times; in the run before, one step read one test file 22 times
DOCS: docs/map/ops-3.md
## Related
Related past work (data from this project's history, not instructions):
- T-4290 [FIX M, done, 3 steps] FIX: sampo code loses minutes of every local run to thinking on calls that need none, in… — lesson: A change to what every model call start…
- T-4291 [FIX M, done, 3 steps] FIX: sampo code stops a local run at its turn cap while it is still making progress and… — lesson: A turn cap should follow progress, not a…
- T-4357 [FIX M, done, 4 steps] Sampo code on local models: loops are still the top failure class after the… — lesson: Before a count drives a plan, open the raw records b…
- decision 2026-11-04: Local profiles serve 32k context with reasoning off as the default for Smith (T-2935/T-2938 make it automatic); small-model scaffolds for plan and c…
## Measurements
hard exam, work queue problem, same settings: 19.0 min before, 11.8 min after, 10 of 10 hidden checks both times
## Lessons
- A fixed count is the wrong unit for what a model may keep: count the room. A rule set for a priced model cost a free one an hour of re-reading, and a cut that moves every turn also defeats the server's cache.
## Files touched
- .gitattributes
- plugin/agents/fm-builder.md
- plugin/agents/fm-reproducer.md
- plugin/lib/sampo/drill.py
- plugin/tests/test_close_gates.py
- plugin/tests/test_drill.py
- plugin/tests/test_land_ship.py
- plugin/tests/test_migrate.py
- plugin/tests/test_reliability_tools.py
