---
id: T-3914
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-08T13:04:09Z
updated: 2026-11-28T03:06:15Z
done_in: T-6698
---
# A test run on 2026-11-06T02:25Z wrote a state-fallback marker into the real…
## Raw request
> A test run on 2026-11-06T02:25Z wrote a state-fallback marker into the real ~/.local/state/foreman (default /nonexistent-home/state): some test runs Sampo with FOREMAN_HOME faked but HOME and XDG_STATE_HOME real; find it (grep tests for /nonexistent-home and state-fallback paths), isolate XDG_STATE_HOME in ForemanTestCase, and have sampo tidy name a marker whose default is not this home's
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
- 2026-11-08T13:04:09Z created
- 2026-11-26T01:50:31Z batched into T-6698
- 2026-11-28T03:06:15Z done in T-6698 (batch)
## Follow-ups captured
