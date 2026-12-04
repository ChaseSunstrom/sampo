# T-8369 combined audit pass (fm-reviewer, round 2 on commit bce337aa2a + rename)

Verdict: changes needed (before the rename and two decisions).

## lens: intent
- MEDIUM cli.py _pm_merge_rec: T-7017 says "newest five containing records"; the loop caps in-window checks at PM_LOOK. Decided: bounded git reads (decisions.md, T-7017 wording).
- MEDIUM test_hooks RepoNoteRecordedWhenShort: T-7126 says "recorded as told when only the short form fits"; behaviour is the opposite. Decided: full note is the one recorded (decisions.md, T-7126 wording). Test name kept.

## lens: adversary
- ok: _rel_ok casefold and Claude config refusal; NaN/1e400 guards; print surrogate fix.

## lens: edge
- ok: _pm_reverted None callers read as falsy.

## lens: operator
- ok: close_cpu one line per brief-bearing close; no new git reads.

## lens: maintainer
- LOW cli.py:2954 `reverted` set holds reverted-or-unknown merges: renamed to `not_standing`.
- Noticed: test_run.py listed set names _task_finish_body (the body that runs the suite); the wrapper _task_finish calls it. test_run.py unchanged in this lane.
