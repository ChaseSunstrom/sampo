---
id: T-10512
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/factory/providers.py, plugin/tests/test_factory_providers.py]
depends_on: [T-10508]
source: user
created: 2026-12-03T19:04:10Z
updated: 2026-12-03T19:04:10Z
asked: derived
parent: T-6407
big_key: c10
big_sig: 80ea856b
harness_plan: big
---
# Providers and harness integrations with server-side keys
## Raw request
> Child c10 of T-6407 (Sampo Factory, self-hosted in one Docker container: organizations, teams, members and…): Providers and harness integrations with server-side keys
> CONTEXT: the user, 2026-11-25: "Can we also have full organization management, application deployments, APIs and a beautiful modern web UI that can manage/view everything, sessions across machines, agents able to collaborate and do stuff across machines/git, etc. self hostable in one docker container, basically a code factory"
## Interpretation
T-6407's Design, the interfaces this child touches:
- none names its files: read T-6407's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] a provider of each kind is created per org, its key is stored 0600 outside the database, no API response or log line ever shows it, and a health probe uses a stand-in server — verify with `python3 plugin/tests/run.py test_factory_providers`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the failing tests including a scan of responses, the audit rows and the database for the key text  <- CURRENT
2. [ ] write providers.py (schema, key files, kinds table, probe, routes())
3. [ ] run the tests
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:04:10Z created
## Follow-ups captured
