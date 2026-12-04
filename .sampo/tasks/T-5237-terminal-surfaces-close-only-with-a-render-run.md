---
id: T-5237
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/concerns.py, plugin/tests/test_seen_terminal.py, plugin/tests/test_concerns_seen.py]
depends_on: [T-5026]
source: user
created: 2026-11-19T06:12:51Z
updated: 2026-11-25T17:13:55Z
parent: T-4322
big_key: c4
big_sig: 1d65d8e5
harness_plan: big
lane: ~/.claude/foreman.lanes/T-5237
builder_model: haiku
lane_branch: foreman/T-5237
base: d9ea18a014a228e07c1f385906cbabb1674a4336
base_tree: 7c42f6fc033360d176ff519859a0438d8a1c4b6c
predict_minutes: 39
predict_attempts: 1
plan0_at: 2026-11-25T17:01:17Z
plan0_scope: [plugin/lib/sampo/concerns.py, plugin/tests/test_seen_terminal.py]
lane_started: 2026-11-25T17:01:20Z
review_tree: 3d5eaddd779b
changes_asked: ac41e13c8f8d5c1a6
changes_asked_at: 2026-11-25T17:09:30Z
changes_asked_tree: 3d5eaddd779b
ptier: normal
ptier_why: claimed M; 269 changed lines
verified: strong
---
# Terminal surfaces close only with a render run
## Raw request
> Child c4 of T-4322 (Built means used, done means seen): Terminal surfaces close only with a render run
## Interpretation
T-4322's Design, the interfaces this child touches:
- note: c3 and c6 share outcomes.py, night.py and doctor.py with lanes T-3951 (outcomes.py +84), T-3265 (night.py +49 -12) and T-5039 (doctor.py +49): additive edits, not rewrites; T-4319 children touch cli.py, not concerns.py
## Assumptions (confidence)
## Acceptance criteria
- [x] a task whose scope or edits touch a TUI screen, a mods hook, a statusline or plugin/lib/sampo/watch.py is refused at close until a green run after its last edit renders that file (the core._need_tui rule: a run naming the file stem, claude plugin test for a mod hook), and a surface waiver still closes it — verify with `python3 plugin/tests/run.py test_seen_terminal`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_concerns_seen.py, plugin/tests/test_concerns_hold.py, plugin/lib/sampo/hooks.py, plugin/tests/test_concerns.py, plugin/tests/test_concerns_repeat.py.
## Execution prompt
## Steps
1. [x] write failing test_seen_terminal: a mods hook edit with unit runs only is refused, claude plugin test after the edit closes it, a run before the edit does not count, a watch.py edit closes with sampo watch --once after it
2. [x] concerns.py: user_facing keeps terminal paths and watch.py, _paths_gap clears them with the core._need_tui render rule
## Resume here
<!-- auto -->
- 2026-11-25T17:08:30Z steps 2/2 done
- git: foreman/T-5237; 3 uncommitted: plugin/lib/sampo/concerns.py, plugin/tests/test_concerns_seen.py, plugin/tests/test_seen_terminal.py
- touched since last checkpoint: plugin/tests/test_seen_terminal.py, plugin/lib/sampo/concerns.py, plugin/tests/test_concerns_seen.py
## Docs impact
none: no doc states the old rule; concerns.py docstrings updated
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_seen_terminal` → exit 0 · Ran 0 tests in 12.0s (0 jobs, 16 at a time; slowest: ; cpu 10.8 s); 9 more green in the cache / OK [ran] [tree 3d5eaddd779b] [world c30dcdb9a4] (2026-11-25T17:05:08Z)
- (step 2) `python3 plugin/tests/run.py test_seen_terminal test_concerns_seen test_concerns test_concerns_hold test_concerns_repeat` → exit 0 · Ran 0 tests in 13.9s (0 jobs, 16 at a time; slowest: ; cpu 12.0 s); 154 more green in the cache / OK [ran] [tree 3d5eaddd779b] [world c30dcdb9a4] (2026-11-25T17:05:23Z)
- (ac 1) `python3 plugin/tests/run.py test_seen_terminal` → exit 0 · Ran 0 tests in 12.0s (0 jobs, 16 at a time; slowest: ; cpu 10.7 s); 9 more green in the cache / OK [ran] [tree 3d5eaddd779b] [world c30dcdb9a4] (2026-11-25T17:05:36Z)
- (step 1) `python3 plugin/tests/run.py test_seen_terminal` → exit 0 · Ran 0 tests in 12.2s (0 jobs, 16 at a time; slowest: ; cpu 10.8 s); 14 more green in the cache / OK [ran] [tree 4aa5f124af39] [world c30dcdb9a4] (2026-11-25T17:12:19Z)
- (step 2) `python3 plugin/tests/run.py test_seen_terminal test_concerns_seen test_concerns test_concerns_hold test_concerns_repeat` → exit 0 · Ran 0 tests in 14.8s (0 jobs, 16 at a time; slowest: ; cpu 12.7 s); 159 more green in the cache / OK [ran] [tree 4aa5f124af39] [world c30dcdb9a4] (2026-11-25T17:12:35Z)
- (ac 1) `python3 plugin/tests/run.py test_seen_terminal` → exit 0 · Ran 0 tests in 13.6s (0 jobs, 16 at a time; slowest: ; cpu 11.5 s); 14 more green in the cache / OK [ran] [tree 4aa5f124af39] [world c30dcdb9a4] (2026-11-25T17:12:50Z)
- (ac 1) `python3 plugin/tests/run.py test_seen_terminal` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T17:12:50Z [ran] [tree 4aa5f124af39] [world c30dcdb9a4] (2026-11-25T17:13:25Z)
- (audit intent) `fm-reviewer pass (intent, adversary, edge); 6 findings, 4 fixed test-first, 2 captured; test_seen_terminal + concerns suites 159 green` → glob scope terminal entries now expanded and rendered; mod hook and watch.py gates hold [tree 4aa5f124af39] (2026-11-25T17:13:25Z)
- (audit adversary) `fm-reviewer pass (intent, adversary, edge); 6 findings, 4 fixed test-first, 2 captured; test_seen_terminal + concerns suites 159 green` → ; and newline-chained runs no longer clear the gate; stem substring kept as the core rule, captured [tree 4aa5f124af39] (2026-11-25T17:13:25Z)
- (audit edge) `fm-reviewer pass (intent, adversary, edge); 6 findings, 4 fixed test-first, 2 captured; test_seen_terminal + concerns suites 159 green` → vendored watch.py skipped; a glob matching nothing is no file; run start time captured [tree 4aa5f124af39] (2026-11-25T17:13:25Z)
## Log
- 2026-11-19T06:12:51Z created
- 2026-11-19T06:19:32Z set depends_on=['T-5026']
- 2026-11-25T17:01:06Z lane: ~/.claude/foreman.lanes/T-5237 on foreman/T-5237
- 2026-11-25T17:01:17Z focused
- 2026-11-25T17:01:17Z predicted from its closes: 39 min, 1 attempt(s)
- 2026-11-25T17:01:21Z focused
- 2026-11-25T17:03:30Z scope widened: plugin/tests/test_concerns_seen.py — its terminal-UI test asserted the old 'not gated' rule that step 2 reverses; updated to the render-run rule
- 2026-11-25T17:04:50Z set scope=['plugin/lib/sampo/concerns.py', 'plugin/tests/test_seen_terminal.py', 'plugin/tests/test_concerns_seen.py']
- 2026-11-25T17:13:00Z lenses: intent/adversary/edge reviewed by one fm-reviewer; 4 of 6 findings fixed with tests (; masking, glob scope, vendored watch.py, close-path test); 2 skipped and captured (stem substring + run start time; cost.py siblings)
- 2026-11-25T17:13:16Z follow-ups settled: f-ae749e52 captured T-6459
- 2026-11-25T17:13:55Z done
## Follow-ups captured
- [captured T-6459] FIX: cost.py splits commands on ; like concerns._renders did before T-5237 (cost.py:406, cost.py:3100): check whether a tail after ; can mask a failure there (f-ae749e52 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-5240 [FEATURE S, planned, 2 steps] Modules and scripts that render a page count as what the user looks at
- T-5241 [FEATURE S, planned, 2 steps] Doctor warns when the unwired count grew
- T-5239 [FEATURE M, planned, 2 steps] The census holds the unwired list and runs each night
- decision 2026-11-14: [confidence: 90%] Snapshot before a one-way step: reproduce the refused close for a lane-built CLEAN task; failing tests in plugin/tests/test_lane_b…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_concerns.py
## Preflight
Changed in scope since this was planned (2026-11-19): plugin/lib/sampo/concerns.py; re-ground the plan against them before editing
## Lessons
- a gate's tests must call the close path, not only the helper: the CLI close test caught wiring the unit tests could not
## Files touched
- plugin/tests/test_seen_terminal.py
- plugin/lib/sampo/concerns.py
- plugin/tests/test_concerns_seen.py
