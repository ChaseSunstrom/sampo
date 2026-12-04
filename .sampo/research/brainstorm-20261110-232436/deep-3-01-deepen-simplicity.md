# Brainstorm — lens: deepen: simplicity

- **Make every completion one verified receipt** — FIX — value 5 — effort M — risk low — category: proof
  Why: 54 steers trace to “fixed” without checking the real thing; T-4157 shows the gap is exists/used/effective, not another detector.
  Done when: a 10-task replay of `sampo close` produces zero unverified closes because each close requires one goal/command/result line.
- **Run one pre-reply probe before claims and actions** — FEATURE — value 5 — effort M — risk med — category: thinking
  Why: 97% of long-session messages had what Sampo needed already; the user wants cheap thinking that stops repeats before they are typed.
  Done when: a 20-task replay catches at least 3 would-be repeats while every claim logs exactly one local probe.
- **Keep all standing preferences and machine names in one steer file** — FIX — value 5 — effort M — risk med — category: memory
  Why: Standing preferences are missed, steer hooks miss 56% mid-turn, and nouns like “the box” need stable names.
  Done when: a queued_command steer updates `steers.md` before the next reply and `sampo next` cites the preference and “the box” without re-statement.
- **Make the whole loop one command with one-line answers** — CLEAN — value 4 — effort M — risk low — category: surface
  Why: The user should not prompt, wait, or check; the Board, status verbs, and cost dashboards all multiply surfaces.
  Done when: `sampo next` is the only required surface and its output passes a ≤5-line test: doing, next, wrong, cost, blocked.
- **Put local model work on one measurable lane** — FEATURE — value 5 — effort L — risk med — category: local
  Why: The user wants local models doing real queue work in every session and measured against Claude, not just scaffolds.
  Done when: `sampo local --task` on one held-out S/M task writes one line with model, cost, pass/fail, and delta vs Claude on the same task.
- **Show one sentence, not the guard stack** — FIX — value 4 — effort M — risk med — category: error
  Why: T-4164 shows 106 self-matching refusal lines, T-4162 counts parse gaps as risk, and T-4163 nags while the gate is still running.
  Done when: a guard failure emits exactly one user sentence naming what, why, and next, and a test rejects stack traces or repeated guard lines.
- **Prove every machine with the same one-line receipt** — FEATURE — value 4 — effort M — risk med — category: remote
  Why: Earlier brainstorms asked whether automatic checks run on JARVIS; the box already fixed bugs this machine had to ask about.
  Done when: JARVIS runs the same `sampo proof` command and a test confirms goal/command/result/alias schema matches.
- **Make the morning report one verified sentence** — FIX — value 4 — effort S — risk low — category: morning
  Why: Earlier brainstorms asked what the user would notice if the morning card lied; a card full of claims is the same “fixed” problem.
  Done when: an injected broken task makes the morning line say wrong with one reason, generated only from receipts, so no unverified “done” appears.
- **Apply one rule to repeated asks** — FIX — value 4 — effort S — risk low — category: asks
  Why: Earlier brainstorms asked whether a re-ask means “missed” or “checking progress”; a simple rule avoids a new classifier.
  Done when: a replay of 20 repeats classifies first repeat as one-line status and a “still/broken” repeat as a miss that triggers the receipt.
- **Reduce the Board to three panels and hide machinery** — CLEAN — value 3 — effort M — risk low — category: surface
  Why: Nine numbered panels bury the only state a human needs; T-0795 asks for close-out legibility.
  Done when: the web Board renders only Running, Next, Wrong at top level, with the nine panels hidden in detail view and no horizontal scroll.
- **Make docs and research one screen of proof** — CLEAN — value 3 — effort L — risk low — category: docs
  Why: The README is a museum and `.sampo/research/` has 2836 files; T-1331 and T-1382 show brainstorms are valuable but unreadable.
  Done when: README is ≤60 lines with install, one example, and one verified receipt, and `sampo research` emits ≤3 evidence-linked pages with older files archived.
- **Make the whole system reducible to one hook and one file** — FEATURE — value 5 — effort L — risk high — category: wild
  Why: wild — “Sampo is just a git hook and a file” is the strongest test: if the state file is source, commands, Board, and receipts regenerate from it.
  Done when: a fresh repo with one hook and one state file passes core suite and boundary tests for zero, empty, secret-like, sibling inputs.
- **Let Sampo infer the next action without verbs** — FEATURE — value 5 — effort L — risk high — category: wild
  Why: wild — The user repeatedly asked for idle work, unshipped shipping, stale re-checks, and “I shouldn't even need to send this message.”
  Done when: a 24 h unattended run starts idle lanes, ships unshipped work, and re-checks stale blocks with zero user verbs, logging each inferred action and receipt.
- **Make forgetting a tested, first-class operation** — FEATURE — value 4 — effort M — risk med — category: wild
  Why: wild — Session length should not degrade work; 2836 research files and long transcripts can bloat context while standing steers must survive.
  Done when: after 10 sessions, non-standing research state stays under a token cap, old items drop by policy, and standing steers/receipts remain unchanged.

Next question: What single state-file schema lets receipts, steers, local results, and remote proofs share one source without a new service?
Next question: What is the cheapest held-out S/M task harness that measures local vs Claude every session as one pass/fail, cost, and latency number?
