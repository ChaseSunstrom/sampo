---
id: T-10417
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T15:37:52Z
updated: 2026-12-03T15:38:18Z
asked: derived
---
# Status line for stalled roots that gate over 20 queued tasks, and a fresh lane from current trunk for each
## Raw request
> Status line for stalled roots that gate over 20 queued tasks, and a fresh lane from current trunk for each
## Interpretation
Reading 1 (chosen): sampo status (STATE.md Hygiene) gains a Gating line naming each open root that gates over 20 open tasks through depends_on chains and is blocked or untouched over 24 h; and the stalled roots each get a fresh lane briefed from current trunk. Reading 2 (ruled out): only a one-off report of the eight November roots, because the pile regrows and the user needs it surfaced every time, not once.
## Assumptions (confidence)
## Acceptance criteria
- [ ] STATE/status prints a Gating line naming each root that gates over 20 open tasks and is blocked or untouched over 24 h (transitive depends_on closure, cycle-safe) — verify with `python3 -m pytest plugin/tests/test_gating_roots.py -q`
- [ ] sampo status shows the Gating line on the live state — verify with `set -o pipefail; sampo status | grep -i gating`
## Non-goals
## Approach (options → choice → why)
Option 1: pure function gating_roots in core.py over briefs, wired into state_dict and render_state; likely outcome: cheap, every surface that reads state_dict shows it, tested on synthetic chains. Option 2: use-what-exists: extend the Blocked section or the existing order_queue dependents walk; likely outcome: order_queue only returns the ordering, so a reverse-closure still has to be written, little saved. Option 3: do-less: just run lane brief on the eight roots by hand; fails if: nothing surfaces the next stalled root, the pile regrows unseen. Option 4: compute in serve.py at run time only; fails if: plain sampo status (hook path, no serve) never shows it. Choice 1 (80%): a pure function is testable, cycle-safe and shows everywhere state does.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test first in plugin/tests/test_gating_roots.py (chain, overlap, cycle, fresh root excluded, threshold 20), then core.gating_roots(briefs, open_ids) and state_dict key gating  <- CURRENT
2. [ ] render_state prints one Gating line in Hygiene, capped to fit the 60-line limit; the same line wherever serve.py renders its own status
3. [ ] One-off pass: sampo lane brief from current trunk for each stalled root, log which got which lane, verify with sampo status
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 -m pytest plugin/tests/test_gating_roots.py -q` → ✗ exit 4 (never ran: no tests ran) · ERROR: file or directory not found: plugin/tests/test_gating_roots.py / no tests ran in 0.00s [ran] [world c30dcdb9a4] (2026-12-03T15:38:18Z)
- (ac 2) `set -o pipefail; sampo status | grep -i gating` → ✗ exit 1 · sampo: running the lane's own plugin at ~/.cache/sampo-scratch-1000/foreman-4a056f/sampo-brief-724fhunl/wt [ran] [world c30dcdb9a4] (2026-12-03T15:38:18Z)
## Log
- 2026-12-03T15:37:52Z created
## Follow-ups captured
