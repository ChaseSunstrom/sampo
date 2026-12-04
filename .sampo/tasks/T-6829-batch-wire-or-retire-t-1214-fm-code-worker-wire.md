---
id: T-6829
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/wired.py, plugin/lib/sampo/cli.py, plugin/tests/test_wired.py, plugin/lib/sampo/bench.py]
depends_on: []
source: discovered
created: 2026-11-26T01:51:41Z
updated: 2026-12-03T17:10:50Z
asked: derived
batch: [T-5919, T-6271, T-6284, T-6528]
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_serve -k PlanHeadsFill, sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*', ! grep -qE -- '--until", "2026-' plugin/tests/test_genesis.py]
lane: ~/.claude/foreman.lanes/T-6829
lane_branch: foreman/T-6829
base: 84d5d47c3815a5c23dd7c37aa322df69c44d46b6
base_tree: f4ad622ef4893269e8a0347bb036ecaec9f31315
predict_minutes: 23
predict_attempts: 1
plan0_at: 2026-11-30T09:36:22Z
plan0_scope: [plugin/lib/sampo/wired.py, plugin/lib/sampo/cli.py, plugin/tests/test_wired.py, plugin/lib/sampo/bench.py]
lane_started: 2026-11-30T09:36:25Z
builder_model: haiku
paused_tree: c1754538c26483d2923ff55fc7683e0443b522e2
run_kept: ~/.claude/foreman.lanes/T-6829
parked_tip: 84d5d47c3815a5c23dd7c37aa322df69c44d46b6
parked_for: T-9519
---
# Batch: Wire or retire: T-1214 fm code --worker…; Wire or retire: T-1255 Every bench resu…; Wire or retire: T-1283 Forem…
## Raw request
> T-5919: Wire or retire: T-1214 fm code --worker: an external CLI does the work, and the harness judges its dif…: no real use in 14 days, landed 33.2 days ago
> T-6271: Wire or retire: T-1255 Every bench result records the Claude Code version it ran on, and the Benchmark…: no real use in 14 days, landed 34.2 days ago
> T-6284: Wire or retire: T-1283 Foreman Code TUI: a beautiful, customizable, extendable terminal UI for fm code…: no real use in 14 days, landed 35.1 days ago
> T-6528: Wire or retire: T-1215 fm code bench: grade any model or worker as a Foreman worker on seeded tasks: no real use in 14 days, landed 36 days ago
## Interpretation
Reading 1: do T-5919, T-6271, T-6284, T-6528 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6829. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5919: the fm code --worker path is removed from src — verify with `test -d src && ! grep -rqs -- '--worker' src/`
- [ ] T-6271: every bench result records the Claude Code version it ran on — verify with `pytest -q -k 'bench_records_claude_code_version'`
- [ ] T-6284: the Foreman Code TUI is removed from src — verify with `test -d src && ! grep -rqs 'Foreman Code TUI' src/`
- [ ] T-6528: fm code bench is removed from src — verify with `test -d src && ! grep -rqs 'fm code bench' src/`
## Non-goals
## Approach (options → choice → why)
1. use what exists: keep the four features and wire each into a real caller, with a test that runs it; fails if: no caller can be wired without a design decision the team has not made. 2. do less: mark the four as deprecated in their help text and docs and leave the code in place; likely outcome: dead code stays and the same question returns in 14 days. 3. retire: delete the code paths, their tests and their help entries for all four; fails if: other modules import them, which would force those imports out first. Choice 3 (60%): the four have no real use in 14 days, and removal is cheaper than keeping them wired; the import risk is checked by the same grep gate.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/tests/test_audit.py, plugin/lib/sampo/core.py, plugin/tests/test_lanes.py, plugin/lib/sampo/train.py; past FIXes T-6188, T-6677, T-6723, T-6768, T-6896.
## Execution prompt
## Steps
1. [ ] T-5919: Wire or retire: T-1214 fm code --worker: an external CLI does the work, and the harness…
2. [x] T-6271: Wire or retire: T-1255 Every bench result records the Claude Code version it ran on, and…
3. [ ] T-6284: Wire or retire: T-1283 Foreman Code TUI: a beautiful, customizable, extendable terminal…  <- CURRENT
4. [ ] T-6528: Wire or retire: T-1215 fm code bench: grade any model or worker as a Foreman worker on…
## Resume here
## Docs impact
## Verification evidence
- (step 2) `pytest -q -k 'bench_records_claude_code_version'` → exit 0 · .                                                                        [100%] / 1 passed, 20251 deselected in 11.44s [ran] [tree c1754538c264] [world c30dcdb9a4] (2026-11-30T09:38:24Z)
## Log
- 2026-11-26T01:51:41Z created
- 2026-11-29T11:22:21Z planning pass: wrote approach, criteria from one model call
- 2026-11-29T17:22:36Z planning pass: scope plugin/lib/sampo/wired.py, plugin/lib/sampo/cli.py, plugin/tests/test_wired.py, plugin/lib/sampo/bench.py
- 2026-11-30T09:36:21Z lane: ~/.claude/foreman.lanes/T-6829 on foreman/T-6829
- 2026-11-30T09:36:22Z focused
- 2026-11-30T09:36:22Z predicted from its closes: 23 min, 1 attempt(s)
- 2026-11-30T09:38:28Z scope widened: plugin/tests/test_bench.py (T-6271: renamed the version test so its name carries bench_records_claude_code_version; the test body is unchanged)
- 2026-11-30T09:38:34Z blocked: Only T-6271 is met (step 2: bench_records_claude_code_version passes). T-5919, T-6284 and T-6528 ask for removal, and the plan's retire choice fails its own precondition: fm run --runner reaches fm code --worker (serve._session_cmd), fm new check loads user extensions through smithtui, louhi.py and scene.py read fm code bench results. Removing them needs design calls the batch doesn't make, so each needs its own task. Criteria 1, 3 and 4 also test 'src/', which this repo doesn't have. Decision recorded (wire for now). Planner verify commands: test_serve PlanHeadsFill passes (12 tests); GIL decision present; test_genesis has no '--until ", "2026-' match.
- 2026-12-03T17:10:50Z unblocked
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8360 [FEATURE M, planned, 4 steps] Batch: Wire or retire: T-1300 Foreman Code TUI…; Wire or retire: T-1320 Can you show bet…; Wire or retire: T-1327 Neste…
- T-6855 [FEATURE M, done, 2 steps] Batch: Custom art engine for cards: procedural…; SVG panel variety: every panel kind get… — lesson: A flag that a sibling mode silently…
- T-6768 [FIX M, done, 2 steps] Batch: FIX: a multi-line --step is cut to its …; Audit results are stored cut at about 4… — lesson: A text cut or join belongs in every pat…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- similar finished tasks took 2–2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_baseline_close.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/cli.py, plugin/lib/sampo/wired.py; re-ground the plan against them before editing
