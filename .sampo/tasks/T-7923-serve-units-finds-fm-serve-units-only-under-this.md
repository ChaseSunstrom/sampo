---
id: T-7923
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T08:07:34Z
updated: 2026-12-03T17:56:27Z
asked: derived
---
# serve.units() finds fm serve units only under this XDG_CONFIG_HOME: uninstall-user…
## Raw request
> serve.units() finds fm serve units only under this XDG_CONFIG_HOME: uninstall-user misses one written under another config home (sibling of T-7822's run_units ask_systemd fix; share one _found(prefix, ours, ask_systemd) helper)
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
- 2026-11-29T08:07:34Z created
- 2026-12-03T17:56:27Z dropped: done on trunk: serve.py:125 units(ask_systemd) with shared _fragment/_listed lookups (T-7822, 83d757f008); setup.py:472 uninstall passes ask_systemd=True; test_serve.py:182 test_uninstall_user_finds_a_serve_unit_written_under_another_config_home
## Follow-ups captured
