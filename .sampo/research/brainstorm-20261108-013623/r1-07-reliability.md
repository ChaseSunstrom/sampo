# Brainstorm — lens: reliability

- **Dry-run the 2026-11-14 verdict day now** — FEATURE — value 5 — effort S — risk low — category: trials
  Why: 29 self-fix trials are registered and none has ever been graded. The first verdict is due 2026-11-14, so the grading path has never run on real rows.
  Done when: `sampo trial --as-of 2026-11-15` on a copy of trials.json grades all 29 rows, each as held, regressed, or ungraded-with-reason, with no traceback.

- **Make a trial with no data read "ungraded", never "held"** — FIX — value 5 — effort S — risk low — category: trials
  Why: "fixes held" is 0 on every trigger row. Once trials mature, a metric with zero samples must not count as a pass. This is the same failure as "examined zero is green".
  Done when: a scenario where the trial's metric has no samples produces the verdict `ungraded` and adds nothing to "fixes held".

- **Check every landed self-fix for a trial row** — FIX — value 5 — effort M — risk low — category: loop closure
  Why: `trials.add` has three callers (evolve.py:205, cli.py:668, outcomes.py:739), yet trials.json holds no row from any of them. Every other row has kind self-fix.
  Done when: an exam kind plants a landed fix in the throwaway copy, and the scenario fails unless a trial row naming that commit appears within one tick.

- **Add a loop-stalled lamp** — FEATURE — value 4 — effort S — risk low — category: observability
  Why: signals are collected and printed, but no fix lands unasked. Friction has 5 open rows and steer has 69 open. A silent loop looks identical to a healthy one.
  Done when: with open friction older than 7 days and no unasked fix landed in that window, `sampo triggers` prints "loop stalled: N days" and files one task about the loop.

- **Fix the failure-signature normaliser, then exam it** — FIX — value 4 — effort M — risk med — category: recurrence
  Why: the recurring-failure trigger fired 4 times and was dropped 4 times (precision 0.00). The gen-1 critique already asked for its grouping to be reworked. A signature that strips paths, line numbers and timestamps could fix that.
  Done when: planted repeats of one failure with shifted paths and line numbers group into one signature. Unrelated failures planted as noise stay separate. Held-out precision on both is at least 0.8.

- **Pair every instruction-file commit with a bench event or a waiver** — SECURITY — value 4 — effort M — risk low — category: gates
  Why: 90 commits since 2026-10-29 touched plugin rules, skills, agents or commands. The ledger holds no bench event since 2026-10-16.
  Done when: a ledger invariant lists commits touching those paths that have neither a bench or evolve event nor a stated waiver, and the hourly tick alarms when the count exceeds 0.

- **Test self-edits for crash safety at each step** — FIX — value 4 — effort M — risk med — category: crash safety
  Why: `evolve`, `rule add` and the research bar each write several artifacts (file, trial row, ledger event). A kill between writes leaves a half-landed edit that nothing detects.
  Done when: killing the process at each write boundary, on a copy of the state, leaves either the full edit or none of it. The scenario verifies this on every kill point.

- **Give each trigger fire a disposition deadline** — FEATURE — value 3 — effort S — risk low — category: triggers
  Why: steer has 69 open fires and friction has 5. Open is a state that only grows.
  Done when: a fire open past 48 hours is auto-resolved as dropped with a reason, or escalated, and the open count in `sampo triggers` falls.

- **Plant a broken trigger as the failure to repair** — FEATURE — value 4 — effort M — risk low — category: planted-in-self
  Why: the failing component is the repair loop itself, with 0.00 precision on two triggers. The exam only plants failures in toy repos, never in the loop.
  Done when: a throwaway copy has recurring-failure's grouping broken on purpose, and the scenario passes only if the loop files and lands a fix that restores grouping on the planted repeats.

- **Wild: revert a past real fix and time how long the loop takes to notice** — FEATURE — value 4 — effort M — risk low — category: regression drill
  Why: assumption: a loop that cannot rediscover a failure it already fixed once does not really learn. The 105 later-fixed tasks provide real fixes to revert.
  Done when: in a throwaway worktree, reverting one real fix leads to the same failure being re-filed within N ticks, with N set by the exam.

- **Wild: run the loop with the strong model removed** — FEATURE — value 3 — effort M — risk low — category: degraded mode
  Why: assumption: self-repair that only works on the best model fails at the moments that matter, such as an outage or a usage limit.
  Done when: one #7 scenario set runs with only a small or local model, and the scorecard reports the pass rate beside the full-model rate.

- **Wild: keep a nightly planted canary fault that the loop must repair on its own** — FEATURE — value 4 — effort L — risk med — category: canary
  Why: assumption: closing the loop end to end is only believed when it recurs unattended. Today no fix lands without a session asking.
  Done when: a nightly run plants one known fault in a throwaway copy, and the ledger shows detected, fixed and trial-registered with no session involved. A missed night shows red on the Board.

Next question: which failures in the repair loop itself (a trigger dropped, a trial never registered, a gate never run) has Sampo already hand-fixed, and does any ledger row record that the loop was the broken part?
Next question: when a trial's 14-day window ends with the user absent, what should the verdict be, and who sees it?
