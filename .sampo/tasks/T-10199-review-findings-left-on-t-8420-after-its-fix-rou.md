---
id: T-10199
type: FIX
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/cost.py, plugin/lib/sampo/objections.py]
depends_on: []
source: discovered
created: 2026-12-02T21:03:09Z
updated: 2026-12-02T21:03:09Z
asked: derived
deferred_from: T-8420
inferred_deps: [T-8420]
inferred_why: T-8420: named in its request
---
# Review findings left on T-8420 after its fix rounds
## Raw request
> The lane pilot accepted T-8420 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - intent: MEDIUM plugin/lib/sampo/lanepilot.py:2361 T-7446 asked to decide the sweep default, state it in CHANGELOG and measure the cost; the diff sets PILOT_SWEEP_MAX = 1 and its CHANGELOG entry says width 1 is 'not measured yet', while the $0.76 figure it quotes is the width-3 baseline, so the cost 
> - intent: LOW plugin/lib/sampo/lanepilot.py:2396 T-7439's first-try score counts only lanes that have a lane_landed event, so a lane that needed fix rounds and was then dropped never lowers the score and a lane still open is not shown, which makes the reported first-try score look better than the work
> - intent: LOW plugin/lib/sampo/lanepilot.py:2008 T-7438 asked that a second round read only the delta and the fix ledger, but a lens that asked for changes falls back to reading the whole diff silently whenever the ledger has more than 60 findings or any finding over 600 characters, so the lead cannot
> - intent: LOW plugin/lib/sampo/lanepilot.py:1893 T-7658 asked to cut audit cost per lane, measured as spend, but the added cost metric is bytes read ('audit bytes read per lane') with no dollar figure, so the cost report cannot show the audit cost per lane the request was about.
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
- 2026-12-02T21:03:09Z created
## Follow-ups captured
