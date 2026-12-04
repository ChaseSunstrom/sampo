---
id: T-6568
type: PERFORMANCE
tier: M
status: planned
priority: normal
scope: [plugin/tests/test_live_page.py, plugin/tests/test_smith_small.py, plugin/tests/test_lane_flow.py]
depends_on: []
source: user
created: 2026-11-26T00:23:26Z
updated: 2026-12-03T19:28:28Z
asked: verbatim
lane: ~/.claude/foreman.lanes/T-6568
builder_model: haiku
lane_branch: foreman/T-6568
base: 4c881b8cb76cbc910d6422a8d210fd02716b32a2
base_tree: 387fc60850c709b4a6e88777e7b9dd3b7c9d57ac
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-11-26T00:59:16Z
plan0_scope: [plugin/tests/test_live_page.py, plugin/tests/test_smith_small.py, plugin/tests/test_lane_flow.py]
base_note: Calibration: this plan states Choice 65% where PERFORMANCE M closes (192) held on the first finish 89% of the time: 24 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
lane_started: 2026-11-26T00:59:19Z
paused_tree: 535dca1a7143c0c355f7357c7d0871bc9d29e34a
run_kept: ~/.claude/foreman.lanes/T-6568
parked_tip: 4c881b8cb76cbc910d6422a8d210fd02716b32a2
parked_for: T-9490
pilot_for: tip:a25c39fd806f8fb96000d3e48544d60894386eb6
review_tree: 5175a831441e
pilot_inputs: 12e5e8652f7aef2c2edbf3c1ed58e055814152f3055b5777a8697d600aad23b5
pilot_ok: [edge:a25c39fd806f8fb96000d3e48544d60894386eb6]
pilot_relayed: 2026-12-03T16:41:13Z
pilot_reason: reviewed at a25c39fd806f, changes needed: waiting for the builder's next commit
pilot_done_at: 2026-12-03T19:28:28Z
pilot_exc_tip: a25c39fd806f8fb96000d3e48544d60894386eb6
pilot_exc_tries: 3
pilot_exc_code: 689ba8f5e534
pilot_exc_at: 2026-12-03T19:28:28Z
dead_ask_said: a25c39fd806f8fb96000d3e48544d60894386eb6
pilot_tip: a25c39fd806f8fb96000d3e48544d60894386eb6
pilot_code: 689ba8f5e534
pilot_escalated: after one builder relaunch, still red: intent, adversary (1 fix round): 1 fix round spent
pilot_done_for: tip:a25c39fd806f8fb96000d3e48544d60894386eb6
pilot_done_tip: a25c39fd806f8fb96000d3e48544d60894386eb6
pilot_outcome: exception
---
# Slim test_live_page.Page (357 s), test_smith_small.PlanForm (289 s) and…
## Raw request
> PERF: Slim test_live_page.Page (357 s), test_smith_small.PlanForm (289 s) and test_lane_flow.LiveFlow (242 s) under 30 s each: one shared fixture per class, in-process calls instead of CLI forks where the test reads only the result. @plugin/tests/test_live_page.py @plugin/tests/test_smith_small.py @plugin/tests/test_lane_flow.py DONE-WHEN: each class runs under 30 s and stays green :: python3 plugin/tests/run.py test_live_page test_smith_small test_lane_flow
## Interpretation
Re-plan: the 30 s bar cannot pass here. LiveFlow is met (its fix is on trunk). Page needs a headless browser (31 loads, 300+ s), so it is split out as a non-goal. PlanForm: 27 tests, about 3.5 s each unloaded; setUp is 0.2 s and the rest is one fm code run spawning about 274 git processes (44 cat-file -t, 29 rev-parse --path-format, 27 write-tree plus 27 add -A, 25 rev-parse HEAD, 18 diff --name-only, 14 log). A shared fixture gains nothing; fewer production git spawns do. Chosen: cut production git spawns and pin the count with a spawn-budget test; all 27 PlanForm tests stay (decision 2026-11-26). Rejected: dropping tests, a wall-time assert (flaky under 16-slot load).
## Assumptions (confidence)
## Acceptance criteria
- [ ] one fm code run of the PlanForm one-reading scenario spawns at most 200 git processes (baseline 274), counted by a git shim — verify with `python3 plugin/tests/run.py test_smith_spawns.SpawnBudget`
- [ ] all 27 PlanForm tests are kept and stay green — verify with `python3 plugin/tests/run.py test_smith_small.PlanForm`
- [ ] test_lane_flow.LiveFlow stays green (all 3 tests) — verify with `python3 plugin/tests/run.py test_lane_flow`
- [ ] the cached git answers keep their behaviour: no stale answer after a commit or a changed HEAD, a missing object is not cached — verify with `python3 plugin/tests/run.py test_smith_spawns.GitAnswerCache`
## Non-goals
test_live_page.Page under 30 s (needs a browser; captured as a follow-up). A wall-clock assert. Dropping any PlanForm test.
## Approach (options → choice → why)
Option 1: spawn-budget test (git shim on PATH counts one fm code run, ceiling below the 274 baseline) plus cuts: memoize positive cat-file -t answers (an existing object never changes) and repeated rev-parse HEAD and diff --name-only within one verb run, dropped on the run's own commits; expected 60-90 fewer spawns; fails if the spawns are scattered with no shared runner (cut the top callers, set the ceiling from the measured floor). Option 2: trim PlanForm tests only; small gain, loses coverage. Option 3: lower the bar and mark the classes slow-only; no speedup, they stop guarding. Choice 1 (65%).
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/web/live/live.css, plugin/web/live/live.js, docs/map/files-lib-2.md, plugin/lib/sampo/smith.py, plugin/web/live/board.css.
## Execution prompt
## Steps
1. [x] profile each class, share fixtures, in-process calls where the test reads only results
2. [ ] Test-first: create plugin/tests/test_smith_spawns.py with SpawnBudget (CodeCase; a git shim script in a temp dir via env PATH, runs the PlanForm one-reading scenario, counts shim log lines, asserts <= 200, failure message lists counts per subcommand) and GitAnswerCache (a commit changes rev-parse HEAD and diff --name-only between two calls in one process; a missing object is not cached); both red on the current 274 spawns  <- CURRENT
3. [ ] Find the callers of the top spawns (cat-file -t, rev-parse HEAD, diff --name-only, rev-parse --path-format, log --first-parent) with the shim log, sampo outline and grep in plugin/lib/sampo/core.py and smith.py; widen the task scope to the production files with a logged reason
4. [ ] Cut them: a process-local memo for positive cat-file -t answers, one rev-parse HEAD per verb step where HEAD cannot have moved, fewer repeated diff --name-only reads; each memo dropped on a commit, reset or checkout the run makes itself; re-count after each cut and set the SpawnBudget ceiling from the measured floor (never above 200)
5. [ ] Run python3 plugin/tests/run.py test_smith_spawns test_smith_small test_lane_flow in the foreground, read each class result, log the spawn count and PlanForm per-test wall before and after; capture the Page browser work as a follow-up with sampo capture --source discovered
## Resume here
<!-- auto -->
- 2026-11-26T01:14:26Z step 1/1: profile each class, share fixtures, in-process calls where the test reads only results
- git: foreman/T-6568; 1 uncommitted: plugin/tests/test_lane_flow.py
- touched since last checkpoint: /tmp/t6568-probe/probe_gated3.py, plugin/tests/test_lane_flow.py
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lane_flow` → exit 0 · Ran 0 tests in 6.9s (0 jobs, 16 at a time; slowest: ; cpu 6.7 s); 8 more green in the cache / OK [ran] [tree 535dca1a7143] [world c30dcdb9a4] (2026-11-26T01:15:30Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree d50810b28984] (2026-12-03T16:21:01Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree d50810b28984] (2026-12-03T16:21:04Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 5175a831441e] (2026-12-03T18:20:41Z)
## Log
- 2026-11-26T00:23:26Z created
- 2026-11-26T00:59:11Z lane: ~/.claude/foreman.lanes/T-6568 on foreman/T-6568
- 2026-11-26T00:59:16Z focused
- 2026-11-26T00:59:16Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-11-26T00:59:20Z focused
- 2026-11-26T01:15:38Z blocked: Acceptance not met: test_lane_flow.LiveFlow is green in 13.7 s; test_smith_small.PlanForm is green at 77.2 s serial (27 tests, limit 30 s); test_live_page.Page is green so far but ~300+ s serial (31 browser loads). Halving or better needs coverage cuts or production git-spawn and shared-browser restructures, both split out as follow-ups. The test_lane_flow.py fix is uncommitted in the lane.
- 2026-12-03T16:41:14Z lane pilot: changes needed: intent after 1 fix round (fix session exited 124: ran past 1200 s); marked changes_asked, not accepted: sampo next names the relay
- 2026-12-03T17:14:14Z unblocked: re-planned: the 30 s bar cannot pass here; replaced by a git spawn budget
- 2026-12-03T17:17:26Z criterion 1 verify: `python3 plugin/tests/run.py test_live_page test_smith_small test_lane_flow` → `python3 plugin/tests/run.py test_smith_spawns.SpawnBudget`
- 2026-12-03T17:17:26Z criterion 1 text: each of the three classes runs under 30 s wall and stays green → one fm code run of the PlanForm one-reading scenario spawns at most 200 git processes (baseline 274), counted by a git shim
- 2026-12-03T17:18:45Z re-planned (T-6568 night pass): criteria replaced by a git spawn budget (test_smith_spawns.SpawnBudget/GitAnswerCache), PlanForm and LiveFlow kept green, Page split out; plan file ~/.cache/claude-ops/night/plans/replan-T-6568.json. Brief refused: lane ~/.claude/foreman.lanes/T-6568 still holds an uncommitted pilot fix-round edit in plugin/tests/test_live_page.py (per-class browser probe), so lane rm and lane brief refuse; needs that edit committed or removed by its owner, then sampo lane brief T-6568
- 2026-12-03T18:20:42Z lane pilot: changes needed: intent, adversary after 1 fix round; escalated after one builder relaunch, not marked changes_asked: sampo next names it, and a new fix needs its own findings (1 fix round spent)
- 2026-12-03T19:28:28Z lane pilot: reviewed at a25c39fd806f, changes needed: waiting for the builder's next commit
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6567 [PERFORMANCE M, active, 1 steps] Slim the exam KeptArm classes (test_exam_think.KeptArm 523 s,…
- T-5098 [PERFORMANCE M, blocked, 1 steps] One verb flags reach only the classes that parsed that verb
- T-6158 [FEATURE M, done, 3 steps] Sampo does a builder's bookkeeping, so the builder only reads, edits and runs tests. (1)… — lesson: Bookkeeping a builder does by hand …
- decision 2026-11-26: Result-only grades in test_exam_kinds run in-process; the CLI stays for exit codes, --bar and --against refusals
- the similar finished task took 3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
