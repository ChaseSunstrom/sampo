# T-8298 audit (fm-reviewer, two passes; second pass after the headroom GIT_* fix)

## Pass 1 (before the headroom fix)
- intent: AC verify (test_lanepilot_trigger) does not run AncestorExitCodes; ran it too (OK). T-5956/T-7561 classes checked on the lane: 56 tests OK.
- adversary: destructive sinks (killsafe.kill, settings.py:408) cleared; pid 0/1/-1 refused. Other findings pre-existing (landlock, killsafe pid guard) -> captured.
- edge: headroom._git_rc ignored GIT_* -> FIXED with GitRcTest; smith._register silent except (pre-existing) -> captured T-9244.

## Pass 2 (after the fix)
- intent: train.py:1616 `!= 1` fault reads as not-held (pre-existing) -> captured.
- adversary: landlock.py:708/751-758 fault reads as not-ancestor, refs_undo can reset a foreign ref (pre-existing) -> captured T-9250 (urgent).
- edge: test assertion tightened to assertEqual(..., 1) -> FIXED.

No in-diff finding left open.
