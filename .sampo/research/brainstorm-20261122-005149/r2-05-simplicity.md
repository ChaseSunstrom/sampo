# Brainstorm — lens: simplicity

Lens: simplicity. The user's deepest push is "no tool calls, incredibly fast and cheap" plus "why isn't there a faster way?" — the need is fewer moving parts, not more automation surface. Most round‑1 ideas added features (daemons, markets, duels). Simplicity says: delete, collapse, and make the happy path the only path. Evidence: ~180k context re-reads per lead turn, 75 general-purpose agents/day, 13 untyped Opus stages, 92 card requests, 40+ deferred tasks, and a card pile that kept growing.

- **Cut subagent context to a typed one-line brief** (FIX) — value 5 — effort M — risk low — category: simplicity/perf
  Why: 180k re-read per lead turn; the startup-line, short-views and resume-brief ideas prove the pattern but are separate features. Collapse them into one brief contract (task, lane, next, ≤1k tokens) enforced by the spawn chokepoint.
  Done when: `sampo run` logs every subagent spawn ≤1k tokens of pre-context and `samo doctor` fails a breach.

- **Delete the card layer that never fired; keep three verbs** (CLEAN) — value 5 — effort M — risk med — category: simplicity
  Why: The card pile ballooned (92 requests, 36 audit cards, 40+ ideas) while uptake is unproven — exactly what the standing "no idea killed for ambition" rule now lets prune by evidence. Keep `find`, `run`, `undo`; drop ranker, market, league, WASM, tournament.
  Done when: `samo ls cards` lists ≤3 verbs and a 30‑day no‑call deletion audit is the only retirement path.

- **One autonomy dial, not per-stage toggles** (CLEAN) — value 4 — effort S — risk low — category: simplicity
  Why: Risk-scaled ceremony and per-stage model/maxTurns each add knobs. One `--autonomy 0-5` maps to a fixed set of typed, capped stages; risk is inferred, not configured.
  Done when: a new project runs on the dial alone with zero per-stage flags.

- **Speculative pipeline with two-phase apply** (FEATURE) — value 4 — effort L — risk high — category: simplicity/perf
  Why: "Incredibly fast" — overlap review/fix/land rather than serializing, and only pay for the binding verdict. Simplicity here is fewer *waiting* turns, not fewer features.
  Done when: a green low-risk task lands with wall‑time <2× its serial baseline and no orphaned speculative branch.

- **Fresh-context lead per phase with a verified handoff receipt** (FEATURE) — value 4 — effort M — risk med — category: simplicity
  Why: Compaction and the 180k re-read are the cost floor. A phase ends by writing one receipt; the next phase starts cold from it. This is the "do less" approach to the same goal.
  Done when: a full task completes across ≥3 phase boundaries with zero context re-read >1k tokens.

- **`samo why` replaces every error taxonomy** (CLEAN) — value 4 — effort M — risk low — category: simplicity/UX
  Why: The user keeps hitting opaque refusals (no-scope, lease, guard, gate). One verb that names the block and the single next step, everywhere, beats N taxonomies.
  Done when: any refusal from guard/lease/gate/`check --lock` prints one line + one next action, verified by a replay test.

- **Evidence is free when already green at this tree** (FIX) — value 4 — effort S — risk low — category: perf
  Why: 81 of 485 evidence calls re-ran an identical test. Making "same tree + green" a free evidence source is a deletion, not a feature.
  Done when: a re-run at an unchanged tree logs 0 test invocations and is counted as evidence.

- **Self-healing trunk red: auto-file + bisect culprit lane** (FIX) — value 4 — effort M — risk med — category: reliability
  Why: The user is blocked on `test_kalevala_landed` red. The lead shouldn't be the one to notice, bisect, and file. Detect, bisect, name the lane, file a fix task — no lead turn.
  Done when: an injected red trunk auto-files a task naming the culprit lane within one poll cycle.

- **Compact state that survives compaction** (FIX) — value 5 — effort M — risk med — category: simplicity/reliability
  Why: If the loop is headless and the lead is an exception terminal, the *only* state the lead needs is small enough to never re-read. One ≤2k-token snapshot is the whole lead context.
  Done when: the lead can resume any run from one file under 2k tokens with no tool call.

- **One headless orchestrator; lead = exception inbox** (FEATURE) — value 5 — effort L — risk high — category: architecture
  Why: The mission's literal goal. Every chore (plan, brief, launch, review, fix, accept, land, close, brainstorm) is an event on a bus; the lead only surfaces a user question, security call, or 3‑strike block. This is the big bet that makes everything else deletable.
  Done when: a full task runs end-to-end with the lead's tool-call count = 0 and only exceptions reaching it.

- **A "no-lead" drill: forbid lead tool calls and fail loudly** (wild) — value 5 — effort M — risk med — category: test/simplicity
  Why: The only way to *prove* zero-touch is a conformance run that physically disables the lead's tools and asserts the pipeline still lands. Turns the user's ask into a regression gate instead of a claim.
  Done when: a CI job runs a task with lead tools disabled, lands it, and fails on any attempted call.

- **Speculatively retire the card feature per harness** (wild) — value 3 — effort S — risk med — category: simplicity
  Why: "Do less" — if a harness (codex, gemini, opencode) has not called a card in 30 days, delete its card code path entirely. Simplicity is per-surface deletion, not a global toggle.
  Done when: `samo doctor` lists a per-harness card path and it is removed after the 30‑day window.

- **One `--budget` number, not a ladder** (CLEAN) — value 3 — effort S — risk low — category: simplicity
  Why: The cost engine, pace, degrade rules and per-category caps are four knobs doing one job. One number; Sampo derives the tier, model and ceremony from it.
  Done when: a run is configured with a single `--budget N` and the Board shows live burn against it.

- **Time-machine replay, branchable at any decision** (wild) — value 4 — effort L — risk high — category: observability
  Why: Simplicity of *trust*: instead of a black-box headless daemon, the user can scrub a finished run and fork at any decision. Makes "I didn't watch it" safe, which is what the user actually needs to let go.
  Done when: a finished run can be replayed and forked at a chosen decision with divergent outcomes shown side-by-side.

- **The lead is a spectator, not a driver** (wild) — value 4 — effort M — risk med — category: UX
  Why: Flip the UI: no controls, no queue, no launch buttons — a live instrument (the Kirjokansi/forge look) that *shows* the pipeline running and only interrupts for exceptions. The Board becomes a watch, not a workbench, matching "you don't prompt, wait or check."
  Done when: a user can watch a full run to completion in the web UI with zero clicks, and the only interactive element is the exception inbox.

Next question: what is the concrete token budget (≤2k?) for the one compact lead snapshot, and which three fields must survive any run?
Next question: after collapsing to three card verbs, which single metric (offer→call→saved over N tasks) decides a card's keep/delete, and what N makes it trustworthy?
