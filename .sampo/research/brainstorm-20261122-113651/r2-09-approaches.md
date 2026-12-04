# Brainstorm — lens: approaches

Reading the pack through **approaches**: every distinct way to solve the stated goals (10× cheaper, faster, one-shot, no breakage, general), each with its trade-off. The lead is drowning in *chores* (review, audits, plan retries, re-queueing, flake diagnosis), so the core approach question is **who does the chore and at what cost**. Most ideas above attack the lead's context or the pipeline graph; the gaps are the *solve-mechanism* choices nobody has enumerated as alternatives.

- **Replace the 5 prose accept-audits with one typed verdict + machine patch** — FEATURE — value 5 — effort M — risk low — category: cost/one-shot
  Why: evidence — "five audit texts per accept", "reports with a typo in a close field (WWHY-NOT-CAUGHT) fall to a hand close". The approach: don't make Claude *write* the audit; make it *judge* against a schema, emit a structured verdict, and let a deterministic step assemble the close fields. Trade-off: needs a schema per audit type; less flexible than prose.
  Done when: an accept needs zero prose from the lead and a typo'd close field is auto-rejected+fixed by the validator, not a hand close.

- **Pre-flight the plan-gate locally before any model gate** — FEATURE — value 5 — effort S — risk low — category: one-shot
  Why: evidence — "3–4 refused rounds per M plan: missing confidence wording, Undo lines, rival read". The approach: run a cheap deterministic pre-check (local model or a card) that fills the missing wording/Undo/rival fields so the first Claude submission passes. Trade-off: must not over-fill fields the gate legitimately should reject; risk of encoding gate bias.
  Done when: plan-gate refusals drop from 3–4 per plan to ≤1, with the pre-check catching the same failures a cold reviewer names.

- **Deterministic flake classifier: replay-in-isolation before blaming lanes** — FIX — value 4 — effort M — risk med — category: breakage
  Why: evidence — "one flaky class parked 16 lanes", "shape cull blamed all 16 lanes for a class red in every subset tree". The approach: instead of blaming the lane, replay the red class in a hermetic single-checkout sandbox; if green there, it's environment and no lane is at fault. Trade-off: extra sandbox build time; needs a flake policy (N-run floor).
  Done when: a class red in every subset tree is classified as flake/environment and parks zero lanes.

- **AST-parsed guard verdict, not regex over raw command** — FIX — value 4 — effort M — risk med — category: security
  Why: evidence — "Bash guard reads > inside a single-quoted awk program as a redirect into Sampo state: awk '{if ($2>m)m=$2}' was refused". The approach: parse command intent as an AST (respecting quotes) before deciding read/write; keep the confinement rule but key it on parsed intent + verified cwd, not a payload substring. Trade-off: a parser is more code and its own attack surface; must handle every shell.
  Done when: `awk '{if ($2>m)m=$2}'` is allowed as a pure read and a real `> state/m` is still refused.

- **Do less: age-out and re-baseline parked lanes instead of re-queuing** — CLEAN — value 4 — effort S — risk low — category: speed
  Why: evidence — "re-queuing parked lanes", "60 merged lanes left open (10 GB of worktrees)", "disk fell to 2.6 GB". The approach: stop the lead hand-re-queueing; let parked lanes age out past a threshold, release their worktree, and re-baseline fresh on the next train. Trade-off: loses in-flight partial work; needs the durable launch receipt to know what was done.
  Done when: a lane parked >2h is auto-released (worktree freed) and re-baselined with no lead turn.

- **Reuse the free JARVIS local models as the whole deterministic-check cache layer** — PERFORMANCE — value 5 — effort M — risk med — category: cost
  Why: evidence — "JARVIS Qwen 27B/35B free and unlimited; 0 of ~120 lanes ran on a local model". The approach: route every deterministic chore (flake replay, shape canaries, close-field validation, gate pre-checks, card generation) to local; Claude is spent only on genuine judgment (risk-gate, final review). Trade-off: local models may not pass some bars; needs a per-gate acceptance table.
  Done when: a full task's deterministic stages run on JARVIS with zero Claude calls and the verdict matches the Claude arm on the same task.

- **Unconventional: the "state token" as the only shared context** — FEATURE — value 4 — effort L — risk high — category: one-shot/simplicity
  Why: evidence — "lead spends most turns on chores", "180k re-read". The approach: collapse lead/builder/reviewer shared state into one small typed token; every agent reads/writes only that token + its own diff. No prose hand-offs. Trade-off: big rewrite of every hand-off; token must carry enough to be useful or it just shifts cost.
  Done when: a builder launches with only the state token + diff (no 180k brief) and lands correct on the same task.

- **Two-phase land: shadow clone run, then real merge, with 24h veto** — FEATURE — value 4 — effort M — risk med — category: breakage
  Why: evidence — "WIP merge committed conflict markers into cli.py: SyntaxError turned 77 test classes red"; "land restarts drop queued closes". The approach: phase 1 merges the whole train on a throwaway clone and runs the gate; only a green shadow phase commits to trunk, and every apply gets a 24h veto/rollback window. Trade-off: doubles merge time per train; needs the shadow clone to be cheap.
  Done when: a train containing a conflict-marker commit never reaches trunk; the shadow reds and the culprit lane is named.

- **Serialize hot lanes on shared modules, parallelize only disjoint ones** — CLEAN — value 4 — effort M — risk low — category: speed/conflict
  Why: evidence — "11+ lanes parked on conflicts in a few giant shared modules (cli.py 12k lines, train.py, lanes.py, core.py)". The approach: stop racing 11 lanes on the same file; detect co-change hot files at plan time and schedule them on a single ownership lane, parallelizing only file-disjoint work. Trade-off: reduces parallelism and throughput; needs the co-change graph.
  Done when: zero conflict parks on the giant shared modules in a week of runs.

- **Do less: make "run X by hand" a lint error in every message Sampo prints** — CLEAN — value 3 — effort S — risk low — category: one-shot
  Why: evidence — "if I ask you to do something, you should be able to do it without me running a command". The approach: instead of building every missing command, make the *telling the user to run something* a failure; the pipeline must find the card, hook or auto-path that already does it (or file the gap). Trade-off: may over-automate things the user genuinely wants to do by hand.
  Done when: no Sampo message contains an imperative to the user to run a command; each such line auto-files a gap card request.

- **wild — a "cost duelist" that must beat the hand baseline on every chore edge** — FEATURE — value 4 — effort M — risk med — category: cost/proof
  Why: evidence — "59% of weekly limit, projected 199% by Wednesday". The approach: for each chore, run two arms on the same input (e.g. Claude prose audit vs local-model typed verdict vs card) and keep whichever is provably cheaper *and* passes; retire the loser. Makes "10× cheaper" a measured per-edge fact, not a vibe. Trade-off: nightly compute; must guard against metric gaming.
  Done when: the Board shows per-chore measured cost for the winner vs the hand baseline, and a retiring arm was replaced by a cheaper passing one.

- **wild — record the lead's current tool calls as a replayable pipeline spec, then replay it headless** — FEATURE — value 5 — effort M — risk med — category: one-shot/no-lead
  Why: evidence — the lead's chores are *known and repeated* (review rounds, audits, re-queueing). The approach: stop designing the pipeline from scratch; instrument the lead, capture its real chore loop as a recorded spec, and run that spec headless (local models where possible) with the lead only as an exception terminal. Trade-off: captures the lead's *current* inefficiencies too; needs a way to detect and drop wasted calls in the recording.
  Done when: a full task's lead chore loop runs unattended from the recorded spec with the lead's tool calls forbidden, and lands green.

- **wild — "one key" mode: one keystroke does the whole day** — FEATURE — value 4 — effort L — risk high — category: delight/simplicity
  Why: evidence — the user keeps asking for full autonomy ("without me running a command", "as much as automated as possible"). The approach: a single trigger that queues the day's backlog, runs it through the compiled pipeline on local models, and returns a one-line receipt with the only human-only exception flagged. Everything else is hands-off. Trade-off: high blast radius; needs the dead-man's switch, veto window and budget cap first.
  Done when: pressing the key takes a backlog from queued to landed with the user touching nothing except the single flagged exception, within the cost budget.

Next question: which single chore in the lead's loop (reading reports, launching reviewers, accepting, polling lands) accounts for the most *tokens* (not just tool-call count), so the first zero-Claude path targets the true cost?
Next question: for the cost duelist and the local-model cache layer, do we already have a per-gate acceptance table (cheapest model that passes each gate per task kind), or is the tier choice still a guess the duelist must discover from scratch?
