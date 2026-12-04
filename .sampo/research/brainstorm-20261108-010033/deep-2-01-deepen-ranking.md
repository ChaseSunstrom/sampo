# Brainstorm — lens: deepen: ranking

- **Build a ranking ledger that scores itself against outcomes** — FEATURE — value 5 — effort M — risk low — category: ranking
  Why: the existing ideas (regret, merge acceptance, replay, precision bounds) all need one shared record: every surfaced finding with its rank, proof tier, detector, and eventual fate (merged, dropped, reverted, ignored). The pack shows "dropped" items with reasons (premise refuted, outdated, closed) that are labelled ground truth no ranker currently reads.
  Done when: `sampo scout --ledger` lists each finding with rank-at-surfacing and fate, and a test replays 20 closed tasks to compute precision@5 from the ledger alone.

- **Mine dropped-task reasons as negative labels** — FEATURE — value 5 — effort S — risk low — category: ranking
  Why: five "dropped" entries in the pack carry classified reasons (premise refuted, flake covered by another task, measured and not built, premise outdated, lane left behind). Each is a detector failure class: stale premise, duplicate of existing fix, speculative performance claim. Rank should demote findings that match those classes.
  Done when: a test feeds the five dropped reasons and a new finding that repeats one class, and the finding ranks below an unmatched peer of equal detector score.

- **Re-verify the premise before ranking, not after** — FIX — value 5 — effort M — risk low — category: ranking
  Why: three of the five drops were premises the code already contradicted (T-1101 base never skipped test files; a load-time flake that passes on HEAD; a land close that already reuses the gate). A cheap premise probe (run the named test on HEAD, grep the named behavior) before the finding enters the rank list would have prevented all three.
  Done when: a finding whose cited test passes on HEAD is marked "premise failed" and never reaches the top 5, shown by a fixture of the T-3436-style flake.

- **Rank by cost to prove, as a tie-break on equal value** — FEATURE — value 4 — effort S — risk low — category: ranking
  Why: the exam scores "tokens per verified result". Among equal-value findings, the one with a one-command repro (`sampo task prove`) turns into a verified result cheapest. Combines with proof-tier ranking: tier is the floor, cost-to-prove orders within a tier.
  Done when: two findings of equal score and tier order by estimated proof cost, and the exam's tokens-per-verified-result drops on the planted-defect repos against the old order.

- **Rank by the user's correction frequency** — FEATURE — value 4 — effort M — risk low — category: ranking
  Why: the user's recent asks repeat classes (stale server serving old code, skills not reaching running sessions, merged work not shipping, lanes miscounted). These are "state outlives its cause" bugs. Weight detectors that find that class higher in any repo.
  Done when: a planted repo with one stale-process bug and one style nit ranks the stale-process bug first with the weight on and ties with it off.

- **Cap surfacing by a false-alarm budget per week** — FEATURE — value 4 — effort S — risk low — category: ranking
  Why: the earlier question about how many false alarms before the user turns the gauntlet off has no answer. A budget (default 2 unproven surfaced per week) makes the rank list shed its weakest tier first when the budget is spent, and the spend is logged.
  Done when: after the budget is spent, scout surfaces only proof-tier findings and states the budget remaining in its one-line header.

- **Add a rank-explain line to every finding** — FEATURE — value 3 — effort S — risk low — category: ranking
  Why: the many ranking factors (tier, corroboration, front, authorship, cost) become untrustable without a visible reason. One line, e.g. "tier 3, 2 detectors agree, touched 4 times this month, 1 command to prove", lets the user steer by correcting a factor.
  Done when: `fm find --rank` prints the line for each item and a test asserts each factor appears in it.

- **Turn a ranking correction into a weight, via the steer pipeline** — FEATURE — value 4 — effort M — risk med — category: ranking
  Why: the standing rule makes every steer a stored rule with an automatic check (`fm decide --check`). "That one shouldn't have been first" should do the same: store a pairwise preference and fail the sweep if the ranker later reverses it.
  Done when: after one recorded pairwise preference, a sweep goes red when a ranker change inverts it, and green when restored.

- **wild — Run a ranking tournament between Sampo's own rankers on its own history** — FEATURE — value 4 — effort L — risk med — category: ranking
  Why: Kalevala already runs generations that select by free arms. Treat each ranking rule as a candidate; replay all closed tasks (thousands in `.sampo/tasks/`) and let Kalevala keep the rule set with the best precision@5, reporting provisional status until the end-of-run exam as the steers require.
  Done when: a generation report names the winning rule set and the margin over the incumbent measured on the held-out third of closed tasks.

- **wild — Rank by what would embarrass the user in review** — FEATURE — value 3 — effort M — risk med — category: ranking
  Why: assumption: severity is not the same as exposure. A finding in a README-visible path, a published release script, or the install.sh the new auto-update runs costs more if wrong. Weight by reach of the file (shipped, documented, auto-run).
  Done when: a planted bug in install.sh outranks an identical bug in an unreferenced test helper.

- **wild — Let the next scout run bet against its own ranking** — FEATURE — value 3 — effort M — risk low — category: ranking
  Why: assumption: calibration beats confidence. Each surfaced finding carries a stated probability of being real; the ledger scores Brier loss per detector, and detectors whose stated probabilities miss are shrunk automatically.
  Done when: after replaying the ledger, a detector that claimed 0.9 but landed 0.4 has its weight cut, and a calibration table is printed by `sampo scorecard`.

- **Rank fixes by blast radius of the fix, not the bug** — FEATURE — value 3 — effort S — risk low — category: ranking
  Why: `fm graph blast` exists. A fix touching few callers lands on a lane safely and unattended; a wide one waits for the user. Order the unattended queue by small blast first, and route the wide ones to a proposal.
  Done when: two equal-value findings with blast sizes 2 and 40 order small-first in `sampo night`, and the wide one is filed as a task, not fixed.

Next question: Which of the ranking signals can be computed from `.sampo/tasks/` alone, with no model call, so a replay of all closed tasks costs zero tokens?
Next question: When two rankers disagree on the top 5 of a repo Sampo has never seen, which should win, and what cold-start prior stands in before any ledger exists?
