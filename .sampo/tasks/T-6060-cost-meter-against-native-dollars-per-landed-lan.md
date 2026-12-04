---
id: T-6060
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-23T00:45:38Z
updated: 2026-11-23T02:30:05Z
asked: verbatim
builder_model: sonnet
base: f3558830f937f4eff39b7291a92469773fe1f021
base_tree: ea413cae415e928588c28bd648ce29eb3385e5aa
predict_minutes: 42
predict_attempts: 1
plan0_at: 2026-11-23T00:55:43Z
plan0_scope: []
pilot_for: 2026-11-23T01:26:00Z
review_tree: 770cbf15998a
pilot_tip: ff7c147fb7e522e8bdbfba0b3ae07c3a5f745cd6
pilot_done_for: 2026-11-23T01:26:00Z
pilot_done_tip: ff7c147fb7e522e8bdbfba0b3ae07c3a5f745cd6
pilot_outcome: changes
builder_returned: 2026-11-23T01:26:00Z
reviewed_tip: ff7c147fb7e522e8bdbfba0b3ae07c3a5f745cd6
ptier: normal
ptier_why: claimed M; 9 files; 527 changed lines; no linked test for plugin/data/model-prices.json, plugin/data/native-reference.json, plugin/lib/sampo/cli.py, 3 left out
accepted_tip: ff7c147fb7e522e8bdbfba0b3ae07c3a5f745cd6
accepted_at: 1795397225.5
lane_stop: merged 2026-11-23T01:36:48Z
verified: strong
unproven: [docs]
---
# Cost meter against native: dollars per landed lane across all roles (lead, builders,…
## Raw request
> FEATURE: Cost meter against native: dollars per landed lane across all roles (lead, builders, reviewers, rivals, fixers, cards), cache-weighted (cache read, cache write and output priced separately), shown in sampo cost and the Board with the 10x target line (one tenth of the plain Claude Code reference) and the trend per day
> CONTEXT: the user's goal (2026-11-22): "not just cost saving for you, but all subagents, etc. 10x cheaper than native claude code, as the goal"; measured: exam s8-049 Sampo $1.83 vs plain Claude Code $0.93 per solved task (~2x MORE); per landed lane lead 465k, builder 778k, reviewer 293k tokens
> CONTEXT: a builder subagent alone is roughly a native Claude Code session doing the task, so 10x cheaper than native means Claude tokens per task must fall ~20x from today: work moves off Claude (local models, scripts) and every Claude call carries far less context
> CONTEXT: no Claude-model exam or bench runs; measure from real lane telemetry; every feature works in Claude Code and headless/local runs
> DONE-WHEN: sampo cost --vs-native prints dollars per landed lane by role, the plain-CC reference and the ratio, and the Board shows the ratio's daily trend
## Interpretation
The user's target is 10x cheaper than plain Claude Code per solved task, across every role. Today nothing prints dollars per landed lane next to a native reference, so no change can be judged against the target. Reading 1 (chosen): sampo cost --vs-native prices the existing per-lane-by-role tokens (cost.py T-5950: input, cache read, cache write, output per role) with a per-model-family price table, adds the native reference (the plain-Claude-Code arm's median dollars per solved task from the recorded exam results, with its n and date; a per-lane builder-alone proxy shown beside it), prints the ratio and the 10x line, and the live page shows the ratio's daily trend. Reading 2: estimate native per lane from diff size; ruled out, an uncalibrated model of native cost would be a made-up number.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo cost --vs-native prints dollars per landed lane by role (lead, builder, reviewer, rival, fixer, cards) priced per token kind and model family, the native reference with its source and n, the ratio, and the 10x line; a lane built by a local model counts zero dollars for that role — verify with `python3 plugin/tests/run.py test_cost -k VsNative`
- [x] the live page shows the native ratio's daily trend over 14 days with the 10x line, from the same numbers — verify with `python3 plugin/tests/run.py test_live -k NativeRatio`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: cost.py's lane-by-role rollup (_role_of, PER_LANE_ROLES, the median table), its WEIGHTS/WRITE_1H cache pricing, the exam result records (examgrade.py; find the plain arm's per-task dollars), and the live page's panel collectors (live.py COLLECTORS); add one price table (per model family, per token kind, in one data file with its date) and the --vs-native view; local-model tokens price at zero dollars but are counted. fails if: no exam record holds the plain arm's dollars: then the reference is the stored s8-049 figure ($0.93, n=1) marked as such until a measured one exists, never a guess. 2) A separate cost service. fails if: duplicates cost.py. 3) Do less: print tokens only. fails if: the target is in dollars and cache reads are priced at a tenth of input. Choice 1 (85%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: VsNative (synthetic lanes by role and model, a local-model lane, missing reference) and NativeRatio, red on trunk; if the live page's tests live elsewhere (grep plugin/tests for COLLECTORS), fix the verify with sampo task ac ID edit 2 --verify
2. [x] price table + --vs-native view in cost.py; the reference from exam records with source and n
3. [x] live page panel: daily ratio trend with the 10x line
## Resume here
<!-- auto -->
- 2026-11-23T01:17:36Z steps 3/3 done
- git: worktree-agent-ae21e8e92466122c4; 0 uncommitted
## Docs impact
docs/map/ops-2.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_cost -k VsNative` → ✗ exit 1 · Ran 6 tests in 4.1s (1 jobs, 16 at a time; slowest: VsNative 0s; cpu 1.2 s) / FAILED (1 classes: test_cost.VsNative) [ran] [tree 203c98891ea3] [world c30dcdb9a4] (2026-11-23T00:57:56Z)
- (ac 1) `python3 plugin/tests/run.py test_cost -k VsNative 2>&1 | tail -30` → ✗ exit 1 · Ran 6 tests in 1.9s (1 jobs, 16 at a time; slowest: VsNative 0s; cpu 1.3 s) / FAILED (1 classes: test_cost.VsNative) [ran] [tree 8521c554e3ba] [world c30dcdb9a4] (2026-11-23T00:58:45Z)
- (ac 1) `python3 plugin/tests/run.py test_cost -k VsNative 2>&1 | tail -40` → ✗ exit 1 · Ran 6 tests in 2.6s (1 jobs, 16 at a time; slowest: VsNative 1s; cpu 1.5 s) / FAILED (1 classes: test_cost.VsNative) [ran] [tree 5999800bf30b] [world c30dcdb9a4] (2026-11-23T00:58:56Z)
- (ac 2) `python3 plugin/tests/run.py test_live -k NativeRatio 2>&1 | tail -20` → exit 0 · Ran 4 tests in 2.2s (1 jobs, 16 at a time; slowest: NativeRatio 1s; cpu 1.6 s) / OK [ran] [tree 20e71feb7131] [world c30dcdb9a4] (2026-11-23T00:59:39Z)
- (step 2) `python3 plugin/tests/run.py test_live -k NativeRatio 2>&1 | tail -20` → exit 0 · Ran 4 tests in 2.2s (1 jobs, 16 at a time; slowest: NativeRatio 1s; cpu 1.6 s) / OK [ran] [tree 20e71feb7131] [world c30dcdb9a4] (2026-11-23T00:59:39Z)
- (step 1) `python3 plugin/tests/run.py test_cost -k VsNative` → exit 0 · Ran 6 tests in 9.9s (1 jobs, 16 at a time; slowest: VsNative 1s; cpu 1.5 s; waited 8 s of 10 s wall for a slot (80%), 8 s summed over jobs) / OK [ran] [tree 86499b57b2a2] [world c30dcdb9a4] (2026-11-23T01:06:56Z)
- (step 2) `python3 plugin/tests/run.py test_cost -k VsNative` → exit 0 · Ran 6 tests in 1.9s (1 jobs, 16 at a time; slowest: VsNative 1s; cpu 1.5 s) / OK [ran] [tree 86499b57b2a2] [world c30dcdb9a4] (2026-11-23T01:06:59Z)
- (step 3) `python3 plugin/tests/run.py test_live -k NativeRatio` → exit 0 · Ran 4 tests in 2.0s (1 jobs, 16 at a time; slowest: NativeRatio 1s; cpu 1.5 s) / OK [ran] [tree 86499b57b2a2] [world c30dcdb9a4] (2026-11-23T01:07:01Z)
- (ac 1) `python3 plugin/tests/run.py test_cost -k VsNative` → ✗ exit 1 · Ran 11 tests in 2.1s (1 jobs, 16 at a time; slowest: VsNative 1s; cpu 1.7 s) / FAILED (1 classes: test_cost.VsNative) [ran] [tree 7d3635dfef49] [world c30dcdb9a4] (2026-11-23T01:20:19Z)
- (ac 1) `python3 plugin/tests/run.py test_cost -k VsNative` → exit 0 · Ran 11 tests in 2.5s (1 jobs, 16 at a time; slowest: VsNative 1s; cpu 1.7 s) / OK [ran] [tree 770cbf15998a] [world c30dcdb9a4] (2026-11-23T01:25:40Z)
- (ac 2) `python3 plugin/tests/run.py test_live -k NativeRatio` → exit 0 · Ran 6 tests in 3.3s (1 jobs, 16 at a time; slowest: NativeRatio 2s; cpu 1.8 s) / OK [ran] [tree 770cbf15998a] [world c30dcdb9a4] (2026-11-23T01:25:45Z)
- (audit intent) `pilot 5-lens review, one fix round: fails closed with no price table, unknown Claude family priced dearest, reference labelled not measured` → ok [tree 770cbf15998a] (2026-11-23T01:27:03Z)
- (audit edge) `missing or corrupt price table gives no dollars and no ratio, never met; 91 test_cost tests green; one test_live flake passed alone` → ok [tree 770cbf15998a] (2026-11-23T01:27:03Z)
- (audit maintainer) `prices/model_family/usd/vs_native split, docs/map/ops-2.md updated, headless children named as not yet counted (T-6071)` → ok [tree 770cbf15998a] (2026-11-23T01:27:04Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 770cbf15998a] (2026-11-23T01:28:16Z)
- (ac 1) `python3 plugin/tests/run.py test_cost -k VsNative` → exit 0 · Ran 11 tests in 2.1s (1 jobs, 16 at a time; slowest: VsNative 1s; cpu 1.6 s) / OK [ran] [tree cbcaa1316835] [world c30dcdb9a4] (2026-11-23T01:40:18Z)
- (ac 2) `python3 plugin/tests/run.py test_live -k NativeRatio` → exit 0 · Ran 6 tests in 2.7s (1 jobs, 16 at a time; slowest: NativeRatio 1s; cpu 1.7 s) / OK [ran] [tree cbcaa1316835] [world c30dcdb9a4] (2026-11-23T01:40:18Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ff7c147fb)` → as recorded before the merge, after lane tip ff7c147fb [tree cbcaa1316835] (2026-11-23T01:40:18Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ff7c147fb)` → as recorded before the merge, after lane tip ff7c147fb [tree cbcaa1316835] (2026-11-23T01:40:18Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ff7c147fb)` → as recorded before the merge, after lane tip ff7c147fb [tree cbcaa1316835] (2026-11-23T01:40:18Z)
## Log
- 2026-11-23T00:45:38Z created
- 2026-11-23T00:55:20Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6060.builder.md
- 2026-11-23T00:55:43Z focused
- 2026-11-23T00:55:43Z predicted from its closes: 42 min, 1 attempt(s)
- 2026-11-23T01:08:15Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-23T01:26:00Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-23T01:36:48Z merged worktree-agent-ae21e8e92466122c4 in merge train
- 2026-11-23T01:40:25Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T01:40:38Z done
- 2026-11-23T01:40:38Z land: close commit pending
- 2026-11-23T02:30:04Z committed a011acfe0 (1 file)
- 2026-11-23T02:30:05Z land: close committed
- 2026-11-23T02:30:05Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ae21e8e92466122c4
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6062 [PERFORMANCE M, planned, 2 steps] Builder explore/edit split: a cheap explorer (Haiku or local) writes a working-set note…
- T-6061 [FEATURE M, planned, 2 steps] Local-first builder cascade for S lanes: the LAN box's local model builds first…
- T-6065 [CLEAN M, planned, 2 steps] Fold follow-ups into the unlanded parent lane: a review finding or follow-up on a lane…
- decision 2026-11-04: [cites: user steer 2026-11-04: MOON CATALOGUE AT SCALE: grow the Moons catalogue to 10,000 candidate moons, all about what Sampo can do for its user…
## Close fields
CHANGELOG: sampo cost --vs-native prints dollars per landed lane by role (each token kind at its model family's price, a local model at zero) against the plain Claude Code reference with the ratio and the 10x line, and the Board's models panel draws the ratio's 14-day trend (T-6060).
TITLE: Cost meter against native: dollars per landed lane, ratio and Board trend (T-6060)
LESSON: a cost target in dollars needs a dated price table per token kind and a reference that says its n and whether it was measured; tokens alone hide that cache reads cost a tenth of input.
NUMBERS: none: the meter prices existing lane telemetry; the stored native reference is one exam task ($0.93, n 1)
DOCS: docs/map/ops-2.md
LENSES: cost: one per_lane read (~3 weeks of transcripts) per `--vs-native` call; the live page runs it in a background thread at most every 600 s, so ~100 agents add no per-request cost; error: unreadable price or reference file gives no families or no ratio, said in the text, never zero for an unknown Claude model; races: the stale-while-refresh cache serves the last trend, and a failed refresh keeps it; test: test_cost.VsNative.test_vs_native_counts_a_local_model_lane_at_zero_dollars_but_keeps_its_tokens fails without the change; input: model names from transcripts only pick a price row, and the reference file is size- and type-checked JSON.
## Measurements
none: the meter prices existing lane telemetry; the stored native reference is one exam task ($0.93, n 1)
## Lessons
- a cost target in dollars needs a dated price table per token kind and a reference that says its n and whether it was measured; tokens alone hide that cache reads cost a tenth of input.
## Plan gaps
- failed first: step 1 test-first: VsNative (synthetic lanes by role and model, a local-model lane, missing reference) and…
## Files touched
- plugin/data/model-prices.json
- plugin/data/native-reference.json
- plugin/tests/test_cost.py
- plugin/tests/test_live.py
- plugin/lib/sampo/cost.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/live.py
- plugin/web/live/board.js
- docs/map/ops-2.md
