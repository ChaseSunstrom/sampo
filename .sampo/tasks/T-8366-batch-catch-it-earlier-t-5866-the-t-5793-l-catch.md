---
id: T-8366
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/tests/test_affected_rules.py, plugin/tests/test_lane_land.py, plugin/tests/test_serve.py, plugin/tests/test_accept_shape.py, plugin/tests/test_prove_lane.py, plugin/tests/test_rename_aliases.py, plugin/tests/test_rename_scan.py, plugin/lib/sampo/redfirst.py]
depends_on: []
source: followup
created: 2026-11-29T23:26:49Z
updated: 2026-12-01T03:46:49Z
asked: derived
batch: [T-6988, T-7285, T-7956, T-7997, T-8022, T-8053, T-8075, T-8194]
inferred_deps: [T-5796]
inferred_why: T-5796: named in its request
---
# Batch: Catch it earlier (T-5866): The T-5793 l…; Catch it earlier (T-7284): 56bab48f6 we…; Catch it earlier (T-5817): t…
## Raw request
> T-6988: T-5866 (test_lane_land.StaleCheckStart: three tests red on trunk 5d98f2aaf: the land starts a real check instead of reading the stale one, so 'held: check red' and 'its FIX landed' never print) wasn't caught before it shipped: The T-5793 lane ran its own tests and did not run `test_lane_land -k StaleCheckStart`, whose tests pin the closure that broke. No gate catches a rebound name inside a function.
> T-7285: T-7284 (Runner pool crashes on its next pass: T-7259's gapped bool overwrites T-7148's gapped dict in _run_pool) wasn't caught before it shipped: 56bab48f6 went onto trunk after T-7148's merge without test_serve run on the combined tree; PlanGate and PlanHeadsRun catch it in 20 s
> T-7956: T-5817 (Builders run the cheap repo-shape scans before reporting; live accepts never reach a train with a silent cut) wasn't caught before it shipped: test_left_out finds the silent cut in 3 s, but only at the train: live mode runs no accept check (T-5447); the builder contract now runs it before the report, pinned by ContractShape
> T-7997: T-6716 (Batch: 'fixed' is reported without checking th…; The friction digest reports a swallowed…; Friction's 'notes repeated 3…) wasn't caught before it shipped: the start tree of a lane restarted after the merge already holds the fix, so sampo task prove cannot see a red base; the base-lib run by hand is the only red check here
> T-8022: T-6617 (Batch: FIX: CI on main is red at f16c5fd (test…; FIX: CI on main is red at 3219b68 (page…; FIX: sampo code keep check: …) wasn't caught before it shipped: no test pinned a shim docstring to the T-2742 convention before the batch edited it; RenameAliases caught it only at the land (test_rename_aliases shim regex), and no test ran a project with no unittest tests through the keep check (NO TESTS RAN read as red)
> T-8053: T-5796 (Trunk shape reds after the night trains: alias shims (fmpulse, fmtargets, fmdeadfeatures, fmpilotsig), unclassified env names (LANE_PILOT, PILOT, PILOT_VERB, CARD_ORIGIN, PROCESS_TIER), silent cuts (lanes.py ~5009/5104, pulse.py ~142), rename_scan baseline 14 vs 13, workflow_stages namespace, fm-fixer/fm-resolver report cap) wasn't caught before it shipped: test_rename_aliases, test_run.EnvClassified, test_left_out and test_agent_report_cap would have caught each; lanes ran only their own modules and the shape stage ran after the merge
> T-8075: T-5796 (Trunk shape reds after the night trains: alias shims (fmpulse, fmtargets, fmdeadfeatures, fmpilotsig), unclassified env names (LANE_PILOT, PILOT, PILOT_VERB, CARD_ORIGIN, PROCESS_TIER), silent cuts (lanes.py ~5009/5104, pulse.py ~142), rename_scan baseline 14 vs 13, workflow_stages namespace, fm-fixer/fm-resolver report cap) wasn't caught before it shipped: the eight-module shape run in the task's criteria, already green on trunk
> T-8194: Audit diff for T-6716 is empty: task base_tree b25f1d0add47 is a tree that already holds the code, so prep's diff shows only the CHANGELOG line and the intent reviewer reviewed nothing (fix base_tree capture at the lane's task start)
## Interpretation
Eight 'catch it earlier' members, with a duplicate. (a) T-6988: the StaleCheckStart tests in test_lane_land.py went red on trunk because the land started a real check; the lane should have run that class, so the affected rules must send a lane_land change to it. (b) T-7285: a combined-tree run was missing; PlanGate and PlanHeadsRun in test_serve.py catch a _run_pool crash in 20 s, so a change to the pool must run them. (c) T-7956: the builder contract must run the cheap repo-shape accept check before it reports (test_accept_shape). (d) T-7997: sampo task prove cannot see a red base after a restarted lane (redfirst._base_tree, redfirst.py:412), so the base-lib run must be in the lane's own gate. (e) T-8022: no test pins a shim docstring to the T-2742 convention (test_rename_aliases). (f) T-8053 and T-8075 are the same trunk-shape red from T-5796 (alias shims, unclassified env names, rename_scan baseline 14 vs 13, silent cuts); they are duplicates and share one fix. (g) T-8194: the audit diff is empty because the task base_tree is captured after the code already landed, so base_tree must be taken at the lane's task start (test_prove_lane). Reading 1 (chosen): one batch, one gate run. Reading 2 (ruled out): close the duplicate (f) and skip it; ruled out because the two members name different symptoms and the lead should see both closed by one fix.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-6988 and T-7285: a lane_land change runs test_lane_land StaleCheckStart, and a _run_pool change runs test_serve PlanGate — verify with `python3 plugin/tests/run.py test_affected_rules test_lane_land.StaleCheckStart test_serve.PlanGate`
- [ ] T-7956 and T-8194: the builder contract runs the repo-shape accept check before its report, and the audit diff uses the base_tree captured at the lane's task start — verify with `python3 plugin/tests/run.py test_accept_shape test_prove_lane`
- [ ] T-7997 and T-8022: a restarted lane still sees a red base through the base-lib run, and the shim docstring is pinned to the T-2742 convention — verify with `python3 plugin/tests/run.py test_prove_lane test_rename_aliases`
- [ ] T-8053 and T-8075 (duplicates): the trunk shape reds are fixed once: alias shims, env names classified, rename_scan baseline matches, silent cuts flagged — verify with `python3 plugin/tests/run.py test_rename_scan test_rename_aliases`
## Non-goals
## Approach (options → choice → why)
1. use what exists: add the missing rules to the affected map and the missing case to each owning test module; fails if: a rule needs a module the affected map does not know, then add it to the map with its test. 2. one harness that replays every T-5796 red and every catch; likely outcome: a large test generator that outgrows this batch. 3. do less: fix (f) and (a) only and leave the audit base for later; likely outcome: the next builder reads an empty audit diff. Choice 1 (80%): each catch is one rule or one test in the module that owns it, and the duplicate is closed once.
## Risks and rollback
Adding affected-map rules that send too many classes to every lane slows the gate; keep each rule to the named class. base_tree captured at task start must still work for a lane that was made from an older base.
## Execution prompt
## Steps
1. [ ] T-6988/T-7285 red-first: add the two rule cases to plugin/tests/test_affected_rules.py (lane_land to StaleCheckStart, pool change to PlanGate); add the rules to the affected map.  <- CURRENT
2. [ ] T-7956/T-8194 red-first: a builder-contract case in plugin/tests/test_accept_shape.py and a task-start base_tree case in plugin/tests/test_prove_lane.py; fix plugin/lib/sampo/redfirst.py _base_tree capture.
3. [ ] T-7997/T-8022 red-first: a restarted-lane case in plugin/tests/test_prove_lane.py and a shim docstring case in plugin/tests/test_rename_aliases.py.
4. [ ] T-8053/T-8075 red-first: the baseline and silent-cut cases in plugin/tests/test_rename_scan.py; fix the shim and env name lists once; note the duplicate in the close.
5. [ ] Run only the new cases per step; the full gates run once at close.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:26:49Z created
- 2026-12-01T03:46:43Z set scope=['plugin/tests/test_affected_rules.py', 'plugin/tests/test_lane_land.py', 'plugin/tests/test_serve.py', 'plugin/tests/test_accept_shape.py', 'plugin/tests/test_prove_lane.py', 'plugin/tests/test_rename_aliases.py', 'plugin/tests', 'plugin/lib/sampo/redfirst.py']
- 2026-12-01T03:46:49Z set scope=['plugin/tests/test_affected_rules.py', 'plugin/tests/test_lane_land.py', 'plugin/tests/test_serve.py', 'plugin/tests/test_accept_shape.py', 'plugin/tests/test_prove_lane.py', 'plugin/tests/test_rename_aliases.py', 'plugin/tests/test_rename_scan.py', 'plugin/lib/sampo/redfirst.py']
## Follow-ups captured
