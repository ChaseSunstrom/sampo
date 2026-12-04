---
id: T-10421
type: FIX
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T15:38:30Z
updated: 2026-12-03T15:38:55Z
asked: derived
---
# Structured finding parser splits 'path:10-20' wrongly and pilot findings carry no file field, so briefs read about 6% of current findings
## Raw request
> Structured finding parser splits 'path:10-20' wrongly and pilot findings carry no file field, so briefs read about 6% of current findings
## Interpretation
Reading 1 (chosen): a finding line 'path:10-20 — text' must keep the whole range as its file and its text intact, and pilot-shaped findings ('MEDIUM path:line text', no file field) must be readable by the brief's 'defects this project keeps shipping' list, so the pilot logs severity, file and line as fields and one shared parse_finding does the parsing. Reading 2 (ruled out): only widening the regex in lanes._FINDING, because 68% of the finding events are pilot-shaped with no file field and cli.past_findings and lanes._finding_rows would still skip them; and T-8517 (cut at 200/300 characters) is a different defect.
## Assumptions (confidence)
## Acceptance criteria
- [ ] 'tidy.py:1259-1260 — text' parses to file tidy.py:1259-1260 and keeps its text; a pilot-shaped finding ('MEDIUM path:line text') appears in past_findings and a builder brief — verify with `python3 plugin/tests/run.py test_lanes -k FindingRangeCitation`
## Non-goals
## Approach (options → choice → why)
Option 1: one shared parse_finding in lanes.py (greedy path, whitespace-required separators, optional leading severity word), used by both _FINDING sites, past_findings and _finding_rows, and lanepilot logs severity/file/line fields; likely outcome: ranges parse and pilot findings reach briefs, one parser to maintain. Option 2: use-what-exists: only add the severity-prefix read to past_findings (the severity=True path _finding_rows already has) and fix the regex; likely outcome: ranges fixed and old events read, but new pilot events still carry no fields and two parsers stay. Option 3: do-less: fix only the _FINDING regex; fails if: pilot findings stay invisible to briefs (68% of events). Option 4: migrate old ledger events to add file fields; fails if: it rewrites history, is slow, and new events still lack fields. Choice 1 (75%): one parser fixes both defects at the source and the old events are read through the same parser.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Failing tests first (class FindingRangeCitation in plugin/tests/test_lanes.py): a range citation keeps its text, a severity-led pilot finding is read by past_findings and _finding_rows  <- CURRENT
2. [ ] One shared parse_finding in lanes.py: greedy path, whitespace-required separators; both _FINDING call sites and cli.past_findings use it
3. [ ] lanepilot logs severity, file and line as fields on its finding events; run test_lanes and the affected gates
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k FindingRangeCitation` → ✗ exit 1 · run.py: no test matches test_lanes with -k FindingRangeCitation [ran] [world c30dcdb9a4] (2026-12-03T15:38:55Z)
## Log
- 2026-12-03T15:38:30Z created
## Follow-ups captured
