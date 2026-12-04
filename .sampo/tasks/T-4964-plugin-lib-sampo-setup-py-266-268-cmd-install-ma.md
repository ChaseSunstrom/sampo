---
id: T-4964
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-18T07:57:31Z
updated: 2026-12-02T19:22:34Z
done_in: T-6600
---
# - plugin/lib/sampo/setup.py:266-268 — `cmd_install` makes the fm link without recording…
## Raw request
> - plugin/lib/sampo/setup.py:266-268 — `cmd_install` makes the fm link without recording it in the manifest, so uninstall relies on a `realpath` match
> (noticed by an agent; research T-4841-review)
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
- 2026-11-18T07:57:31Z created
- 2026-11-26T01:49:25Z batched into T-6600
- 2026-12-02T19:22:34Z done in T-6600 (batch)
## Follow-ups captured
