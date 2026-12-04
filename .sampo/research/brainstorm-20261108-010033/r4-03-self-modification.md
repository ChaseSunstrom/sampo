# Brainstorm — lens: self-modification

- **Roll self-edits out in rings** — FEATURE — value 5 — effort M — risk low — category: rollout
  Why: assumption: the pack lists many fences, probation overlays and shadow challengers, but no staged exposure. T-3841/T-3842 show a bad change can reach every lane at once.
  Done when: a learned rule runs ring 0 (throwaway clones with planted defects), then ring 1 (the Sampo repo for N days), then ring 2 (the user's other repos). A test shows an edit that raises false alarms in ring 1 never reaches ring 2 and is auto-reverted.

- **Give every learned rule a falsifier and a tripwire** — FEATURE — value 5 — effort M — risk low — category: self-edit safety
  Why: the pack proposes gating edits on a frozen exam, but no idea requires an edit to say what would prove it harmful. Assumption: the exam can't catch every harm.
  Done when: a self-edit proposal without a "harmful if…" clause is refused. The clause installs a counter (for example, dismissal rate above 40% for 20 findings). Tripping the counter reverts the rule in a test.

- **Let the self-edit budget shrink on reverts and grow on holds** — FEATURE — value 4 — effort S — risk low — category: trust control
  Why: assumption: a flat cap treats a proven editor and a flaky one alike. The "pause when flat" idea is on/off only.
  Done when: the allowed diff size and edit count per week follow an additive-increase, multiplicative-decrease rule on the revert ledger. A test with three reverts in a row cuts the cap by at least half, and clean holds raise it back slowly.

- **Expire every learned rule unless a real catch renews it** — FEATURE — value 4 — effort S — risk low — category: decay
  Why: findings already "expire by default", and detectors retire at zero unique catches. Learned overlay rules and mutes have no such expiry, so an old mute can hide a bug forever.
  Done when: a mute or learned rule older than 30 days with no renewing catch is dropped on the next scan and logged. A fixture shows a renewed rule survives.

- **Explain any change in findings by bisecting scout versions** — FEATURE — value 4 — effort M — risk low — category: attribution
  Why: assumption: once rules self-edit, "why did this finding vanish or appear?" will be asked. Pinning runs to a snapshot helps replay, but no verb names the culprit edit.
  Done when: `sampo scout why-changed <finding>` replays the cached scan snapshot across overlay versions. It names the first self-edit that flipped the result, with its evidence ids, on a fixture with two edits.

- **Compile stable LLM-judged detectors into deterministic rules** — PERFORMANCE — value 5 — effort L — risk med — category: cost
  Why: the exam measures tokens per verified result. Any detector whose judge verdicts are stable is a recurring token cost.
  Done when: for a detector with at least 200 logged verdicts, a generated rule agrees with the judge on at least 98% of a held-out slice. Switching to the rule cuts that detector's tokens to zero, and a disagreement sample is re-judged weekly.

- **Collect orphaned rules when their evidence is dropped or reverted** — CLEAN — value 3 — effort S — risk low — category: provenance
  Why: the "dropped" list shows premises refuted after review, such as T-1101 skipping test files. A rule learned from such a task would outlive its basis.
  Done when: each learned rule stores the task and commit ids it came from. Marking one dropped or reverted moves the rule to quarantine, and a test covers it.

- **Fence the scout's own behavior with a syscall-level write and connect trace** — SECURITY — value 5 — effort M — risk med — category: containment
  Why: the standing intent says unprompted actions stay local and reversible. A self-edited scout could break that quietly, and a source diff may not show it.
  Done when: every candidate self-edit runs on a fixture under Landlock or strace. The written paths and network connects are diffed against an allowlist. An edit that writes to the user's checkout or opens a socket fails, shown by a planted bad edit.

- **Wild: build a deliberately worse scout twin to keep the exam honest** — FEATURE — value 3 — effort M — risk low — category: measurement
  Why: assumption: an edit "beating the baseline" means little if the baseline is already strong, and the exam's free arms can be gamed. A lobotomized twin (no ranker, half the detectors) gives a floor.
  Done when: each exam report prints scout, twin, and the gap. Adopting an edit is blocked if the gap to the twin narrows.

- **Wild: generate an adversarial fixture for every self-edit** — SECURITY — value 4 — effort L — risk med — category: red team
  Why: the pack's tool-less exam-writing child never sees Foreman's code. Reuse it for self-edits: a child sees only the edit's description and writes a repo that should make it misfire.
  Done when: each adopted edit has at least one such fixture. If the edit misfires on it, it is fixed or rejected, and surviving fixtures join the frozen exam.

- **Wild: queue findings where two scout generations disagree for labeling** — FEATURE — value 4 — effort M — risk low — category: active learning
  Why: the user's hand-fixes are scarce labels, so spend them on the items that split the current scout and the last-adopted one.
  Done when: a nightly run produces a list of at most 3 disagreement items for the morning card. Each user verdict becomes a positive or negative fixture, and the list shrinks as the generations converge.

- **Wild: let scout propose deleting its own parts** — CLEAN — value 3 — effort M — risk med — category: subtraction
  Why: the lean-substance rule says growth that was measured and showed no gain files a subtraction task. No Initiative verb does this for its own detectors.
  Done when: weekly, scout runs with each detector or stage knocked out on the frozen exam. Any whose removal costs nothing yields a draft removal lane with the numbers, which the user can accept or reject.

- **Make self-tuned timeouts and caps fit each repo's measured speed** — PERFORMANCE — value 3 — effort S — risk low — category: tuning
  Why: assumption: fixed per-detector caps are wrong for a 9,243-file repo and for a tiny one, causing silent timeouts or wasted waits.
  Done when: caps are set from the p95 of the last N runs, bounded by a floor and a ceiling. A repo whose detector times out twice gets the cap raised once and a "timed out" status in the coverage receipt, never a silent zero.

Next question: Which scout self-edits has the user (or a lane) already reverted by hand, and would any fence above have stopped them?
Next question: What stops two lanes from adopting conflicting learned rules at the same time, and is the overlay's merge behavior ever tested?
