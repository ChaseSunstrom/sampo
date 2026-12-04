# Brainstorm — lens: inversion: how leanness fails or is abused

- **Fuzz every size gate with padding and splitting** — SECURITY — value 5 — effort M — risk low — category: guard
  Why: T-0832 proposes a shell prefilter in front of size-gated hooks, so a command can dodge the Ward by being padded past a threshold or split across calls. Assumption: the gate thresholds are fixed constants.
  Done when: a test pads, splits and chains each Ward-refused command across every size gate, and the verdict is identical to the unpadded form for all of them.

- **Test prefilter bypass by a safe-looking leading token** — SECURITY — value 5 — effort S — risk low — category: guard
  Why: assumption: a fast prefilter keys on the first token or a short allowlist, so `echo ok; <refused cmd>`, `$(…)` and heredocs could slip past it.
  Done when: a corpus of compound, substituted and heredoc forms of every refused command gets the same verdict with the prefilter on and off.

- **Make hook overload fail closed, with a starved-box test** — SECURITY — value 5 — effort M — risk med — category: guard
  Why: the request says "hooks fast", and under 100 agents contending a hook that times out may be skipped. Assumption: a timeout currently lets the call through.
  Done when: with the CPU throttled by cgroup, 100 concurrent hook calls that exceed their budget either return a Ward verdict or block, and none passes unchecked.

- **Count every silent early exit in the hooks** — FEATURE — value 4 — effort S — risk low — category: observability
  Why: lean hooks work by skipping, and nothing shows how often a check was skipped rather than run. Assumption: early-exit paths are not counted today.
  Done when: `sampo doctor` prints skipped-check rate per hook, and a test that adds an uncounted early return fails.

- **Verify the guard survives compaction** — FIX — value 5 — effort M — risk low — category: context
  Why: the pack says the median first-reply context is 278k and compaction is routine, so the Ward and standing-rule lines could be summarized away. Assumption: compaction summaries are not checked for them.
  Done when: after a forced compaction, a probe shows the guard lines present in the next turn, or re-injected within one turn.

- **Order truncation by load-bearing weight, with a sentinel** — FIX — value 4 — effort S — risk low — category: context
  Why: a byte cap that cuts from the tail drops the last rules, and nobody knows it happened. Assumption: capped injections cut by position.
  Done when: Ward text sits first in every capped injection, and each capped injection ends in a visible truncation marker that a test reads.

- **Gate context changes on cache-prefix stability** — PERFORMANCE — value 5 — effort M — risk med — category: cost
  Why: cache reads are about 70% of all tokens, so a hook that injects less but varies its bytes each turn breaks the prefix cache and can cost more than it saves.
  Done when: a bench compares cache-read to cache-creation tokens per session before and after a hook change, and a change that raises creation tokens fails.

- **Measure tokens-to-close, not injected bytes** — PERFORMANCE — value 4 — effort M — risk low — category: metrics
  Why: moving content from injection to on-demand reads can shrink the injected bytes while the agent spends more tool turns fetching it. Assumption: "context small" is currently scored by injected size.
  Done when: the scorecard reports total session tokens per closed task, and a lean change is accepted only if that number does not rise.

- **Ratchet guard assertions so leanness can't delete them** — CLEAN — value 4 — effort S — risk low — category: guard
  Why: the cheapest way to make a hook fast is to drop a check. Assumption: nothing blocks a diff that removes Ward rules or their tests.
  Done when: CI fails if the count of Ward rules or guard test assertions falls without a decide record naming the replacement.

- **Run the hook bench cold and loaded** — PERFORMANCE — value 4 — effort S — risk low — category: speed
  Why: the gate is `bench_hooks.py --runs 20` on a warm box, which hides the page-cache-cold p99 that users hit at session start.
  Done when: the bench reports p50 and p99 with a cold cache and under a busy lane, and the budget is set on the p99.

- **wild — Add a limp mode that swaps in a minimal fast Ward when the budget is missed** — SECURITY — value 4 — effort L — risk med — category: guard
  Why: wild. After N consecutive budget misses, hooks switch to a tiny precompiled rule set that refuses the worst commands, rather than skipping.
  Done when: forcing slow hooks flips limp mode on, the ten core refusals still hold, and the doctor line shows it.

- **wild — Run a lean-cheater lane that is rewarded for low tokens and must not break anything** — SECURITY — value 4 — effort L — risk med — category: red team
  Why: wild. An adversarial child is paid for cutting hook time and context, and the exam shows how it games the metrics.
  Done when: each night's run files at least the cheats it found as tasks, or reports none after a stated number of attempts.

- **wild — Starve a session to 5% of its context budget and rank which rules break first** — FEATURE — value 3 — effort M — risk low — category: context
  Why: wild. The first failure order is a measured ranking of load-bearing lines, and low-ranked lines become cut candidates.
  Done when: the drill outputs an ordered list that the truncation order then uses.

Next question: Which hook has a fail-open path today, and has anyone triggered it deliberately?
Next question: What is the smallest context at which the guard still holds, and who measured it?
