---
id: T-6850
type: SECURITY
tier: M
status: planned
priority: normal
scope: []
depends_on: [T-6300]
source: discovered
created: 2026-11-26T01:51:51Z
updated: 2026-11-26T01:51:52Z
asked: derived
batch: [T-6347, T-6364]
---
# Batch: Raw command text still reaches state fi…; Two cut-before-redact leaks left after …
## Raw request
> T-6347: Raw command text still reaches state files outside the ledger, unredacted: the evidence 'cmd' field (cli.py args.run), ambient.py ~245 and ~273, hooks.py ~4011, the fix recall store (fixes.py ~417), and watch.py ~963 shows a stored check command as is; pass each through core.redact before it is stored or shown
> T-6364: SECURITY: two cut-before-redact leaks left after T-6300: hooks._stamp_lastcmd writes the raw last command to its lastcmd file with no redaction (T-6300's scan test exempts it), and lanepilot.py ~1605 calls c.redact((text or '')[:N]), cutting before redacting so a secret split at the cut escapes. Route both through core.cmd_for_log / redact-then-fit, and drop the scan test's exemption
## Interpretation
Reading 1: do T-6347, T-6364 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6850. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-6347: a command carrying a token is stored and shown redacted at every listed site — verify with `python3 plugin/tests/run.py test_evidence_quality -k StateFilesRedact`
- [ ] T-6364: Two cut-before-redact leaks left after T-6300: hooks._stamp_lastcmd writes the raw last… works
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] T-6347: test-first: StateFilesRedact red on trunk (one planted token per site)  <- CURRENT
2. [ ] T-6347: c.redact at each store and display site
3. [ ] T-6364: Two cut-before-redact leaks left after T-6300: hooks._stamp_lastcmd writes the raw last…
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:51:51Z created
## Follow-ups captured
