---
id: T-9408
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T11:08:14Z
updated: 2026-12-03T18:04:11Z
asked: derived
---
# The user's rule no longer holds: Standing rule (user steer 2026-10-31 #2): finish round 1 completely, in order: …
## Raw request
> [steer-check 48a3a31b@f25875b55e20] fm genesis steer (T-2350): the user's rule `Standing rule (user steer 2026-10-31 #2): finish round 1 completely, in order: …` has the check `python3 plugin/tests/run.py test_core test_hooks test_loop`, and at commit f25875b55e20 it fails: Command '['/usr/bin/python3', 'plugin/tests/run.py', 'test_core', 'test_hooks', 'test_loop']' timed out after 900 secon…. Fix what broke the rule; the rule stands until the user's own steer reverses it.
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-01T11:08:14Z created
- 2026-12-03T18:04:11Z dropped: duplicate of T-10302: trunk red test_core.LazyPatterns (core.py:2212 module-level re.compile of SQUASH_LANDING, red alone now); T-10302 fixes exactly that class; test_hooks and test_loop in this check are green
## Follow-ups captured
