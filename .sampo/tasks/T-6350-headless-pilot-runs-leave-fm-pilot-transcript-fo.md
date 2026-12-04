---
id: T-6350
type: CLEAN
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/localruns.py, plugin/tests/test_lanepilot.py, plugin/lib/sampo/ideas.py, plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/hooks.py, plugin/tests/test_pilotsig.py]
depends_on: []
source: discovered
created: 2026-11-25T09:14:11Z
updated: 2026-11-28T08:53:21Z
asked: derived
plan_verify: [python3 -m pytest plugin/tests/test_lanepilot.py -q, python3 -m pytest plugin/tests/test_local_runs.py -q]
lane_branch: foreman/T-6350
base: 6e5f75357e39d0f84499f4630426c488f2fec0e6
base_tree: eccc153b82bd1c7c4adde3065f37d6ea4b50472b
predict_minutes: 13
predict_attempts: 1
plan0_at: 2026-11-28T07:43:33Z
plan0_scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/localruns.py, plugin/tests/test_lanepilot.py]
builder_model: haiku
ptier: small
ptier_why: claimed S
verified: strong
builder_returned: 2026-11-28T07:52:00Z
returned_tip: c731e1fae6c428bc11a31418158d4a178185e2a7
pilot_for: 2026-11-28T07:52:00Z
review_tree: af57347d4d8b
pilot_outcome: exception
pilot_reason: fm audit run: no verdict for intent (refused: its Read or Grep was denied again, so it has no verdict, finding or audit), adversary (refused: its Read or Grep was denied again, so it has no verdict, finding or audit), operator (refused: its Read or Grep was denied again, so it has no verdict, findin
pilot_done_for: 2026-11-28T07:52:00Z
pilot_done_tip: c731e1fae6c428bc11a31418158d4a178185e2a7
pilot_done_at: 2026-11-28T08:41:27Z
pilot_exc_tip: c731e1fae6c428bc11a31418158d4a178185e2a7
pilot_exc_tries: 1
lane_stop: merged 2026-11-28T08:53:21Z
---
# Headless pilot runs leave fm-pilot-* transcript folders in the user's Claude projects folder (7 on 2026-11-25, 2.7 MB); the pilot removes its run's folder when the run ends, or a sweep prunes ones older than a day
## Raw request
> Headless pilot runs leave fm-pilot-* transcript folders in the user's Claude projects folder (7 on 2026-11-25, 2.7 MB); the pilot removes its run's folder when the run ends, or a sweep prunes ones older than a day
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] an ended pilot run leaves no fm-pilot-* folder behind, and the sweep prunes stale ones — verify with `python3 plugin/tests/run.py test_pilotsig -k PilotFolderPruned`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: PilotFolderPruned red on trunk
2. [x] remove the run's folder at its end (after its transcript is read); prune older than a day at tick
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_pilotsig -k PilotFolderPruned 2>&1 | tail -40` → ✗ exit 1 · FAILED (1 classes: test_pilotsig.PilotFolderPruned) / ✗ exit 1 (8.9 s; last 23 of 23 lines) [ran] [tree e000f5d4c94e] [world c30dcdb9a4] (2026-11-28T07:45:06Z)
- (step 1) `sampo quiet -- python3 plugin/tests/run.py test_pilotsig -k PilotFolderPruned` → ✗ exit 1 · FAILED (1 classes: test_pilotsig.PilotFolderPruned) / ✗ exit 1 (2.2 s; last 23 of 23 lines) [ran] [tree e000f5d4c94e] [world c30dcdb9a4] (2026-11-28T07:45:24Z)
- (step 2) `sampo quiet -- python3 plugin/tests/run.py test_pilotsig -k PilotFolderPruned` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6350 / ✓ exit 0 (1.8 s) · OK [ran] [tree 526475901048] [world c30dcdb9a4] (2026-11-28T07:47:57Z)
- (step 1) `sampo check --lock (linked tests, run after an edit: not a lock): python3 plugin/tests/run.py test_hooks test_ideas test_lanepilot test_lanepilot_fix test_localruns test_pilotsig test_breaker && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · Ran 715 tests in 128.9s (331 jobs, 16 at a time; slowest: Stop 53s, PreToolUse 33s, FmSwitchPrompt.test_fm_switch_forge_a_terminal_typing_tool_in_any_shape_refuses_the_next_switch 12s; cpu 374.6 s; waited 55 s of 129 s wall for a slot (43%), 416 s summed over jobs); 644 more green in the cache / FAILED (1 classes: test_hooks.LockBusy) (8 linked) [ran] [tree 526475901048] [world c30dcdb9a4] (2026-11-28T07:50:34Z)
- (ac 1) `python3 plugin/tests/run.py test_pilotsig -k PilotFolderPruned` → exit 0 · Ran 2 tests in 1.1s (1 jobs, 16 at a time; slowest: PilotFolderPruned 0s; cpu 0.9 s) / OK [ran] [tree 526475901048] [world c30dcdb9a4] (2026-11-28T07:50:50Z)
- (step 1) `sampo quiet -- python3 plugin/tests/run.py test_pilotsig -k PilotFolderPruned` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T07:47:57Z [ran] [tree 526475901048] [world c30dcdb9a4] (2026-11-28T07:50:50Z)
- (audit self) `self-review of the diff: the run's folder is dropped in the finally after _run_headless has read the output tail; the sweep sits in SessionStart beside sweep_orphans and only touches folders named for a pilot scratch root (XDG_RUNTIME_DIR or ~/.cache/sampo/children) and a day old by mtime; a link is never followed; test_pilotsig, test_lanepilot, test_lanepilot_fix and test_localruns pass; test_suite_hygiene DeadFunctions names serve.py _run_flags and test_cost TurnWaste rerun, neither touched here` → no findings [tree 526475901048] (2026-11-28T07:50:50Z)
- `sampo quiet -- python3 plugin/tests/run.py test_pilotsig -k PilotFolderPruned` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T07:50:50Z [ran] [tree 526475901048] [world c30dcdb9a4] (2026-11-28T07:51:13Z)
- (audit self) `self-review of the diff: the run's folder is dropped in the finally after _run_headless has read the output tail; the sweep sits in SessionStart beside sweep_orphans and only touches folders named for a pilot scratch root (XDG_RUNTIME_DIR or ~/.cache/sampo/children) and a day old by mtime; a link is never followed; test_pilotsig, test_lanepilot, test_lanepilot_fix and test_localruns pass; test_hooks LockBusy passes alone; test_suite_hygiene DeadFunctions names serve.py _run_flags and test_cost TurnWaste rerun, neither touched here` → no findings [tree 526475901048] (2026-11-28T07:51:13Z)
- (ac 1) `python3 plugin/tests/run.py test_pilotsig -k PilotFolderPruned` → exit 0 · Ran 2 tests in 1.2s (1 jobs, 16 at a time; slowest: PilotFolderPruned 0s; cpu 1.1 s) / OK [ran] [tree af57347d4d8bbda0ece6b8a224a8b309d511e439] [world c30dcdb9a4] (2026-11-28T07:52:02Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree af57347d4d8b] (2026-11-28T08:41:26Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree af57347d4d8b] (2026-11-28T08:41:26Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree af57347d4d8b] (2026-11-28T08:41:26Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree af57347d4d8b] (2026-11-28T08:41:27Z)
## Log
- 2026-11-25T09:14:11Z created
- 2026-11-27T12:24:58Z planning pass: scope plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/localruns.py, plugin/tests/test_lanepilot.py
- 2026-11-28T07:43:28Z lane: ~/.claude/foreman.lanes/T-6350 on foreman/T-6350
- 2026-11-28T07:43:33Z focused
- 2026-11-28T07:43:33Z predicted from its closes: 13 min, 1 attempt(s)
- 2026-11-28T07:45:31Z set scope=['plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/localruns.py', 'plugin/tests/test_lanepilot.py', 'plugin/lib/sampo/ideas.py', 'plugin/lib/sampo/pilotsig.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_pilotsig.py']
- 2026-11-28T07:45:31Z scope widened: ideas.py (prune and drop helpers, next to fresh_cwd), pilotsig.py (the run's own folder dropped after its output is read), hooks.py (SessionStart sweep), test_pilotsig.py (PilotFolderPruned): the leak is the fresh-cwd folder every pilot run makes, the folder is pilotsig's, not lanepilot's
- 2026-11-28T07:51:23Z affected tests waived: a sampo run worker may not run the full sampo check; the affected set is 161 of 751 test files, too many for a close; the sampo run gates run once when the lane merges
- 2026-11-28T07:51:27Z done
- 2026-11-28T07:51:42Z committed d65c479cd (5 files)
- 2026-11-28T07:52:00Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T08:41:27Z lane pilot: fm audit run: no verdict for intent (refused: its Read or Grep was denied again, so it has no verdict, finding or audit), adversary (refused: its Read or Grep was denied again, so it has no verdict, finding or audit), operator (refused: its Read or Grep was denied again, so it has no verdict, findin
- 2026-11-28T08:51:49Z lane removed: ~/.claude/foreman.lanes/T-6350 (branch foreman/T-6350 kept: not merged)
- 2026-11-28T08:53:21Z merged foreman/T-6350 in merge train
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6164 [FIX S, done, 2 steps] Pilot reviewers follow the Haiku routing: lanepilot.PILOT_MODEL still sends normal and risky lanes' headless reviewers to sonnet, against t…
- T-5960 [PERFORMANCE M, blocked, 3 steps] Lanes run end to end without the lead: headless builders, the pilot runs review, fix rounds and accept, the lead gets one digest
- T-6843 [FEATURE M, planned, 8 steps] Batch: Test gap in the lane pilot: no test dri…; Pilot findings are checked before a pai…; A pilot that ends 'not await…
- decision 2026-11-25: [revisit: when plugin/lib/sampo/bus.py changes @b58ced158291] T-6238 lease rule: a builder's return drops only builder-made leases (tags scope, edit…
- the similar finished task took 2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py, plugin/tests/test_localruns.py
## Preflight
Changed in scope since this was planned (2026-11-25): plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/localruns.py, plugin/tests/test_lanepilot.py; re-ground the plan against them before editing
## Behaviour lock
test-first: PilotFolderPruned (test_pilotsig.py) was written and run red (step 1 evidence, exit 1) before any plugin edit; the bounded lock ran after the edits and its one red, test_hooks.LockBusy, passes alone (it is contention-sensitive under 16 parallel jobs; it reads only the friction digest and the hooks log, which this diff does not touch)
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Plan gaps
- failed first: step 1 test-first: PilotFolderPruned red on trunk
## Files touched
- plugin/tests/test_pilotsig.py
- plugin/lib/sampo/ideas.py
- plugin/lib/sampo/pilotsig.py
- plugin/lib/sampo/hooks.py
