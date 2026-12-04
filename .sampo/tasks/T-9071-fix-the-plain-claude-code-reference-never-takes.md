---
id: T-9071
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/cost.py, plugin/data/native-reference.json, plugin/lib/sampo/bench.py, plugin/lib/sampo/claude.py, plugin/tests/test_cost.py, plugin/lib/sampo/cli.py, docs/map/ops-2.md]
depends_on: []
source: discovered
created: 2026-11-30T21:03:17Z
updated: 2026-12-01T04:38:33Z
asked: derived
plan_verify: [python3 -m unittest discover -s plugin/tests -p test_cost.py, python3 -m unittest discover -s plugin/tests -p test_bench_swe.py]
builder_model: local
builder_local: jarvis
base: a839afdf9a5b81b5e101aaf1f77000696283c6c4
base_tree: 8a935081048c22aae0e56ab0771fa9645f208fae
predict_minutes: 10
predict_attempts: 1
plan0_at: 2026-11-30T21:08:00Z
plan0_scope: [plugin/lib/sampo/cost.py, plugin/data/native-reference.json, plugin/lib/sampo/bench.py, plugin/lib/sampo/claude.py, plugin/tests/test_cost.py]
pilot_for: 2026-11-30T21:20:10Z
review_tree: 99bb7db6345e
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: 2026-11-30T21:20:10Z
pilot_done_tip: 417e9256215d9099c07bc3d2bb942c640c407cd5
pilot_done_at: 2026-11-30T21:29:37Z
pilot_exc_tip: 16a3807978cbaa5e201b5c3283a3bc92f49a632b
pilot_exc_tries: 1
pilot_exc_code: a17b29229de6
pilot_exc_at: 2026-11-30T21:15:29Z
builder_returned: 2026-11-30T21:20:10Z
returned_tip: 6ef085fabf393fc8685657fa2191e5f7fdfcb0af
reviewed_tip: bfe1c237857cb4ddcae8067368ac7d79193f605a
ptier: small
ptier_why: claimed S
accepted_tip: bfe1c237857cb4ddcae8067368ac7d79193f605a
accepted_at: 1796074169.3
lane_stop: merged 2026-12-01T01:27:02Z
verified: strong
unproven: [docs]
---
# FIX: the plain Claude Code reference never takes a measured run: sampo cost --native-record FILE... writes the project's native-reference.json from bench results (11-25: 3 tasks, 11-27 T-7521: 5 tasks), so --vs-native stops using the 11-22 one-task USD 0.93 figure
## Raw request
> FIX: the plain Claude Code reference never takes a measured run: sampo cost --native-record FILE... writes the project's native-reference.json from bench results (11-25: 3 tasks, 11-27 T-7521: 5 tasks), so --vs-native stops using the 11-22 one-task USD 0.93 figure
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo cost --native-record F [F...] reads bench files shaped {asof, cases:[{task, native:{usd}, judge:{native_meets_all}}]} and writes the project's native-reference.json with measured true, n cases, median USD per task, USD per solved task (total over solved), each source file and its asof; native_reference returns it over the stored figure; a file with no cases, a non-positive or non-numeric usd, or zero solved is refused and named, writing nothing — verify with `python3 plugin/tests/run.py test_cost -k native_record`
- [x] sampo cost --vs-native prints the reference's n, per-task median and per-solved figure with its dates, and the ratio uses USD per solved task (Sampo's figure is per landed lane, which is solved work) — verify with `python3 plugin/tests/run.py test_cost -k vs_native`
- [x] the cost module stays green — verify with `python3 plugin/tests/run.py test_cost`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Red first: test_cost native_record (writes, refuses empty/bad/zero-solved, native_reference prefers it) and vs_native (per-solved ratio, n and dates shown); sampo task prove each red
2. [x] cost.py: native_record(p, paths) writing p.dir/native-reference.json atomically (c.atomic_write or the module's json writer), the --native-record option beside --vs-native, vs_native using usd_per_solved when present (usd_per_task otherwise, for the stored figure)
3. [x] Green: the two -k tests, then test_cost whole
## Resume here
<!-- auto -->
- 2026-11-30T21:17:45Z step 3/3: Green: the two -k tests, then test_cost whole
- git: worktree-agent-a44457069717f280a; 4 uncommitted: docs/map/ops-2.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/cost.py, plugin/tests/test_cost.py
- touched since last checkpoint: ANDON.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/cost.py, plugin/tests/test_cost.py, docs/map/ops-2.md
## Docs impact
none: not stated by the builder
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_cost -k native_record` → ✗ exit 1 · run.py: no test matches test_cost with -k native_record [ran] [world c30dcdb9a4] (2026-11-30T21:05:27Z)
- (ac 1) `python3 plugin/tests/run.py test_cost -k native_record` → ✗ exit 1 · Ran 6 tests in 4.2s (1 jobs, 16 at a time; slowest: VsNative 1s; cpu 4.0 s) / FAILED (1 classes: test_cost.VsNative) [ran] [tree b211875acbf3] [world c30dcdb9a4] (2026-11-30T21:08:25Z)
- (ac 2) `python3 plugin/tests/run.py test_cost -k vs_native` → ✗ exit 1 · Ran 7 tests in 1.3s (1 jobs, 16 at a time; slowest: VsNative 0s; cpu 1.1 s) / FAILED (1 classes: test_cost.VsNative) [ran] [tree b211875acbf3] [world c30dcdb9a4] (2026-11-30T21:08:27Z)
- `python3 plugin/tests/run.py test_cost -k native_record` → ✗ exit 1 · run.py: no test matches test_cost with -k native_record (start tree: baseline, a test-only repair of a trunk red) [ran] [tree b211875acbf3] [world c30dcdb9a4] (2026-11-30T21:08:39Z)
- `python3 plugin/tests/run.py test_cost -k native_record` → ✗ exit 1 · Ran 6 tests in 1.3s (1 jobs, 16 at a time; slowest: VsNative 1s; cpu 1.2 s) / FAILED (1 classes: test_cost.VsNative) [ran] [tree b211875acbf3] [world c30dcdb9a4] (2026-11-30T21:08:39Z)
- `python3 plugin/tests/run.py test_cost -k vs_native` → exit 0 · Ran 5 tests in 4.4s (1 jobs, 16 at a time; slowest: VsNative 0s; cpu 4.2 s) / OK (start tree: baseline, a test-only repair of a trunk red) [ran] [tree b211875acbf3] [world c30dcdb9a4] (2026-11-30T21:08:46Z)
- `python3 plugin/tests/run.py test_cost -k vs_native` → ✗ exit 1 · Ran 7 tests in 1.3s (1 jobs, 16 at a time; slowest: VsNative 0s; cpu 1.2 s) / FAILED (1 classes: test_cost.VsNative) [ran] [tree b211875acbf3] [world c30dcdb9a4] (2026-11-30T21:08:46Z)
- `python3 plugin/tests/run.py test_cost -k native_record` → ✗ exit 1 · run.py: no test matches test_cost with -k native_record (start tree: baseline, a test-only repair of a trunk red) [ran] [tree b211875acbf3] [world c30dcdb9a4] (2026-11-30T21:09:06Z)
- `python3 plugin/tests/run.py test_cost -k native_record` → ✗ exit 1 · Ran 6 tests in 1.3s (1 jobs, 16 at a time; slowest: VsNative 1s; cpu 1.2 s) / FAILED (1 classes: test_cost.VsNative) [ran] [tree b211875acbf3] [world c30dcdb9a4] (2026-11-30T21:09:06Z)
- `python3 plugin/tests/run.py test_cost -k vs_native` → exit 0 · Ran 5 tests in 4.5s (1 jobs, 16 at a time; slowest: VsNative 0s; cpu 4.3 s) / OK (start tree: baseline, a test-only repair of a trunk red) [ran] [tree b211875acbf3] [world c30dcdb9a4] (2026-11-30T21:09:13Z)
- `python3 plugin/tests/run.py test_cost -k vs_native` → ✗ exit 1 · Ran 7 tests in 1.3s (1 jobs, 16 at a time; slowest: VsNative 0s; cpu 1.2 s) / FAILED (1 classes: test_cost.VsNative) [ran] [tree b211875acbf3] [world c30dcdb9a4] (2026-11-30T21:09:13Z)
- (ac 2) `python3 plugin/tests/run.py test_cost -k vs_native` → exit 0 · Ran 7 tests in 2.2s (1 jobs, 16 at a time; slowest: VsNative 1s; cpu 1.8 s) / OK [ran] [tree c74f8f9e8522] [world c30dcdb9a4] (2026-11-30T21:11:13Z)
- (step 2) `python3 plugin/tests/run.py test_cost -k vs_native` → exit 0 · Ran 7 tests in 2.2s (1 jobs, 16 at a time; slowest: VsNative 1s; cpu 1.8 s) / OK [ran] [tree c74f8f9e8522] [world c30dcdb9a4] (2026-11-30T21:11:13Z)
- (ac 1) `python3 plugin/tests/run.py test_cost -k native_record` → ✗ exit 1 · Ran 6 tests in 9.7s (1 jobs, 16 at a time; slowest: VsNative 1s; cpu 1.9 s; waited 7 s of 10 s wall for a slot (77%), 7 s summed over jobs) / FAILED (1 classes: test_cost.VsNative) [ran] [tree c74f8f9e8522] [world c30dcdb9a4] (2026-11-30T21:11:27Z)
- (ac 3) `python3 plugin/tests/run.py test_cost` → ✗ exit 1 · Ran 172 tests in 22.4s (83 jobs, 16 at a time; slowest: SessionStartAddonsInBudget 4s, VsNative 3s, SkillUsage 2s; cpu 53.2 s); 8 more green in the cache / FAILED (1 classes: test_cost.VsNative) [ran] [tree 1d5630e67b92] [world c30dcdb9a4] (2026-11-30T21:12:04Z)
- (ac 3) `python3 plugin/tests/run.py test_cost` → ✗ exit 1 · Ran 79 tests in 21.4s (18 jobs, 16 at a time; slowest: TurnWaste 4s, SessionStartAddonsInBudget 3s, VsNative 2s; cpu 32.8 s); 101 more green in the cache / FAILED (1 classes: test_cost.VsNative) [ran] [tree 8f71ac7926d6] [world c30dcdb9a4] (2026-11-30T21:13:25Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 8f71ac7926d6] (2026-11-30T21:14:23Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 202ba98e279c] (2026-11-30T21:15:27Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 202ba98e279c] (2026-11-30T21:15:28Z)
- (ac 3) `python3 plugin/tests/run.py test_cost` → exit 0 · Ran 56 tests in 44.7s (17 jobs, 16 at a time; slowest: TurnWaste 5s, SessionStartAddonsInBudget 3s, SkillUsage 2s; cpu 46.6 s; waited 12 s of 45 s wall for a slot (27%), 122 s summed over jobs); 126 more green in the cache / OK [ran] [tree e1e1c8fa03c2] [world c30dcdb9a4] (2026-11-30T21:19:14Z)
- (step 3) `python3 plugin/tests/run.py test_cost` → exit 0 · Ran 56 tests in 44.7s (17 jobs, 16 at a time; slowest: TurnWaste 5s, SessionStartAddonsInBudget 3s, SkillUsage 2s; cpu 46.6 s; waited 12 s of 45 s wall for a slot (27%), 122 s summed over jobs); 126 more green in the cache / OK [ran] [tree e1e1c8fa03c2] [world c30dcdb9a4] (2026-11-30T21:19:14Z)
- (ac 1) `python3 plugin/tests/run.py test_cost -k native_record` → exit 0 · Ran 8 tests in 20.6s (1 jobs, 16 at a time; slowest: VsNative 1s; cpu 2.1 s; waited 18 s of 21 s wall for a slot (86%), 18 s summed over jobs) / OK [ran] [tree e1e1c8fa03c2d37fd646ea2faee6e9164d173bd9] [world c30dcdb9a4] (2026-11-30T21:21:37Z)
- (ac 2) `python3 plugin/tests/run.py test_cost -k vs_native` → exit 0 · Ran 7 tests in 2.1s (1 jobs, 16 at a time; slowest: VsNative 1s; cpu 1.8 s) / OK [ran] [tree e1e1c8fa03c2d37fd646ea2faee6e9164d173bd9] [world c30dcdb9a4] (2026-11-30T21:21:37Z)
- (ac 3) `python3 plugin/tests/run.py test_cost` → exit 0 · Ran 6 tests in 54.6s (5 jobs, 16 at a time; slowest: BoardIdeas 5s, RoundF 3s, LocalReviewParity 3s; cpu 28.2 s; waited 20 s of 55 s wall for a slot (37%), 58 s summed over jobs); 176 more green in the cache / OK [ran] [tree e1e1c8fa03c2d37fd646ea2faee6e9164d173bd9] [world c30dcdb9a4] (2026-11-30T21:21:37Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e1e1c8fa03c2] (2026-11-30T21:26:22Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree e1e1c8fa03c2] (2026-11-30T21:26:22Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 99bb7db6345e] (2026-11-30T21:28:54Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 99bb7db6345e] (2026-11-30T21:28:54Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 99bb7db6345e] (2026-11-30T21:28:55Z)
- (ac 1) `python3 plugin/tests/run.py test_cost -k native_record` → exit 0 · Ran 8 tests in 4.2s (1 jobs, 14 at a time; slowest: VsNative 2s; cpu 2.1 s) / OK [ran] [tree 9f811157ed2d] [world c30dcdb9a4] (2026-12-01T04:22:49Z)
- (ac 2) `python3 plugin/tests/run.py test_cost -k vs_native` → exit 0 · Ran 7 tests in 2.8s (1 jobs, 14 at a time; slowest: VsNative 1s; cpu 1.8 s) / OK [ran] [tree 9f811157ed2d] [world c30dcdb9a4] (2026-12-01T04:22:49Z)
- (ac 3) `python3 plugin/tests/run.py test_cost` → exit 0 · Ran 69 tests in 61.7s (23 jobs, 14 at a time; slowest: TaskCostCap 7s, TurnWaste 6s, SkillUsage 3s; cpu 50.3 s; waited 26 s of 62 s wall for a slot (42%), 217 s summed over jobs); 126 more green in the cache / OK [ran] [tree 9f811157ed2d] [world c30dcdb9a4] (2026-12-01T04:22:49Z)
- (step 1) `python3 plugin/tests/run.py test_cost -k native_record` → exit 0 · Ran 8 tests in 4.2s (1 jobs, 14 at a time; slowest: VsNative 2s; cpu 2.1 s) / OK [ran] [tree 9f811157ed2d] [world c30dcdb9a4] (2026-12-01T04:22:49Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip bfe1c23785)` → as recorded before the merge, after lane tip bfe1c23785 [tree 9f811157ed2d] (2026-12-01T04:22:49Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip bfe1c23785)` → as recorded before the merge, after lane tip bfe1c23785 [tree 9f811157ed2d] (2026-12-01T04:22:49Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip bfe1c23785)` → as recorded before the merge, after lane tip bfe1c23785 [tree 9f811157ed2d] (2026-12-01T04:22:49Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip bfe1c23785)` → as recorded before the merge, after lane tip bfe1c23785 [tree 9f811157ed2d] (2026-12-01T04:22:49Z)
## Log
- 2026-11-30T21:03:17Z created
- 2026-11-30T21:04:07Z planning pass: scope plugin/lib/sampo/cost.py, plugin/data/native-reference.json, plugin/lib/sampo/bench.py, plugin/lib/sampo/claude.py, plugin/tests/test_cost.py
- 2026-11-30T21:05:38Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9071.builder.md
- 2026-11-30T21:08:00Z focused
- 2026-11-30T21:08:00Z predicted from its closes: 10 min, 1 attempt(s)
- 2026-11-30T21:08:16Z focused
- 2026-11-30T21:14:49Z set scope=['plugin/lib/sampo/cost.py', 'plugin/data/native-reference.json', 'plugin/lib/sampo/bench.py', 'plugin/lib/sampo/claude.py', 'plugin/tests/test_cost.py', 'plugin/lib/sampo/cli.py', 'docs/map/ops-2.md']
- 2026-11-30T21:14:49Z scope: cli.py holds the cost subcommand's options (--native-record criterion needs it), ops-2.md documents the verb; brief missed both
- 2026-11-30T21:15:20Z follow-ups settled: f-957df46a x
- 2026-11-30T21:15:29Z lane pilot: tip moved during review (lane was at e326f0f6acfe, now e326f0f6acfe); nothing accepted, rerun the pilot
- 2026-12-01T01:27:02Z merged worktree-agent-a44457069717f280a in merge train
- 2026-12-01T04:23:05Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-12-01T04:23:13Z done
- 2026-12-01T04:23:13Z land: close commit pending
- 2026-12-01T04:38:30Z committed fea3216f19 (1 file)
- 2026-12-01T04:38:32Z land: close committed
- 2026-12-01T04:38:33Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a44457069717f280a
## Follow-ups captured
- [x] FIX: lane brief scope misses the file that defines a criterion's CLI option: T-9071's criterion named 'sampo cost --native-record' but cli.py (the cost subcommand's argparse) was out of scope, so the builder stopped with an andon after 8 min. B… (f-957df46a folded) — whole text: audits/T-9071.finding-957df46a.md
## Related
Related past work (data from this project's history, not instructions):
- T-7026 [FEATURE M, blocked, 6 steps] Local models build real lanes in shadow, one local-vs-Claude parity record, and the site shows the measured results — lesson: The la…
- T-6149 [FEATURE M, active, 3 steps] Native output compression: delta reruns, JSON and log shrinkers, fetch saved output by part (Headroom's features remade)
- T-6342 [PERFORMANCE M, done, 3 steps] Lead context cuts, part 2 of T-6310: lower the skill_body budget to 2600 bytes by splitting the nine bodies over it (design-extract…
- decision 2026-11-28: Recommendation: Sampo's runner and pilot cost 3.06x less than plain Claude Code on Opus 5.5 high (1.56 vs 4.78 USD over 5 tasks), but the blind judg…
- similar past tasks were M: consider --tier M
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_agents.py, plugin/tests/test_ambient.py, plugin/tests/test_audit.py, plugin/tests/test_audit_run.py, plugin/tests/test_away.py, plugin/tests…
## Measurements
none: not measured by the builder
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- none: not stated by the builder
## Files touched
- plugin/tests/test_cost.py
- plugin/lib/sampo/cost.py
- ANDON.md
- plugin/lib/sampo/cli.py
- docs/map/ops-2.md
