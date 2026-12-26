# Moon grow budget (T-12729)

Question: for T-6606 step 1 (fill the moons candidate grid toward its 10,000-kept goal), grant a capped paid spend or cap it — with a number. Decision: **cap it**. The `moons-grow` spend group is capped at **$0.00 per day** until the weekly reset at **2026-12-16 07:00 UTC**; no grant now. Re-decide at the reset with a per-day USD number from the measured yield. Confidence in this choice: about 80% (the usage pace is measured; the per-candidate cost is not).

The numbers behind it, as of 2026-12-10:

- Weekly usage stood at 89% with the projection at 267% by the reset, so optional spend waits (the usage-pacing rule stops at 95%).
- Step 1 needs about 6,300 more kept moons (3,714 kept of 88,551 candidates so far), roughly 150k+ paid candidates.
- The per-candidate cost is not measured; the code's fallback estimate is $0.05 a call (`FALLBACK` in `plugin/lib/sampo/moonscale.py`).
- $0.07 was spent over 29 runs before the cap was set; `sampo budget show` reads "spend moons-grow in all projects: $0.07 of $0.00 day".

Options:

1. **Grant a capped spend now** (any per-day figure). Rejected: at 89% weekly usage with a 267% projection, every figure breaks the weekly pace before the yield is measured.
2. **Cap `moons-grow` at $0 per day until the reset.** Chosen. The cap is applied with `sampo budget set --group moons-grow --usd 0` — a paid-spend decision needs its cap applied through the budget group, not just recorded — and re-decided at 2026-12-16 07:00 UTC with a per-day number from the measured yield.
3. **No group cap; rely on the global per-run and per-day caps alone.** Rejected: the ask is a number for this group, and grow's paid calls keep passing the global caps one at a time.

What the cap does and does not bind: group spend budgets are enforced where a lane launches paid work (`budget.spend_refusal`, called for the `builder` and `fix` groups). `sampo moons grow`'s own paid path checks only the global run/day caps (`budget.check` in `plugin/lib/sampo/moonscale.py`), so the group cap's enforcement there is the gap captured as T-12954. Local-model grow work is governed by the local-only rule until the same reset, so the cap waits on spend, not on the grid.

Recorded in `sampo decide` on 2026-12-10 (re-confirmed at this task's close); revisit trigger: after 2026-12-16 07:00 UTC. Update this document when the cap is re-decided.
