---
id: T-5430
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-21T15:27:54Z
updated: 2026-12-03T18:35:46Z
inferred_deps: [T-5007]
inferred_why: T-5007: named in its request
---
# A lane check dies on a project-lock clash with the train's accept (LockTimeout in…
## Raw request
> A lane check dies on a project-lock clash with the train's accept (LockTimeout in cli.mutate, T-5007's check log, 2026-11-19 14:39) and the lane sits as 'check ended: accept again' until someone re-accepts it: retry the state write, never end the check on it
## Interpretation
Reading 1 (chosen): the lane's detached check process (python -m sampo.train, train._main -> _accept_check_child) runs with core.LOCK_WAIT at its 5 s module default because it never goes through cli.main, so any project-lock hold over 5 s (a train's accept, a land) makes one of its state writes (_set_check, need_brief via cli.mutate) raise LockTimeout; the exception escapes the child, the check ends with no result and the lane lists 'check ended: accept again' until someone re-accepts it. Fix: the check child waits out the lock (a raised LOCK_WAIT, the way sampo run does, T-7195) and every state write it makes retries across lock windows, so a busy lock never ends a check that already ran. Reading 2 (ruled out): shorten the train's accept hold so the clash is rarer, because the hold is the train's own bookkeeping and any hold over 5 s kills a check that may have run for an hour; the child must tolerate the lock, not hope for it.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A lane check whose first state writes hit a LockTimeout (cli.mutate raising c.LockTimeout for the first N calls) still ends green and queues the lane, never raising out of _accept_check_child — verify with `python3 plugin/tests/run.py test_accept_check -k CheckLockRetry`
- [ ] The accept check process raises core.LOCK_WAIT to at least 300 s for its own run and restores it after, so a train's multi-second hold never times out a write — verify with `python3 plugin/tests/run.py test_accept_check -k CheckLockWait`
## Non-goals
## Approach (options → choice → why)
Option 1: in train._main for an accept child set c.LOCK_WAIT to max(current, CHECK_LOCK_WAIT_S=300) and wrap the check's state writes (_set_check, the need_brief reads after the run, _queue's first_ids) in one bounded retry helper over c.LockTimeout (CHECK_LOCK_TRIES windows); likely outcome: a lock held for minutes delays the write, the result is recorded, the lane is queued; adds one helper and one constant. Option 2: use-what-exists: copy serve._mutate_retry style (RUN_LOCK_TRIES windows of RUN_LOCK_WAIT_S) by calling that helper from train; likely outcome: works but couples train to serve's private helper and its 'fm run' stderr text; fine if the helper is public, else a small local one is cleaner. Option 3: do-less: only raise c.LOCK_WAIT in _main, no retry; fails if: the lock stays busy past the single window (a long land), then the check still dies on the write after an hour of tests. Option 4: catch LockTimeout in _accept_check_child and leave the result in the log only; fails if: the lane stays unrecorded and still needs a hand re-accept, which is the defect. Choice 1 (70%): a raised wait covers the common short hold cheaply, and the bounded retry covers a long hold; both are small and testable with a mocked cli.mutate.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write failing tests first in plugin/tests/test_accept_check.py: class CheckLockRetry (mock cli.mutate to raise c.LockTimeout twice then succeed during a green check: the lane ends green and queued; a hold longer than the tries gives up with the check record intact and a log line, not a traceback) and class CheckLockWait (train._main with an accept arg sees c.LOCK_WAIT >= 300 while it runs and restored after).  <- CURRENT
2. [ ] In plugin/lib/sampo/train.py add CHECK_LOCK_WAIT_S and CHECK_LOCK_TRIES, a small _lock_retry(fn) helper that retries c.LockTimeout with a stderr line per window, route _set_check and the post-run need_brief and _queue calls in _accept_check_child through it, and raise c.LOCK_WAIT in _main for an accept child (restore after).
3. [ ] Run the two new classes and the neighbouring classes (test_accept_check, test_accept_restart, test_accept_harness, test_accept_batch, test_accept_shape) green, then sampo check --affected.
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_accept_check -k CheckLockRetry` → ✗ exit 1 · run.py: no test matches test_accept_check with -k CheckLockRetry [ran] [world c30dcdb9a4] (2026-12-03T18:35:46Z)
- (ac 2) `python3 plugin/tests/run.py test_accept_check -k CheckLockWait` → ✗ exit 1 · run.py: no test matches test_accept_check with -k CheckLockWait [ran] [world c30dcdb9a4] (2026-12-03T18:35:46Z)
## Log
- 2026-11-21T15:27:54Z created
## Follow-ups captured
