---
id: T-5841
type: FEATURE
tier: M
status: planned
priority: urgent
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_audit.py, docs/map/]
depends_on: [T-5715]
source: user
created: 2026-11-22T11:56:09Z
updated: 2026-12-01T07:40:45Z
asked: derived
builder_model: haiku
big_base: da1d67e40ba8643be92046e39f7cd317ec8928d4
base: 9996e756f7d05a92b6dc93c1c338bdd50a4297fb
base_tree: 7c2ec041c8cc5ee988a31b03313662ea36bae3f8
predict_minutes: 58
predict_attempts: 1
plan0_at: 2026-11-22T12:00:46Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_audit.py, docs/map/]
pilot_for: 2026-11-22T18:14:49Z
review_tree: 0cba5d13f73a
builder_returned: 2026-11-22T18:14:49Z
reviewed_tip: 2658c77dcf6274069cbc67c2b5e90084252abb9a
accepted_at: 1795355230.0
recoveries: [merge_conflict@2026-11-22T13:36:42Z]
stacked_on: T-5715
resolves: [uncommitted@2026-11-22T18:11:46Z, uncommitted@2026-11-22T18:13:07Z]
lane_stop: merged 2026-11-22T19:10:16Z
---
# Review depth map: lenses and model from the process tier, protected-path floor, derived floor and SAMPO_REVIEW_DEPTH=full, printed by audit prep (part 1 of T-5767)
## Raw request
> Review depth map: lenses and model from the process tier, protected-path floor, derived floor and SAMPO_REVIEW_DEPTH=full, printed by audit prep (part 1 of T-5767)
## Interpretation
Reading 1: one pure function, lanes.review_depth(b, files, diff), maps the T-5713 process tier to the lenses and the reviewer model, with a protected-path floor, a floor derived from past findings, a security-tag rule and a full-depth override; audit prep reads it here and audit run reads it in part 2. T-5715's required_audits stays the close gate's map, and a test pins that the gate never asks for a lens depth did not run. Reading 2: only a cheaper model for small tasks, with the same five lenses. Chosen: Reading 1, because lens count drives cost as much as the model does. One deviation from the parent plan: T-5715 already asks the gate for less than depth runs (small: one combined group, normal: two), so 'the gate requires the same set' becomes 'the gate's set is covered by what ran'.
## Assumptions (confidence)
- core.ptier_of(b, files, diff) (core.py:9467) is the one score, PTIERS are trivial, small, normal and risky, and T-5715's required_audits(b, files, diff) returns groups any depth-run lens set can satisfy: small one combined group, normal intent plus one of adversary, edge, operator or maintainer, risky five (75%)
- Protected paths reuse what exists: core._RISKY_PATH (hooks, migrations, sql, guard, schema, protocols, settings) and core._sensitive_path (auth, crypt, secret, guard, sudo and so on), plus a short exec and land list added here; no second list elsewhere (75%)
- [verified: `grep -n 'b.type in ("PERFORMANCE", "SECURITY")' plugin/lib/sampo/train.py` → exit 0 · 2791:    kind = 0 if b.type in ("PERFORMANCE", "SECURITY") else 1 if b.meta.get("source") == "user" else 2 / 2800:    return b.type in ("PERFORMANCE", "SECURITY") or b.priority == "urgent"] A security-tagged task is a brief of type SECURITY or one carrying a security tag in its meta (90%: verified, train.py:2800 tests b.type in ("PERFORMANCE", "SECURITY"))
- The derived floor: a finding event (reported or confirmed, not rejected) on a task whose stamped ptier is trivial or small raises each file it names to normal for the next review; kind-filtered ledger reads keep it cheap (70%)
- Changing the audit --model default to None is safe: auditrun (part 2) and direct callers read None as 'the depth map's model, else sonnet' (80%)
## Acceptance criteria
- [ ] lanes.review_depth(b, files, diff) returns the lenses and the reviewer model from the process tier: trivial or small gives intent and adversary on haiku, normal gives intent, adversary and edge on sonnet, risky gives all five lenses; a file under the guard, hooks, secrets, auth, exec or land paths, or a security-tagged task, always gives all five — verify with `python3 plugin/tests/run.py test_audit -k risk_depth`
- [ ] Every audit group core.required_audits (T-5715) names for the same task and diff is satisfied by the lenses review_depth runs, so the close gate never asks for a lens that did not run, and sampo audit prep lists exactly the depth map's lenses — verify with `python3 plugin/tests/run.py test_audit -k risk_depth_gate`
- [ ] SAMPO_REVIEW_DEPTH=full gives all five lenses in review_depth and in audit prep, and a file that a finding on a trivial or small lane named is scored normal at least on the next review (a floor derived from the recorded finding events) — verify with `python3 plugin/tests/run.py test_audit -k risk_depth_full`
## Non-goals
## Approach (options → choice → why)
1) use what exists: tier alone (S picks haiku, M picks sonnet in T-5706's pilot). Outcome: no code. Fails because tier is set at intake and misjudges big diffs filed as S and trivial ones filed as M. 2) do less: drop to three lenses everywhere. Outcome: about 40% cheaper. Fails because high-risk diffs lose the edge and maintainer lenses that catch real findings. 3) risk-mapped depth in one function over core.ptier_of, with the protected-path floor, the derived floor and the override; required_audits stays the gate's map. Outcome: most small lanes cost two lenses on haiku. Fails if ptier under-scores a risky change; the protected-path list and the derived floor are the backstops, and SAMPO_REVIEW_DEPTH=full restores five everywhere. 4) a model judges depth per diff. Outcome: adaptive. Fails because it adds a call per lane to save calls, and it is nondeterministic. Choice 3 (80%): deterministic, with two floors and one override.
## Risks and rollback
A misjudged low-risk lane gets weaker review: the backstops are the protected-path floor, the derived floor, the security-tag rule and SAMPO_REVIEW_DEPTH=full. It depends on T-5715 landing first. The audit --model default change could surprise a script that relied on sonnet: it still gets sonnet unless the map says haiku. Rollback: SAMPO_REVIEW_DEPTH=full at once; git revert.
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/train.py, docs/map/files-lib-4.md, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py; past FIXes T-3707, T-3994, T-3995, T-4007, T-4015.
## Execution prompt
## Steps
1. [x] Write red tests in plugin/tests/test_audit.py (risk_depth, risk_depth_gate, risk_depth_full): the ptier-to-lenses-and-model map, the protected-path and security-tag floor, the gate agreement against required_audits, the full override, a finding event raising its file's floor
2. [x] Add review_depth(b, files, diff) and floor_for(p, files) to plugin/lib/sampo/lanes.py on top of core.ptier_of and T-5715's required_audits: one map, deterministic, the lenses in DEFAULT_LENSES order; floor_for reads kind finding events via c.ledger_tail
3. [x] In cli.py make cmd_audit prep (lenses at cli.py:8885) take its lenses from review_depth when --lens is absent, and change the audit --model default to None so auditrun can take the map's model; run test_audit, test_audit_run and the docs shape modules
## Resume here
<!-- auto -->
- 2026-11-22T12:27:07Z step 1/3: Write red tests in plugin/tests/test_audit.py (risk_depth, risk_depth_gate, risk_depth_full): the ptier-to-lenses-and-model map, the protected-path and security-tag floor, the gate agreement against required_audits, the full override, a finding event raising its file's floor
- git: worktree-agent-a60b5c46dbdac739d; 1 uncommitted: plugin/lib/sampo/lanes.py
- touched since last checkpoint: plugin/lib/sampo/auditrun.py, plugin/lib/sampo/cli.py, plugin/tests/run.py, plugin/tests/test_audit_run.py, plugin/tests/test_audit.py, plugin/tests/test_diff_gates.py, docs/map/files-lib-1.md, plugin/lib/sampo/lanes.py
## Docs impact
docs/map/files-lib-1.md (the fmauditrun line) and plugin/skills/intake/references/audit.md (a review depth map section: the tier table, the floors, SAMPO_REVIEW_DEPTH=full)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_audit -k risk_depth 2>&1 | tail -15` → ✗ exit 1 · Ran 31 tests in 13.4s (4 jobs, 16 at a time; slowest: RiskDepthPrep 5s, RiskDepthFull 1s, RiskDepth 0s; cpu 8.1 s) / FAILED (4 classes: test_audit.RiskDepth, test_audit.RiskDepthFull, test_audit.RiskDepthPrep, test_audit.RiskDepthGate) [ran] [tree 2c56a72293a9] [world c30dcdb9a4] (2026-11-22T12:03:44Z)
- (step 1) `python3 plugin/tests/run.py test_audit -k risk_depth` → ✗ exit 1 · Ran 31 tests in 8.2s (4 jobs, 16 at a time; slowest: RiskDepthPrep 5s, RiskDepthFull 1s, RiskDepth 1s; cpu 4.6 s) / FAILED (4 classes: test_audit.RiskDepth, test_audit.RiskDepthFull, test_audit.RiskDepthPrep, test_audit.RiskDepthGate) [ran] [tree 2c56a72293a9] [world c30dcdb9a4] (2026-11-22T12:03:56Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k risk_depth` → ✗ exit 1 · Ran 31 tests in 4.8s (4 jobs, 16 at a time; slowest: RiskDepthPrep 3s, RiskDepthFull 1s, RiskDepthGate 0s; cpu 4.6 s) / FAILED (3 classes: test_audit.RiskDepth, test_audit.RiskDepthFull, test_audit.RiskDepthPrep) [ran] [tree b7966d0511b4] [world c30dcdb9a4] (2026-11-22T12:06:01Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k risk_depth` → ✗ exit 1 · Ran 31 tests in 9.5s (4 jobs, 16 at a time; slowest: RiskDepthPrep 5s, RiskDepthFull 2s, RiskDepthGate 1s; cpu 4.9 s) / FAILED (1 classes: test_audit.RiskDepthFull) [ran] [tree dbf4d9950143] [world c30dcdb9a4] (2026-11-22T12:07:26Z)
- (step 2) `python3 plugin/tests/run.py test_audit -k risk_depth` → exit 0 · Ran 31 tests in 1.5s (9 jobs, 16 at a time; slowest: RiskDepthPrep.test_risk_depth_gate_prep_normal_and_protected_paths 1s, RiskDepthPrep.test_risk_depth_gate_prep_a_ui_diff_adds_design_to_the_map 1s, RiskDepthPrep.test_risk_depth_gate_prep_an_explicit_lens_overrides_the_map 1s; cpu 4.5 s) / OK [ran] [tree b0b764d3e34d] [world c30dcdb9a4] (2026-11-22T12:10:26Z)
- (step 3) `python3 plugin/tests/run.py test_audit test_audit_run test_ptier_audits test_diff_gates` → exit 0 · Ran 18 tests in 15.3s (9 jobs, 16 at a time; slowest: NextHint 2s, AuditSurvives 1s, Bench 1s; cpu 17.3 s); 234 more green in the cache / OK [ran] [tree b0b764d3e34d] [world c30dcdb9a4] (2026-11-22T12:10:43Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k risk_depth` → exit 0 · Ran 31 tests in 1.3s (9 jobs, 16 at a time; slowest: RiskDepthPrep.test_risk_depth_gate_prep_normal_and_protected_paths 1s, RiskDepthPrep.test_risk_depth_gate_prep_a_ui_diff_adds_design_to_the_map 1s, RiskDepthPrep.test_risk_depth_gate_prep_an_explicit_lens_overrides_the_map 0s; cpu 3.7 s) / OK [ran] [tree b0b764d3e34d] [world c30dcdb9a4] (2026-11-22T12:10:45Z)
- (ac 2) `python3 plugin/tests/run.py test_audit -k risk_depth_gate` → exit 0 · Ran 7 tests in 1.2s (6 jobs, 16 at a time; slowest: RiskDepthPrep.test_risk_depth_gate_prep_normal_and_protected_paths 1s, RiskDepthPrep.test_risk_depth_gate_prep_a_ui_diff_adds_design_to_the_map 1s, RiskDepthPrep.test_risk_depth_gate_prep_lists_the_depth_map_lenses_for_each_tier 0s; cpu 2.7 s) / OK [ran] [tree b0b764d3e34d] [world c30dcdb9a4] (2026-11-22T12:10:47Z)
- (ac 3) `python3 plugin/tests/run.py test_audit -k risk_depth_full` → exit 0 · Ran 10 tests in 1.1s (2 jobs, 16 at a time; slowest: RiskDepthPrep 0s, RiskDepthFull 0s; cpu 1.3 s) / OK [ran] [tree b0b764d3e34d] [world c30dcdb9a4] (2026-11-22T12:10:49Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k risk_depth` → ✗ exit 1 · Ran 38 tests in 12.4s (4 jobs, 16 at a time; slowest: RiskDepthPrep 8s, RiskDepthFull 2s, RiskDepth 0s; cpu 6.7 s) / FAILED (2 classes: test_audit.RiskDepthFull, test_audit.RiskDepth) [ran] [tree 53678a2f5120] [world c30dcdb9a4] (2026-11-22T12:29:19Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k risk_depth` → exit 0 · Ran 38 tests in 10.1s (4 jobs, 16 at a time; slowest: RiskDepthPrep 8s, RiskDepthFull 2s, RiskDepth 0s; cpu 6.5 s; waited 8 s of 10 s wall for a slot (76%), 14 s summed over jobs) / OK [ran] [tree 1f302a89b127] [world c30dcdb9a4] (2026-11-22T12:29:51Z)
- (step 1) `python3 plugin/tests/run.py test_audit test_audit_run test_diff_gates test_ptier_audits test_left_out test_docs` → exit 0 · Ran 310 tests in 92.1s (94 jobs, 16 at a time; slowest: DiffGates 21s, Fences.test_a_panel_that_quits_or_hangs_never_passes 11s, RiskDepthPrep 10s; cpu 106.9 s; waited 42 s of 92 s wall for a slot (46%), 477 s summed over jobs); 10 more green in the cache / OK [ran] [tree 1f302a89b127] [world c30dcdb9a4] (2026-11-22T12:31:32Z)
- (step 1) `python3 plugin/tests/run.py test_run -k EnvClassified` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 1.2 s) / OK [ran] [tree 1f302a89b127] [world c30dcdb9a4] (2026-11-22T12:31:40Z)
- (audit intent) `ac 1-3 evidence (31, 7, 10 tests); fix round: 310 tests across test_audit test_audit_run test_diff_gates test_ptier_audits test_left_out test_docs OK` → pass: audit prep picks lenses and reviewer model from the process tier (light: intent+adversary on haiku; normal: +edge on sonnet; risky or protected: all five on sonnet), with a finding floor and SAMPO_REVIEW_DEPTH=full [tree 1f302a89b127] (2026-11-22T12:34:00Z)
- (audit adversary) `reviewer checked every audit_groups result is covered by the depth lenses across 12 tier/type cases` → pass: the close gate's required groups always intersect the map's lenses; a floored light lane still asks for self (tested) [tree 1f302a89b127] (2026-11-22T12:34:00Z)
- (audit edge) `checked an unreadable ledger, a finding with no brief, the lane's own findings, false-positive paths` → pass: unreadable ledger floors to risky; own findings excluded; protected match anchored to whole path words (authors.py, landing/, execution.py stay light) [tree 1f302a89b127] (2026-11-22T12:34:00Z)
- (audit operator) `checked floor_for cost and docs` → pass: brief index loaded once per call; ledger tail capped at 20000 lines; audit.md documents the depth table and the full switch [tree 1f302a89b127] (2026-11-22T12:34:00Z)
- (audit maintainer) `read review_depth, floor_for, cmd_audit prep and auditrun` → pass: one map; header says review depth full when forced; follow-up noted: core _SENSITIVE_PATH has the same substring over-match [tree 1f302a89b127] (2026-11-22T12:34:00Z)
- (audit intent) `recovery after a trunk conflict in cli.py cmd_audit: kept trunk's T-5725 stale_stack note, dropped only its duplicate lanes import; test_audit test_audit_run test_ptier_audits test_diff_gates test_lane_land 273 run, risk_depth slices green` → pass: audit prep takes lenses and model from the risk depth map with protected-path and past-finding floors; the close gate's groups never exceed it [tree 200f491e414e] (2026-11-22T13:47:08Z)
- (audit adversary) `checked the resolution keeps both intents` → pass: stale_stack still prints the stale-dependency note; review_depth import earlier in the function covers it [tree 200f491e414e] (2026-11-22T13:47:08Z)
- (audit edge) `checked the one red` → pass: test_lane_land.CloseFields fails on trunk itself (T-5681 made fixer close fields stored), a known trunk red T-5774 fixes, not this merge [tree 200f491e414e] (2026-11-22T13:47:08Z)
- (audit operator) `checked cost` → pass: one ledger-tail read capped at 20000 lines per audit prep [tree 200f491e414e] (2026-11-22T13:47:08Z)
- (audit maintainer) `read the resolution` → pass: minimal; T-5842 and T-5843 merge this branch next to share it [tree 200f491e414e] (2026-11-22T13:47:08Z)
- (step 3) `python3 -m pytest plugin/tests/test_audit.py plugin/tests/test_audit_run.py -q -x` → ✗ exit 1 · /usr/bin/python3: No module named pytest [ran] [tree 200f491e414e] [world c30dcdb9a4] (2026-11-22T18:12:01Z)
- (step 3) `python3 -m unittest plugin.tests.test_audit plugin.tests.test_audit_run` → exit 0 · Ran 111 tests in 45.4s (69 jobs, 16 at a time; slowest: RiskDepthPrep.test_risk_depth_gate_prep_a_ui_diff_adds_design_to_the_map 6s, AuditRun.test_one_verdict_per_lens_and_the_findings 5s, AuditRun.test_a_ui_diff_adds_the_design_reviewer 5s; cpu 57.3 s; waited 22 s of 45 s wall for a slot (48%), 234 s summed over jobs; left free slots to others: a priority run 7 s of 45 s wall) / OK [ran] [tree 200f491e414e] [world c30dcdb9a4] (2026-11-22T18:12:49Z)
- (step 3) `python3 -m pytest plugin/tests/test_audit.py plugin/tests/test_audit_run.py -q` → ✗ exit 1 · /usr/bin/python3: No module named pytest [ran] [tree 200f491e414e] [world c30dcdb9a4] (2026-11-22T18:13:33Z)
- (step 3) `python3 -m unittest plugin.tests.test_audit plugin.tests.test_audit_run` → exit 0 · Ran 24 tests in 45.4s (20 jobs, 16 at a time; slowest: AuditSurvives 1s, ImportCards.test_audit_prep_of_an_l_task_that_used_a_card_runs 1s, TaskLifecycle 1s; cpu 31.5 s); 87 more green in the cache / OK [ran] [tree 200f491e414e] [world c30dcdb9a4] (2026-11-22T18:14:32Z)
- (audit intent) `read the bde3349e42 and 71ca75912a source diffs (lanes.py review_depth, floor_for; cli.py cmd_audit; auditrun.py run): lenses and model come from the depth map, floors and the full switch are in review_depth, the gate's groups are kept as scored` → pass: the map does what the close fields say; note: the AC's security-tagged task is checked as type SECURITY only, since no meta security tag exists in the code; the code matches what exists [tree 1a93bd215ca8] (2026-11-29T02:43:59Z)
- (audit adversary) `read review_depth and _DEPTH_PROTECTED (anchored to whole path words), floor_for (own findings and rejected ones excluded, unknown tiers and an unreadable ledger floor up), and the protected-path skip for doc and tests-folder files` → pass: a path can only raise review, never lower it; the protected match cannot be dodged by a name like authors.py or execution.py; the env switch only adds review [tree 1a93bd215ca8] (2026-11-29T02:44:00Z)
- (audit edge) `traced an unreadable ledger (floors every file), a finding with no brief (counted as unknown, so floored), a finding on the lane's own task (excluded), a finding that names a path only in its text (_FLOOR_LEAD), and a tier this map does not know (risky)` → pass: each case lands on the side that adds review; the lenses stay in DEFAULT_LENSES order [tree cd101d47e100] (2026-11-29T02:44:00Z)
- (step 1) `python3 plugin/tests/run.py test_audit -k risk_depth` → exit 0 · Ran 38 tests in 11.8s (4 jobs, 16 at a time; slowest: RiskDepthPrep 6s, RiskDepthFull 2s, RiskDepth 0s; cpu 7.2 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:44:16Z)
- (step 2) `python3 plugin/tests/run.py test_audit -k risk_depth` → exit 0 · Ran 38 tests in 8.3s (4 jobs, 16 at a time; slowest: RiskDepthPrep 6s, RiskDepthFull 2s, RiskDepth 0s; cpu 7.2 s; waited 5 s of 8 s wall for a slot (61%), 13 s summed over jobs) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:44:27Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k risk_depth` → exit 0 · Ran 38 tests in 22.1s (4 jobs, 16 at a time; slowest: RiskDepthPrep 6s, RiskDepthFull 2s, RiskDepth 0s; cpu 7.4 s; waited 20 s of 22 s wall for a slot (91%), 49 s summed over jobs) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:44:52Z)
- (ac 2) `python3 plugin/tests/run.py test_audit -k risk_depth_gate` → exit 0 · Ran 8 tests in 26.4s (2 jobs, 16 at a time; slowest: RiskDepthPrep 5s, RiskDepthGate 0s; cpu 4.9 s; waited 20 s of 26 s wall for a slot (76%), 33 s summed over jobs) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:45:20Z)
- (ac 3) `python3 plugin/tests/run.py test_audit -k risk_depth_full` → exit 0 · Ran 14 tests in 12.2s (2 jobs, 16 at a time; slowest: RiskDepthPrep 2s, RiskDepthFull 2s; cpu 3.6 s; waited 9 s of 12 s wall for a slot (73%), 10 s summed over jobs) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:45:35Z)
- `python3 plugin/tests/run.py test_audit -k risk_depth` → ✗ exit 1 · Ran 38 tests in 58.1s (4 jobs, 16 at a time; slowest: RiskDepthPrep 6s, RiskDepthFull 1s, RiskDepth 0s; cpu 11.8 s; waited 39 s of 58 s wall for a slot (67%), 99 s summed over jobs) / FAILED (3 classes: test_audit.RiskDepthPrep, test_audit.RiskDepthFull, test_audit.RiskDepth) (start tree + this task's tests) [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:47:02Z)
- `python3 plugin/tests/run.py test_audit -k risk_depth` → exit 0 · Ran 38 tests in 23.3s (4 jobs, 16 at a time; slowest: RiskDepthPrep 5s, RiskDepthFull 2s, RiskDepth 0s; cpu 7.1 s; waited 20 s of 23 s wall for a slot (87%), 45 s summed over jobs) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:47:02Z)
- (step 3) `python3 plugin/tests/run.py test_audit_run` → exit 0 · Ran 2 tests in 15.6s (1 jobs, 16 at a time; slowest: BareVerdict 2s; cpu 13.7 s); 98 more green in the cache / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:49:06Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k risk_depth` → exit 0 · Ran 38 tests in 5.9s (11 jobs, 14 at a time; slowest: RiskDepthFull 2s, RiskDepthPrep.test_risk_depth_full_audit_prep_head_says_full_not_a_small_tier 1s, RiskDepthPrep.test_risk_depth_gate_prep_a_ui_diff_adds_design_to_the_map 1s; cpu 8.7 s) / OK [ran] [tree 65396b14bba0] [world c30dcdb9a4] (2026-12-01T07:39:57Z)
- (ac 2) `python3 plugin/tests/run.py test_audit -k risk_depth_gate` → exit 0 · Ran 8 tests in 6.1s (7 jobs, 14 at a time; slowest: RiskDepthPrep.test_risk_depth_gate_prep_a_floored_small_lane_still_asks_for_self 1s, RiskDepthPrep.test_risk_depth_gate_prep_normal_and_protected_paths 1s, RiskDepthPrep.test_risk_depth_gate_prep_a_ui_diff_adds_design_to_the_map 1s; cpu 5.7 s) / OK [ran] [tree 65396b14bba0] [world c30dcdb9a4] (2026-12-01T07:40:05Z)
- (ac 3) `python3 plugin/tests/run.py test_audit -k risk_depth_full` → exit 0 · Ran 14 tests in 5.6s (3 jobs, 14 at a time; slowest: RiskDepthFull 2s, RiskDepthPrep.test_risk_depth_full_audit_prep_head_says_full_not_a_small_tier 1s, RiskDepthPrep.test_risk_depth_full_audit_prep_lists_all_five 1s; cpu 3.8 s) / OK [ran] [tree 65396b14bba0] [world c30dcdb9a4] (2026-12-01T07:40:12Z)
- (audit intent) `read the lane diff (bde3349e42 + 71ca75912a: lanes.py review_depth and floor_for, cli.py cmd_audit prep, auditrun.py run) against the criteria: lenses and model by process tier, protected-path and past-finding floors, SAMPO_REVIEW_DEPTH=full, gate agreement` → lanes.py:2419-2421 DEPTH_LENSES and DEPTH_MODEL give trivial and small intent+adversary on haiku, normal adds edge on sonnet, risky all five; review_depth (lanes.py, after floor_for) applies the protected-path floor, the SECURITY floor (eco.LABEL_TYPES maps the security label to type SECURITY, so type is the tag), the past-finding floor and the full switch; auditrun.py model = args.model or prep.depth model (cmd_audit sets args.depth at cli.py:8952); the three criteria checks pass on trunk now (risk_depth 38 tests, risk_depth_gate 8, risk_depth_full 14) [tree 65396b14bba0] (2026-12-01T07:40:35Z)
- (audit edge) `traced an unreadable ledger, a finding with no brief, the lane's own finding, a rejected finding, a tier the map does not know, a file that is a doc or tests-folder file, and a briefed header of only self` → floor_for returns the full want list on a ledger error (fails toward review); own findings skipped (lanes.py floor_for, own check); rejected findings and unnamed paths skipped; an unknown brief counts as unknown and floors (light[tid]=True); an unknown tier maps to risky (review_depth); a doc or tests-folder file is excluded from the protected floor; auditrun raises a usage error when the briefed lenses are only self, so no empty reviewer run starts; no path lowers a lens set below the close gate's groups [tree 65396b14bba0] (2026-12-01T07:40:36Z)
- (audit adversary) `the protected-path regex and the lens model decide how much paid review runs: checked whether a file name can dodge the protected floor or a model string can reach the argv of a reviewer` → _DEPTH_PROTECTED (lanes.py:2425) needs a delimiter or path start before guard/hook/secret/auth/exec/land, so authors.py, landing/ and execution.py stay light as designed, but fmguard.py (no delimiter) is not matched; the core guard lists still cover hooks and guards as before, so the gap is the depth map's floor only; model reaches _argv from --model or the map's haiku/sonnet value, both fixed strings in the map, so no injection path into the reviewer argv [tree 65396b14bba0] (2026-12-01T07:40:37Z)
- (audit adversary) `the protected-path regex and the lens model decide how much paid review runs: checked whether a file name can dodge the protected floor or a model string can reach the argv of a reviewer` → _DEPTH_PROTECTED (lanes.py:2425) needs a delimiter or path start before guard/hook/secret/auth/exec/land, so authors.py, landing/ and execution.py stay light as designed; a guard name with no delimiter (fmguard.py) is still scored risky because core._RISKY_PATH (core.py:9411, guard|schema in a path segment) feeds ptier_now before the floors; secrets, auth, exec and land files rely on _DEPTH_PROTECTED alone; the model reaches _argv only from --model or the map's fixed haiku/sonnet strings, so no injection path into the reviewer argv [tree 65396b14bba0] (2026-12-01T07:40:45Z)
## Log
- 2026-11-22T11:56:09Z created
- 2026-11-22T11:56:41Z set priority=urgent
- 2026-11-22T11:56:42Z part of T-5767
- 2026-11-22T11:56:45Z set depends_on=['T-5715']
- 2026-11-22T12:00:13Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5841.builder.md
- 2026-11-22T12:00:46Z focused
- 2026-11-22T12:00:46Z predicted from its closes: 58 min, 1 attempt(s)
- 2026-11-22T12:11:48Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T12:33:41Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T13:20:57Z land: parked: conflicts with foreman/build: plugin/lib/sampo/cli.py
- 2026-11-22T13:36:42Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a60b5c46dbdac739d removed, work kept on worktree-agent-a60b5c46dbdac739d — recovery 1 of 2: merge conflict
- 2026-11-22T13:36:48Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5841.builder.md
- 2026-11-22T13:38:20Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-afa78f1564bcbe302: its start point is now this checkout's (was 327f427e4); work done in the other is not in this diff
- 2026-11-22T13:38:20Z focused
- 2026-11-22T13:46:55Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T18:11:51Z focused
- 2026-11-22T18:13:19Z focused
- 2026-11-22T18:14:49Z lane pilot: a headless agent resolved the stopped lane; it returns to the review
- 2026-11-22T19:10:16Z merged worktree-agent-afa78f1564bcbe302 in merge train
- 2026-11-29T00:15:56Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-afa78f1564bcbe302
- 2026-11-29T02:47:06Z lesson: name an env var the way the code reads it; mirror_env rewrites SAMPO_X to FOREMAN_X at import, so a reader of only SAMPO_X sees nothing in a child process
- 2026-11-29T02:47:07Z scope: edits outside the scope globs: plugin/lib/sampo/auditrun.py (audit run takes the map's model and lenses from the prep brief), plugin/tests/run.py (one line registers the test module), plugin/tests/test_audit_run.py and plugin/tests/test_diff_gates.py (their assertions follow the new --model default), plugin/skills/intake/references/audit.md (the depth map is documented where the audit lenses are)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5704 [PERFORMANCE L, planned, 1 steps] Process cost scales with risk (the user 2026-11-22: 'For things like this that genuinely…
- T-5767 [PERFORMANCE L, planned, 4 steps] Risk-scaled review depth. `sampo audit prep` and the lane pilot pick the lenses and…
- T-5715 [PERFORMANCE M, active, 3 steps] Close and accept audits read the process tier
- decision 2026-11-22: T-5715 andon: a claimed S/M diff scored risky keeps its own audit groups plus the adversary lens on the sensitive files; only a claimed L+ owes the …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_rules.py, plugin/tests/test_affected_symbols.py, plugin/test…
## Close fields
CHANGELOG: `sampo audit prep` and `audit run` now take their lenses and reviewer model from a review depth map by process tier (light: intent and adversary on haiku; normal: plus edge; risky or a protected path: all five), with a floor from past findings and `SAMPO_REVIEW_DEPTH=full` (T-5841).
TITLE: Review depth map: lenses and model from the process tier, floors, printed by audit prep (T-5841)
LESSON: Name an env var the way the code reads it: `mirror_env` rewrites SAMPO_X to FOREMAN_X at import, so a reader of only SAMPO_X sees nothing in a child process.
NUMBERS: none: behaviour change in review selection, no metric was measured
DOCS: docs/map/files-lib-1.md (the fmauditrun line)
## Preflight
Changed in scope since this was planned (2026-11-22): docs/map/files-lib-1.md, docs/map/files-lib-8.md, docs/map/ops-1.md, docs/map/ops-2.md, docs/map/ops-5.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/tests/test_audit.py; re-ground the plan against them before editing
