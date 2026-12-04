# Brainstorm — lens: bold bets

- **Shard one backlog across the user's machines with git-ref leases** — FEATURE — value 4 — effort L — risk med — category: multi-machine
  Why: the user is already asking Sampo to manage the JARVIS box's session and keep it in sync. Heartbeats and single-firing-machine election exist, but no design lets two boxes work one queue at once. Assumption: a lease ref per task is enough to prevent double lanes.
  Done when: in a fixture with two clones, a forced race on the same task yields exactly one lane and one closed task.

- **Allocate budget across every project on the box by value density** — FEATURE — value 4 — effort M — risk med — category: portfolio
  Why: the usage-governor ask and the many open towers show the budget is split by first-come order. Per-project caps exist, but nothing ranks work across projects. Assumption: the ledger holds enough closed-task value data to rank by.
  Done when: replaying a ledger with two projects and a 10% budget funds the higher value-per-token task first, and the choice is printed with its numbers.

- **Ship the discipline kernel as an embeddable stdlib library with a frozen API** — FEATURE — value 4 — effort L — risk low — category: distribution
  Why: the standing rule says Sampo is not tied to Claude Code and the docs call it the discipline layer for coding agents. Today a harness can only adopt it through the plugin. Assumption: the Ward and ledger can be separated from the Board without new dependencies.
  Done when: a script outside the repo imports the kernel, runs one guarded command, and gets the same verdict the plugin gives on the same input.

- **Publish a Ward conformance suite that any harness can run** — FEATURE — value 4 — effort M — risk low — category: ecosystem
  Why: Codex, Gemini and opencode adapters are supported on paper, but nothing lets an outside harness prove it obeys the Ward. Assumption: a harness author will run a test kit if it is one command and writes a badge.
  Done when: a harness written outside the repo passes the conformance run and the run prints a pass count with any failing fixture named.

- **Run incidents as towers with a rollback-first runbook** — FEATURE — value 3 — effort M — risk med — category: incidents
  Why: deployed projects' error logs are covered in the ideas, but nothing owns an incident from alarm to resolution. Assumption: the user has at least one deploy target that Sampo can see.
  Done when: a fault injected into a fixture deploy opens an incident with a timeline and proposes a rollback that waits for one user approval before it runs.

- **Run a weekly league between two full Sampo stacks on the same backlog** — wild — FEATURE — value 2 — effort L — risk med — category: competition
  Why: wild. The pack already has tournaments and Elo ideas for scenarios, but not for whole stacks judged on what the user keeps. Assumption: two stacks on different model families produce different enough work to compare.
  Done when: a fixture backlog runs through both stacks for a week and the scorer prints a tally of commits the user kept, not commits merged.

- **Show two morning cards and let dwell time pick the layout** — wild — FEATURE — value 2 — effort S — risk low — category: ui experiment
  Why: wild. The UI pillar wants motion and states, but no experiment shows which layout the user reads. Assumption: dwell time on a card is a usable signal without tracking keystrokes.
  Done when: the two layouts alternate by day, each day's dwell is logged, and the winner after two weeks is printed with its sample size.

- **Give the morning card one line on what Sampo declined to do and why** — FEATURE — value 3 — effort S — risk low — category: transparency
  Why: refusals and skipped fires already exist in the ideas, but they never reach the user's first screen. Evidence: the user's own asks have repeatedly arrived as surprises. Assumption: one line a day is read.
  Done when: a day with at least one refusal shows exactly one line naming the refusal's class and the ledger entry it links to.

- **Make `sampo` with no arguments run the next safe action and say so** — FEATURE — value 3 — effort S — risk low — category: entry point
  Why: the first answer the user sees is the verb list, and the user's own asks show they want the next step, not the menu. Assumption: a bare run is the most common entry.
  Done when: bare `sampo` in a repo with one open task names that task, the one command that advances it, and exits 0 without changing state.

- **Offer a one-line "why is nothing happening?" answer that reads the drive's state** — FEATURE — value 3 — effort S — risk low — category: observability
  Why: the drive can sit idle for reasons (budget hold, lock, waiting on a user item) that are scattered across logs. Evidence: the pack's own question on which failure classes are common goes unanswered in the UI.
  Done when: with the drive held by a budget rule, the command prints the hold's name, its reset time, and the one thing that would release it.

**Next question:** Which tasks does the user already run on a second machine by hand, and would they accept a lease handoff for those first?
**Next question:** If two stacks raced on the same backlog, what would the user accept as proof that the winner is better, and what would show the judge was wrong?
