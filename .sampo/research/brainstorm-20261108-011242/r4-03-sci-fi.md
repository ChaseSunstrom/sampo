# Brainstorm — lens: sci-fi

- **Fold mid-flight user messages into the live plan** — FEATURE — value 4 — effort M — risk med — category: planner
  Why: assumption: a user message that arrives while a thinking pass runs currently restarts it or is read after the fact. Tasks with 3 to 8 steers a day suggest this happens often.
  Done when: a scenario with a steer injected at step 3 of 6 keeps the earlier probe results, re-runs only the nodes the steer touches, and the receipt names which were re-run.

- **Contract an anytime best-so-far plan** — FEATURE — value 4 — effort M — risk low — category: planner
  Why: Kalevala sessions are capped and timeouts are booked at the cap, so a killed pass loses everything. Assumption: a partial tree with stated confidence beats nothing.
  Done when: killing a thinking child at a random point still leaves a plan file that passes the lint, marked "partial: N of M angles probed".

- **Arm tripwires from each kill reason during the edit** — FEATURE — value 4 — effort M — risk med — category: execution
  Why: a kill reason implies the condition under which the loser would win (for example "the shared module has more than 3 callers"). Assumption: today nothing watches those conditions once editing starts.
  Done when: a scenario whose edit reveals a fourth caller fires the tripwire, warms the runner-up and prints one line naming the node.

- **Choose by minimax rework when the posterior is flat** — FEATURE — value 3 — effort S — risk low — category: chooser
  Why: when probes don't separate approaches, a first-instinct tiebreak is the failure mode the request names. Assumption: each approach can carry a worst-case rework estimate.
  Done when: on 3 planted flat-posterior scenarios the chooser picks the lowest worst-case option, and the receipt shows both numbers.

- **Pre-warm a probe-answer table overnight** — PERFORMANCE — value 4 — effort M — risk low — category: probes
  Why: the pack says a probe must be cheap enough that S tasks don't pay L costs. Assumption: about 20 probe kinds (callers, test coverage, last-fix, owner, size) can be answered per file by lookup, keyed on file hash.
  Done when: a depth-2 pass on a warm repo makes zero tool calls for those kinds, and a changed file hash invalidates its rows.

- **Predict probe outcomes, run only the surprising ones** — PERFORMANCE — value 3 — effort M — risk med — category: probes
  Why: tokens per verified result is the exam metric. Assumption: a kNN over past probe results predicts most outcomes with high margin.
  Done when: a sampled audit shows predicted-and-skipped probes agree with real runs above a stated floor, and the skip rate is reported per probe kind.

- **Add a sunk-cost meter to the implementation phase** — FEATURE — value 3 — effort S — risk low — category: execution
  Why: a flip to the runner-up is rational only while the switch cost is small. Assumption: this is measurable as lines that would be discarded.
  Done when: each checkpoint prints "switch cost: N lines", and a scenario that passes a set threshold refuses to reopen the choice without a new fact.

- **Compare approaches as patch skeletons** — FEATURE — value 3 — effort M — risk med — category: comparison
  Why: prose approaches are where fake alternatives hide. Assumption: file lists plus signature stubs are cheap to produce from tool-less children.
  Done when: two approaches with identical skeletons are flagged as one, and a skeleton that overlaps a live lane's files raises a collision warning before any edit.

- **Stamp commits with decision provenance** — FEATURE — value 4 — effort S — risk low — category: memory
  Why: a later session can silently undo a deliberate choice, and the killed alternatives live only in a task file. Assumption: a trailer such as `Decided: T-3843#n4 (killed: X, probe p2)` is enough to retrieve them.
  Done when: editing a line whose commit carries a trailer shows the node and its kill reasons at the edit site.

- **Rehearse the rollback as a chooser feature** — FEATURE — value 3 — effort M — risk med — category: chooser
  Why: reversibility already sets depth, but it isn't tested as a property of the approach. Assumption: apply then revert in a lane can be checked for a byte-identical tree.
  Done when: an approach whose revert leaves residue is demoted with a stated reason, and a clean one is marked "undo proven".

- **Wild: race approaches on one shared scaffold** — FEATURE — value 4 — effort L — risk high — category: race
  Why: wild; k full lanes cost k times the tokens. Assumption: for L tasks the seam or interface can be written once and each approach plugs in behind it.
  Done when: on 3 L scenarios the scaffold race reaches the same winner as the full-lane race at under half the tokens.

- **Wild: push a falsified premise to every live tree and lane** — FEATURE — value 4 — effort M — risk med — category: coordination
  Why: wild; premise hashes catch staleness at pick time, but parallel lanes keep building on a fact another lane just disproved. Assumption: a local event file that lanes poll is enough.
  Done when: falsifying a premise in lane A marks the dependent node in lane B stale within one tick, and B's receipt cites A.

- **Wild: fund rework from a reopen insurance pool** — FEATURE — value 3 — effort M — risk med — category: governor
  Why: wild; depth tuning has no live signal tied to what reopens actually cost. Assumption: each accepted approach "pays" a premium sized to predicted rework, and reopens draw on the pool.
  Done when: a depleted pool raises the depth floor for the next tier-M tasks, a fat pool lowers it, and a reopen shows up as a draw in the receipt.

Next question: Which of the last 50 reopened or FIX-after-close tasks had the right approach in the tree and chose wrongly, rather than never listing it? That split decides whether to invest in readings or in the chooser.
Next question: Does any hook or Kalevala step already read the plan after the edit starts, or is the Approach section write-once?
