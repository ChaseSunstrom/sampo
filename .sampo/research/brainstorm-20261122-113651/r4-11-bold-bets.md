# Brainstorm — lens: bold bets

- **Batch all hook state notes into one local inference pass** — PERFORMANCE — value 5 — effort M — risk med — category: hook latency
  Why: 368 slow PreToolUse hooks, 1.2 s state mean, 73 skipped card notes; JARVIS is free.
  Done when: under load, card-note p95 < 50 ms and no per-hook model call remains.

- **Route every paid model call through a local data-minimization vault** — SECURITY — value 5 — effort M — risk med — category: privacy
  Why: Claude is at 59% weekly and projected 199%; local models are free and unlimited.
  Done when: egress audit shows zero paid calls carry unredacted repo paths, secrets, or transcript context beyond patch and invariants.

- **Review as isolated jurors, not transcript readers** — PERFORMANCE — value 5 — effort M — risk high — category: review
  Why: review rounds and 180k context re-reads spend tokens; jurors need only diff, invariants, acceptance.
  Done when: three isolated jurors match full-transcript verdicts with ≤20% tokens on 10 historical lanes.

- **Compile acceptance from the repo’s past accepted lanes** — FEATURE — value 5 — effort L — risk high — category: one-shot
  Why: plan-gate gets 3-4 refusals for missing confidence wording, Undo lines, rival read; assumption: accepted lanes teach the schema.
  Done when: pre-filled plans pass the first gate ≥70% for 20 historical plans.

- **Distill every landed lane into a parametric capability, not just a card** — FEATURE — value 5 — effort L — risk med — category: capability
  Why: 92 cards saw 18 calls, while landed lanes are already proven solutions to repeated chores.
  Done when: a repeat task kind lands with zero Claude tokens by replaying a parameterized prior lane.

- **Let a local proof-search planner run before any Claude call** — PERFORMANCE — value 4 — effort M — risk med — category: routing
  Why: lead spends most turns on chores; local models are unlimited; first-try is the goal.
  Done when: ≥30% of chore turns close via local cards/commands with no Claude tokens.

- **Keep a value ledger from user ask to landed outcome** — FEATURE — value 4 — effort M — risk low — category: accounting
  Why: “cheap” is still a vibe; scheduler needs value, not just cost, to shed low-value work.
  Done when: every close shows ask, tokens, wall clock, rework, and landed value, and chores rank by value/cost.

- **Pay local adversaries to break every acceptance claim** — SECURITY — value 4 — effort M — risk med — category: safety
  Why: security fixes needed 2-4 rounds; quality is never traded; false passes are costly.
  Done when: planted regressions cannot close while a bounty is open, and bounties retire only after N clean local attacks.

- **Plan across the whole estate as one mission graph** — FEATURE — value 4 — effort L — risk med — category: estate
  Why: the user asked for all repos/projects; conflicts, evidence, and machines are currently per-repo.
  Done when: a multi-repo task leases shared files, reuses one evidence cache, and lands one receipt.

- **Make docs a live conformance suite** — FEATURE — value 3 — effort M — risk low — category: docs
  Why: docs/developer experience are thin; MASTER.md, AGENTS.md, and card menus drift from capabilities.
  Done when: docs are generated from live conformance tests and stale or unproven claims fail CI.

- **Anchor every model claim to a local witness chain** — SECURITY — value 4 — effort M — risk med — category: trust
  Why: wild; prose reports typo into hand close, false passes exist, and model output is untrusted.
  Done when: no verdict closes unless every claim resolves to a local file hash or test result.

- **Run the next 24h as a local shadow estate before paid calls** — PERFORMANCE — value 4 — effort L — risk high — category: speculation
  Why: wild; gate took 153 min, usage is projected 199%, and local models are free.
  Done when: shadow forecast names top blockers and executing them cuts wall-clock ≥30%.

- **Give Sampo a scoped self-improvement mandate under invariants** — FEATURE — value 5 — effort L — risk high — category: autonomy
  Why: wild; user wants improvements across all repos without running commands; self-modification needs guardrails.
  Done when: Sampo files, lands, and replays a pipeline change, auto-rolling back on any invariant regression.

Next question: What hard per-run and per-day token ceiling will the user set, so the value ledger and shadow estate can be tuned to a number?
Next question: Which single chore should first run as isolated jurors, so we can measure token and first-try lift before rolling it out?
