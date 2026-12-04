# Brainstorm — lens: cost and speed guard

Answers to the earlier questions this lens can reach:
- **Review-start wait (42.6 h median):** the pack can't say. The guard below (idea 2) logs queue-wait and reviewer-active time as separate fields, so the cause gets measured.
- **Repeat reads (19,273 lead turns):** idea 7 measures this directly, through a hash per session.

- **Gate every intelligence idea on cost per landed task** — FEATURE — value 5 — effort M — risk low — category: cost ledger
  Why: The pack says no idea may raise cost per landed task. It also says verification tokens must be paid back. Today nothing enforces either rule. The ledger already holds sessions, reviews and fix rounds. A mechanism ships behind a flag, and the ledger compares tokens and wall time per *landed* task, flag on against flag off. The mechanism is auto-disabled if it loses.
  Done when: `sampo ledger guard <flag>` prints Δtokens, Δwall time and Δfix-rounds per landed task with a confidence interval, and refuses to default-on a flag whose Δcost is above 0.

- **Split lane time into phases and charge each one** — FEATURE — value 4 — effort S — risk low — category: speed ledger
  Why: Review-to-accept p90 is 65 h, but the alarm mixes causes (T-8885). Recording queue-wait, builder-active, reviewer-active and train separately shows which seconds a mechanism really adds.
  Done when: every lane row has four phase durations that sum to its total.

- **Constrain local tool calls with a grammar** — FIX — value 4 — effort S — risk low — category: local decode
  Why: The local act-turn parse rate is 89.1% against a 95% gate. Grammar or JSON-schema decoding on the LAN box's server costs no extra tokens and removes the retries.
  Done when: the shadow-lane parse rate reaches at least 99% over 200 turns, with no rise in median turn latency.

- **Keep the LAN model warm and reuse its prefix cache** — PERFORMANCE — value 4 — effort S — risk low — category: local latency
  Why: A cold first call takes 168–235 s. A keep-alive ping and a stable system/tool prefix ordered first let the KV cache be reused across turns and lanes.
  Done when: the first-call latency is under 20 s and the cache-hit ratio is logged per lane.

- **Compact lane context with a rolling summary** — PERFORMANCE — value 4 — effort M — risk med — category: context budget
  Why: Context grows from 3k to 40k tokens over a lane, so every turn gets slower and costlier. Older tool results are replaced with summaries plus file:line pointers, and the window is capped near 12k.
  Done when: p50 tokens per turn falls by at least 40% in shadow lanes, with an equal or better exam pass rate.

- **Spend idle review-wait hours on local best-of-N, never on the critical path** — FEATURE — value 5 — effort M — risk med — category: slack compute
  Why: Lanes wait hours for review, and LAN-box time is free during that wait. Per S* and R2E-Gym, the 27B generates candidate patches plus distinguishing tests. A candidate only reaches the reviewer if it beats the lane's own diff on those tests. Cost: $0 API spend.
  Done when: changes-asked rate falls on lanes where a local candidate was offered, with zero added builder-start latency.

- **Pre-screen diffs with a LoRA verifier trained on the ledger** — FEATURE — value 5 — effort L — risk med — category: cheap verifier
  Why: SWE-Gym's outcome reward model lifts results 20.6 → 32.0%. The ledger already labels "accepted first time" against "changes asked". A small local scorer flags likely-reject diffs before the paid review, so they go to a fix round first.
  Done when: on held-out lanes the verifier's AUC is at least 0.7, and paid review calls per landed task drop.

- **Cache tool reads by content hash within a session** — PERFORMANCE — value 3 — effort S — risk low — category: token waste
  Why: The repeat-read question is open, and lead turns number 19k. A repeated read with the same file hash returns "unchanged since turn N" instead of the full output.
  Done when: tokens per session drop by a measured share, and the ledger reports the duplicate-read rate.

- **Route by predicted fix rounds, not by a red alone** — FEATURE — value 4 — effort M — risk med — category: routing
  Why: Routing today starts with Haiku and moves to Sonnet only after a red. Fix rounds have a p90 of 14, and each one is a full builder session plus a review. A cheap classifier over brief features and past ledger outcomes picks the starting model. This extends T-8884 from reactive to predictive.
  Done when: mean fix rounds fall at equal or lower dollars per landed task.

- **Salvage committed work from unreturned builders** — FIX — value 4 — effort S — risk low — category: waste recovery
  Why: 381 builder reports never came back, so that work was paid for and then thrown away. If a lane has commits whose tests pass, review them instead of rebuilding from scratch.
  Done when: the count of re-runs on lanes with green commits reaches zero.

- **Guard hook and start paths with a bench budget** — PERFORMANCE — value 3 — effort S — risk low — category: speed guard
  Why: The rule is that nothing new goes on hook paths or a builder's start. `bench_hooks.py --runs 20` already exists. Make it a gate with a fixed millisecond budget per hook.
  Done when: a ship fails if p95 hook time exceeds the budget.

- **Run a cost-matched exam: Sampo plus local models against a bare frontier session at equal dollars** — FEATURE — value 5 — effort M — risk med — category: proof (wild)
  Why: The pack notes that almost no published comparison is cost-matched. This would be the one honest measure of "smarter than Opus". The Claude arm runs only with the user's yes; local and Haiku arms can run now.
  Done when: a scorecard plots pass rate against dollars for both arms on the 88 held-out scenarios.

- **Night shift: local best-of-16 over the deferred queue** — FEATURE — value 4 — effort M — risk med — category: free compute (wild)
  Why: The LAN box sits idle overnight, and deferred tasks like T-0034 and T-0035 wait. It drafts candidate patches plus tests at $0. Each morning only the candidates that pass the tests become briefs.
  Done when: each morning's report lists green candidates with their tests, and API spend on those tasks is zero until a human picks one.

- **Use speculative decoding with a tiny draft model on the LAN box** — PERFORMANCE — value 3 — effort M — risk med — category: local throughput (wild)
  Why: The 27B is too slow for the critical path. A 0.5–1.5B draft model of the same family speeds up tokens per second without changing outputs. That could bring local models onto lanes at all. Assumption: the server supports draft models.
  Done when: tokens per second rise at least 1.8× with identical greedy outputs on 50 prompts.

Next question: What is the dollar and wall-time cost of one fix round (builder plus review) in the ledger? That is the payback threshold every verifier must beat.
Next question: How many idle LAN-box GPU-hours are there per day, and which hours, so slack-compute ideas know their real budget?
