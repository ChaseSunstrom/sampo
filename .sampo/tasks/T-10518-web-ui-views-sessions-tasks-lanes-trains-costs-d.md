---
id: T-10518
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/web/factory/views.js, plugin/web/factory/charts.js, plugin/tests/test_factory_ui_views.py]
depends_on: [T-10514, T-10515, T-10516, T-10517]
source: user
created: 2026-12-03T19:04:10Z
updated: 2026-12-03T19:04:10Z
asked: derived
parent: T-6407
big_key: c13
big_sig: da3bd4c5
harness_plan: big
---
# Web UI views: sessions, tasks, lanes, trains, costs, deployments, providers
## Raw request
> Child c13 of T-6407 (Sampo Factory, self-hosted in one Docker container: organizations, teams, members and…): Web UI views: sessions, tasks, lanes, trains, costs, deployments, providers
> CONTEXT: the user, 2026-11-25: "Can we also have full organization management, application deployments, APIs and a beautiful modern web UI that can manage/view everything, sessions across machines, agents able to collaborate and do stuff across machines/git, etc. self hostable in one docker container, basically a code factory"
## Interpretation
T-6407's Design, the interfaces this child touches:
- none names its files: read T-6407's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] each view renders from a stand-in API with real-shaped data, deployments can be started and rolled back and a provider added from the page, with no console error at both widths — verify with `python3 plugin/tests/run.py test_factory_ui_views`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the failing page tests for each view and each action  <- CURRENT
2. [ ] write views.js and charts.js (the cost chart from usage rollups) and register them from factory.js through its view table
3. [ ] check screenshots in both themes at both widths
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:04:10Z created
## Follow-ups captured
