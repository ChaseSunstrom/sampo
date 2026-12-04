---
id: T-5544
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T03:27:55Z
updated: 2026-12-02T19:22:34Z
done_in: T-6600
---
# - plugin/lib/sampo/setup.py:253-256 with hooks.py:808 — a marketplace install links to…
## Raw request
> - plugin/lib/sampo/setup.py:253-256 with hooks.py:808 — a marketplace install links to `PLUGIN_ROOT` (the plugin cache) at session start, while uninstall compares to `foreman_home()/plugin/bin`. The …
> (a follow-up captured on T-3330)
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
- 2026-11-22T03:27:55Z created
- 2026-11-26T01:49:25Z batched into T-6600
- 2026-12-02T19:22:34Z done in T-6600 (batch)
## Follow-ups captured
