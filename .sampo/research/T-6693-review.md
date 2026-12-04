# T-6693 re-audit: fm-reviewer report (haiku)

Verdict: approve with nits. Both acceptance criteria met in code. Verify commands run by the lane: test_which -k UserOnlySkill OK (2 tests), test_doctor -k HookLogWarn OK (9 tests).

## lens: intent
- LOW: CHANGELOG.md:9 hunk serves no plan step. Resolved: line removed (repo convention 631a758db6, release note written at close).

## lens: adversary
- Destructive sinks cleared (doctor.py:2322, playbooks.py:722, py.py:261 compute targets from state/repo paths; test cleanups under temp home). kill_group goes through killsafe.killpg, which refuses non-int or pid <= 1 and checks ownership. which.py:63 uses c.plain; no new subprocess, env, or hook verdict.
- No findings.

## lens: edge
- LOW: doctor.py:1793-1825 (_hook_log_gap): clock moved back puts a future-stamped drop inside the 24 h window until the clock catches up. Captured as follow-up.
- LOW: doctor.py:1793-1825 (_unreadable) reads the whole hooks.log via _read just to test readability; open and read one byte. Captured as follow-up.

## lens: operator
- LOW: hooks.py:586-598: hooks.log.dropped appended on every rotation, never pruned (about 180 KB/year at 10 rotations/day). Captured as follow-up.

## lens: maintainer
- No findings. The unreadable-log test does not depend on root (patches d._read).

## Noticed (not this diff)
- core.py:305-306: now() appends "Z" to clock() without UTC conversion. Pre-existing; not verified. Captured as follow-up.
- test_doctor.py:746-747 and 758-759 skip chmod tests as root (past finding, not rechecked).
