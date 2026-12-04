# Brainstorm — lens: structural re-architecture of roles and sessions

- **Replace the long-lived lead with a stateless broker** — FEATURE — value 5 — effort L — risk med — category: session architecture
  Why: measured: one long lead session, 186k median context, 70% of lead cost in cache reads; assumption: 80k is enough for lead decisions.
  Done when: real lanes show lead median context under 80k and lead cost per change under $1.00 with first-pass rate unchanged.

- **Split the lead into planner, scheduler, and lander** — FEATURE — value 5 — effort L — risk med — category: role split
  Why: one lead mixes planning, queue records, git/verify, and steering; separate roles can carry only their needed context.
  Done when: on 50 sampled turns, planner prompts contain no git status, scheduler prompts contain no file contents, and lander prompts contain no whole-file Reads.

- **Split builders into scout, implement, prove micro-sessions** — FEATURE — value 5 — effort L — risk med — category: builder lifecycle
  Why: builders average 143–185 turns, Haiku output is 43% of cost with 69% thinking, and repeated Bash/Read are large; phase splitting caps each context.
  Done when: builder p95 turns per task are under 60 and first-pass rate is unchanged on real Claude and headless lanes.

- **Start a new session when the cache prefix changes** — PERFORMANCE — value 5 — effort M — risk med — category: cache topology
  Why: long sessions pay cache writes when stable prefix changes; new task, new diff, or new lens should end the session rather than rewrite context.
  Done when: cache-write share of role cost falls from 16–41% to under 10% on real lanes.

- **Make lane state the resumption contract, not transcripts** — FEATURE — value 5 — effort M — risk low — category: durable state
  Why: builders and lead resume from conversation; durable lane records (goal, checks, last delta, parked reason) can replace replayed context.
  Done when: a resumed builder starts from a lane record under 3k tokens and passes the lane’s checks without re-reading the old transcript.

- **Enforce per-role context and turn budgets at hook time** — FEATURE — value 4 — effort S — risk low — category: role budgets
  Why: roles have different measured costs; budgets prevent drift and force state externalization.
  Done when: PreToolUse or PostToolUse blocks/shrinks any role exceeding its budget in a 50-lane sample.

- **Make the lander the only privileged test runner** — SECURITY — value 5 — effort M — risk low — category: trust boundary
  Why: `workset._test_cmd` accepts any model-written command naming a test file; separating builder from lander creates a trust boundary.
  Done when: a builder-proposed `rm -rf src tests/test_x.py` is refused before execution and only the lander can run allowlisted test commands.

- **Replace low-entropy lead and builder turns with deterministic or local jobs** — FEATURE — value 4 — effort M — risk med — category: role replacement
  Why: 10% of Bash calls repeat exactly, tool chars are mostly Bash/Read, and routine turns are cheap to script or run locally; assumption: 30% of turns are low-entropy.
  Done when: at least 30% of builder/lead turns are handled by scripts/local jobs with no first-pass regression.

- **Run reviews as stateless delta-batch sessions** — FEATURE — value 4 — effort M — risk low — category: review sessions
  Why: each lens re-writes the same diff/files (cache writes 37–41%) and reviewer output is mostly thinking; reviews need only the new delta plus prior verdict claims.
  Done when: review cost per change falls below $0.30 and reviewer cache writes are under 15% on sampled lenses.

- **Create a session of record separate from work sessions** — FEATURE — value 4 — effort M — risk low — category: control plane
  Why: recover, parked, stall, and user steering need durable task ownership; disposable work sessions can keep small context.
  Done when: user can recover or restart a lane from the session of record with less than 30k tokens of lead context.

- **Auction each turn to the cheapest capable session** — FEATURE — value 4 — effort M — risk high — category: wild routing
  Why: wild — many turns are status, parsing, or simple edits; a confidence-checked router can send them to local/Haiku sessions and reserve Claude for high-entropy decisions.
  Done when: 50% of turns are routed to non-Sonnet/local roles and first-pass rate is unchanged.

- **Let sessions inherit compact genomes, not histories** — FEATURE — value 4 — effort M — risk med — category: wild memory
  Why: wild — lessons and failed-session corrections are stored as text; structured genomes (task vector, constraints, diff summary, failure class) can seed new sessions.
  Done when: new sessions seeded from genomes repeat fewer known failure classes than transcript-resumed sessions.

- **Run a local-model hive for low-risk lanes** — FEATURE — value 4 — effort L — risk high — category: wild swarm
  Why: wild — the home server can time-share tiny single-purpose sessions; assumption: 2 slots can serve S-tier lanes; Claude only handles escalation.
  Done when: 70% of S-tier lane turns are local and cost per S-tier change falls below $0.20.

Next question: What fraction of review rounds is caused by context drift, stale lane state, or avoidable conflicts rather than genuine design findings?
Next question: What minimum lane-state schema lets a fresh session prove safety without replaying transcripts, and which fields must be signed by the session of record?
