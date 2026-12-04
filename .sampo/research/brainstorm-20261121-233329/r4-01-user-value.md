# Brainstorm — lens: user value

Interpreting "user value" as: what gets the user's chores done sooner and cuts what they have to ask for twice. The ideas below avoid the ones already listed.

- **Add `sampo card why-not` to explain a missed offer** — FEATURE — value 5 — effort S — risk low — category: reach
  Why: the user wants cards "actually used". There is no calls.jsonl, and pick() only ranks without saying why a card lost. Today a non-offer can't be debugged.
  Done when: `sampo card why-not NAME "task text"` prints the card's rank score, the terms that matched or missed, and the card that outranked it, and the output is tested on a fixture.

- **Replay logged pick() queries after every card or description change** — FIX — value 4 — effort M — risk low — category: ranker
  Why: tuning descriptions against a reach set is blocked (T-1620). A new card can silently push an older one out of the top three.
  Done when: `sampo card rank --replay` over the last 200 queries lists every query whose top-3 changed, and the suite fails on an unexplained drop of a previously offered card.

- **Cluster cards by behaviour on one shared fixture corpus** — CLEAN — value 4 — effort M — risk low — category: simplicity
  Why: there are 73 cards (37 built-in, 36 authored), most of them near-identical css/html/json/jsonl audits, and 92 requests are waiting. Clustering by name misses cards that behave the same under different names.
  Done when: `sampo card doctor` prints groups of cards whose outputs match on at least 90% of the fixtures, and each group names a merge candidate.

- **Add a `ward-explain` fact card that dry-runs a command against the guard** — FEATURE — value 5 — effort S — risk low — category: security / DX
  Why: T-5379's guard hard-denied ordinary commands (HOME, TMPDIR, argv words) in unattended sessions. No one can ask "would this be denied, and which rule fires?" before running it.
  Done when: `sampo card call ward-explain cmd='…'` returns allow or deny, the rule id, and the nearest allowed rewrite, and a regression test covers the T-5379 false denies.

- **Seed honeytoken files into every card's scratch copy** — SECURITY — value 4 — effort S — risk low — category: card jail
  Why: the jail has no sockets, but a card's output is applied or returned. Nothing detects a generator that reads files outside its declared scope and smuggles them into its result.
  Done when: a test card that reads an undeclared `.env` canary and echoes it is returned as `checker_failed` with a "canary read" reason, and clean cards never trip it.

- **Write a pre-compaction fact card that survives context loss** — FEATURE — value 4 — effort M — risk low — category: agents
  Why: the long-horizon tier plants forced compaction as a fault, and the "Stamp fact results with tree hash" idea is a related building block. Nothing writes a compact, tree-hash-stamped task digest (scope, failing frame, next step) for the post-compaction session to read first.
  Done when: after a forced compaction in the fault tier, the resumed session's first card call returns the digest, and a stale tree hash makes it return `stale`.

- **Add `sampo card dev`, a watch loop with a jail-denial trace** — FEATURE — value 3 — effort M — risk low — category: DX
  Why: the human or Claude author of a card gets only a pass or fail from the confined runner. An authored card that fails inside the Landlock jail gives no trace of which syscall or path was refused.
  Done when: editing `gen.py` reruns tests.json and prints a diff of the output, and any jail denial names the path or syscall it blocked.

- **Forecast the saving at `sampo next`** — FEATURE — value 4 — effort M — risk low — category: user value
  Why: the user's asks centre on speed and cost. A forecast ("3 of this task's steps match cards, about 9 turns saved, about 6 min") makes a card worth reaching for before the work starts, and the task close can compare it with the actual figure.
  Done when: `sampo next` prints a forecast, and `sampo task finish` records forecast against actual turns for that task.

- **Run a deck librarian agent weekly with a checked report** — FEATURE — value 3 — effort M — risk med — category: agents
  Why: the deck work in the list (dedup, retire, promote, drain requests) has no single owner. A haiku-run agent could do it unattended and a checker could verify the result.
  Done when: one run produces a report listing merges, retirements and promotions, and a checker rejects the report if any named card is missing or its stated numbers differ from the ledger.

- **Refuse edits until a reproduction exists (wild: gate a big model's debugging)** — FEATURE — value 4 — effort M — risk med — category: big-model cards
  Why: assumption: a repeated cause of fix rounds is a fix made without reproducing the failure. A reproduction card (failing-frame or failing-test-repro) would give a big model a checklist and also serve as a gate. wild.
  Done when: in a fix-kind task with the gate on, an Edit before a passing repro-card call is denied with the card to call, and the denial can be turned off per task.

- **Predict the user's next asks and draft their cards overnight (wild)** — FEATURE — value 4 — effort L — risk med — category: initiative
  Why: the user's own words show clear recurring themes (red trunk, CPU, waiting on hand-run commands, merge conflicts). A tool-less child that plays the user from steer history could file predicted asks, and the top few could get cards drafted before they are asked. wild.
  Done when: a held-out set of the user's real asks shows at least 3 of 10 predicted within a week, each linked to a drafted card that passes its tests.

- **Run `sampo card tour --repo URL` on a stranger's repo (wild)** — FEATURE — value 3 — effort M — risk med — category: demo
  Why: a demo on the user's own repo already exists. A tour on a fresh clone would show cards' value on a repo the user has never configured. The clone must be treated as untrusted (assumption). wild.
  Done when: the command clones into an empty directory, runs the stack-matched starter deck read-only, and prints "N facts found, M turns by hand", with no write outside the clone.

- **Give the user a one-line "next card to build" pick (wild)** — FEATURE — value 3 — effort S — risk low — category: user value
  Why: 92 requests are waiting and the user never has to read them. A single line at session start with the one request whose replayed turn saving is highest, and a "go" to author it, would turn the queue into progress. wild.
  Done when: `sampo card next` names one request with its estimated saving, and `sampo card next go` authors it and reports pass or fail.

Next question: which five chores did the user hand-do this week that would pass a checker offline, and what did each cost in turns?
Next question: which of the surfaces (Claude Code, `sampo code`, the Board, a second harness) can first show a call ledger row, so that "exists, used, effective" becomes one measurable number?
