---
id: T-7275
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T09:16:12Z
updated: 2026-12-03T18:37:16Z
asked: derived
inferred_deps: [T-6599, T-6606]
inferred_why: T-6599: named in its request; T-6606: named in its request
---
# The runner stops ('2 sessions in a row ended unfinished; stopping', exit 1, systemd…
## Raw request
> FIX: the runner stops ('2 sessions in a row ended unfinished; stopping', exit 1, systemd restarts it 2 min later) when two builders in a row end by blocking their task (T-6599, T-6606 at 03:09/03:11 on 2026-11-27): a builder that blocks with a diagnosis is a finished session, not a broken one; count only sessions that end with no state change (planned/active, no block, no commit) toward the stop streak, with a test in test_serve
## Interpretation
Reading 1 (chosen): in the parallel pool (serve.py _run_pool, the ended() callback), a builder that blocks its own task with a diagnosis but commits nothing leaves an empty lane; the empty lane is removed and the session counts as a miss (fails += 1), so FAILS_MAX (2) such sessions in a row make cmd_run call fail('N sessions in a row ended unfinished; stopping'), exit 1, and the unit restarts it 2 minutes later, draining every live lane. A task that ended blocked, dropped or deferred changed state, so it is a finished session and must not count. Only a session that ends with no state change (task still planned or active, no commit, no block) is a miss. Reading 2 (ruled out): change the serial path in cmd_run; it already treats blocked/dropped/deferred as no failure (it adds the task to skip and never touches fails), and T-7244 already made a kept lane with work reset the streak, so neither needs a change. Reading 3 (ruled out): raise FAILS_MAX; that hides the miscount and still stops the run on a longer streak of blocks.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a builder session that blocks its task with a diagnosis and commits nothing never counts toward the FAILS_MAX unfinished streak, so FAILS_MAX + 2 of them in a row never stop the run (exit 0, no 'in a row ended unfinished') — verify with `python3 plugin/tests/run.py test_serve -k test_builders_that_block_with_no_work_never_stop_the_run`
- [ ] sessions that end with no state change still stop the run at FAILS_MAX, and the neighbouring kept-lane and refused-start tests stay green — verify with `python3 plugin/tests/run.py test_serve.RefusedStartBlocks`
## Non-goals
## Approach (options → choice → why)
Option 1: in ended(), count a miss only when the task is still not in blocked/dropped/deferred: `elif not hit and not refused and after.status not in ('blocked','dropped','deferred'): fails += 1`; add a test in test_serve RefusedStartBlocks (stub claude that runs `fm task block $FOREMAN_DRIVE_TASK` with no commit, FAILS_MAX + 2 tasks, assert no 'in a row ended unfinished', exit 0, every task blocked). likely outcome: a three-line change, mirrors the serial path, the runner-made quarantine block (stuck, status active at that point) still counts. Option 2: use-what-exists: reuse the `worked` reset branch by treating a builder block as progress (fails = 0); likely outcome: also green, but it would reset a streak of real misses between two blocks, hiding a run of broken sessions; the serial path only skips, never resets. Option 3: do-less: raise FAILS_MAX or document the restart; fails if: three blocked builders in a row still stop the run and drain every live lane, the 2 minute restart loop stays. Option 4: have the runner read the log for a block line; fails if: the brief status already says it and a log scrape breaks on a reworded line. Choice 1 (85%): same rule as the serial path, smallest change, the block is state the runner already reads (after.status).
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write the failing test test_builders_that_block_with_no_work_never_stop_the_run in test_serve.RefusedStartBlocks (stub claude runs fm task block, no commit, FAILS_MAX + 2 tasks); run it red  <- CURRENT
2. [ ] In serve.py _run_pool ended(), do not count a session whose task ended blocked, dropped or deferred as a miss; update the comment above it
3. [ ] Run the RefusedStartBlocks and Run classes green, then the full test_serve module; record the evidence
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_serve -k test_builders_that_block_with_no_work_never_stop_the_run` → ✗ exit 1 · run.py: no test matches test_serve with -k test_builders_that_block_with_no_work_never_stop_the_run [ran] [world c30dcdb9a4] (2026-12-03T18:37:16Z)
## Log
- 2026-11-27T09:16:12Z created
## Follow-ups captured
