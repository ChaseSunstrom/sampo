# Brainstorm — lens: reliability

- **Distinguish "found nothing" from "never looked"** — FIX — value 5 — effort S — risk low — category: thinking integrity
  Why: Kalevala already fails a session that files nothing. A thinking pass that returns an empty reading set (child crash, truncated output) looks the same as a thorough pass that found no new angles.
  Done when: a thinking record must list the angles searched. A fixture with an empty child reply is marked FAILED, not "no new readings", and blocks an L task.

- **Put a truncation sentinel on every thinking child's output** — FIX — value 4 — effort S — risk low — category: child output
  Why: Capped `claude -p` children (T-0831) lose their tail. The tail of a thinking reply is where the last rejected approaches and kill reasons sit.
  Done when: a reply with no closing sentinel is rejected or marked partial. A test that cuts a reply mid-list shows "partial: 3 of ?" in the close receipt.

- **Make a retried task inherit the previous attempt's tree** — FEATURE — value 4 — effort M — risk med — category: retries
  Why: Assumption: after a failed attempt or a hold-after-two-failures, the next session re-thinks from scratch. That pays full depth again and can re-pick the approach that just failed.
  Done when: attempt 2 starts with attempt 1's readings, the chosen approach marked "failed with <reason>", and its spend reduced. A test shows the failed approach isn't re-proposed without new evidence.

- **Cap thinking spend below a reserved verification share** — FEATURE — value 5 — effort S — risk low — category: budget
  Why: The Kalevala spend cap bounds spend between share checks. Exhaustive thinking could use the cap and leave nothing for `task prove` and the gates.
  Done when: thinking stops at a configurable fraction of the cap (e.g. 70%). A simulated cap hit during thinking still leaves room for the red-first proof to run.

- **Order angles by expected yield so a cap cut loses the least** — PERFORMANCE — value 4 — effort M — risk low — category: budget degradation
  Why: Thinking cut mid-list today loses an arbitrary suffix. Premise falsification and blast radius find the most per token, but may run last.
  Done when: with the cap forced to 30%, the exam recall drop is smaller than with the current order, measured on the 18 train scenarios.

- **Quarantine exam scenarios whose judge verdict flips on replay** — FIX — value 4 — effort S — risk low — category: exam reliability
  Why: Assumption: the readings exam is graded by a model. A scenario graded differently on the same transcript can't tell depth changes from noise.
  Done when: each scenario is graded k times on a fixed transcript, and any with disagreement is excluded from the score and listed.

- **Refuse to tune depth on a delta below the measured noise floor** — SECURITY — value 4 — effort M — risk low — category: self-tuning
  Why: Steers say depth thresholds are tuned from exam and trial data. With 27 scenarios, a one-scenario swing can drive an edit that is pure noise.
  Done when: the tuner replays the unchanged build k times, and a proposed edit with an exam delta inside that spread is rejected with "within noise". A test with a synthetic ±1 delta confirms it.

- **Pin one depth-policy version per task** — FIX — value 3 — effort S — risk low — category: consistency
  Why: Depth rules are editable, and a Kalevala round lasts hours. A task whose reading step used policy v1 and whose review used v2 can pass an inconsistent gate.
  Done when: the task record stores the policy hash at the start of thinking, and a mid-run edit doesn't change that task's gates. A test edits the policy mid-task.

- **Write a fail-mode table per tier for broken thinking infrastructure** — FEATURE — value 4 — effort S — risk med — category: degradation
  Why: When a child times out, tools are missing or output is malformed, behaviour is ad hoc. An S task should proceed with a visible note, an L task should stop.
  Done when: a table maps (tier × failure kind) to proceed, retry or stop, and an injected failure for each cell behaves as written.

- **Cross-check blast radius against a plain grep** — FIX — value 4 — effort M — risk low — category: blast accuracy
  Why: `fm graph blast` is a base input. A stale or incomplete index gives a confidently small radius, which would make the task look cheap to think about.
  Done when: for the changed symbols, a symbol-name grep finds callers that the graph missed, and the pass flags "blast may be undercounted" and widens the tier.

- **Wild: dead-letter lane for tasks whose thinking failed twice** — FEATURE — value 3 — effort M — risk low — category: recovery
  Why: Wild. A task that fails twice at thinking loops or holds forever. It instead goes to a "needs framing" lane with the partial tree and the failure causes attached, for the user or a stronger-model pass.
  Done when: the third attempt isn't started, and `sampo next` shows the item with its partial tree.

- **Wild: replay old thinking capsules on every new model to catch regressions** — PERFORMANCE — value 4 — effort L — risk med — category: model drift
  Why: Wild. Each non-trivial task stores a replay capsule (brief, tree hash, policy). On a model change, a sample of 10 capsules is rerun and compared to the stored readings. A model that finds fewer angles is a silent depth regression.
  Done when: the nightly job reports readings-found delta per capsule, and a deliberately weakened model shows a drop.

- **Wild: a reliability twin that deliberately sabotages one reading step per run** — FEATURE — value 3 — effort M — risk med — category: fault injection
  Why: Wild. In a scratch lane, one thinking step is corrupted per run (duplicate readings, a swapped kill reason, a stale HEAD stamp). The checks must catch each corruption, otherwise that check is dead.
  Done when: every planted corruption is caught. Any uncaught one files a task.

Next question: Which of the thinking-step failures above actually occurred in Kalevala's first real rounds, and can the ledger of failed or empty sessions be read for them?
Next question: Is a thinking-spend share ever measured against verified results, or only total tokens?
