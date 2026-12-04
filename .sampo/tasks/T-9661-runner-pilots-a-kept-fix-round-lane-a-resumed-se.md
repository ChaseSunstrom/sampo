---
id: T-9661
type: FIX
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
depends_on: [T-9032]
source: discovered
created: 2026-12-01T20:15:37Z
updated: 2026-12-01T21:22:10Z
asked: derived
inferred_deps: [T-5121]
inferred_why: T-5121: named in its request
---
# Runner pilots a kept fix-round lane: a resumed session that commits and exits with the task still active is left as 'lane kept with its work' with no builder_returned stamp, so the pilot refuses it as not awaiting a merge (T-5121 strands 10)
## Raw request
> Runner pilots a kept fix-round lane: a resumed session that commits and exits with the task still active is left as 'lane kept with its work' with no builder_returned stamp, so the pilot refuses it as not awaiting a merge (T-5121 strands 10)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a runner session that resumes a changes-asked lane, commits, and exits 0 with the task active is stamped builder_returned and handed to the lane pilot, not kept — verify with `python3 plugin/tests/run.py test_serve -k kept_fix_round`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Red: test_serve kept_fix_round (resumed changes-asked lane, tip moved during the session, status active, exit 0 → expects run_return and a pilot call); sampo task prove red  <- CURRENT
2. [ ] serve.py session-end branch (~2313-2380): when the tip moved during the session and the lane has changes_asked or a resume, route it through _via_pilot like a done lane instead of run_kept; check T-9032 step 10's owner sweep first and reuse its classifier if it already covers this
3. [ ] Green: the test, then test_serve whole
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-01T20:15:37Z created
- 2026-12-01T20:15:55Z T-5121 detail: its builder_proc still names pid 70132, a long-lived interactive claude --continue session (the original Agent builder's parent), so proc == alive forever; the runner's run at 17:01 popped builder_returned (RETURN_STAMPS) and never re-stamped it nor replaced builder_proc with its own session. The fix must also make the runner's session own builder_proc while it runs.
- 2026-12-01T21:22:10Z steer: T-9685 covers the general case (any runner worker that exits with the task active gets builder_returned); build T-9661 after it or fold it in
## Follow-ups captured
