---
id: T-6347
type: SECURITY
tier: S
status: planned
priority: normal
scope: []
depends_on: [T-6300]
source: discovered
created: 2026-11-25T09:10:08Z
updated: 2026-11-26T01:51:52Z
asked: derived
batched_in: T-6850
---
# Raw command text still reaches state files outside the ledger, unredacted: the evidence 'cmd' field (cli.py args.run), ambient.py ~245 and ~273, hooks.py ~4011, the fix recall store (fixes.py ~417), and watch.py ~963 shows a stored check command as is; pass each through core.redact before it is stored or shown
## Raw request
> Raw command text still reaches state files outside the ledger, unredacted: the evidence 'cmd' field (cli.py args.run), ambient.py ~245 and ~273, hooks.py ~4011, the fix recall store (fixes.py ~417), and watch.py ~963 shows a stored check command as is; pass each through core.redact before it is stored or shown
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a command carrying a token is stored and shown redacted at every listed site — verify with `python3 plugin/tests/run.py test_evidence_quality -k StateFilesRedact`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test-first: StateFilesRedact red on trunk (one planted token per site)  <- CURRENT
2. [ ] c.redact at each store and display site
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-25T09:10:08Z created
- 2026-11-25T09:10:09Z set depends_on=['T-6300']
- 2026-11-26T01:51:52Z batched into T-6850
## Follow-ups captured
