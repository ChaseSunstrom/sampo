---
id: T-9053
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T20:17:44Z
updated: 2026-12-01T03:42:13Z
asked: derived
inferred_deps: [T-6197, T-7320]
inferred_why: T-6197: named in its request; T-7320: named in its request
---
# Tasks held by a blocked, captured or elsewhere-active dependency wait forever: 82…
## Raw request
> FIX: tasks held by a blocked, captured or elsewhere-active dependency wait forever: 82 'Dangling' links in sampo queue on 2026-11-30 (e.g. a dependent of a blocked task, T-6197 on captured inbox tasks), the runner's '82 deps open' hold; T-3303's hourly blocked review is built but these still sit. Done when: each dangling link is acted on automatically (the blocked dependency is unblocked, re-planned or dropped, a captured one is queued ahead of its dependent, or the edge is cut with a logged reason), sampo next names the count when over 10, and a test pins each case. Related: T-7320 (lanes built on a blocked lane), T-3430 (archived deps).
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
- 2026-11-30T20:17:44Z created
- 2026-12-01T03:42:13Z 2026-11-30 21:40 census: 114 queued tasks hold on 356 open deps; 284 are batch members of 55 hosts (10 hosts blocked off-queue: T-6592 T-6640 T-6667 T-6699 T-6703 T-6739 T-6740 T-6802 T-7027 T-8291), 26 captured (being planned into the queue by hand, wave 2), 29 blocked (3 need only a hand close: T-5881 T-5731 T-5084; 9 parked lanes; 5 builder-stopped). The fix needs: captured deps auto-planned (T-9204 path), blocked hosts surfaced to a fixer, and a dependent released when its dep is only a close away.
## Follow-ups captured
