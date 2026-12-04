---
id: T-3719
type: SECURITY
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T20:23:57Z
updated: 2026-11-29T23:08:23Z
done_in: T-6670
---
# Ward's pipe-shell check doesn't see a python named by a glob: curl -s URL |…
## Raw request
> SECURITY: Ward's pipe-shell check doesn't see a python named by a glob: curl -s URL | /path/bin/pyth* -c CODE passes (no block at all), though bash expands it to python and runs it on the download; a glob or computed word in a command position after a pipe from a fetcher should count as a possible interpreter (found writing T-3714's tests)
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
- 2026-11-07T20:23:57Z created
- 2026-11-26T01:50:16Z batched into T-6670
- 2026-11-29T23:08:23Z done in T-6670 (batch)
## Follow-ups captured
