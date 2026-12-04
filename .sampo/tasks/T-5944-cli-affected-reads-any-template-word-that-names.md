---
id: T-5944
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T19:23:28Z
updated: 2026-11-30T09:31:18Z
asked: derived
done_in: T-8297
---
# cli.affected reads any template word that names an existing file as the runner (home,…
## Raw request
> cli.affected reads any template word that names an existing file as the runner (home, _runner_takes_class_ids), so an absolute path in an affected template (e.g. a mark file) silently drops every test: only the template's first runner token should count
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
- 2026-11-22T19:23:28Z created
- 2026-11-29T23:25:27Z batched into T-8297
- 2026-11-30T09:31:18Z done in T-8297 (batch)
## Follow-ups captured
