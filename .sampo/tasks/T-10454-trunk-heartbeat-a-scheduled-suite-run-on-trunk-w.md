---
id: T-10454
type: FEATURE
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T16:58:24Z
updated: 2026-12-03T16:58:49Z
asked: derived
---
# Trunk heartbeat: a scheduled suite run on trunk when no merge is pending, one ledger row per run, failing classes filed as trunk-red FIXes
## Raw request
> Trunk heartbeat: a scheduled suite run on trunk when no merge is pending, one ledger row per run, failing classes filed as trunk-red FIXes
## Interpretation
Reading 1 (chosen): a function in lanes.py that, when no post-merge verify record is pending, runs the suite command (pm_cmd) on trunk HEAD in a scratch tree, writes one run row, and files each failing class through eco.trunk_red_file (deduped on the class key), called from the night job on an every-N-hours guard. Reading 2 (ruled out): hook it into pm_verify or the runner/pilot loop, because pm_verify only handles pending merge records and the runner and pilot are meant to stay off; the heartbeat is a separate entry run from the night job.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A fixture trunk with one red test yields one run row and one trunk-red FIX; a second heartbeat run files no duplicate; a green run files nothing; a pending merge record skips the run — verify with `python3 plugin/tests/run.py test_lanes -k TrunkHeartbeat`
## Non-goals
## Approach (options → choice → why)
Option 1: new lanes.trunk_heartbeat(p, main) reusing c.scratch_tree, c.run_command, pm_cmd, pm_classes and eco.trunk_red_file, called from night.py; likely outcome: small diff in lanes.py and night.py, dedupe free from capture_once. Option 2: use-what-exists: enqueue a synthetic pm record for HEAD and let pm_verify run it; likely outcome: it would revert or mark a merge for a red it did not cause, and pm_verify blames merges, so it fits badly. Option 3: do-less: only add a doctor warning when trunk was last verified more than N hours ago; fails if: nothing runs the suite, so a red trunk stays blind. Option 4: a systemd timer unit running the suite directly; fails if: the timer units are staged and need the user's yes, so it would not run tonight. Choice 1 (80%): reuses the existing dedupe and runs from the night job as the spec says.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write failing test_lanes.TrunkHeartbeat tests: red fixture trunk files one FIX and one run row, a repeat files none, a green run files nothing, a pending merge skips  <- CURRENT
2. [ ] Add lanes.trunk_heartbeat(p, main): skip while any pm record is pending, else run pm_cmd on trunk HEAD in a scratch tree, record one run row, file each failing class through eco.trunk_red_file
3. [ ] Call it from the night job (night.py), not the runner or pilot, with an every-N-hours guard; run test_lanes and the repo-shape tests
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k TrunkHeartbeat` → ✗ exit 1 · run.py: no test matches test_lanes with -k TrunkHeartbeat [ran] [world c30dcdb9a4] (2026-12-03T16:58:49Z)
## Log
- 2026-12-03T16:58:24Z created
## Follow-ups captured
