# Brainstorm — lens: simplicity

- **Push every landed lane straight to GitHub main through one gate** — FEATURE — value 5 — effort L — risk med — category: pipeline
  Why: no push to main for 2 days. Ship is a second pipeline (hold, suite slot, push) that re-judges commits the land already gated. Replaces the trunk-then-ship split, the push hold, and post-merge verify with one pre-merge gate on the rebased tree, keyed by tree hash. Expected done→pushed is minutes instead of hours. It must keep the self-gate for hook/lib code, just run once per lane.
  Done when: a lane touching hook code reaches origin main in under 15 min with no separate ship run, and the Ward and self-gate results are in its gate record.

- **Make land a `git push` to a local bare trunk with a pre-receive gate** — CLEAN — value 5 — effort L — risk med — category: land
  Why: today's land has a lock, a train, batching, a foreman and a resolver that gave up 18 times. A rejected push makes the builder, which holds the context, rebase and retry. This deletes the cold resolver and the land lock; git serializes the queue. Assumption: a rebase-retry cost in the builder is below the resolver's failure cost.
  Done when: a seeded conflicting pair of lanes lands with no resolver process and zero lanes waiting for a person.

- **Auto-split any plan whose brief exceeds 8k chars into chained lanes** — FEATURE — value 4 — effort M — risk low — category: planning
  Why: briefs ≤8k land first time 93%, >16k only 48%. Task size becomes a plan-gate invariant rather than a lead judgment, so the unit of work is the one that lands first try.
  Done when: no accepted plan renders a brief over 8k chars, and first-time landing for lanes over the old 16k line rises above 85%.

- **Replace the suite-slot lock with one test-runner service** — CLEAN — value 4 — effort M — risk med — category: tests
  Why: the ship's suite waited on a niced verify holding the slot (priority inversion), and 264 merges sat unverified. A single runner owns a queue of (tree hash, scope) requests, dedupes identical ones, and orders by priority. Ship, land and verify become subscribers to one result, so priority inversion can't occur and a duplicate run is never made.
  Done when: two requests for the same tree hash cause one suite execution, and a ship request is never blocked behind a lower-priority run.

- **Cap concurrent builders at about cores/2 and let throughput prove it** — PERFORMANCE — value 4 — effort S — risk low — category: scheduling
  Why: load sits at 15.5/16 all day with ~100 agents, test CPU is 69.5 s per lane, and everything queues behind suites. This is "do less" at the system level: fewer lanes in flight, each finishing sooner. Assumption: landed lanes per hour stays flat or rises. It's a cheap A/B for one day.
  Done when: a day at the cap lands at least as many lanes as the 294/day baseline with median builder-done→landed under 30 min.

- **Delete the builder report; derive CHANGELOG, TITLE, LESSON and LENSES from the diff** — CLEAN — value 3 — effort M — risk low — category: builder
  Why: the report is prose the builder writes and later stages parse. The pilot-verdict parse bug and the close-gate refusals (missing audit lines, bad docs-impact) are all format failures. Replaces the builder's report with a cheap one-shot generator over diff plus evidence.
  Done when: a builder that replies with only "done" still lands a lane with valid close fields.

- **Move all lane and task state into one SQLite file** — CLEAN — value 4 — effort L — risk med — category: state
  Why: JSONL ledgers, briefs as Markdown, many lock files, and a 3,500-file stat walk on the hot path. Transactions replace locks and leases, and indexed queries replace the walks. stdlib `sqlite3` works in every harness. It differs from an event-sourced ledger in that it removes the lock-file zoo outright.
  Done when: no `.lock` file remains in state/ and a hook state read takes a single query.

- **Run the guard as a resident daemon behind a thin hook client** — PERFORMANCE — value 3 — effort M — risk med — category: hooks
  Why: hooks run on every tool call across ~100 agents and the hook bench takes minutes. The daemon holds parsed policy and indexes in memory, and the hook is a few-line socket client that fails closed. Assumption: Python startup and state loading dominate hook latency.
  Done when: p95 hook latency falls at least 5x and the daemon being killed makes the hook deny, not allow.

- **Add a net-negative lines ratchet at merge** — CLEAN — value 3 — effort S — risk low — category: codebase
  Why: 197k lines, 123 cards with 11% ever used. Like the cost ratchet, each feature lane must delete at least as many lines as it adds, or name a waiver. Unused code is found by call-count telemetry.
  Done when: total lines fall week over week for 4 weeks while the 711 tests stay green.

- **wild — Make lane state a directory name** — CLEAN — value 3 — effort M — risk low — category: state
  Why: assumption: the stage machine is simple enough. A lane is a directory that moves queue/ → build/ → review/ → accepted/ → landed/. `ls` is the whole status, inotify wakes actors, and a rename is the atomic transition. It replaces most of the status plumbing and the polling turns.
  Done when: killing every process mid-lane and restarting resumes from directory position alone.

- **wild — Store merge conflicts as data (jj-style) instead of blocking the land** — FEATURE — value 4 — effort L — risk high — category: vcs
  Why: conflicts are the biggest source of human waits (18 give-ups today). A lane lands with its conflict recorded as a first-class object, and the next lane to touch that file resolves it with full context. Assumption: a conflicted-but-recorded state can be kept off trunk's green path.
  Done when: a conflicting lane no longer parks, and trunk stays green because the conflicted hunk is excluded until resolved.

- **wild — Reduce a lane to a loop: a verify script, a token cap, and nothing else** — FEATURE — value 5 — effort M — risk med — category: builder
  Why: the pipeline's ceremony (brief, report, lens relay, accept) exists around one fact: the criteria `text :: verify cmd`. `sampo loop` runs a headless builder until every verify command passes or the cap is hit, then emits one diff. Replaces briefing, relay turns and prose handoffs for well-specified tasks.
  Done when: 20 small tasks land with zero lead turns between plan and merge, at under a third of today's tokens per lane.

- **wild — Add a `sampo wontdo` rejection list that deletes pipeline stages by evidence** — CLEAN — value 2 — effort S — risk low — category: process
  Why: every stage must prove it catches something. Each gate or lens logs catches vs. cost per week, and any stage with zero catches in 200 lanes is switched off automatically and reported once. Review lenses with no findings are the likely first casualties.
  Done when: a lens or gate with no catches over its window is disabled, and the disable is logged with its numbers.

Next question: Which of the current gates (plan, rival, each lens, close, hold, verify) has caught a real defect in the last 1,000 lanes, so we know which can be deleted rather than optimized?
Next question: What fraction of lead turns would remain if the land were a plain git push, and does that leave anything worth a model?
