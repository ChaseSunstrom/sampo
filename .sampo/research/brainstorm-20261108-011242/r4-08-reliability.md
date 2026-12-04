# Brainstorm — lens: reliability

- **Journal thinking passes and cache child results by prompt hash** — FEATURE — value 4 — effort M — risk low — category: resilience
  Why: the standing steer says to wait out usage limits and resume where stopped. A paused or killed pass currently re-pays every tool-less child. Assumption: children are deterministic enough to reuse by (brief hash, lens, step).
  Done when: killing a pass after step 3 and resuming makes zero repeated child calls for steps 1–3, and the final tree is byte-equal to an uninterrupted run.

- **Reject non-answers before they count as readings** — FIX — value 4 — effort S — risk low — category: validation
  Why: assumption: a rate-limit message, refusal, truncation or prompt echo from a child can be parsed as a "reading", so the list looks long and is empty. A filter on shape and length-versus-prompt similarity is cheap.
  Done when: planted child outputs (API error, refusal, echoed prompt, empty list) are all rejected, and the pass is marked degraded rather than complete.

- **Classify thinking failures and alarm on the unclassified share** — FEATURE — value 4 — effort M — risk low — category: observability
  Why: earlier ideas cover single failures (truncation, "probe could not run"). Nothing counts causes in one place. Assumption: today failures end up as "no readings".
  Done when: every failed or degraded pass carries one cause from a fixed list (timeout, cap, malformed, refused, tool missing, stale index, other), and `sampo scorecard` raises a task when "other" exceeds 10% for two ticks.

- **Let degraded thinking raise downstream scrutiny** — FEATURE — value 4 — effort M — risk low — category: compensation
  Why: a capped or partial pass currently just logs. Assumption: the close gates don't read the pass's quality. This links the close gates to the depth receipt.
  Done when: a task whose pass closed degraded gets a cold second read at close and its receipt says so. A task with a full pass doesn't.

- **Test depth monotonicity** — FEATURE — value 3 — effort S — risk low — category: metamorphic test
  Why: no listed idea checks that deeper policy yields a superset-ish reading set. A violation shows the thinker is noisy, not thorough.
  Done when: running each of the 27 scenarios at depth 1, 2 and 3 reports the share where depth N+1 lost a key reading found at depth N, with a ratchet on that share.

- **Pin exam fixtures to a frozen snapshot and lint answer keys for renamed names** — FIX — value 4 — effort M — risk med — category: exam integrity
  Why: the "exists" kind asks whether a tool already exists, and the Foreman→Sampo rename (aliases, shims, `fm` vs `sampo`) can silently make keys wrong. Assumption: keys name live verbs.
  Done when: every "exists" key resolves against its pinned snapshot, and a lint fails if a key cites a name the snapshot lacks.

- **Check the exam judge against a frozen golden set before each scoring run** — FEATURE — value 3 — effort S — risk low — category: exam integrity
  Why: earlier ideas cover scenario flips and a verbosity-bias test, not drift in the judge itself. Assumption: the judge model can change between runs.
  Done when: six frozen answer/verdict pairs are judged first, and scoring refuses to run if two or more verdicts differ.

- **Report thinking coverage as an SLI with bypass reasons** — FEATURE — value 3 — effort S — risk low — category: scorecard
  Why: this is the direction's model-free measure, which `sampo scorecard` already computes and ticks hourly. Assumption: M and L tasks can skip the pass unnoticed.
  Done when: the scorecard shows the share of M/L tasks with a valid depth receipt, each bypass has a typed reason, and falling below the bar for two ticks files a task.

- **Detect sessions running a stale depth policy** — FIX — value 3 — effort S — risk low — category: staleness
  Why: the user's own report: a session started 2026-11-07 never learned skills that landed later, and the self-editing tower changes depth rules often. Assumption: policy text loads once at session start.
  Done when: a session whose loaded policy hash differs from the current one gets a one-line notice at its next prompt, and `sampo doctor` lists such sessions.

- **Write a pre-step black-box record, and add `sampo think autopsy`** — FEATURE — value 3 — effort M — risk low — category: diagnosis — wild
  Why: assumption: a crashed or capped pass leaves only a missing artifact. A write-ahead line before each step shows the step in flight.
  Done when: killing a pass mid-probe lets `sampo think autopsy <task>` name the step, its inputs and its elapsed time.

- **Require a quorum of two thinkers to agree on blast class for irreversible tasks** — FEATURE — value 3 — effort M — risk med — category: redundancy — wild
  Why: a single thinker's wrong blast-radius call is the costliest failure. Assumption: irreversibility can be detected cheaply from touched paths such as guard, installer or state-migration code.
  Done when: an irreversible-flagged task needs two independent classifications (one from a different model), and a disagreement forces the higher class.

- **Rerun the thinking exam with child latency multiplied by 5** — FEATURE — value 3 — effort S — risk low — category: stress test — wild
  Why: stop rules and caps may depend on speed rather than yield, and the box is often busy with parallel lanes. Assumption: timeouts are the first limit hit.
  Done when: one exam run with an injected 5× delay reports which stop rules change the answer, and each is either fixed or recorded as a known limit.

- **Make the per-brief reading set pass a seed-stability check** — FEATURE — value 3 — effort M — risk low — category: variance
  Why: the order-invariance and paraphrase ideas cover input changes, not rerunning the same brief. Assumption: the same brief gives different reading sets on reruns.
  Done when: a sampled brief run three times reports the overlap of its reading sets, and a brief below the threshold is flagged and routed one depth tier up.

Next question: What share of reopened tasks in the last month had thinking that ran degraded or was skipped, as opposed to thinking that ran fully and still missed the angle?
Next question: Which files can the tower itself write that change depth behavior (policy text, caps, exam keys), and is each covered by a check the same edit cannot loosen?
