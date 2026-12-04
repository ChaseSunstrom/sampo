# Brainstorm — lens: test-time compute for small models

- **Sample N candidates in one batched decode, never one after another** — PERFORMANCE — value 5 — effort S — risk low — category: throughput
  Why: the pack measures cold calls at 168–235 s, and every best-of-N idea above silently assumes N calls. On a vLLM/llama.cpp server, batch-8 decode costs about 1.3–1.6× the wall time of batch-1, because decode is memory-bound. Assumption: jarvis runs a batching server.
  Done when: `fm bench jarvis --n 1,4,8` records wall time per batch size in the ledger, and best-of-N callers issue one batched request.

- **Fork the trajectory at the first edit, not at the start** — PERFORMANCE — value 5 — effort M — risk med — category: search
  Why: context grows from 3k to 40k tokens, and most of that is shared localisation and reads. Snapshot the KV state at the first edit and branch N continuations from it. Branching then costs the edit tokens, not 40k of prefill each time.
  Done when: a shadow lane's best-of-4 uses under 1.5× the prefill tokens of best-of-1 (from the server's metrics).

- **Use the 27B's own log-probs as a free verifier feature** — FEATURE — value 4 — effort S — risk low — category: selection
  Why: frontier APIs hide token confidence, but local models expose it. Self-certainty (mean negative entropy over edit tokens) ranks best-of-N candidates with no reward model, at zero extra calls. Feed it into the hybrid score.
  Done when: replayed shadow candidates show AUROC > 0.6 for self-certainty against "accepted first time".

- **Choose revise-vs-resample by predicted difficulty** — FEATURE — value 4 — effort M — risk low — category: allocation
  Why: published compute-optimal scaling work finds sequential revision wins on easy tasks and parallel sampling wins on hard ones. Today the fix rounds are purely sequential: p90 of 14 rounds.
  Done when: the ledger replay shows the learned split beating "always revise" on local-model pass rate at an equal token budget.

- **Memoize test outcomes across candidates by touched-file hash** — PERFORMANCE — value 4 — effort M — risk med — category: verification
  Why: N candidates mostly share untouched modules. Key each test result on (test id, hash of its import closure) so verifying N candidates costs about 1.x test runs. This respects the "no full suite per train" rule.
  Done when: verifying 8 candidates takes under 2× the time of verifying one, on a fixture repo.

- **Check each diff by reverse-spec: infer the intent blind, then compare it with the brief** — FEATURE — value 4 — effort S — risk low — category: verification
  Why: execution-free verifiers plateau at 42–43% alone (R2E-Gym) but add lift in a hybrid. A tool-less 27B call writes "what this diff does" without seeing the brief. A Haiku-free similarity check against the brief's done-when criteria catches scope drift and partial work cheaply.
  Done when: on past changes-asked lanes it flags at least 30% of "incomplete or out-of-scope" findings, with ≤10% flags on first-time accepts.

- **Spend parse-failure compute locally: resample only the broken act turn** — FIX — value 4 — effort S — risk low — category: reliability
  Why: the act-turn parse rate is 89.1% against a 95% gate. Validate the call against its schema, and on failure resample that turn alone (k ≤ 3, lower temperature) before the agent sees an error. This costs about 0.1 turns per turn on average. Unlike the failed small-model mode, the prompt is unchanged.
  Done when: the shadow-lane parse rate is ≥ 95% at under 15% extra act-turn tokens.

- **Learn decoding settings per stage from the ledger** — FEATURE — value 3 — effort S — risk low — category: tuning
  Why: assumption: one temperature and min-p are used everywhere. Localisation wants near-greedy decoding, diverse drafts want higher temperature, and tool JSON wants greedy. Run a small bandit per stage on exam scenarios, using local runs only.
  Done when: the per-stage settings file is used by `sampo smith` and the local exam score is ≥ baseline on a held-out split.

- **Majority-vote reproduction tests before the patch exists** — FEATURE — value 4 — effort M — risk low — category: tests
  Why: Agentless and S* both depend on good repro tests. Sample k tests, keep the ones that fail on trunk, and cluster them by failure message. The largest cluster becomes the red test that `sampo task prove` needs. This uses compute on the cheaper artifact.
  Done when: the share of fix tasks whose first red test is accepted unchanged by review rises on the replay set.

- **Halt a candidate when its step verifier and its log-probs both collapse** — PERFORMANCE — value 3 — effort S — risk med — category: pruning
  Why: this combines step pruning with the self-certainty idea. Two cheap signals together cut the false-kill rate of either one alone, so sequential halving can be more aggressive.
  Done when: candidates are pruned at least 40% earlier with no drop in Best@N on replay.

- **Report "compute receipts" per stage in `sampo select`** — CLEAN — value 3 — effort S — risk low — category: DX
  Why: thin areas are DX and docs. Each selection logs its candidates, tokens, seconds, and the signal that decided the winner. A one-page doc explains how to read them, which makes the payback meter auditable.
  Done when: `sampo select --explain T-xxxx` prints this, and docs/test-time-compute.md exists.

- **Evolve candidates for tasks with a numeric fitness** — FEATURE — value 4 — effort L — risk med — category: search — wild
  Why: performance and bench tasks (bench_hooks.py) have a measurable score. An overnight evolutionary loop in the style of AlphaEvolve, with a diversity archive on jarvis, can beat a single frontier pass on exactly these tasks.
  Done when: one deferred perf task lands with a measured speedup found by the overnight run.

- **Train the 27B for minutes on the touched module before hard tasks** — FEATURE — value 3 — effort L — risk high — category: adaptation — wild
  Why: test-time training on code near the change, using a few LoRA steps over the module and its tests, adapts the model per task. Run it only when predicted difficulty is high and the lane is waiting in review anyway.
  Done when: an A/B on 20 replayed hard tasks shows TTT ≥ +2 passes at the same sampling budget.

- **Run a "thinking auction" between candidates mid-decode** — FEATURE — value 3 — effort M — risk med — category: allocation — wild
  Why: rather than splitting compute evenly, every few hundred tokens the live branches bid with their self-certainty plus step score. Compute flows to the leaders, which approximates bandit allocation inside a single batch.
  Done when: Best@8 under the auction matches uniform Best@16 on the local exam.

Next question: what is jarvis's actual serving stack (vLLM, llama.cpp, SGLang), its maximum batch, and whether it exposes log-probs and KV snapshotting? Half these ideas hinge on that.
Next question: on the local exam, how does the 27B's pass rate scale from N=1 to N=16 on the 88 scenarios? Is coverage (any candidate passes) far above 4/88, meaning selection is the bottleneck, or not?
