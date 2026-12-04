# Brainstorm — lens: simplicity

- **Make `sampo run --auto` the only lead path** — FEATURE — value 5 — effort M — risk med — category: simplicity
  Why: the request wants "no tool calls, incredibly fast." `sampo run` already works headless (`claude -p` workers, --parallel, --max-usd) and never wakes the lead. Collapsing "launch builders, review, fix, accept, land, close, trunk-fix, brainstorm" into one verb hides 10 chore classes behind one command; the lead literally types one line.
  Done when: a single `sampo run --auto` on a seeded queue ends with closed tasks and a landed merge, and the lead transcript contains zero tool calls.

- **One autonomy dial, not per-stage toggles** — CLEAN — value 4 — effort M — risk low — category: simplicity
  Why: "Process cost scales with risk" (steer) and "incredibly cheap" conflict with a menu of switches. A single `--autonomy <level>` sets model tier, review depth and fix rounds for the whole run; risk is read from the diff, not configured.
  Done when: `sampo doctor` names no per-stage autonomy flags, and one flag change measurably shifts spend.

- **Cut subagent context to one line** — PERFORMANCE — value 5 — effort S — risk low — category: simplicity
  Why: T-5686/T-5687 + "One short startup line" ask: builders and reviewers already get a code-start card, per-lens pack and resume brief, so the ~180k lead project block in their startup is pure overhead. One line (task, lane, next) replaces it.
  Done when: a subagent's first turn reads ≤ 512 tokens of context; bench confirms the ~1Mtok saving.

- **Collapse the "card" pile into three verbs** — CLEAN — value 3 — effort M — risk med — category: simplicity
  Why: hundreds of card ideas and a 60-card deck all fight one goal. Three verbs — `find`, `run`, `why` — cover discover, execute, explain; everything else is a card, not a verb.
  Done when: `sampo help` lists three card verbs and no fourth.

- **Delete the card feature that never fired** — CLEAN — value 3 — effort S — risk low — category: simplicity
  Why: "Delete a card unused for 30 days, with no committee" is already on the list but not automated. A dead code path is a simplicity tax; let `sampo doctor` retire it.
  Done when: a 30-day-dead card is removed and `fm map` no longer counts it.

- **`sampo why` replaces every error taxonomy** — FEATURE — value 4 — effort S — risk low — category: simplicity
  Why: "Make run X by hand a lint error" + "Explain every wait, denial or red state." One verb that reads state and says the single next step beats N status codes.
  Done when: every red gate and every Ward denial, passed to `sampo why`, returns exactly one sentence with the next command.

- **Kill the second status surface** — CLEAN — value 3 — effort M — risk med — category: simplicity
  Why: Board, terminal pane and web UI show overlapping state (T-0166 band/pane, T-1217 background). Two sources of truth force the lead to cross-check. One canonical state, one render.
  Done when: `sampo doctor` reports one state source feeding all surfaces.

- **One failure path: three-strike, then stop** — SECURITY — value 4 — effort S — risk low — category: reliability
  Why: "the lead only sees exceptions (a user question, a security call, a 3-strike block)." A single triage rule — three identical failures → pause + file + report — replaces per-error branches.
  Done when: an injected repeating failure halts the run in exactly three strikes with a filed task.

- **One `--budget` number, not a ladder** — PERFORMANCE — value 4 — effort S — risk med — category: simplicity
  Why: "staying incredibly fast and cheap" + "a real usage limit is waited out." A single dollar/turn budget drives model tier, lane count and pacing; no separate caps to tune.
  Done when: `sampo run` takes one `--budget` and no other spend flag.

- **Make the default the good one** — CLEAN — value 4 — effort S — risk low — category: simplicity
  Why: the steers already decide most choices (push grant, pace, round-first). Baking those into defaults means a fresh `sampo run` needs zero flags to behave correctly.
  Done when: `sampo run` on a clean repo ships a lane with no flags given.

- **wild — the lead is a spectator, not a driver** — FEATURE — value 5 — effort L — risk high — category: delight
  Why: the request asks the lead to "not call tools or really do anything." Radical reading: the lead opens a live view (Board) and watches; Sampo is the agent, the human is the audience. No terminal to type into.
  Done when: a user completes a full cycle (brainstorm→land→close) by only watching the Board and answering one question.

- **wild — "one key" mode: one keystroke does the whole day** — FEATURE — value 4 — effort M — risk med — category: delight
  Why: simplicity taken to one input. A single hotkey (or `sampo go`) triggers drain-queue, run, review, land, close, and digest; interrupt with the same key.
  Done when: one keypress on an idle morning returns a completed run by lunch.

- **wild — self-tuning Sampo: it rewrites its own defaults** — FEATURE — value 5 — effort L — risk high — category: simplicity
  Why: "staying incredibly fast and cheap" is a moving target. If Sampo measures which defaults waste turns or dollars and quietly retunes them (logged, reversible), the user never tunes anything again.
  Done when: after a week, Sampo's config changed itself at least once with a receipt, and the bench shows lower cost.

Next question: is "simplicity" about fewer verbs for the lead, or fewer moving parts in the pipeline — because the first optimizes the interface and the second optimizes the internals, and a round that only trims verbs leaves a complex engine.
Next question: which of the ~90 card ideas are load-bearing for "no tool calls" versus nice-to-have, so we can cut the 80% that the autopilot path never touches?
