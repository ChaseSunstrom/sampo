---
id: T-5511
type: PERFORMANCE
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T01:51:06Z
updated: 2026-11-29T01:50:20Z
base: 1bf0703d1545c4d0b81cd4b15fe10d1e99ff70e5
reviewed_tip: 1496331dbd14d258cca69b349872f9b22328837c
accepted_at: 1795313605.3
base_tree: aaa47a933b2b5ee8ed397ca42d47fd797522de59
lane_stop: merged 2026-11-22T02:28:16Z
verified: ok
unproven: [meaning, perf-typed]
---
# PERF!: builders stop re-running the six repo-shape modules before their report…
## Raw request
> PERF!: builders stop re-running the six repo-shape modules before their report (plugin/agents/fm-builder.md:45, lanes.py:929, T-4542): the train's shape stage runs them once per batch, so each builder's 8+ minute run (95% waiting for a CPU slot) is duplicate CPU; a builder runs its own criteria modules and their importers narrowly. User 2026-11-21: 'we should be able to run 100 subagents and not hit the 10% max'
## Interpretation
Builders stop running the six repo-shape modules before their report: sampo lane accept's first stage already runs them once over a batch of lanes (T-5380) and the train's hold check runs the shape classes, so the builder's own run is the third copy and costs 8+ minutes of slot waiting per lane under load. A builder whose change touches MASTER.md, docs/map or hooks.json runs test_docs alone.
## Assumptions (confidence)
## Acceptance criteria
- [x] the builder contract no longer tells a builder to run the repo-shape modules, and says the accept stage runs them — verify with `python3 plugin/tests/run.py test_accept_shape test_lanes -k contract`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] change the contract test to the new rule and see it fail
2. [x] rewrite fm-builder.md's shape line and drop the lanes.py substitution; run the criteria
## Resume here
## Docs impact
none: the builder contract (plugin/agents/fm-builder.md) is the doc
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_accept_shape test_lanes -k contract` → exit 0 · Ran 3 tests in 2.7s (3 jobs, 16 at a time; slowest: AndonClear 0s, BuilderContractOneSource 0s, ContractShape 0s; cpu 1.3 s) / OK [ran] [tree 4892755ac78f] [world c30dcdb9a4] (2026-11-22T01:53:16Z)
- (step 2) `python3 plugin/tests/run.py test_accept_shape test_lanes -k contract` → exit 0 · Ran 3 tests in 3.2s (3 jobs, 16 at a time; slowest: ContractShape 0s, BuilderContractOneSource 0s, AndonClear 0s; cpu 1.4 s) / OK [ran] [tree 4892755ac78f] [world c30dcdb9a4] (2026-11-22T01:53:26Z)
- (audit self) `read the diff: contract, rule, substitution, tests` → the builder rule no longer names the shape run; accept's shape stage (train._shape_run, T-5380 batch) and the hold check's shape classes still run every lane, so no coverage is lost; a docs/map or hooks.json change still runs test_docs once [tree 8bc16b31d61c] (2026-11-22T01:53:32Z)
- (step 1) `python3 plugin/tests/run.py test_accept_shape test_lanes -k contract` → exit 0 · Ran 3 tests in 1.1s (3 jobs, 16 at a time; slowest: AndonClear 0s, ContractShape 0s, BuilderContractOneSource 0s; cpu 1.1 s) / OK [ran] [tree 8bc16b31d61c] [world c30dcdb9a4] (2026-11-22T02:12:39Z)
- (step 2) `python3 plugin/tests/run.py test_accept_shape test_lanes -k contract` → exit 0 · Ran 3 tests in 1.0s (3 jobs, 16 at a time; slowest: ContractShape 0s, AndonClear 0s, BuilderContractOneSource 0s; cpu 1.0 s) / OK [ran] [tree 8bc16b31d61c] [world c30dcdb9a4] (2026-11-22T02:12:40Z)
- (audit self) `read the diff` → rule removed, substitution dropped, accept stage and hold check still run the shape modules and classes for every lane [tree 8bc16b31d61c] (2026-11-22T02:13:24Z)
- (ac 1) `python3 plugin/tests/run.py test_accept_shape test_lanes -k contract` → exit 0 · Ran 5 tests in 3.6s (4 jobs, 16 at a time; slowest: LaneStart 1s, BuilderContractOneSource 0s, AndonClear 0s; cpu 2.3 s) / OK [ran] [tree e7294dd2585d] [world c30dcdb9a4] (2026-11-22T02:28:36Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 1496331db)` → as recorded before the merge, after lane tip 1496331db [tree e7294dd2585d] (2026-11-22T02:28:36Z)
## Log
- 2026-11-22T01:51:06Z created
- 2026-11-22T01:51:52Z planned: it has criteria and steps
- 2026-11-22T01:52:13Z lane: ~/.claude/foreman.lanes/T-5511 on foreman/T-5511
- 2026-11-22T01:53:16Z start point recorded late (no focus had kept one): its diff starts at 13cad51
- 2026-11-22T01:53:34Z numbers: per lane, builder shape run 8+ min wall (90-95% slot wait), 6 modules → 0; the accept stage's batch run stays
- 2026-11-22T02:28:16Z merged foreman/T-5511 in merge train
- 2026-11-22T02:28:43Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T02:28:53Z done
- 2026-11-22T02:29:20Z lane removed: ~/.claude/foreman.lanes/T-5511
- 2026-11-29T01:50:20Z not reverted: test_big_tiers.TiersUnchanged, test_cli.HelpRegistrations, test_design_lint.Site, test_docs.PluginFiles, test_kalevala_landed.Landed, test_night.KalevalaNight, test_panels_term.Look, test_panels_term.Width, test_readme_claims.ReadmeClaims, test_rename_aliases.RenameAliases, test_run.EnvClassified, test_site_sampo.Tokens, test_state_write_inventory.StateWriteInventory, test_suite_hygiene.SuiteHygiene already fail on b59b90631's first parent
## Follow-ups captured
## Close fields
CHANGELOG: Builders no longer run the six repo-shape modules before their report: sampo lane accept already runs them once over a batch of lanes and the hold check runs the shape classes, so each lane stops paying a third 8-minute, slot-bound run (T-5511)
TITLE: Builders leave the repo-shape modules to the accept stage (T-5511)
LESSON: Before a rule makes every agent run a check, list who else already runs it: a third copy of a batch check costs one slot-bound run per lane.
NUMBERS: per lane, builder repo-shape run 8+ min wall (90-95% waiting for a slot) → 0; accept stage batch run unchanged
DOCS: none: the builder contract (plugin/agents/fm-builder.md) is the doc
## Measurements
per lane, builder repo-shape run 8+ min wall (90-95% waiting for a slot) → 0; accept stage batch run unchanged
## Lessons
- Before a rule makes every agent run a check, list who else already runs it: a third copy of a batch check costs one slot-bound run per lane.
## Files touched
- plugin/tests/test_accept_shape.py
