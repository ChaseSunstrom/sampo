---
id: T-8280
type: RESEARCH
tier: M
status: blocked
priority: normal
scope: [plugin/lib/sampo/louhi.py, plugin/lib/sampo/research.py, plugin/lib/sampo/models.py]
depends_on: []
source: followup
created: 2026-11-29T23:25:08Z
updated: 2026-11-30T03:48:53Z
asked: derived
batch: [T-3986, T-7520]
planned_by: run-plan
plan_verify: [sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*']
base: cf3fd0a180523d49d29f2e49a8365f5762a016b6
base_tree: 4e5615f16f87e9389d0856bddd5ada66b885426f
predict_minutes: 7
predict_attempts: 1
plan0_at: 2026-11-30T03:44:46Z
plan0_scope: [plugin/lib/sampo/louhi.py, plugin/lib/sampo/research.py, plugin/lib/sampo/models.py]
builder_model: haiku
paused_tree: 4e5615f16f87e9389d0856bddd5ada66b885426f
---
# Batch: RESEARCH: rerun the T-3952 Louhi ladder…; Model-matched T-5498 before/after: 20 S…
## Raw request
> T-3986: RESEARCH: rerun the T-3952 Louhi ladder A/B with more n (2+ languages, 3 seeds) before changing routing: Haiku-then-Sonnet 21/35 vs equal-attempts Sonnet 17/35 isn't significant at n=35
> T-7520: RESEARCH: model-matched T-5498 before/after: 20 Sonnet builder runs after 2026-11-22 03:01Z vs 20 before (current 5 vs 5 mixes Haiku and Sonnet; 20 vs 20 medians show turns 77 to 62, cache-read 3.72M to 3.30M, Sonnet-only n=8 after)
## Interpretation
Reading 1: do T-3986, T-7520 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8280. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3986: RESEARCH: rerun the T-3952 Louhi ladder A/B with more n (2+ languages, 3 seeds) before… works — verify with `sampo research show louhi-ladder-ab-rerun`
- [ ] T-7520: Model-matched T-5498 before/after: 20 Sonnet builder runs after 2026-11-22 03:01Z vs 20… works — verify with `sampo research show model-matched-t5498-before-after`
## Non-goals
## Approach (options → choice → why)
1. use what exists: rerun the existing T-3952 Louhi ladder harness with more n (2+ languages, 3 seeds), and for T-7520 read the existing per-run records filtered to Sonnet builder runs by their model field; fails if: the harness has no seed or language flag, so 3 seeds need a change first. 2. do less: rerun one language with 3 seeds and report the Sonnet-only before/after on the 8 runs; likely outcome: criterion 1 fails, since it needs 2+ languages. 3. write a new research harness for both members; fails if: it duplicates the T-3952 harness and the runs drift from it. Choice 1 (60%): the existing harness and records are the cheapest route to a usable n, and no routing change follows from this task alone; confidence is moderate because the harness flags were not read here. The two criteria name research notes that this task creates.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_research.py, plugin/tests/test_claude_gate.py, plugin/tests/test_models.py, plugin/tests/test_louhi_models.py, plugin/lib/sampo/cli.py; past FIXes T-5504, T-6677, T-7781.
## Execution prompt
## Steps
1. [ ] T-3986: RESEARCH: rerun the T-3952 Louhi ladder A/B with more n (2+ languages, 3 seeds) before…  <- CURRENT
2. [x] T-7520: Model-matched T-5498 before/after: 20 Sonnet builder runs after 2026-11-22 03:01Z vs 20…
## Resume here
## Docs impact
## Verification evidence
- (step 2) `sampo research show model-matched-t5498-before-after | grep -q 'Stratified by task type' && echo ok` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-8280 / ok [ran] [tree 4e5615f16f87] [world c30dcdb9a4] (2026-11-30T03:48:34Z)
## Log
- 2026-11-29T23:25:08Z created
- 2026-11-30T02:47:23Z planning pass: fill refused: the reply has no usable approach, criteria
- 2026-11-30T03:44:00Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T03:44:34Z planning pass: scope plugin/lib/sampo/louhi.py, plugin/lib/sampo/research.py, plugin/lib/sampo/models.py
- 2026-11-30T03:44:43Z lane: ~/.claude/foreman.lanes/T-8280 on foreman/T-8280
- 2026-11-30T03:44:46Z focused
- 2026-11-30T03:44:46Z predicted from its closes: 7 min, 1 attempt(s)
- 2026-11-30T03:45:16Z focused
- 2026-11-30T03:48:42Z blocked: T-3986 cannot run under the standing rule: the louhi ladder rerun uses Claude-model arms (Haiku, Sonnet, Opus), and the 2026-11-22 rule bars them until the user lifts it. T-3986 stays captured for that call. T-7520 is done: research note model-matched-t5498-before-after (stratified by type and tier: the 20-vs-20 drop is a mix artifact; FEATURE M only falls, total median turns rise 49 to 60).
- 2026-11-30T03:48:53Z lane removed: ~/.claude/foreman.lanes/T-8280
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6837 [FEATURE M, blocked, 7 steps] Batch: Measure per-class test-cache misses by …; Measure the share of hook calls that fa…; Measure how much of the buil…
- T-8294 [PERFORMANCE M, done, 2 steps] Batch: Sampo misses: the report cache stats ev…; PERF: concerns.fold recomputes each don… — lesson: the folder-stamp racy guard mea…
- T-6627 [SECURITY S, done, 2 steps] Batch: Guard: write classification never treat…; Guard: _EVAL_WORD (fmguard ~834) misses…
- decision 2026-11-08: Adopt a two-rung Haiku-then-Sonnet ladder for exam-style plain sessions (21/35 pass at $0.060 per pass vs all-Sonnet 16/35 at $0.129, and 17/35 at $…
- similar finished tasks took 2–2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_core.py, plugin/tests/test_mint.py, plugin/tests/test_models.py, plugin/tests/test_moons_scale.py, plugin/tests/test_rename_scan.py, plugin/…
