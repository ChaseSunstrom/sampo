---
id: T-10527
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/secscan.py, plugin/lib/sampo/cli.py, plugin/tests/test_secscan_autofix.py]
depends_on: [T-10524, T-10525]
source: discovered
created: 2026-12-03T19:05:38Z
updated: 2026-12-03T19:05:51Z
asked: derived
---
# Security scan autofix ladder: rule fix patches and OSV version bumps proven by rescan, the rest become SECURITY tasks (part 4 of T-6956)
## Raw request
> Security scan autofix ladder: rule fix patches and OSV version bumps proven by rescan, the rest become SECURITY tasks (part 4 of T-6956)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] A SARIF rule fix patch and an OSV fixed-version bump apply to a throwaway copy of a fixture repo and a rescan proves the finding gone — verify with `python3 plugin/tests/run.py test_secscan_autofix -k deterministic`
- [ ] A finding no deterministic fix covers is filed as a SECURITY task once (no duplicate on rerun) with its CWE, file:line and a rescan-proves-gone criterion — verify with `python3 plugin/tests/run.py test_secscan_autofix -k security_task`
- [ ] A fix that leaves the finding in place or breaks the repo's tests is discarded, never applied to the real tree — verify with `python3 plugin/tests/run.py test_secscan_autofix -k discard`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write failing tests in plugin/tests/test_secscan_autofix.py with fixture repos and fake engines  <- CURRENT
2. [ ] Add the fix applier (patch and version bump) working only on a copy, then the rescan check, to secscan.py
3. [ ] Add sampo scan --fix and the SECURITY task filing through the capture path; run the tests
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:05:38Z created
- 2026-12-03T19:05:51Z set depends_on=['T-10524', 'T-10525']
## Follow-ups captured
