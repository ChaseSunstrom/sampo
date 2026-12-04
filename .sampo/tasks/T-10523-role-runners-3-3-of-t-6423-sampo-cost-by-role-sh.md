---
id: T-10523
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/cost.py, plugin/lib/sampo/roles.py, plugin/lib/sampo/serve.py, plugin/tests/test_run_roles_cost.py]
depends_on: [T-10522]
source: discovered
created: 2026-12-03T19:04:38Z
updated: 2026-12-03T19:05:23Z
asked: derived
---
# Role runners 3/3 (of T-6423): sampo cost --by-role shows each role's runs, spend and throughput
## Raw request
> Role runners 3/3 (of T-6423): sampo cost --by-role shows each role's runs, spend and throughput
## Interpretation
Reading 1 (chosen): the last slice of T-6423: the pool records each role's spend as ledger rows run.build, run.land and run.chores (feature name, runs, usd), and sampo cost --by-role prints per role the runs, usd and finished count, in text and --json; a role with no rows prints zero. Reading 2 (ruled out): per-role token shares from transcripts (cost --per-lane already has builder, reviewer and fixer shares): the request asks for per-role cost and throughput of the runner pools, which the spend ledger already holds.
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo cost --by-role (and --json) prints per role (build, land, chores) the runs, usd and finished count from the ledger rows run.build, run.land and run.chores; a role with no rows prints zero — verify with `python3 plugin/tests/run.py test_run_roles_cost`
- [ ] existing cost suite stays green — verify with `python3 plugin/tests/run.py test_cost`
## Non-goals
## Approach (options → choice → why)
Option 1: record through budget.record with feature run.<role> where the pool finishes a session, a merge and a chore, and read them back from the ledger in cost.py; likely outcome: small and testable from fixture ledger rows. Option 2: use-what-exists: cost --per-lane; likely outcome: roles are builder or reviewer shares of landed lanes, not the runner's build, land and chores pools, so chores would never show. Option 3: do-less: print the caps only; fails if spend and throughput per role must show. Option 4: a new ledger file per role; fails if a second source of truth splits spend from the existing ledger and its readers. Choice 1 (80%): one ledger, a feature name per role.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test first (red today): ledger rows per role to the report, empty role, JSON shape  <- CURRENT
2. [ ] Record run.build, run.land, run.chores spend in the pool and add --by-role in cost.py; docs line and changelog.d entry; run sampo check --affected
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:04:38Z created
- 2026-12-03T19:04:45Z set scope=['plugin/lib/sampo/cost.py', 'plugin/lib/sampo/roles.py', 'plugin/lib/sampo/serve.py', 'plugin/tests/test_run_roles_cost.py']
## Follow-ups captured
