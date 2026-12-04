# Brainstorm — lens: self-modification

- **Force a redesign on the third fix to one function** — FEATURE — value 4 — effort M — risk low — category: self-repair
  Why: `sampo hotfn` already ranks Sampo's own functions by churn × size × FIX touches (T-3271), but only captures refactor tasks. Repeated patches on the same function (the lane/prove/ship paths in T-3841 and T-3842) are the signature of a wrong design.
  Done when: a third FIX closed on one function within 30 days auto-files a redesign spike. It blocks further FIX tasks on that function until it is closed or dropped with a reason.

- **Gate self-edits on the mutation-survivor delta** — SECURITY — value 4 — effort M — risk low — category: self-edit gates
  Why: `bench guard --mutate --module X --flip` exists (T-3273) and lists survivors per module. A self-edit can pass its own tests while weakening the module's real coverage.
  Done when: a self-edit to module X lands only if the survivor count for X doesn't rise. A test plants a deleted assertion and the gate fails it.

- **Revert one hunk, not the whole edit, when a measure regresses** — FEATURE — value 4 — effort M — risk med — category: rollback
  Why: `sampo bisect --hunks` names the guilty hunk of the first bad commit (T-3269). The scorecard tick (new) knows when a measure crosses its bar for two ticks.
  Done when: a seeded two-hunk self-edit, one hunk bad, is detected by the tick. A revert task is filed for only the bad hunk, and the good hunk survives.

- **Order pending self-edits as a dependency graph** — FEATURE — value 3 — effort M — risk med — category: landing order
  Why: assumption: tower rounds produce edits that build on each other (a seed edit, then a mission edit that assumes it). The merge train treats lanes as independent, so reverting one can leave its dependent half-working.
  Done when: each self-edit declares `after: <id>`. Land order follows the graph, and reverting a parent files reverts for its dependents.

- **Require independent evidence before a tower edits itself** — CLEAN — value 3 — effort S — risk low — category: noise control
  Why: assumption: a quiet round makes the proposer invent edits. The T-3843 note says a session that files nothing failed, which pressures sessions toward filing something.
  Done when: a self-edit must cite at least 3 evidence events from at least 2 distinct tasks or days. A test with one repeated citation is refused.

- **Report rule skew at lane merge** — FIX — value 4 — effort M — risk low — category: lanes
  Why: lanes live for hours or days, and rules, skills and Ward patterns change under them. `lane new` + `task prove` already misbehaved on state differences (T-3842).
  Done when: `sampo lane land` prints which framework files changed between lane start and merge. It re-runs the gates when any of them are hooks or the Ward, and a test changes a rule mid-lane.

- **Snapshot verb output goldens and name every change** — FEATURE — value 3 — effort M — risk low — category: regression
  Why: hook replay is covered by earlier ideas, but verb output (`fm next`, `task finish`, `scorecard`) is what the user and sessions read. Self-edits shift it silently.
  Done when: 20 recorded verb invocations are diffed on each self-edit. A changed output must be named in the task's Close, or the close is refused.

- **Give each tower a file ownership map** — SECURITY — value 3 — effort M — risk low — category: concurrency
  Why: several towers (aspect-4 and the root) edit shared framework files. Kalevala runs waves of K sessions, so two can touch the same prompt file in one round.
  Done when: a tower's session can write only its owned globs, and a cross-tower edit needs a lease. A test has two towers attempt the same file and one waits.

- **Merge rule and prompt files by clause, not by line** — FEATURE — value 3 — effort L — risk med — category: merging
  Why: assumption: the rules, seeds and skills are prose that several lanes edit. Line merges conflict on rewraps and silently pick one side of a semantic conflict.
  Done when: two lanes adding different clauses to one rules file merge clean. Two lanes changing the same clause conflict by clause ID, and a test covers both.

- **Wild: Write the hindsight refactor nightly** — FEATURE — value 3 — effort L — risk low — category: wild
  Why: assumption: a stranger session with the whole history can see the architecture Sampo should have had. This is "future-me" rather than a patch.
  Done when: the tower writes the refactor on a scratch branch, with no merge. A morning card shows its exam and scorecard delta against HEAD, or "no better" with the numbers.

- **Wild: Ship the smallest of three variants of every edit** — PERFORMANCE — value 3 — effort M — risk low — category: wild
  Why: assumption: edits drift long. Generate 3 variants (narrow, minimal wording, a no-code data change), run each through the same gates, and land the smallest that passes.
  Done when: the landed edit's line count is at most the median of its passing variants. The receipt lists the rejected variants.

- **Wild: Silence-consents sunset notices** — CLEAN — value 3 — effort S — risk med — category: wild
  Why: assumption: features nobody used pile up in a system that only grows. Sunset of unexercised paths exists as an idea, but the user has to approve each removal.
  Done when: an unused verb gets a one-line notice at session start. If the user doesn't object in 14 days it moves to a quarantined `retired/` folder with a one-command restore.

Next question: Which self-edits since 2026-10-30 were later hand-fixed or reverted, and what was the first signal that would have caught each?
Next question: Does the user read self-edit receipts at all, or only the morning outcome, so the gates carry the whole load?
