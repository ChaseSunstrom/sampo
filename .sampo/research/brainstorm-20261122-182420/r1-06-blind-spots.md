# Brainstorm — lens: blind spots

The pack's missed asks fall into seven classes. Each idea below answers the question a brainstorm should have asked to catch its class.

- **Sweep every sibling site of a fixed defect** — FEATURE — value 5 — effort M — risk low — category: fix-class
  Why: T-6019 is a follow-up to T-5987 (unexpanded `~` in one path builder, link-scan limits in another). T-6025 is a follow-up to T-5968. Fixes land at one site and the same bug survives next door.
  Done when: closing a FIX task runs a structural search seeded from the diff and lists every similar site, each patched or marked "checked, not affected" in the close record. Replaying T-5987 must surface the T-6019 sites.

- **Generate prompt and parser from one schema** — CLEAN — value 5 — effort M — risk low — category: contracts
  Why: T-6028 was two prompts (CLOSING and `_REVIEW_OUT`) demanding contradictory formats, and every pilot verdict was lost for hours. The lanepilot JSON output also contradicts what pilotsig reads. Each producer and consumer pair was hand-written.
  Done when: reviewer prompts, pilot output and parsers are all rendered from one typed definition. A test round-trips every prompt's example output through its parser, and a deliberately conflicting edit fails the build.

- **Make every gate fail closed with a canary** — SECURITY — value 5 — effort M — risk med — category: gates
  Why: T-6025's fallback to the brief base is fail open. T-6028 shows a gate that silently yields "no verdict".
  Done when: a registry lists each gate's behaviour on missing input. A nightly probe feeds each gate absent or garbled input and alarms unless it refuses or escalates loudly.

- **Alarm on the verdict-rate drop** — FIX — value 4 — effort S — risk low — category: observability
  Why: the lead found the parse bug, not Sampo. Every pilot answer logged "no JSON answer" for hours with nothing paging.
  Done when: a pipeline-stage invariant ("verdicts per finished pilot ≥ 95%") fires a self-filed task within 10 minutes when injected failures drop it.

- **Detect repeated pure work and memoize it by default** — PERFORMANCE — value 5 — effort M — risk low — category: dedup
  Why: T-6031 (the same 20 commits re-judged every ship, 66 minutes each), the ship's suite not credited to verify, and 69.5 CPU-s per lane all repeat work that was never recorded as done.
  Done when: a call tracer flags any (function, input-hash) pair executed more than twice a day. Each flagged pair shows up in the doctor output with its cost and gets either a memo or a documented reason it has none.

- **Lint locks and slots for priority inversion** — FIX — value 4 — effort M — risk low — category: scheduling
  Why: T-6032, where a niced verify holds the suite slot a ship needs. A slot is already a sibling of the land lock, file leases and function leases.
  Done when: every lock acquisition records holder priority and wait time. A simulation test with a low-priority holder and a high-priority waiter ends with the holder yielding or being preempted within N seconds.

- **Test tripwire for pinned inventories** — CLEAN — value 3 — effort S — risk low — category: test-coupling
  Why: T-6024 shows `test_state_write_inventory` going red because of T-5974, so a lane broke trunk without knowing it touched a pinned inventory.
  Done when: each pinned-inventory test names the source files it depends on. The lane gate runs it whenever those files change, and a test lane that changes `landlock` triggers it.

- **Give the tool surface an observer-parity test** — FEATURE — value 3 — effort S — risk low — category: tooling
  Why: T-6029 shows `sampo shot` captured only 9 of the Board's 14 panels, so the tool's view differed from the user's.
  Done when: for every UI or report surface, a parity check compares the tool's capture to the full content, and a panel added below the fold fails it.

- **Tie each bug-class fix to a permanent class-wide regression** — FEATURE — value 4 — effort M — risk low — category: immune-system
  Why: the missed asks arrive as follow-ups with the same shape (fail open, unexpanded path, format conflict). Fixes address instances rather than classes.
  Done when: the close gate requires a named class tag plus a test that fails on any instance of that class. Introducing a fresh unexpanded-`~` site breaks CI.

- **Ask "what would the user have to message next?" at lane accept** — FEATURE — value 4 — effort M — risk med — category: user-value
  Why: "every single message I have sent, I shouldn't have needed to." The follow-up asks (T-6019, T-6025, T-6028) were predictable from the originals' diffs.
  Done when: accept runs a cold "next-ask predictor" over the diff plus lessons and files its predictions as tasks. Backtested on the last 30 landed lanes, it recovers at least 3 follow-ups that were actually later filed.

- **Wild: an adversarial "second-author" lane that breaks every fix** — FEATURE — value 4 — effort L — risk med — category: red-team
  Why: assumption: the follow-up defects are findable by a cold reader writing exploit tests against the just-landed fix. This amounts to a review that runs after landing, with a new objective.
  Done when: for 20 landed security-class lanes, the second author finds at least one defect missed by round one in a measured fraction, and files it automatically.

- **Wild: run a replay museum of every user steer as a continuous exam** — FEATURE — value 4 — effort M — risk low — category: regression
  Why: the pack's steered and dropped items are ground truth for "should have figured it out". They are the closest thing to a test set for autonomy.
  Done when: each past steer becomes a replayable scenario, and a nightly run reports how many Sampo now resolves unaided, with the number on the Board.

- **Wild: auto-diff the pack's own forecasts against reality** — FEATURE — value 3 — effort S — risk low — category: meta
  Why: the "missed" list shows brainstorms never score their own predictions.
  Done when: every brainstorm idea is later tagged hit, miss or later-filed. The recall rate per lens is printed next to each lens's next brainstorm.

- **Wild: make the pipeline emit its own contradiction report** — FEATURE — value 3 — effort L — risk med — category: consistency
  Why: assumption: the 229 modules contain more producer and consumer pairs with disagreeing contracts (prompts, JSON shapes, docs and gates).
  Done when: a tool extracts every format spec from prompts, docstrings and parsers, diffs them, and lists at least the T-6028 conflict as a known true positive.

Next question: Which gates and parsers still have an unreviewed pair of hand-written producer and consumer, and how many of them have no test feeding real output into the parser?
Next question: What fraction of the last 100 follow-up tasks were sibling-site defects, and is that rate falling after each class-wide fix?
