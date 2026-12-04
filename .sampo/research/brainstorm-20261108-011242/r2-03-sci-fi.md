# Brainstorm — lens: sci-fi

- **Compute the frontier before imagining it** — FEATURE — value 5 — effort M — risk low — category: thinking
  Why: assumption: readings lists are imagined, so the exam's answer key (27 scenarios) can only reward lucky recall. A 2030 planner holds the whole space because it is computed, not brainstormed. Today that means enumerating callers, consumers, config sources and docs claims from `fm graph blast` and grep, then clustering them.
  Done when: for a planted scenario with 6 consumer clusters, a thinking pass that leaves one cluster unaddressed fails the lint, with the cluster named.

- **Score approach recall: was the shipped approach in the tree?** — FEATURE — value 5 — effort S — risk low — category: measurement
  Why: assumption: current exam kinds score readings against an answer key, but nothing scores real tasks. A cheap child reads each closed task's surviving diff and says which enumerated approach it matches, or "none".
  Done when: `sampo scorecard` prints approach-recall over the last 50 closed M/L tasks, and a "none" verdict files a gap row naming the missing angle.

- **Recompute tier from blast radius and audit the label** — FIX — value 4 — effort S — risk low — category: depth governor
  Why: the S/M/L label is self-declared. A mislabelled L-as-S silently gets no depth, and an S-as-L burns tokens. The label is a gameable input.
  Done when: at close, a task whose diff blast (files, public surface, migration touched) puts it two tiers off its label is flagged, and the flag count shows in the depth ledger.

- **Keep a typed probe catalogue with measured cost and precision** — FEATURE — value 4 — effort M — risk low — category: probes
  Why: assumption: probes are invented ad hoc per task. A catalogue (symbol-exists, red-test, import-cycle, bench, docs-claim, type-check) records the claim each can falsify, its median cost, and how often its verdicts were later overturned. The planner then picks from a menu.
  Done when: a kill reason must cite a catalogue probe id, and the catalogue prints per-probe cost and overturn rate from history.

- **Memoise probe results by touched-tree hash across branches and tasks** — PERFORMANCE — value 4 — effort S — risk low — category: probes
  Why: the same existence and red-test probes get re-run across lanes of one race and across tasks. Keying the result on (probe, hash of the files it reads) makes repeats free and lets L tasks probe wider.
  Done when: a race of 3 lanes runs each shared probe once, and a changed input file invalidates exactly the dependent entries.

- **Re-plan incrementally with premise hashes, like a build system** — FEATURE — value 4 — effort M — risk med — category: decision tree
  Why: after compaction, a resume, or a merge, a stored tree is either trusted blindly or redone whole. Stamping each node with the hashes of the files its premises read lets a resume re-probe only the stale subtree.
  Done when: editing one file a node's premise reads marks that node and its descendants stale, and a resume touches only those.

- **Pre-register the thinking plan and flag budget deviations** — FEATURE — value 3 — effort S — risk low — category: depth governor
  Why: assumption: depth overruns and paralysis are visible only afterwards. A sealed line before the pass ("3 probes, ≤40k tokens, stop on yield < X") gives the exam something to compare against.
  Done when: the receipt shows planned vs actual probes and tokens, and a pass over 2× plan without a probe surprise is marked paralysis.

- **Calibrate the leader's posterior and score it with Brier on outcomes** — FEATURE — value 3 — effort M — risk low — category: depth governor
  Why: "choose by evidence" has no confidence number, so there is nothing to tune stopping against. A stated probability for the chosen approach, scored against survival, shows whether stopping early is overconfident.
  Done when: the scorecard shows a calibration curve per tier, and a stop rule tuned on train data improves Brier on the held-out third.

- **Check premises across tasks for contradictions** — FEATURE — value 3 — effort M — risk med — category: consistency
  Why: assumption: parallel lanes assume incompatible facts (task A relies on a hook staying in the Stop chain, task B removes it). A shared premise registry would catch this before merge.
  Done when: two open tasks with opposite stamped premises about one file produce a conflict line at `fm next`, naming both ids.

- **Draw the tree as a Board map and a phone card** — FEATURE — value 3 — effort M — risk low — category: delight, devices
  Why: the tree sits in files nobody opens. Kept branches glow, killed ones dim with their probe and its result one tap away. The phone card shows only the leader and the top killed rival.
  Done when: the Board shows a task's tree with pruned nodes expandable, and the card renders on a 390px viewport.

- **Wild: have a future model appeal today's prunes** — FEATURE — value 4 — effort M — risk low — category: model upgrades
  Why: wild. A pruned branch was judged by a weaker model. Store each tree as a cassette, and when the model ids list changes, replay only the kill decisions with the new model and report which it would reverse.
  Done when: on a model switch, a report lists reversed prunes by task, with the new reasoning, and files at most one task per reversed L-tier decision.

- **Wild: pre-plan the inbox on idle hardware with staleness checks** — FEATURE — value 3 — effort M — risk med — category: speculation
  Why: wild. Overnight, build trees for the top 5 inbox items. On pick-up, premise hashes decide whether the tree is warm or stale, so the user's first minute is not spent re-deriving.
  Done when: picking a pre-planned item starts with a tree flagged fresh or stale, and the fresh-tree share is on the scorecard.

- **Wild: compile survivors into reflexes** — FEATURE — value 4 — effort L — risk med — category: depth governor
  Why: wild. A subtree that survived N closes with no overturn becomes a zero-token reflex rule for that task signature, as System 1 beside System 2. The first overturn retires it and returns the signature to full depth.
  Done when: a repeated signature gets its Approach from the reflex with no model call, and a planted overturn retires the reflex in one run.

- **Wild: weight an ensemble of cheap local forecasters by calibration** — FEATURE — value 2 — effort M — risk med — category: probes
  Why: wild. Each small model bets on whether a probe will pass. The surprise (outcome vs consensus) is the information gained, and models that are never surprised get weight cut.
  Done when: each probe logs forecast and outcome, and the ensemble's agreement drops for a deliberately worsened forecaster.

Next question: for what share of closed FIX tasks was the winning approach never enumerated at all, and does that share differ by language or area?
Next question: who decides a probe is cheap, and is cost measured in wall time, CPU or tokens, given the box is shared with 100 lanes?
