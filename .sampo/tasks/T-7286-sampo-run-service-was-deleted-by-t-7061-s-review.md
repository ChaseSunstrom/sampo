---
id: T-7286
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-27T10:08:37Z
updated: 2026-11-27T10:18:50Z
asked: derived
base: db29d0bb28aa1d4ccf34a8d97a59a7e193c80095
base_tree: 9cb2ee1959a23a0f09bb69323c7026dbe03d8066
predict_minutes: 9
predict_attempts: 1
plan0_at: 2026-11-27T10:16:28Z
plan0_scope: []
ptier: small
ptier_why: claimed S
verified: strong
unproven: [meaning]
---
# smith.py lost its import errno in revert 109c7febb: errno.EFBIG raises NameError and UndefinedNames is red on trunk
## Raw request
> sampo run --service was deleted by T-7061's review fixer (5cd9b8847 removed cmd_run_service and the run parser's --service flag); run_service_on/_run_flags in serve.py are left dead, so test_suite_hygiene DeadFunctions is red on trunk. Restore the verb (T-7051's tests) or remove the dead helpers on purpose
## Interpretation
Reading 1 (chosen): revert 109c7febb dropped smith.py's 'import errno' together with the T-4301 hunk that used it, but two other errno uses (errno.EFBIG at the pin-size checks) predate T-4301 and stay, so test_suite_hygiene UndefinedNames is red on trunk and every close that runs it fails; add the import back. The run --service loss is handled by T-7051's lane, not here. Reading 2 (ruled out): drop the errno.EFBIG uses; ruled out because they give callers a real errno to branch on.
## Assumptions (confidence)
## Acceptance criteria
- [x] test_suite_hygiene UndefinedNames passes on trunk with smith.py importing errno — verify with `python3 plugin/tests/run.py test_suite_hygiene -k UndefinedNames`
## Non-goals
## Approach (options → choice → why)
Option 1: add 'import errno' to smith.py's import block; likely outcome: UndefinedNames green, nothing else moves. Option 2 (do-less): replace errno.EFBIG with a literal 27; fails if: a reader loses the name and other platforms differ. Option 3 (use-what-exists): re-apply the whole reverted T-4301 merge; fails if: the revert's reason still holds. Choice 1 (95%): one line, restores exactly what the revert dropped by accident.
## Risks and rollback
## Execution prompt
## Steps
1. [x] plugin/lib/sampo/smith.py: add 'import errno' to the module import block; run test_suite_hygiene -k UndefinedNames green
## Resume here
## Docs impact
## Verification evidence
- `python3 plugin/tests/run.py test_suite_hygiene -k UndefinedNames` → ✗ exit 1 · Ran 1 tests in 26.3s (1 jobs, 16 at a time; slowest: UndefinedNames 10s; cpu 14.5 s) / FAILED (1 classes: test_suite_hygiene.UndefinedNames) (start tree + this task's tests) [ran] [tree 417e250cb4e2] [world c30dcdb9a4] (2026-11-27T10:17:29Z)
- `python3 plugin/tests/run.py test_suite_hygiene -k UndefinedNames` → exit 0 · Ran 1 tests in 13.9s (1 jobs, 16 at a time; slowest: UndefinedNames 12s; cpu 10.1 s) / OK [ran] [tree 417e250cb4e2] [world c30dcdb9a4] (2026-11-27T10:17:29Z)
- (step 1) `python3 plugin/tests/run.py test_suite_hygiene -k UndefinedNames` → exit 0 · Ran 1 tests in 15.4s (1 jobs, 16 at a time; slowest: UndefinedNames 13s; cpu 10.1 s) / OK [ran] [tree 417e250cb4e2] [world c30dcdb9a4] (2026-11-27T10:17:47Z)
- (ac 1) `python3 plugin/tests/run.py test_suite_hygiene -k UndefinedNames` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T10:17:47Z [ran] [tree 417e250cb4e2] [world c30dcdb9a4] (2026-11-27T10:18:01Z)
- (audit edge) `self: one-line import restore; grep shows errno.EFBIG at smith.py two pin-size raises and no other errno names left undefined; UndefinedNames red on the start tree, green after` → errno is stdlib, imported at module top like its neighbours; no new import cost of note (errno is builtin-backed) [tree 417e250cb4e2] (2026-11-27T10:18:01Z)
- (audit intent) `self: one-line import restore; grep shows errno.EFBIG at smith.py two pin-size raises and no other errno names left undefined; UndefinedNames red on the start tree, green after` → restores only what 109c7febb dropped by accident; T-4301's reverted hunk stays reverted [tree 417e250cb4e2] (2026-11-27T10:18:01Z)
- (audit self) `self: one-line import restore; grep shows errno.EFBIG at smith.py two pin-size raises and no other errno names left undefined; UndefinedNames red on the start tree, green after` → no findings [tree 417e250cb4e2] (2026-11-27T10:18:01Z)
- (audit edge) `self: one-line import restore; grep shows errno.EFBIG at smith.py two pin-size raises and no other errno names left undefined; UndefinedNames red on the start tree, green after` → errno is stdlib, imported at module top like its neighbours; no new import cost of note [tree 417e250cb4e2] (2026-11-27T10:18:30Z)
- (audit intent) `self: one-line import restore; grep shows errno.EFBIG at smith.py two pin-size raises and no other errno names left undefined; UndefinedNames red on the start tree, green after` → restores only what 109c7febb dropped by accident; T-4301's reverted hunk stays reverted [tree 417e250cb4e2] (2026-11-27T10:18:30Z)
- (audit self) `self: one-line import restore; grep shows errno.EFBIG at smith.py two pin-size raises and no other errno names left undefined; UndefinedNames red on the start tree, green after` → no findings [tree 417e250cb4e2] (2026-11-27T10:18:30Z)
## Log
- 2026-11-27T10:08:37Z created
- 2026-11-27T10:10:53Z cause: T-7061's review diff (base 78b719df9414) carried T-7051's merged commits ('the filter for other tasks' merged files did not run'), the intent lens flagged run --service as unasked, and the round-1 fixer 5cd9b8847 deleted it. Fix: restore only the run --service parts of 5cd9b8847 (cli.py parser flag + dispatch, serve.py cmd_run_service, test_serve RunService, MASTER.md line), keep its sentinel changes
- 2026-11-27T10:12:16Z steer: also restore smith.py's 'import errno' (revert 109c7febb dropped it; errno.EFBIG at ~6491 and ~7042 now NameErrors; UndefinedNames red on trunk)
- 2026-11-27T10:13:24Z steer: narrowed: T-7051's active lane (00b90ea25) already restores run --service and lands it; T-7286 keeps only smith.py's import errno (UndefinedNames)
- 2026-11-27T10:13:24Z set title=smith.py lost its import errno in revert 109c7febb: errno.EFBIG raises NameError and UndefinedNames is red on trunk, tier=S, type=FIX
- 2026-11-27T10:16:28Z focused
- 2026-11-27T10:16:28Z predicted from its closes: 9 min, 1 attempt(s)
- 2026-11-27T10:18:36Z affected tests waived: a one-line stdlib import: the only behaviour change is that two errno.EFBIG raises stop being NameErrors; UndefinedNames proves it red->green and the next land train's full gate covers the tree
- 2026-11-27T10:18:42Z done
- 2026-11-27T10:18:50Z committed 45abac4f9 (1 file)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5995 [FIX S, done, 1 steps] Trunk red: test_suite_hygiene.DeadFunctions: train._map_only left dead by T-5937 — lesson: When a wider check replaces a helper's only call…
- research T-7051-review: Verdict: changes needed.** The restart-loop finding is plausible but not confirmed, and the tests were not run. [stale: plugin/lib/sampo/cli.py, …
- T-5981 [FIX M, done, 1 steps] Trunk red on test_moons_ground: T-5179 uses moonscale._kept from T-3051, which a revert removed at 10:05 while T-3051 stayed done — lesson:…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
## Files touched
- plugin/lib/sampo/smith.py
