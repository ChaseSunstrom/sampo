---
id: T-10528
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/secscan.py, plugin/lib/sampo/cli.py, plugin/tests/test_secscan_report.py]
depends_on: [T-10524]
source: discovered
created: 2026-12-03T19:05:42Z
updated: 2026-12-03T19:05:52Z
asked: derived
---
# Security scan report page: findings by severity, trend, fix rate (part 5 of T-6956)
## Raw request
> Security scan report page: findings by severity, trend, fix rate (part 5 of T-6956)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo scan --report writes one page with findings by severity, a trend over past scans and the fix rate, readable in dark and light — verify with `python3 plugin/tests/run.py test_secscan_report -k report_page`
- [ ] The report escapes finding text (a message with HTML or a script is shown as text) and an empty ledger renders a clear empty state — verify with `python3 plugin/tests/run.py test_secscan_report -k escape_empty`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write failing tests in plugin/tests/test_secscan_report.py  <- CURRENT
2. [ ] Add the report renderer to secscan.py reading the ledger history, and --report to sampo scan
3. [ ] Run the tests and check the page at phone and desktop width
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:05:42Z created
- 2026-12-03T19:05:52Z set depends_on=['T-10524']
## Follow-ups captured
