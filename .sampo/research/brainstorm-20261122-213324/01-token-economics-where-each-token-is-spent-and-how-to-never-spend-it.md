# Brainstorm — lens: token economics: where each token is spent and how to never spend it

- **Price every token by role, prefix, and tool receipt** — FEATURE — 5 — M — low — cost ledger
  Why: measured lead cache reads are 70% of lead cost and lead is $2.06 per landed change, making lead cache reads the likely real cost floor; no ledger isolates prefix, tool, or turn spend.
  Done when: every request has a durable ledger row with role, lane, model, token class, prefix hash, and $ estimate, and `sampo cost` reports per landed change within 5% of transcript totals.

- **Freeze a byte-identical trunk prefix for every lane** — PERFORMANCE — 5 — M — low — cache prefix
  Why: reviewer cache writes are 37–41% and Haiku writes 24% because repeated diff/files enter prompts; cache-shaped prompts are filed but not enforced.
  Done when: two lanes on the same trunk commit share the first 64k prompt bytes and p90 cache-write tokens per lane drop at least 50% on real lanes.

- **Run the lead as a stateless 25k-token orchestrator** — PERFORMANCE — 5 — L — med — lead context
  Why: lead context is 186k median and 265k p90, and lead cache reads dominate cost; a lead budget alone may not stop long-session reads.
  Done when: the real-lane ledger shows no lead call over 30k tokens and first-pass rate stays within 3 points.

- **Deny duplicate tool calls with zero-cost receipts** — PERFORMANCE — 4 — S — low — turn economy
  Why: 10% of Haiku Bash calls repeat an earlier command exactly, and repeated Reads still create turns and output tokens even when unchanged.
  Done when: PreToolUse intercepts an exact repeated Bash/Read in a session and returns a one-line receipt with no tool-output tokens.

- **Cache review verdicts by diff, tests, and lens hash** — PERFORMANCE — 5 — M — low — review cost
  Why: reviewers spend 33–44% of cost on output and re-write the same diff/files; a verdict cache exists but may not cover changed-but-equivalent states.
  Done when: an unchanged diff/lens hash returns the cached verdict with zero model tokens, and changed diffs only pay for the delta.

- **Require schema-only final reports from builders and reviewers** — PERFORMANCE — 4 — S — low — output tokens
  Why: Haiku output is 43% of builder cost with thinking 69% of output; prose reports and explanations are expensive and often unnecessary.
  Done when: real-lane reports show p90 builder/reviewer final messages under 300 tokens and output cost share down at least 20% with no first-pass regression.

- **Route by token price, not by agent role** — PERFORMANCE — 5 — M — med — routing
  Why: the standing goal is 10x cheaper; local builders and Haiku-default asks show the cheapest available engine should do most low-risk steps.
  Done when: at least 60% of low-risk builder turns run on local/Haiku, and first-pass rate is within 5 points of Claude.

- **Land trivial green changes without a model turn** — FEATURE — 5 — M — med — micro land
  Why: assumption: docs/data/one-line edits are a meaningful share of landed lanes; the user asked to ship from verify records and deterministic gates can prove them.
  Done when: a data/docs/one-line change with green repo-shape and test_docs lands with zero Claude tokens and zero reviewer turns.

- **Make every landed change carry a cost proof certificate** — FEATURE — 5 — M — low — accountability
  Why: the 10x target is measurable but currently not enforced; per-change cost should be a gate, not a dashboard.
  Done when: each lane stores a token ledger summary and the train gate refuses a change whose cost exceeds the agreed 10x baseline without explicit user override.

- **Use a shadow token market to price expensive actions** — FEATURE — 4 — L — high — token market
  Why: wild — models currently have no local price signal for context, tool calls, and retries, so they cannot trade cheap actions against expensive ones.
  Done when: a shadow ledger prices each action and PreToolUse can deny/rewrite over-budget calls, reducing expensive calls by at least 20% in shadow mode.

- **Distill briefs with a local model into cheaper task contracts** — FEATURE — 4 — L — med — prompt distill
  Why: wild — briefs are 8k chars plus 3k tokens; a local model on the home server could compress repo state into the minimum contract needed.
  Done when: local distiller briefs are at least 30% smaller and first-pass rate remains within 3 points of baseline briefs.

- **Speculatively prepare deterministic verify records for trivial patches** — FEATURE — 3 — M — med — spec land
  Why: wild — cheap deterministic edits, formatting, and test runs can pre-build green verify records before a model is asked to explain or implement.
  Done when: at least 10% of eligible trivial changes land from speculative records with zero model tokens and no quality gate regression.

- **Turn cost regressions into self-improvement lessons** — FEATURE — 3 — M — low — cost learning
  Why: the self-improvement loop files failures but not token spend; lessons should include what made a lane expensive and what rule prevents it.
  Done when: the nightly loop files a token-regression class for any lane over threshold and at least one accepted rule lowers the following week’s cost per landed change.

Next question: Which exact prompt sections are still changing between lanes on the same trunk, and which can be canonicalized into the frozen prefix?
Next question: Which tool results remain in context long enough to become cache-read cost, and what rule should expire them?
