---
id: T-10509
type: SECURITY
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/factory/security.py, docs/factory-security.md, plugin/tests/test_factory_security.py]
depends_on: [T-10507]
source: user
created: 2026-12-03T19:04:09Z
updated: 2026-12-03T19:04:09Z
asked: derived
parent: T-6407
big_key: c14
big_sig: 52376889
harness_plan: big
---
# Security: exposure gate, headers, rate limit, review record
## Raw request
> Child c14 of T-6407 (Sampo Factory, self-hosted in one Docker container: organizations, teams, members and…): Security: exposure gate, headers, rate limit, review record
> CONTEXT: the user, 2026-11-25: "Can we also have full organization management, application deployments, APIs and a beautiful modern web UI that can manage/view everything, sessions across machines, agents able to collaborate and do stuff across machines/git, etc. self hostable in one docker container, basically a code factory"
## Interpretation
T-6407's Design, the interfaces this child touches:
- interface: security: security.gate(bind, config, root) returns ok or the list of reasons; a non-loopback bind needs tls or a trusted proxy setting and a review record docs/factory-security.md whose recorded code id equals the current factory tree id; security.headers() and a per-token rate limit apply to every response.
## Assumptions (confidence)
## Acceptance criteria
- [ ] gate() refuses a non-loopback bind without tls or a trusted proxy and without a review record matching the current factory tree id, passes with both, and the headers and per-token rate limit hold — verify with `python3 plugin/tests/run.py test_factory_security`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the failing tests: refusal reasons, pass case, header set, rate limit, audit chain tamper detected  <- CURRENT
2. [ ] write security.py and the review record docs/factory-security.md (threat model, checks run, code id)
3. [ ] run the tests
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:04:09Z created
## Follow-ups captured
