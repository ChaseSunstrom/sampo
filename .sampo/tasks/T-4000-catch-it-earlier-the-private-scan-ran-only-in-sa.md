---
id: T-4000
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-08T20:30:46Z
updated: 2026-12-02T13:07:30Z
done_in: T-6593
---
# Catch it earlier: the private scan ran only in sampo ship; lane merge never ran it, so…
## Raw request
> T-3999 (SECURITY: a builder committed a private remote address (the JARVIS login) into plugin/tests/test_bus.py (T-3932, merge 117c0126); every sampo ship since is refused, and nothing caught it before 47 commits built on it) wasn't caught before it shipped: the private scan ran only in sampo ship; lane merge never ran it, so the builder's commit landed on foreman/build unseen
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
- 2026-11-08T20:30:46Z created
- 2026-11-26T01:49:22Z batched into T-6593
- 2026-12-02T13:07:30Z done in T-6593 (batch)
## Follow-ups captured
