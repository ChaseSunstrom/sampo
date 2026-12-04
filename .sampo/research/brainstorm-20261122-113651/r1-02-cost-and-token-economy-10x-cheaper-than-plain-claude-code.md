# Brainstorm — lens: cost and token economy: 10x cheaper than plain Claude Code

- **Pre-flight the plan-gate so the first submission passes** — FIX — value 5 — effort S — risk low — category: one-shot
  Why: the pack logs 3-4 refused plan-gate rounds per M plan, all for missing confidence wording, Undo lines, rival read — boilerplate an Opus turn re-writes each time. A deterministic wrapper appends those sections and pre-fetches the rival lane before the Opus turn, so round one passes.
  Done when: a fresh M plan clears the gate on its first submission with zero retry turns.

- **Order the lead's context for a cache-hit prefix** — PERFORMANCE — value 5 — effort M — risk med — category: token-economy
  Why: the lead re-reads a ~180k context every turn. If the stable 90% (brief, acceptance, standing steers, cards) is a byte-frozen prefix and only the event tail moves, each turn becomes a 0.1x cache read — near the 10x by itself. Assumption: the endpoint supports prompt-cache control.
  Done when: a turn over a stable context reports cache-read share ≥ 80% and a 5-10x lower per-turn token cost.

- **Let a free local model draft the whole lane; Claude reviews only the diff** — FEATURE — value 5 — effort L — risk med — category: wild
  Why: wild — the build is the costliest part and 0 of ~120 lanes ran on a local model. A free Qwen lane generates code+tests during idle; Claude pays one review turn on the delta, not a full build. That is the 10x mechanism.
  Done when: a standard S task lands with Claude spend ≤ one review turn, measured against a same-task full-Claude run.

- **Route the five accept audits to local and collapse them to one verdict** — FEATURE — value 4 — effort M — risk low — category: token-economy
  Why: five audit texts per accept is a 5x multiplier, and most are mechanical (style, obvious bugs, diff sanity). Send the mechanical reads to free local models and fold into one structured verdict; Claude keeps only the judgment call.
  Done when: an accept spends ≤ one local-audit batch plus one Claude verdict instead of five Claude texts.

- **Diet every tool result before it reaches a model** — PERFORMANCE — value 4 — effort S — risk low — category: token-economy
  Why: Read/Grep/Glob results are 5-20x the tokens a model needs (whitespace, boilerplate, out-of-scope files). A deterministic truncator strips the noise and returns a fetch handle for the full text, shrinking every tool call's input across all models and harnesses. Assumption: the 5-20x is an estimate to be measured.
  Done when: a 500-line file read enters the model as ≤ 150 relevant lines, with the full text fetchable.

- **Build the 10x proof rig: dual-run CC and Sampo on one task** — FEATURE — value 5 — effort M — risk low — category: wild
  Why: wild — the user says "10x cheaper than CC" but the pack has no baseline ("No Claude-model benchmarks"). A standing rig runs the same task in plain Claude Code and in Sampo, meters tokens both ways, and publishes the ratio per task kind as the KPI every other cost idea tunes against.
  Done when: the Board shows a live Sampo/CC token ratio per task kind, green when ≤ 0.1x.

- **Always retry one tier cheaper** — FEATURE — value 4 — effort M — risk low — category: one-shot
  Why: the 2-4 security fix rounds and plan-gate retries re-run the expensive model for a known, named defect. A retry for a known-format or named defect routes to the cheapest tier (or a deterministic path) that can fix it — the re-work is the waste.
  Done when: a retry on a named defect spends no more model tokens than one cheap-tier turn.

- **Enforce a per-turn cache-hit SLO** — FEATURE — value 3 — effort S — risk low — category: token-economy
  Why: turns the cache idea into a check. Every lead turn reports its cache-hit share; a turn that forces a large context rewrite without a cache hit is flagged and auto-filed. Makes 10x a per-turn guard, not a vibe.
  Done when: a turn that drops below the SLO is flagged in the ledger with the offending context block named.

- **Pre-slice the builder's working set into the brief** — FEATURE — value 3 — effort S — risk low — category: one-shot
  Why: builders burn tokens on discovery Read/Grep before they edit. If the brief carries the exact file slices plus the relevant cards, the builder's first action is edit, not read — the discovery round-trips (each a token cost) vanish. Assumption: discovery reads are a real share of a lane's tokens.
  Done when: a builder lane makes zero Read/Grep discovery calls before its first edit.

- **Validate close fields deterministically before submission** — FIX — value 3 — effort S — risk low — category: one-shot
  Why: a typo in a close field (WWHY-NOT-CAUGHT) falls to a hand close, costing human attention plus a Claude re-turn. A schema check on every accept/close field before it ships catches the typo for free.
  Done when: a malformed close field is rejected by a deterministic check and never reaches a hand close.

- **Track rework-tokens, not just total tokens** — FEATURE — value 3 — effort S — risk low — category: one-shot
  Why: the "one shot" desire = minimize round-2+ tokens. The real metric is the rework token rate per task kind (tokens spent after the first attempt), targeted to near zero. Raw totals hide whether a run is one-shot or thrashing.
  Done when: each task kind reports a rework-token % and the loop is graded on it trending to ~0.

- **Time-travel a finished run to show the dollars over-spent** — FEATURE — value 3 — effort M — risk low — category: wild
  Why: wild — after any run, replay its routing with the cheapest viable tier and show the exact $ a cheaper path would have saved; auto-file a task if over-spend beats a threshold. Makes over-spend concrete and self-reporting.
  Done when: a finished run prints a "spent X, could have spent Y" line and files a task when X/Y > 1.3.

Answering the left questions my lens can:
- The per-run/per-day ceiling should be **derived, not flat**: measured CC baseline per task kind (from the rig) ÷ 10, so the scheduler sheds against a real number.
- The single costliest lead chore is the **plan-gate retry** — 3-4 full Opus turns re-reading the whole plan per M plan — ahead of the 5-audit accept.

Next question: Do the session logs already record per-turn tokens plus model ID per call (a cost ledger we can mine), or is building that ledger itself the first task, since every cost idea above needs it to prove the saving?
Next question: Does the lead's model endpoint actually expose prompt-cache control and can we reorder context assembly to put the stable 90% first, or does the harness own the context order — which would cap how much the cache-stable idea can save?
