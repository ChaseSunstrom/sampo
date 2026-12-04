# Brainstorm — lens: deepen: one-shot

- **Make every lane start from a machine-checked contract** — FEATURE — value 5 — effort M — risk low — category: one-shot
  Why: unifies pre-slicing the working set, AST intent locks, compiled acceptance, injected known fix-failures and the counterexample rule into one linter that blocks the lane's first model call until the contract (acceptance, allowed files, working set, rework budget) passes; today builders guess what they may do, which is what spawns fix rounds. Assumption: a contract schema already exists in briefs.
  Done when: on 10 sampled lanes, zero model tokens are spent before the contract linter passes and no first call is an exploration tool call.

- **Run review, fix, accept and close off one typed event log** — FEATURE — value 5 — effort M — risk med — category: one-shot
  Why: answers the "smallest event schema" question left open: a per-lane append-only log of {stage_start, verdict{kind,evidence}, fix_request{failure_word,files}, reverify{green}, close{derived}} lets all four stages run with no prose; today a typo in a close field (WWHY-NOT-CAUGHT) and five audit texts per accept force hand closes and re-reads.
  Done when: a lane closes with zero prose reads and zero hand closes from typos, close fields 100% derived from events.

- **Score plans against the gate's refusal classes before any model sees them** — FIX — value 4 — effort S — risk low — category: one-shot
  Why: the lead's costliest re-read loop is plan-gate retries — 3–4 rounds per M plan for the same three classes (missing confidence wording, Undo lines, rival read); making those structural fields with a local deterministic pre-check answers which chore burns the most context. A plan failing pre-check never reaches a model gate.
  Done when: plan-gate first-submission refusal rate is ~0, refusals only for genuinely-new classes in the log.

- **Give every lane a hard rework budget the scheduler enforces** — FEATURE — value 4 — effort S — risk low — category: one-shot cost
  Why: "budget round trips" grown: a lane over budget (e.g. 2 rounds) is promoted to a higher tier with a compact brief or parked with a typed reason; turns "security fixes needed 2–4 rounds" from silent drift into visible, metered events so rework-tokens stop being an afterthought.
  Done when: no lane silently exceeds N rounds and every promotion logs a typed reason plus token delta.

- **Make the second stage a local model that returns a patch, not a complaint list** — FEATURE — value 5 — effort M — risk med — category: one-shot cost
  Why: verifier-with-patch run on the free JARVIS 27B/35B: the builder returns a self-check, the local verifier emits green or a patch, one re-verify, done — no second prose review round; today 0 of ~120 lanes ran local and reviewer complaints force 2–4 fix rounds. Assumption: 27B/35B clears the review bar for non-security lanes.
  Done when: median fix rounds per lane is 1 and rework-tokens per lane fall vs the 11-21 baseline.

- **Route each gate to the cheapest model that passes its bar** — PERFORMANCE — value 5 — effort M — risk med — category: cost
  Why: answers the "cheapest model per gate" question left open: a per-task-kind map (plan pre-check, review, flake triage, log reading → local; plan author, security → Claude) makes "10x cheaper" a router setting, not a vibe; the evidence is 199%-by-Wednesday burn with cards and the local harness at 0 usage.
  Done when: weekly Claude usage drops a measured % with zero quality-gate regression.

- **Land any new ask as a replay before spending a model token** — FEATURE — value 5 — effort L — risk med — category: one-shot — wild
  Why: generalizes "detect the and-again re-ask" and "compile acceptance from past accepted lanes": before a token is spent, check past lanes for a diff that matches the intent, applies cleanly to trunk, and still passes acceptance — a re-ask is the trivial replay, and the user's repos re-ask the same fixes, so most should replay at zero cost.
  Done when: on the user's last 20 asks, ≥30% land as replays with zero model tokens.

- **Have the guard hand back the corrected command and pre-rewrite future ones** — FIX — value 4 — effort S — risk low — category: one-shot
  Why: "return the corrected command" + "false-denials into grammar vaccines" grown: each denial returns a patch to the command and the pattern is mined into a pre-flight rewrite so the model never sees the refusal; today the awk `>` -as-redirect false refusal and hand-written dodge scripts are pure round trips.
  Done when: a known false-refusal class is corrected pre-flight with zero model round trips and the false-refusal rate falls.

- **Make reboot restore lanes and the land with no lead relaunch** — FIX — value 5 — effort M — risk med — category: reliability
  Why: the 11:00 evidence — two reboots killed the land and 19 builders, and recovery needs the lead to re-read each brief from scratch; persisting a compact machine state (contract, event tail, worktree, disk ledger) makes `sampo recover` restart everything from checkpoint.
  Done when: after a reboot, `sampo recover` restores all lanes and the land within N minutes with zero lead tool calls.

- **Blame a lane only for reds in a single generated red ledger** — FIX — value 5 — effort M — risk low — category: one-shot
  Why: answers the "single source of truth for red / is select.md generated or hand-kept" question: one generated ledger of per-class status per tree; a gate must cite an entry red only in that lane's tree, and a class red in every subset tree is FLAKY-TRUNK with zero blame; today the shape cull parked 16 lanes for a class red in all trees.
  Done when: the 16-lane test_fast_equiv.Passthrough scenario re-run parks zero lanes and select.md is generated from the ledger.

- **Ship one number: the per-lane one-shot score** — FEATURE — value 4 — effort S — risk low — category: one-shot — wild
  Why: a meta-gauge = (rounds/budget)×(rework-tokens/budget)×(blame incidents) on every receipt and land summary, so "10x cheaper" tunes to a number rather than a vibe (answers the ceiling-tuning questions); every pre-check ships with a measured delta to it.
  Done when: the gauge is computed per lane and the last train's mean is lower than the previous train's.

- **Execute any user ask with safe defaults instead of asking for a command** — FEATURE — value 4 — effort M — risk med — category: one-shot — wild
  Why: the user's own words — "if I ask you to do something, you should be able to do it without me running a command" and the existing trigger-budget hook — grown: any action the guard permits is taken with safe defaults logged and one-tap undo; "run X by hand" becomes a lint error in every message Sampo prints.
  Done when: a day's lead transcript has zero "please run / you'll need to" and every ask ends in a receipt.

- **Generate the builder brief as one function of the whole state** — CLEAN — value 5 — effort M — risk low — category: one-shot
  Why: unifies pre-slicing, known-failure injection, last-accepted-plan template, compiled acceptance and the card list into one deterministic generator (ask, repo state, red ledger, failures, cards, guard grammar) → a complete brief, so a builder's first message is never "let me look around".
  Done when: on sampled lanes, no builder makes an exploration call before its first edit.

- **Turn the lead's five recurring chores into cards it calls with one token** — FEATURE — value 4 — effort M — risk low — category: one-shot cost
  Why: the pack shows 92 cards (tiny file utilities), 18 calls ever, none in 8h, and no cards for accept/triage/log-reading while the lead burns turns on five audit texts, plan re-reads, re-queuing, flake diagnosis, disk care; admit a card only when it replays its chore's output on 3 past instances.
  Done when: the lead's turn count on the five named chores drops a measured % and card calls move from 18-forever to daily.

Next question: Which lanes are "local-safe" — i.e., is there a stored per-task-kind acceptance bar we can run the free 27B/35B against (with a measured pass rate) before we trust it on review/accept without a Claude fallback?
Next question: Do we have a diff-addressable index of past accepted lanes (diff + acceptance + a trunk-applicability check) that replay-first and the brief generator can query, or is that index the actual missing piece?
