---
id: T-5943
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T19:17:55Z
updated: 2026-12-03T03:18:18Z
asked: derived
inferred_deps: [T-5900]
inferred_why: T-5900: named in its request
done_in: T-6808
---
# A lane that adds a plugin/lib module parks at the train on…
## Raw request
> A lane that adds a plugin/lib module parks at the train on test_rename_aliases.RenameAliases (T-5900 at 12:30, T-5180 at 13:17 today), costing a land round and a recovery: when a lane's diff adds a file under plugin/lib or plugin/hooks, its builder's finish check runs the repo-shape classes that judge new files (the ones T-5511 keeps out of builders otherwise)
## Interpretation
Reading 1: a builder's finish check in a lane holds the repo-shape classes (core.repo_shape_classes: PluginFiles, MasterShape, RenameAliases, EnvClassified) whenever the lane's diff touches a file they read (MASTER.md, docs/map, plugin/lib, plugin/hooks, plugin/tests/test_run.py), so a new module without its fm shim, a second MASTER bullet, a wrong section count or an unclassified env name goes red in the lane, not at the land; and the lane start brief states the four rules in one short block. Reading 2: only the brief text. Ruled out: T-7051 and T-7060 both parked on 2026-11-26 on rules a brief line did not stop; the check is what holds.
## Assumptions (confidence)
## Acceptance criteria
- [ ] in a lane whose diff adds a plugin/lib/sampo module, edits MASTER.md or docs/map, or reads a new SAMPO_ or FOREMAN_ env name, sampo check --affected runs the repo-shape classes without --hold; a lane touching none of those does not — verify with `python3 plugin/tests/run.py test_check -k ShapeAuto`
- [ ] the lane start brief names the four repo-shape rules (fm shim per new module, one MASTER bullet, the ops section count, env names classified in OPERATOR_SWITCHES or HARNESS_ENV) in at most 400 bytes — verify with `python3 plugin/tests/run.py test_lanes -k ShapeRulesBrief`
## Non-goals
## Approach (options → choice → why)
1) cli's affected check sets hold on its own in a lane (b.meta lane set) when the changed files hit the shape inputs, through one map beside train.shape_classes so both agree. Fails if: every lane pays the shape run (only when the files hit). 2) Always --hold in lanes. Fails if: ~40 s on every docs-free lane. 3) The land runs them earlier. Fails if: it already does; the park is the cost. 4) Do nothing. Fails if: 2 of 25 stuck lanes on 2026-11-26. 5) Use what exists: the --hold option (cli.py:9102), train.shape_classes's file lists, the start brief's rules block. Fails if: shape_classes's lists drift from what the classes read (one shared list). Choice 1 with 5 (85%).
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Failing tests first: test_check -k ShapeAuto, test_lanes -k ShapeRulesBrief  <- CURRENT
2. [ ] train.py: a shape_inputs(files) helper beside shape_classes; cli.py: the affected check sets hold from it in a lane
3. [ ] lanes.py: the start brief's rules block gains the four lines
4. [ ] docs: MASTER.md line, CHANGELOG
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T19:17:55Z created
- 2026-11-26T01:51:29Z batched into T-6808
- 2026-12-03T03:18:18Z done in T-6808 (batch)
## Follow-ups captured
