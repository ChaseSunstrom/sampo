# Brainstorm — lens: bold bets: ideas no agent framework has

- **Make every landed change pay a price tag** — PERFORMANCE — 5 — M — low — cost
  Why: the pack measures $5.50 vs $0.93, and lead cache reads are 70% of lead cost at 186k median context, so lead cache reads are the real cost floor; assumption: a per-task budget will steer routing and compaction.
  Done when: at least 80% of landed tasks land within their predicted token/cost budget without first-pass regression.

- **Route by predicted cheapest proof, not model size** — FEATURE — 5 — M — med — routing
  Why: local builders, Haiku default, already-true check, and test-only repair show cheap paths exist; bold bet: a tiny local oracle on the home server predicts no-lane, test-only, headless, Haiku, or full route before dispatch.
  Done when: cost per landed change drops 30% while the oracle’s route is top-3 for 80% of tasks.

- **Land trivial changes with zero model tokens** — FEATURE — 5 — M — med — microchange
  Why: the earlier question asks how many lanes are trivially small; assumption: docs/data/one-line edits are common and verify records already prove the newest trunk commit green.
  Done when: 50% of docs/data/one-line changes land from verify records with zero Claude tokens and zero review turns.

- **Keep a shared prompt-cache ledger** — PERFORMANCE — 5 — L — med — cache
  Why: reviewer cache writes are 37–41% because each lens re-writes the same diff and files; cache-shaped prompts are filed; bold bet: Sampo owns hashed prompt blocks and reuses them across roles, lenses, turns, and headless runs.
  Done when: shared-prefix cache hit rate exceeds 90% in real lanes.

- **Turn volatile content into side-channel tokens** — SECURITY — 4 — M — low — cache
  Why: Env dumps were asked for, Headroom has a cache aligner, and volatile content busts prompt-cache prefixes; replace timestamps, env dumps, raw paths, and hashes with stable tokens, then restore on demand.
  Done when: prompt-cache bust rate from volatile blocks drops by 50% in real lanes.

- **Compress thinking, not just output** — PERFORMANCE — 5 — M — low — output
  Why: builder output is 43% of builder cost, Haiku thinking is 69% of output, Sonnet thinking is 38%, and a local model once spent its whole output budget thinking with no text; terse output steering is filed.
  Done when: thinking tokens per builder turn drop 40% while first-pass rate holds.

- **Use persistent tool-state deltas as the default** — FEATURE — 5 — M — low — state
  Why: 10% of Bash calls repeat exactly, Read results average 32.6k chars, and delta outputs are filed; bold bet: every tool result becomes a persistent state object, so repeats return only deltas and unchanged proofs.
  Done when: repeated Bash/Read calls consume less than 10% of the original tool tokens in real lanes.

- **Review only where risk or cross-file evidence says so** — FEATURE — 5 — M — med — review
  Why: review rounds are 1.64, reviewer cache writes are high, and local reviews with parity sampling exist; assumption: many rounds are preventable from lens text, single-file blast radius, or existing verify records.
  Done when: review rounds per landed change drop below 1.0 while first-pass rate holds.

- **Turn every failure into an automatic guard** — FEATURE — 5 — M — low — selfheal
  Why: the user explicitly asked that every failure becomes an automation without a steer, and Sampo already has a lessons/friction loop and failure-class filer.
  Done when: a new recurring failure class automatically produces a passing guard and no duplicate user steer.

- **Run a shadow trunk for optimistic low-risk lands** — FEATURE — 4 — L — high — shadow
  Why: the earlier question asks what cost of a wrongly merged low-risk lane is acceptable; verify records and train gates make reversible speculative landing possible; wild.
  Done when: shadow-trunk lands auto-revert 100% of injected regressions before user-visible trunk.

- **Keep a token bank to buy risk** — FEATURE — 4 — M — med — bank
  Why: Sampo already has cheap local paths, effort by step, and verify records; wild: saved tokens become a budget that buys extra Claude review or higher effort only when expected quality gain exceeds token price.
  Done when: 70% of extra Claude spend is triggered by a risk or expected-value signal.

- **Let a cost critic veto expensive plans** — FEATURE — 4 — M — med — critic
  Why: bold bet: a local model on the home server reviews the plan for token waste — full Reads, repeated commands, verbose briefs, oversized context — before execution, not just code correctness; wild.
  Done when: cost-critic veto/steer reduces cost per change by 20% in real lanes.

- **Learn task topology from landed changes** — FEATURE — 4 — L — high — topology
  Why: trains merge 8 lanes with one gate, but reviewer lenses repeat the same diff and lanes repeat context; bold bet: Sampo learns when to merge, split, or lane-less-run tasks from dependency graphs; wild.
  Done when: tokens per landed change drop 20% while conflict and red rates do not rise.

Next question: Which 20% of landed changes produce 80% of token cost, so the cost critic and token bank can be tuned on the right workloads?
Next question: What measurable quality gate and revert latency should block optimistic shadow-trunk lands from becoming user-visible failures?
