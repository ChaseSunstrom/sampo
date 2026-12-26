---
id: T-8381
type: FEATURE
tier: M
status: planned
priority: urgent
scope: [plugin/lib/sampo/control.py, plugin/lib/sampo/watchdog.py, plugin/tests/test_control.py]
depends_on: [T-7045]
source: discovered
created: 2026-11-29T23:27:08Z
updated: 2026-12-02T09:45:22Z
asked: derived
batch: [T-7046, T-7706, T-7736, T-7820, T-7847, T-7892, T-7911, T-8098]
inferred_deps: [T-6659]
---
# Batch: Promote a trunk build to the pipeline o…; Fmguard _statement_window and _bracket_…; Guard: a planted .pyc in a l…
## Raw request
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-7046: a land whose canary fails leaves the pin where it was and files one task with the canary's failing class — verify with `python3 plugin/tests/run.py test_control -k Canary`
- [ ] T-7046: a breach after promotion rolls back to the previous pin once and files one task naming the merges between the pins; a second breach does not loop — verify with `python3 plugin/tests/run.py test_control -k Rollback`
- [ ] T-7706: _statement_window and _bracket_end have boundary tests for the 12-line cap, the two-line neighbours and the 3-line tail, and the _same_runner residual list is out of the docstring — verify with `python3 plugin/tests/run.py test_guard -k StatementWindow`
- [ ] T-7736: a planted .pyc in a lane's plugin/lib __pycache__ makes _same_runner refuse the runner — verify with `python3 plugin/tests/run.py test_guard -k PlantedPyc`
- [ ] T-7820 and T-7847: the sampo CLI writes no bytecode into the lane tree, so sampo gates and sampo evidence leave no __pycache__ beside plugin — verify with `python3 plugin/tests/run.py test_lanes -k NoBytecodeInTree`
- [ ] T-7892: a lane's tests can run on uncommitted code through the lead's guard-approved path, not only after a commit — verify with `python3 plugin/tests/run.py test_lanes -k UncommittedPrecheck`
- [ ] T-7911: a stale __pycache__ in a worktree does not make _same_runner refuse the runner — verify with `python3 plugin/tests/run.py test_guard -k SameRunnerBytecode`
- [ ] T-8098: a finished_lanes cache hit reads no lane tip through a git process — verify with `python3 plugin/tests/run.py test_lanes -k FinishedLanesNoGit`
## Non-goals
## Approach (options → choice → why)
1. use what exists: canary = a bounded run of the existing pipeline classes plus the dry land in control.py, promotion through the existing _write_pin (atomic rename); rollback and breach checks in watchdog.tick (hoist pattern); bytecode via sys.dont_write_bytecode set at the CLI entry, reusing the PYTHONDONTWRITEBYTECODE pattern already used in prove.py and mint.py; the guard strict pass ignores __pycache__ only after the magic-number check. fails if: the CLI flag is set after the first import, so the first run still writes .pyc. 2. do less: fix only the guard (T-7736, T-7911) and leave the CLI writing bytecode; likely outcome: T-7820 and T-7847 stay red because a lane's first run still creates __pycache__ in the tree the guard judges. 3. build a separate canary service with its own health probe; fails if: it duplicates the watchdog and the pin file, two sources of truth for the pin. Choice 1 (70%): every member has an existing owner (control.py for the pin, watchdog.py for the breach, fmguard for the guard, lanes for the precheck), so each is a small change there; option 2 leaves two named reds open; option 3 duplicates state.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Red first: add the eight named tests (test_control Canary, Rollback; test_guard StatementWindow, PlantedPyc, SameRunnerBytecode; test_lanes NoBytecodeInTree, UncommittedPrecheck, FinishedLanesNoGit); each fails on trunk now  <- CURRENT
2. [ ] T-7046: control.canary(p, sha) in control.py: bounded run of the pipeline classes plus a dry land, promote on green via _write_pin
3. [ ] T-7046: watchdog.tick breach check and one rollback to the previous pin; the second breach files and stops
4. [ ] T-7706: boundary tests for the _statement_window and _bracket_end caps in fmguard; move the residual list out of the docstring into a constant
5. [ ] T-7736 and T-7911: _same_runner ignores __pycache__ only after the magic-number check, in the strict pass
6. [ ] T-7820 and T-7847: set sys.dont_write_bytecode at the sampo CLI entry before any plugin/lib import
7. [ ] T-7892: lane uncommitted precheck path in lanes.py, reusing sampo lane precheck
8. [ ] T-8098: finished_lanes reads each lane HEAD ref from the file, cache key on the stat, no git process on a hit
9. [ ] Docs: MASTER.md and CHANGELOG for the canary and the bytecode rule
10. [ ] Close: sampo task finish T-8381 with the lenses edge and operator; each member closed done in the batch
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:27:08Z created
## Follow-ups captured
