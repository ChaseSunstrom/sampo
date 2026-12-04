---
id: T-5870
type: SECURITY
tier: S
status: planned
priority: normal
scope: []
depends_on: [T-5860]
source: user
created: 2026-11-22T15:29:05Z
updated: 2026-11-26T01:49:58Z
asked: derived
batched_in: T-6642
---
# Sampo's own landing verbs refuse under the headless pilot: sampo task done/finish, sampo ship, sampo lane land/accept/merge and sampo pause refuse when headless_pilot() is true, so code a resolver runs through the allowed test runner can't land or close; _note_claude failing after the spawn kills the claude; the pilot kills every process in the claude's session before clearing its record; the core.py docstring stops claiming fmguard refuses setsid (T-5860 review)
## Raw request
> Sampo's own landing verbs refuse under the headless pilot: sampo task done/finish, sampo ship, sampo lane land/accept/merge and sampo pause refuse when headless_pilot() is true, so code a resolver runs through the allowed test runner can't land or close; _note_claude failing after the spawn kills the claude; the pilot kills every process in the claude's session before clearing its record; the core.py docstring stops claiming fmguard refuses setsid (T-5860 review)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] each listed verb refuses with headless_pilot() true and runs with it false; a failed post-spawn note kills the child; a setpgid'd descendant is killed with the session — verify with `python3 plugin/tests/run.py test_pilotsig -k HeadlessVerbs`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] red tests; one refusal helper called by the verbs; fail-closed note; session-wide kill via /proc sid scan  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T15:29:05Z created
- 2026-11-26T01:49:58Z batched into T-6642
## Follow-ups captured
