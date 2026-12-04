# Brainstorm — lens: unspoken needs

- **Cap the catalogue's footprint in context** — FEATURE — value 5 — effort M — risk low — category: context cost
  Why: the user keeps hitting fixed-context limits (skill listing at 2699 of 2600 chars, "fixed context not in transcripts", compact output). Hundreds of new cards will blow this the same way. The user will want more cards without any extra standing tokens.
  Done when: a session with 500 cards loaded carries at most N bytes of card text at start. Cards load by ranked top-k or by lazy lookup, and a test fails if the listing exceeds the cap.

- **Shadow-run each card on what the agent did by hand** — FEATURE — value 5 — effort M — risk low — category: effectiveness
  Why: "exists ≠ used ≠ effective", and no calls.jsonl exists. At task finish, run the ranked card in scratch against the pre-state. If its output equals the agent's diff, record a "missed use"; if it differs, record that too. This measures effect without trusting self-reports or costing tokens.
  Done when: finishing a task with a hand edit that a card reproduces writes a `missed_use` row naming the card, and `sampo doctor` prints the count.

- **Make cards lane-aware** — FIX — value 4 — effort M — risk med — category: parallel lanes
  Why: work runs in parallel lanes with file locks and scope, and a land settles "files edited outside scope". A card that writes outside the lane's scope or into the main checkout would add to that class of blocker. Assumption: `card call` currently resolves the repo root rather than the lane worktree.
  Done when: `card call` inside a lane worktree reads and writes only there, refuses paths outside the lane's scope with a typed result, and a test covers it.

- **Ship registry-append cards that cannot conflict** — FEATURE — value 5 — effort M — risk low — category: conflict prevention
  Why: the user asked for conflict-free shared registries. MASTER.md index lines, PluginFiles lists and card indexes are where lanes collide and where the trunk-red docs-cap failures come from. A card adds an entry in sorted position, wraps it to the line cap and checks the section cap, so builders stop hand-editing these.
  Done when: two lanes adding registry entries via the card merge with zero conflicts, and `test_docs` passes after each.

- **Answer a Ward denial with a card** — FEATURE — value 4 — effort M — risk med — category: guard
  Why: T-5379's guard hard-denies ordinary commands in unattended sessions. A denial that only says no wastes turns. Pair each denial class with a safe-equivalent card (jailed, no sockets) so the agent gets "refused, here is the card call that does it".
  Done when: a denied `env`-style command returns a card suggestion, and the replayed call succeeds without a guard bypass.

- **Backtest a card request against history** — FEATURE — value 4 — effort M — risk low — category: prioritisation
  Why: there are 92 card requests and no way to rank them by value. Replay each proposed card against the pre-states of the last ~200 merged tasks and count where it would have produced the shipped diff or caught the review finding. Drain the requests in order of the turns they would have saved.
  Done when: `sampo card requests --backtest` prints would-have-fired counts per request and the drain order follows them.

- **Mine review findings into pre-review cards** — FEATURE — value 4 — effort M — risk low — category: review rounds
  Why: the user asked for fewer fix rounds, and close reviews keep finding the same classes (import-time compiles, unescaped model output into claims, ok ignoring joined). A card per recurring finding class runs at lane check time and returns the file and line, before a reviewer is spent.
  Done when: a lane reintroducing a past finding class fails the card check at `sampo check`, and the class's recurrence rate drops over the next 50 reviews.

- **Route chores to cards when the pace holds** — FEATURE — value 4 — effort S — risk low — category: budget
  Why: T-5562 makes Agent launches drop to haiku under pace. A card-able chore is cheaper still, with zero model tokens for py and template kinds. While pace holds, the drive tries `card rank` first, and only then a haiku agent.
  Done when: under a simulated pace-hold, a card-covered chore consumes no Agent launch and the receipt shows the route taken.

- **Promote a card from project to machine after two projects pass it** — FEATURE — value 3 — effort M — risk med — category: portability
  Why: the user wants every project Sampo runs in to get the same performance as Sampo's own repo, but authored cards live in per-project state. A card whose tests pass in a second project's repo moves to the machine layer.
  Done when: a card authored in project A is listed in project B after passing B's confined test run, and it is not offered where its tests fail.

- **Wild: keep the drive moving on local cards during a usage wait** — FEATURE — value 4 — effort L — risk med — category: resilience
  Why: the user's rule is to wait out real limits and keep going. During a wait, run card-only and local-model work on card-covered tasks, with the card checker as the only authority to apply. Assumption: some queue items are card-sized.
  Done when: a simulated limit pause lands at least one card-covered task, applied only on a checker pass, with no paid call made.

- **Wild: tell the user which of their asks would have been a card** — FEATURE — value 3 — effort M — risk low — category: intake
  Why: each user ask (red-trunk classes, chores that cost agent turns, stale-lane re-runs) was hand-filed after the fact. At intake, a local model matches the ask against the catalogue and drafts the card request. The next occurrence of that class is then a call, not a task.
  Done when: filing an ask resembling a past red-trunk class prints "card X covers this" or opens a drafted card request.

- **Wild: score a card by the question its output ends** — FEATURE — value 3 — effort M — risk low — category: effectiveness
  Why: assumption: the best card result is one after which the agent stops searching. Measure the follow-up reads and greps that touch the same files within three turns of a call. A high follow-up rate means the card's facts are incomplete and it needs reshaping.
  Done when: each card shows a follow-up rate, and a card above the threshold is flagged for rework in `sampo doctor`.

- **Wild: run card tests on macOS and Linux every night** — CLEAN — value 3 — effort S — risk low — category: reliability
  Why: a macOS red appeared from a probe and shared-temp hang, and the Landlock jail is Linux-specific. Cards that pass here may return `environment` elsewhere without anyone noticing. Run the full card matrix in CI, with the jail fallback made explicit.
  Done when: CI runs every card's tests.json on both platforms, and a card that only passes under Landlock is labelled so.

Next question: Which unattended, card-covered chores would the user be willing to see applied with no preview at all, and what proof would they need first (a replay receipt, a mutation score, a week of shadow agreement)?
Next question: How many tokens do the 37 built-in cards' descriptions, examples and schemas add to a session's fixed context today, and is that already inside the caps the user keeps tripping?
