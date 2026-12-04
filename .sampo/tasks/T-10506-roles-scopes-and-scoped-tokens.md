---
id: T-10506
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/factory/authz.py, plugin/tests/test_factory_authz.py]
depends_on: [T-10505]
source: user
created: 2026-12-03T19:04:09Z
updated: 2026-12-03T19:04:09Z
asked: derived
parent: T-6407
big_key: c2
big_sig: e78738b9
harness_plan: big
---
# Roles, scopes and scoped tokens
## Raw request
> Child c2 of T-6407 (Sampo Factory, self-hosted in one Docker container: organizations, teams, members and…): Roles, scopes and scoped tokens
> CONTEXT: the user, 2026-11-25: "Can we also have full organization management, application deployments, APIs and a beautiful modern web UI that can manage/view everything, sessions across machines, agents able to collaborate and do stuff across machines/git, etc. self hostable in one docker container, basically a code factory"
## Interpretation
T-6407's Design, the interfaces this child touches:
- none names its files: read T-6407's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] a token issued for a member authenticates, a wrong or expired one is refused, a call outside the role's scopes is denied, and every denial adds an audit row — verify with `python3 plugin/tests/run.py test_factory_authz`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the failing tests for issue, authenticate, expiry, role-to-scope table, Actor.can and the audited denial  <- CURRENT
2. [ ] write authz.py with the scrypt-hashed token table (ensure) and the ROLES table
3. [ ] run the tests
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:04:09Z created
## Follow-ups captured
