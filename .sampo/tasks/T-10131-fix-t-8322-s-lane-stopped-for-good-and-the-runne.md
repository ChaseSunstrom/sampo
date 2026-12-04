---
id: T-10131
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T17:17:11Z
updated: 2026-12-03T17:48:16Z
asked: derived
trigger: lane-stuck
trigger_key: 1d24ded70820e964
group: stuck lanes need a recovery route
---
# FIX: T-8322's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-8322's lane stopped for good, and the runner won't resume it
> lane stuck: T-8322
> CONTEXT: lane ~/.claude/foreman.lanes/T-8322 at a62844ebe14c holds its work. Its last reasons: the lane pilot gave up resolving its park; open findings: LOW plugin/lib/smoke_web.cjs:64 (adversary): 68 / LOW plugin/lib/sampo/lanepilot.py:2079 (operator): 2084 / (tripwire): T-6861 and T-6862 are marked met with no test run; the report says 'Not run' and gives no command output. / (tripwire): T-8116 is marked partly verifiable, but the report never checks that devicePixelRatio is normalised o…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-8322: fm task unblock resets its recovery count, so this FIX's builder never runs it)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-02T17:17:11Z created
- 2026-12-03T17:48:16Z dropped: done on trunk: Merge T-8322 is commit 908979dc40 on foreman/build; T-8322 status done
## Follow-ups captured
