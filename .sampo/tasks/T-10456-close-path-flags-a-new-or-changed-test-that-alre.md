---
id: T-10456
type: FEATURE
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T16:58:32Z
updated: 2026-12-03T16:58:56Z
asked: derived
---
# Close path flags a new or changed test that already passes on the trunk base (fail-on-base proof, automatic)
## Raw request
> Close path flags a new or changed test that already passes on the trunk base (fail-on-base proof, automatic)
## Interpretation
Reading 1 (chosen): at close, for any task type, every new or changed test file in the lane is run on the trunk base (lanepilot.trunk_base) and at the tip; a test that passes on both sides is a close gap (proves nothing), with an exemption flag for guards of new behaviour and a skip when the base cannot run. Reading 2 (ruled out): make sampo task prove itself mandatory for every task, because prove needs the task's start snapshot and a --run command per task, while the spec wants an automatic check on the lane diff using the trunk base.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A fixture lane with a test that passes on both the trunk base and the tip is flagged; one that fails on base and passes on tip is proven; an exempt lane passes; a base that cannot run is skipped — verify with `python3 plugin/tests/run.py test_cli -k FailOnBaseProof`
## Non-goals
## Approach (options → choice → why)
Option 1: add a gap function beside _proved_gaps in cli.py, called from _close_refusals and finish, running the lane's test files on base and tip via the existing _run_at/archive helpers; likely outcome: a flag at close with no builder action, one new test class. Option 2: use-what-exists: extend task_prove_vacuous (start-tree run of each criterion) to run at close; likely outcome: covers criteria only, not new test files, and uses the task start snapshot rather than the trunk base. Option 3: do-less: only print a hint at lane accept; fails if: nobody acts on a hint and the gap stays. Option 4: gate in the land train only; fails if: the lane has already merged when it is refused, and the finish path is not covered. Choice 1 (75%): a close gap reuses the existing gap plumbing and trunk_base, and is exempt-able and skippable.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Red first: add class FailOnBaseProof to plugin/tests/test_cli.py with fixture lanes (passes both sides, red on base then green, exempt, base cannot run)  <- CURRENT
2. [ ] Add a base-proof gap function in plugin/lib/sampo/cli.py that runs a lane's new or changed test files on lanepilot.trunk_base and the tip, with an exemption flag and a skip when the base cannot run
3. [ ] Wire the gap into the close checks (_close_refusals in train.py and finish) and run the class plus the neighbouring prove tests green
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_cli -k FailOnBaseProof` → ✗ exit 1 · run.py: no test matches test_cli with -k FailOnBaseProof [ran] [world c30dcdb9a4] (2026-12-03T16:58:56Z)
## Log
- 2026-12-03T16:58:32Z created
## Follow-ups captured
