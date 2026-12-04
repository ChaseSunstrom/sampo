---
id: T-8460
type: FEATURE
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/watchdog.py, plugin/lib/sampo/away.py, plugin/tests/test_watchdog.py, plugin/tests/test_away.py]
depends_on: []
source: steer
created: 2026-11-29T23:28:40Z
updated: 2026-12-01T04:21:48Z
asked: derived
batch: [T-8186, T-8230]
plan_verify: [python3 -m unittest plugin.tests.test_watchdog, python3 -m unittest plugin.tests.test_away]
base: a839afdf9a5b81b5e101aaf1f77000696283c6c4
base_tree: 8a935081048c22aae0e56ab0771fa9645f208fae
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-30T08:45:55Z
plan0_scope: [plugin/lib/sampo/watchdog.py, plugin/lib/sampo/away.py, plugin/tests/test_watchdog.py, plugin/tests/test_away.py]
builder_model: sonnet
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py, plugin/lib/sampo/cardauthor.py, plugin/tests/test_cardauthor.py, 2 left out; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard.py, plugin/tests/test_guard_diff.py
verified: strong
unproven: [meaning, ui-unshot]
review_tree: 4975b4addfa7
pilot_tip: 4fb03d8e4e79e41be954b0d30f1e2677a8343b8e
pilot_inputs: a785caec5721f5b6d61f84e2e7fa2c822c00c9b75323b32b29c12bf6f8b1c75e
pilot_code: 726a5b58a5c8
pilot_ok: [adversary:4fb03d8e4e79e41be954b0d30f1e2677a8343b8e]
changes_asked: a8c943a156d220dd4
changes_asked_at: 2026-11-30T09:36:33Z
changes_asked_tree: a11765fc51c2
pilot_outcome: accepted
pilot_reason: 
recoveries: [run_unfinished@2026-11-30T09:05:16Z, run_unfinished@2026-11-30T16:40:03Z, run_unfinished@2026-11-30T21:21:45Z]
deferred_to: T-9090
deferred_tree: 4975b4addfa7
reviewed_tip: 4f0308cfe25570b5eb199b9262fcf33d7d1c9262
accepted_tip: 4f0308cfe25570b5eb199b9262fcf33d7d1c9262
accepted_at: 1796075554.1
lane_stop: merged 2026-12-01T01:27:02Z
lane_stop_tip: 88317322052669d80467819de05e1212c7036d2d
run_kept: ~/.claude/foreman.lanes/T-8460
pilot_for: tip:4f0308cfe25570b5eb199b9262fcf33d7d1c9262
pilot_done_for: tip:4f0308cfe25570b5eb199b9262fcf33d7d1c9262
pilot_done_tip: 4f0308cfe25570b5eb199b9262fcf33d7d1c9262
pilot_done_at: 2026-11-30T21:52:37Z
---
# Batch: While the user is away, run a recurring…; While the user is away, run each watchd…
## Raw request
> T-8186: Overnight watchdog (user asleep; goal: the whole queue landed by morning; never idle, never break things). In ~/.claude/foreman, check, in one or two Bash calls: (1) land: `tail -8 state/projects/foreman-4a056f/land.log` and whether an `fm lane land` process runs; no land running and lanes accepted → `timeout 60 ./plugin/bin/fm lane land --bg`; (2) runner: `pgrep -af '[s]ampo run|[f]m run'`; T-7801 on trunk (`git log --oneline -300 foreman/build | grep -c T-7801`) and no runner → start it the way ~/.cache/claude-ops/scripts/runner_after.sh does; (3) trunk health: last 3 commits, `sampo next` head; a red trunk from a landed merge → fix it in a lane, or revert that merge; (4) disk `df -h /home` (under 9 GB: free lane caches/targets before any train); (5) stuck lanes: lanes parked or 'waiting for the builder's next commit' with no fixer running → launch sampo:fm-fixer agents (worktree isolation, adopt branch foreman/<id>) in one message; (6) builders busy, CPU sane. Act on what's broken, then end the turn quietly (one line, no message unless something changed). Respect all standing constraints (no FOREMAN_PILOT_* env, no sampo ask, no kill of land/runner/pilots, trunk frozen during trains, kith untouched, local models off).
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-8230: Overnight watchdog (user asleep; goal: the whole queue landed by morning; never idle, never break things). In ~/.claude/foreman, check, in one or two Bash calls: (1) land: `tail -8 state/projects/foreman-4a056f/land.log` and whether an `fm lane land` process runs; no land running and lanes accepted → `timeout 60 ./plugin/bin/fm lane land --bg`; (2) runner: `pgrep -af '[s]ampo run|[f]m run'`; T-7801 on trunk (`git log --oneline -300 foreman/build | grep -c T-7801`) and no runner → start it the way ~/.cache/claude-ops/scripts/runner_after.sh does; (3) trunk health: last 3 commits, `sampo next` head; a red trunk from a landed merge → fix it in a lane, or revert that merge; (4) disk `df -h /home` (under 9 GB: free lane caches/targets before any train); (5) stuck lanes: lanes parked or 'waiting for the builder's next commit' with no fixer running → launch sampo:fm-fixer agents (worktree isolation, adopt branch foreman/<id>) in one message; (6) builders busy, CPU sane. Act on what's broken, then end the turn quietly (one line, no message unless something changed). Respect all standing constraints (no FOREMAN_PILOT_* env, no sampo ask, no kill of land/runner/pilots, trunk frozen during trains, kith untouched, local models off).
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
Reading 1: do T-8186, T-8230 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8460. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-8186: While the user is away, run a recurring watchdog in `~/.claude/foreman` whose… works
- [x] T-8230: While the user is away, run each watchdog tick in `~/.claude/foreman` against… works
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] T-8186: While the user is away, run a recurring watchdog in `~/.claude/foreman` whose…
2. [x] T-8230: While the user is away, run each watchdog tick in `~/.claude/foreman` against…
## Resume here
<!-- auto -->
- 2026-11-30T09:31:18Z steps 2/2 done
- git: foreman/T-8460; 3 uncommitted: CHANGELOG.md, plugin/lib/sampo/watchdog.py, plugin/tests/test_watchdog.py
- touched since last checkpoint: plugin/lib/sampo/watchdog.py
## Docs impact
## Verification evidence
- (step 1) `python3 -m unittest plugin.tests.test_watchdog` → exit 0 · Ran 63 tests in 69.9s (10 jobs, 16 at a time; slowest: Ticks 1s, Overnight 1s, Census 0s; cpu 26.8 s; waited 44 s of 70 s wall for a slot (63%), 212 s summed over jobs; left free slots to others: a priority run 1 s of 70 s wall) / OK [ran] [tree 877e7cb2bdeb] [world c30dcdb9a4] (2026-11-30T08:50:01Z)
- (step 2) `python3 -m unittest plugin.tests.test_away` → exit 0 · Ran 13 tests in 45.0s (13 jobs, 16 at a time; slowest: Away.test_a_compact_or_clear_start_after_a_gap_has_no_away_line 1s, Away.test_the_session_line_names_the_newest_ids 1s, Away.test_a_short_gap_has_no_away_line 1s; cpu 37.8 s; waited 5 s of 45 s wall for a slot (11%), 33 s summed over jobs); 6 more green in the cache / OK [ran] [tree 877e7cb2bdeb] [world c30dcdb9a4] (2026-11-30T08:50:47Z)
- (ac 1) `python3 -m unittest plugin.tests.test_away` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T08:50:47Z [ran] [tree 877e7cb2bdeb] [world c30dcdb9a4] (2026-11-30T08:51:25Z)
- (ac 2) `python3 -m unittest plugin.tests.test_away` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T08:50:47Z [ran] [tree 877e7cb2bdeb] [world c30dcdb9a4] (2026-11-30T08:51:25Z)
- (audit self) `self: re-read the diff. Overnight checks run only while away_now (silence reaches now), never start a process (runner_alive reads /proc), each check is one note line, a failing check never costs the tick. The 3 baseline failures were stale tests from T-6859 round 1 (idle no longer a crossing; capture_once mock lacked status): tests fixed, code unchanged. Adversary not run: no auth, crypto, secrets, exec or deserialization in the change.` → no findings [tree 877e7cb2bdeb] (2026-11-30T08:51:25Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 67822278b8b4] (2026-11-30T09:00:52Z)
- (step 1) `python3 -m unittest plugin.tests.test_watchdog` → exit 0 · Ran 66 tests in 108.1s (10 jobs, 16 at a time; slowest: Ticks 1s, Overnight 1s, Census 0s; cpu 27.1 s; waited 84 s of 108 s wall for a slot (78%), 428 s summed over jobs; left free slots to others: a priority run 5 s of 108 s wall) / OK [ran] [tree 9dc397bf3de3] [world c30dcdb9a4] (2026-11-30T09:11:14Z)
- (step 2) `python3 -m unittest plugin.tests.test_away` → exit 0 · Ran 13 tests in 37.7s (1 jobs, 16 at a time; slowest: Away 3s; cpu 35.7 s); 9 more green in the cache / OK [ran] [tree 9dc397bf3de3] [world c30dcdb9a4] (2026-11-30T09:11:53Z)
- (step 1) `python3 -m unittest plugin.tests.test_watchdog` → exit 0 · Ran 9 tests in 27.1s (1 jobs, 16 at a time; slowest: Overnight 1s; cpu 19.9 s); 57 more green in the cache / OK [ran] [tree 549b515a16e6] [world c30dcdb9a4] (2026-11-30T09:23:23Z)
- (step 2) `python3 -m unittest plugin.tests.test_away` → exit 0 · Ran 13 tests in 40.1s (1 jobs, 16 at a time; slowest: Away 3s; cpu 35.9 s); 9 more green in the cache / OK [ran] [tree 549b515a16e6] [world c30dcdb9a4] (2026-11-30T09:24:05Z)
- (step 1) `python3 -m unittest plugin.tests.test_watchdog` → exit 0 · Ran 70 tests in 30.4s (10 jobs, 16 at a time; slowest: Ticks 1s, Overnight 1s, Census 0s; cpu 22.3 s; waited 9 s of 30 s wall for a slot (31%), 21 s summed over jobs) / OK [ran] [tree a11765fc51c2] [world c30dcdb9a4] (2026-11-30T09:32:59Z)
- (step 2) `python3 -m unittest plugin.tests.test_away` → exit 0 · Ran 13 tests in 36.5s (1 jobs, 16 at a time; slowest: Away 3s; cpu 35.1 s); 13 more green in the cache / OK [ran] [tree a11765fc51c2] [world c30dcdb9a4] (2026-11-30T09:33:37Z)
- (step 1) `python3 -m unittest plugin.tests.test_watchdog` → exit 0 · Ran 70 tests in 18.4s (10 jobs, 16 at a time; slowest: Ticks 1s, Overnight 1s, Census 0s; cpu 17.9 s) / OK [ran] [tree 878131d652ac] [world c30dcdb9a4] (2026-11-30T09:38:09Z)
- (step 2) `python3 -m unittest plugin.tests.test_away` → exit 0 · Ran 13 tests in 31.0s (1 jobs, 16 at a time; slowest: Away 2s; cpu 30.1 s); 13 more green in the cache / OK [ran] [tree 878131d652ac] [world c30dcdb9a4] (2026-11-30T09:38:41Z)
- (audit self) `self review after the last change: watchdog diff and tests read, 70 watchdog and 13 away tests run` → OK: nothing open from self review [tree 878131d652ac] (2026-11-30T09:39:04Z)
- (audit intent) `fm-reviewer pass: runner argv short of run_keeper's flags; T-7801 gate; steps 3, 5, 6 not in the tick` → runner argv fixed to run --parallel 32 --max 60; T-7801 is on foreman/build (a1054a89a5), so its gate is met; steps 3, 5, 6 recorded as decisions [tree 878131d652ac] (2026-11-30T09:39:05Z)
- (audit adversary) `fm-reviewer adversary lens: future stamp idles the runner for days; detached note hides refusals; no kill, rm or reset sinks` → stale future stamps now allowed once (bounded by GAP_S); note names watchdog-starts.log; no sinks found [tree 878131d652ac] (2026-11-30T09:39:05Z)
- (audit self) `self, intent and adversary (fm-reviewer pass) recorded after the last change; 70 watchdog and 13 away unit tests OK; the overnight runner, land and stamp gate fixed` → no findings [tree 878131d652ac] (2026-11-30T09:39:32Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 8bd74d272902] (2026-11-30T09:48:50Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 0981bae3ff36] (2026-11-30T09:50:22Z)
- (audit intent) `fm audit run (findings deferred to T-8763)` → ok [tree 0981bae3ff36] (2026-11-30T09:50:22Z)
- (audit edge) `merged trunk into the lane: test_watchdog takes trunk's T-6725 pilot-stage hoist tests in the three conflict hunks, the lane's own overnight tests kept; HARNESS_ENV names PILOT_ since launch() strips FOREMAN_PILOT_ by prefix; ran test_watchdog and test_run.EnvClassified` → 72 tests ran, all OK, EnvClassified green where the train had it red [tree 6adf388f5e46] (2026-11-30T12:53:30Z)
- (audit intent) `read the lane's watchdog diff: the overnight check starts a detached land when finished lanes wait with none running, and the runner when tasks queue with none, at most once per gap, disk floor first, pilot settings never passed on` → matches the ask: the overnight chores run from the tick instead of a lead turn [tree 6adf388f5e46] (2026-11-30T12:53:30Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 4975b4addfa7] (2026-11-30T21:52:19Z)
- (audit adversary) `fm audit run (findings deferred to T-9090)` → ok [tree 4975b4addfa7] (2026-11-30T21:52:20Z)
- (audit edge) `fm audit run (findings deferred to T-9090)` → ok [tree 4975b4addfa7] (2026-11-30T21:52:21Z)
- `python3 -m unittest plugin.tests.test_watchdog plugin.tests.test_away` → exit 0 · Ran 92 tests in 1610.8s (12 jobs, 16 at a time; slowest: Away 8s, Ticks 3s, Overnight 1s; cpu 72.2 s; waited 1541 s of 1611 s wall for a slot (96%), 7735 s summed over jobs) / OK [ran] [tree 4975b4addfa7] [world c30dcdb9a4] (2026-11-30T22:27:29Z)
- (audit adversary) `self: re-read the lane diff vs trunk after the merge: tick gains one _overnight_notes line after trunk's T-8885 ownerless/outcome changes, _load keeps launched, both test classes present; 79+13 tests OK` → clock stepped back (stamp up to GAP_S ahead holds the gate, further ahead is stale) and disk under floor (no start) held; argv is a fixed list, no shell; the security-sensitive files the gate names are trunk's, brought by the merge, untouched by this lane [tree 4975b4addfa7] (2026-11-30T22:27:29Z)
- (audit edge) `self: re-read the lane diff vs trunk after the merge: tick gains one _overnight_notes line after trunk's T-8885 ownerless/outcome changes, _load keeps launched, both test classes present; 79+13 tests OK` → merge conflict resolved keeping both appended classes; no marker left [tree 4975b4addfa7] (2026-11-30T22:27:29Z)
- (audit self) `self: re-read the lane diff vs trunk after the merge: tick gains one _overnight_notes line after trunk's T-8885 ownerless/outcome changes, _load keeps launched, both test classes present; 79+13 tests OK` → no findings [tree 4975b4addfa7] (2026-11-30T22:27:29Z)
## Log
- 2026-11-29T23:28:40Z created
- 2026-11-30T08:42:34Z planning pass: scope plugin/lib/sampo/watchdog.py, plugin/lib/sampo/away.py, plugin/tests/test_watchdog.py, plugin/tests/test_away.py
- 2026-11-30T08:45:53Z lane: ~/.claude/foreman.lanes/T-8460 on foreman/T-8460
- 2026-11-30T08:45:55Z focused
- 2026-11-30T08:45:55Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-30T08:48:50Z hypothesis: the 3 baseline failures are stale tests from T-6859 round 1 (idle no longer a crossing; capture_once mock lacks status); fixed the tests, not the code. Overnight checks are new and pass.
- 2026-11-30T08:51:41Z done
- 2026-11-30T08:51:52Z committed 4fb03d8e4e (3 files)
- 2026-11-30T08:58:43Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T09:09:15Z hypothesis: overnight() only noted; fix = detached launch of land/runner with GAP_S cooldown and a /proc match tightened to the CLI; disk and the rest stay notes
- 2026-11-30T09:22:37Z andon answered: the watchdog now starts land and runner detached (cooldown 30 min); runner_alive matches the CLI only; ANDON.md deleted
- 2026-11-30T09:27:33Z scope: CHANGELOG.md watchdog entry (the prior session also edited it; this one reworded the line)
- 2026-11-30T09:39:08Z scope: CHANGELOG.md line 13 (the watchdog entry) is outside the scope globs; it is the changelog entry for this change
- 2026-11-30T09:39:46Z done
- 2026-11-30T09:39:53Z committed 301d25d15f (3 files)
- 2026-11-30T09:46:52Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T09:50:28Z speed note: 1 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/watchdog.py: subprocess.Popen([os.path.join(c.PLUGIN_ROOT, "bin", "fm"), *argv], cwd=p.root,… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-11-30T10:43:43Z left out of a merge train: its merge turns the repo-shape classes red (test_run.EnvClassified)
- 2026-11-30T10:43:46Z land: parked: its merge turns the repo-shape classes red (test_run.EnvClassified)
- 2026-11-30T12:53:31Z speed note: 1 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/watchdog.py: subprocess.Popen([os.path.join(c.PLUGIN_ROOT, "bin", "fm"), *argv], cwd=p.root,… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-11-30T13:35:14Z land: parked: its change lands in plugin/lib/sampo/watchdog.py::outcome_of (task T-8697 (session 06b3e98f)), plugin/lib/sampo/watchdog.py::tick (task T-8697 (session 06b3e98f)), plugin/tests/test_watchdog.py::test_a_landed_lane_keeps_its_first_return_over_a_later_brief_return (task T-8697 (session 06b3e98f)), wh…
- 2026-11-30T21:39:47Z scope: every file outside scope came in with the foreman/build merge (4f0308cfe2); the lane's own diff vs trunk is watchdog.py, test_watchdog.py, CHANGELOG.md, test_run.py only
- 2026-11-30T21:39:48Z surface waived: the board/web/site files are trunk's, brought by the merge; this lane's change is a model-free watchdog tick with no page
- 2026-11-30T21:52:26Z speed note: 1 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/watchdog.py: subprocess.Popen([os.path.join(c.PLUGIN_ROOT, "bin", "fm"), *argv], cwd=p.root,… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-11-30T22:28:23Z done
- 2026-12-01T01:27:02Z merged foreman/T-8460 in merge train
- 2026-12-01T04:21:48Z lane removed: ~/.claude/foreman.lanes/T-8460
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6631 [FEATURE M, blocked, 8 steps] Batch: Cap the CPU that Sampo and everything i…; CPU is no longer a constraint. Run buil…; Keep Sampo's working state (…
- T-6607 [FEATURE M, blocked, 8 steps] Batch: Build on what already exists. Before ma…; Treat the framework itself (its catalog…; After finishing a task, don'…
- T-6599 [FEATURE M, blocked, 8 steps] Batch: **Gate on small models first.** Before …; Treat the smaller local models as a sta…; Treat local-model evaluation…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_away.py, plugin/tests/test_watchdog.py
## Files touched
- plugin/tests/test_watchdog.py
- plugin/lib/sampo/watchdog.py
- CHANGELOG.md
- MASTER.md
- README.md
- demo/figures/chart-models-dark.svg
- demo/figures/chart-models-light.svg
- demo/figures/data.json
- demo/figures/model-scene-dark.svg
- demo/figures/model-scene-light.svg
- demo/readme_figures.py
- docs/capabilities.md
- docs/map/files-lib-2.md
- docs/map/files-lib-4.md
- docs/map/guide-1.md
- docs/map/ops-1.md
- docs/map/ops-4.md
- plugin/agents/fm-builder.md
- plugin/cards/_lib/variety.py
- plugin/cards/art-abstract/gen.py
- plugin/cards/git-ignore-add/card.json
- plugin/cards/json-remove-key/card.json
- plugin/cards/json-set-key/card.json
- plugin/cards/md-append-bullet/card.json
- plugin/lib/fmguard.py
- plugin/lib/sampo/benchtb.py
- plugin/lib/sampo/board.py
- plugin/lib/sampo/budget.py
- plugin/lib/sampo/bus.py
- plugin/lib/sampo/callcards.py
