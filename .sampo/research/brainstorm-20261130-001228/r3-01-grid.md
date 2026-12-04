# Brainstorm — lens: grid

- **Record why every dropped user ask was dropped, and show it back** — FIX — value 4 — effort S — risk low — category: user asks
  Why: cell user × missing. The pack's "dropped" rows, such as the land-train note "not a defect: live mode already trains every ready lane", close asks without a reason the user can see. Assumption: the reasons already exist in the ledger but never reach the user.
  Done when: every dropped ask in the morning summary carries a one-line reason and a link to its evidence; a test drops a seeded ask and finds its reason in the output.

- **Give each unattended run a confession** — FEATURE — value 4 — effort S — risk low — category: unattended trust
  Why: wild. Cell unattended run × unclear. Runs end with 1,623 of 1,859 pilot reviews in exception outcomes, and the user cannot tell which decisions the run was unsure of. The run lists its three weakest decisions, each with the steer rule it relied on, for the user to overturn in the morning.
  Done when: an unattended run ends with a receipt of at most five lines naming its three lowest-confidence decisions and their rule ids, and a seeded low-confidence decision appears in it.

- **Settle a red gate with a stake, not a blind rerun** — FEATURE — value 3 — effort M — risk med — category: gate trust
  Why: wild. Cell unattended run × wrong. 95 lane_train_red and 100 postmerge_inherited failures are whole-tree classes that run after merge, and some are flaky. Two lanes each bet on whether the red is theirs; the loser pays the rerun budget, so the rerun is only paid when someone disputes the verdict.
  Done when: a seeded flaky test resolves in one train with no human, and the rerun spend is recorded against the losing side.

- **Write a builder's partial report to disk at each step** — FIX — value 4 — effort S — risk low — category: builder reports
  Why: cell builder × missing. 381 builder reports were never returned across 205 tasks, and the lead's next turn treats the missing report as a loss. Writing a partial report as the builder goes means a dead builder still leaves a readable trail.
  Done when: killing a builder at step 3 leaves a partial report the lead reads on its next turn, and no task is marked "report missing" when the file exists.

- **Adopt an empty grid cell as a standing lane with a weekly budget** — FEATURE — value 3 — effort M — risk med — category: genesis grid
  Why: wild. Cell unattended run × missing. The coverage grid has empty cells that stay empty between rounds because nothing owns them. A cell can be adopted by one standing lane with a weekly cap, so an empty cell is never left unowned.
  Done when: an adopted cell gets a grounded idea within one generation, and the cap stops the lane at its weekly limit with a receipt.

- **Cache bench_hooks as a sampled median and widen only on regression** — PERFORMANCE — value 3 — effort S — risk low — category: gate speed
  Why: cell CLI gate × slow. The gate list runs `bench_hooks.py --runs 20` on each check. Assumption: a sampled median of about five runs catches the same regressions. Widen to twenty runs only when the median moves past the threshold.
  Done when: a clean tree passes in five runs or fewer, and a seeded 20% slowdown still fails the gate.

- **Cut subagent thinking carried into each new reply** — PERFORMANCE — value 4 — effort S — risk med — category: subagent tokens
  Why: cell subagent (builder, reviewer) × slow. Subagent thinking is the largest re-read at 451.3M of 2,437.7M, and repeated reads are rare, so the cost is context growth per turn. Assumption: old thinking blocks are rarely needed after their tool call returns.
  Done when: per-call input tokens on a fixed brief fall at least 30% on the replay set, and the landed rate on that set does not drop.

- **Write foreign-harness receipts in Claude's schema** — FEATURE — value 3 — effort M — risk med — category: harness parity
  Why: cell other agents (Codex, Gemini CLI, opencode) × unclear. Receipts differ by harness, and T-0336 and T-0337 are blocked on live checks. Assumption: one schema lets the same brief be compared across harnesses.
  Done when: a Codex lane and a Claude lane on the same brief produce receipts that differ only in the harness field.

- **Show each empty grid cell with its status and last try** — FEATURE — value 3 — effort S — risk low — category: genesis grid
  Why: cell web UI × unclear. A cell is either filled, marked n/a with a recorded reason, or empty. The site shows none of these states, so an empty cell gives no sign it was tried.
  Done when: the site lists every cell as filled, n/a with its reason, or empty with its last try, and no cell is left without one.

- **Show the next lane's budget as a fuse on the Board** — FEATURE — value 3 — effort S — risk low — category: spend visibility
  Why: wild. Cell web UI × unsafe. Spend is recorded per lane, but the user sees it only after it lands. A fuse on the Board that dims as the weekly cap nears gives the user a warning before a new lane starts.
  Done when: the Board shows the fuse at 80% and 100% of the cap, and a lane that would cross the cap waits with the fuse named as the reason.

Empty cells, with reasons:
- Reviewer × unsafe: covered by the existing read-path preflight and reviewer binding ideas.
- Lead × missing: covered by the existing journal and replay ideas.
- Phone view × unsafe: covered by the scoped read-only token idea.
- Headless run × unclear: no new evidence in the pack beyond the existing harness-parity work.
- Push credential × unsafe: covered by the scoped push credential idea.

Next question: Which lanes stop being worth their budget first, and does the confession receipt capture the moment a lane should have been stopped?
Next question: For each grid cell an adopted lane fills, does anything check that the idea is not a rename of an existing one?
