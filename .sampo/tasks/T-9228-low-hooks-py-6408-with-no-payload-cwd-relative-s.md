---
id: T-9228
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T04:14:15Z
updated: 2026-12-03T17:57:30Z
asked: derived
---
# LOW: hooks.py ~6408 with no payload cwd, relative script reads resolve against the…
## Raw request
> LOW: hooks.py ~6408 with no payload cwd, relative script reads resolve against the hook's own cwd (edge; fail-closed in _plugin_runner, but the read path may still fail open)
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
- 2026-12-01T04:14:15Z created
- 2026-12-03T17:57:30Z dropped: duplicate of T-9230: same hooks.py no-payload-cwd handling (pl.get('cwd') or '' vs _cwd(pl)); state_env_run already gets _cwd(pl) at hooks.py:6896
## Follow-ups captured
