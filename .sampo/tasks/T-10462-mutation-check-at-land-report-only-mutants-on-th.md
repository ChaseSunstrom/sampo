---
id: T-10462
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T16:58:45Z
updated: 2026-12-03T16:59:09Z
asked: derived
---
# Mutation check at land, report-only: mutants on the diff's touched functions, survivors written to the lane evidence
## Raw request
> Mutation check at land, report-only: mutants on the diff's touched functions, survivors written to the lane evidence
## Interpretation
Reading 1 (chosen): a flag-gated, report-only step on the land path that mutates the Python functions a lane's diff touches (at most 5 mutants, a deadline checked inside the mutant loop) and writes surviving mutants as a line in the task's evidence; it never holds a lane. Reading 2 (ruled out): a hard gate that blocks a land on survivors, because the spec says never block yet and the point is to measure how many landed tests prove nothing before a gate is chosen.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A fixture lane with a weak test reports the surviving mutant in its evidence; a strong test reports none; the deadline stops the run mid-loop — verify with `python3 plugin/tests/run.py test_lanes -k LandMutationReport`
## Non-goals
## Approach (options → choice → why)
Option 1: add an optional deadline to mutate.run_each and modmutate.run, and a lanes.land_mutation_report that picks touched functions from the diff, runs modmutate.run on them and calls add_evidence with the survivors; likely outcome: small, reuses the existing mutant machinery, testable with a fixture tree. Option 2: use-what-exists: call modmutate.run unchanged and bound it only by its per-mutant timeout; likely outcome: a slow suite overruns the budget before the loop ends, so the deadline cannot stop mid-loop. Option 3: do-less: only log mutants tried, no evidence line; fails if survivors are not visible in the lane evidence, which is the whole purpose. Option 4: run it inside selfgate.gate as a hold category; fails if it blocks a land, which the spec rules out, and it would put cost on the train's critical path. Choice 1 (80%): reuses the machinery, adds only the missing in-loop deadline, and stays report-only behind a flag.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Add a deadline (monotonic cutoff checked inside the mutant loop) to mutate.run_each and modmutate.run, returning how many mutants were tried before it fired  <- CURRENT
2. [ ] In lanes.py add land_mutation_report: behind a flag (SAMPO_LAND_MUTATE), pick the Python functions the lane diff touches, run at most 5 mutants via modmutate.run with a short deadline, write survivors to the task's evidence via add_evidence; report-only, never a hold
3. [ ] Add LandMutationReport tests in test_lanes.py: a weak-test fixture reports its survivor, a strong-test fixture reports none, the deadline stops mid-loop; run them and the modmutate tests
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k LandMutationReport` → ✗ exit 1 · run.py: no test matches test_lanes with -k LandMutationReport [ran] [world c30dcdb9a4] (2026-12-03T16:59:09Z)
## Log
- 2026-12-03T16:58:45Z created
## Follow-ups captured
