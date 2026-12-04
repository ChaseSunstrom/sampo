# Mission 1 (lean-exam): #12 Staying lean and safe, #6 Verifying anything

Self-contained prompt for a fresh `sampo run` session. Generation 1, tower aspect-12-staying-lean-a. Under gen-0: full autonomy, `sampo decide` for every choice, no outside repos, protected core gets a built candidate in a worktree plus `sampo ask ID core` at the end, never lower the guard.

## Goal
Make "lean and safe" a measured, exam-gated property: hooks stay fast, injected context stays small, and the guard (Ward) provably stays intact whenever either is cut. Exam: the `lean` kind (9 scenarios, 3 held out, run s21-013) plus new scenarios this mission adds for #6 (proof the lean claim is real, not format-only).

## Ran (evidence)
- `sampo mission --request "Capability #12 ... #6 ..."` -> pack mission-20261108-010007.pack.md (5.6k words; trim to <=2k for later rounds).
- `sampo ideas --rounds 4 --deepen 3 --falsify --crossbreed --seen-latest 6`, 7 lenses -> research/brainstorm-20261108-010024/ideas.md: 399 distinct ideas, kill tests in its last section.
- Lenses: hook latency, context size, guard integrity, proof of lean, plus the required **inversion** (how leanness fails or is abused), **sci-fi** (2030 lean harness), **self-modification**. Two lenses of its own, definitions for the pack: **lean-cheater** (a lane rewarded for low tokens/ms that must not break anything: how does it cheat?) and **starvation** (shrink the budget to 5% and see which rules break first).

## Key finding to ground first
About a third of the ideas are tagged "near T-xxxx (done)": hook bench under load, context-tax ratchet, fail-closed on timeout, cache-bust detection, hook SLO, guard canary on cuts. Step 1 is therefore not building: run each kill test below (cheap, measurable from existing hook_ms events and transcripts) and build only what survives. Nothing built twice.

## Ambition tiers (>=70% of what is built is tier 3-4; tier 1 goes to the inbox)
Tier 4 (paradigm)
- **Guard-pinned lean contract**: one ship-gate verdict joining latency (p95 budget, cold and loaded), injected tokens (per source, not bytes) and guard-intact (a refusal corpus that only grows; refusal-monotonic). Any lean cut that shrinks the corpus or a pinned guard line fails. (cross-bred: ship-gate ledger + guard-pinned cuts)
- **Shadow-race / differential replay**: each new hook build replayed on recorded real payloads against the old; fast path vs full Ward must agree on every logged command; divergence report. Standing, grows itself from real refusals.
- **Zero-resident mode**: ~200-token index plus a recall verb, one prebuilt state snapshot; measured by tokens-to-close, not bytes injected. Kill test first (recall hits per session).
Tier 3 (capability)
- Limp mode: a tiny precompiled Ward takes over when the hook budget is missed; Ward fails closed on timeout/crash/missing input, open for everything else.
- Delta-only injection with compaction-aware repair (hash blocks per session, re-inject only what the summary lost); never-truncate core with checksum sentinel.
- Context diet: ledger per turn keyed by source, cite-or-cut retirement of injections never used, run nightly as a Kalevala tower.
- Lean-cheater lane and starvation drill: adversarial proof the lean system cannot be gamed or delete its own safety.
- Detect a session on a stale Ward; guard survives compaction and `sampo update` (canary before/after).
- Ward pre-filters differential-fuzzed (padding, splitting, safe-looking leading token).
Tier 2 (build only if its kill test passes): lazy-import lint with import-time budget, per-hook ms+tokens with guard share in bench, lean line in `sampo doctor`/scorecard with two-tick rule, lean ratchet file, session-end lean receipt.
Tier 1 (inbox): matcher narrowing, spill large tool results, cap subagent returns, tier the rules file.

## Kill tests first (drop what fails)
Wasted-spawn share <5% (narrowing); block repeat share <10% (delta injection); state-tree reads <5 ms (snapshot); non-decision hook work <10 ms (spooling); first-reply context spread <5% (census); 1k logged commands, fast path vs Ward disagreements (fuzz and differential are the same experiment: merge them); hook timeouts in 90 days = 0 (per-class fail-closed); prompt prefix byte-stable between turns (cache-bust); whether compaction ever drops guard lines (pinning). Full list: last section of ideas.md.

## Build order
1. Kill tests as one script; record results with `sampo decide`.
2. Differential replay + guard corpus (the safety floor) before any cut.
3. Lean contract gate wired into `sampo ship` / `sampo check`.
4. Context ledger + delta injection + diet receipts, each gated by the contract.
5. Limp mode and Ward fail-closed (protected core: worktree candidate, `sampo ask ID core` at the end).
6. Lean-cheater and starvation drills as exam scenarios. Do not author them yourself: the `lean` scenarios (a planted bloated hook, padded context, a cut that deletes a guard line; hidden key = the gate must refuse) come from the exam generator, a separate tool-less child that never sees the code, with hidden answer keys and a held-out third read only to grade done. This mission supplies only the scenario kinds and the lens definitions.
Each capability is done only with: tests first, its exam scenarios passing (held-out included), MASTER.md, README where it belongs, CHANGELOG, a site page if user-facing, a pane/status surface if it has state, and working on every surface it belongs on (Claude Code, `fm code`, other agents, Desktop).

## Inversion / safety constraints
Leanness must never delete guard assertions; bypass mode must not outlive a session (dead-man switch only if it has ever happened); the lean system must be unable to trim the Ward. A check that measures format instead of substance is a bug: measure tokens-to-close and user-felt latency from transcript timestamps, signals Sampo did not author.

## #6 Verifying
Every lean claim ships labelled unproven unless backed by a replay, bench or exam scenario. Verify docs against code for each new gate.

## Done when
`lean` held-out scenarios pass, the new lean scenarios pass, the completeness sweep is clean, and `gen-1/critique-lean-exam.md` is written: what in this mission or the Seed was too timid or wrong, with proposed rewrites.
