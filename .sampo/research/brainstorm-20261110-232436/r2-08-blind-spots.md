# Brainstorm — lens: blind spots

- **Run every existing check on the JARVIS box, not just this one** — FEATURE — 5 — M — risk low — reliability
  Why: T-4161 (mid-turn messages) and T-4162 (parse-gap risk) were both mined from JARVIS logs *after* the user reported them; no earlier idea asked "does this detector actually run on every machine the user meets Sampo?" The answer to "does any automatic check today run on the JARVIS box?" is no.
  Done when: `sampo doctor --all` runs the steer-miner, risk-budget probe, and stop-hook quiet check on the JARVIS box via its SSH channel and returns the same scorecard as local; a planted parse-gap on JARVIS is caught without a user message.

- **Classify every user message before it lands in the queue** — FIX — 5 — M — risk low — reliability
  Why: T-4161 showed 56–64% of messages were invisible because they arrived as `queued_command` attachments. The brainstorm question: "when a message arrives mid-turn, does the system decide it is a steer, a status poll, or noise *before* the next reply?" No idea answered that.
  Done when: a `queued_command` containing "still broken" is classified as a miss, pre-empts the current step, and the reply leads with fresh evidence, not a re-answer.

- **Give the user a "you didn't have to say that" counter that ticks live, not weekly** — FEATURE — 4 — S — risk low — user value
  Why: The user's 573-message audit found ~70% of steers were repeats. Existing ideas file a weekly report. The question: "does the user see the cost of their repetition *as it happens*, so they stop repeating?" No idea covered the live counter.
  Done when: after the third time the user types a steer that matches a standing rule, the Board shows a small "this is repeat #3 of N" badge and the reply cites the rule it should have already applied.

- **Treat "the box" and "the bench" as first-class named entities with a rename owner** — CLEAN — 3 — S — risk low — developer experience
  Why: A left-brainstorm question asks which nouns are stable enough to store. No earlier idea defined who renames what. If the user says "the box" meaning JARVIS and the agent stores "JARVIS," a later "rename to smith" silently breaks references.
  Done when: `sampo alias list` shows `box → JARVIS (owner: user, locked)`, and a rename attempt without user grant is refused with the owner named.

- **Every fixed cap ships with its derivation or a "guessed" flag** — CLEAN — 4 — S — risk med — reliability
  Why: Left question: "which caps were measured and which were guessed?" The risk budget's "106 of 6" is a guessed threshold that misfired on JARVIS. No idea made the derivation visible at the cap's point of use.
  Done when: `sampo cap show SESSION_K` prints `value=8, source=measured (box latency p95), date=2026-11-09`; a cap with no source prints `source=guessed (default)` and is highlighted in `sampo doctor`.

- **The morning card lies only if it can be replayed** — FIX — 5 — S — risk low — reliability
  Why: Left question: "what would the user notice first if the morning card lied, and is any check run on that path before it's written?" No idea tested the card against repo state at write time.
  Done when: every claim in the morning card carries a one-line `verified: T-4116 close, exit 0` or `unverified (probe pending)`; a claim that cannot be probed is marked and the user sees the gap before trusting the card.

- **A refusal that names its own rewrite is a one-shot, not a pattern** — FIX — 4 — S — risk low — agent
  Why: T-4164: the self-matching `pgrep` refusal was hit 106 times. The brainstorm question: "when a guard rejects a command and suggests a fix, does the agent remember that specific pairing so it doesn't re-hit it?" No idea covered refusal memory at the guard level.
  Done when: after one `pgrep` refusal, the next attempt in the same session uses the suggested rewrite without a second guard hit; the guard log shows `refusal-matched → rewrite applied` once, not 106 times.

- **Stop-hook silence is a state, not an afterthought** — FIX — 4 — S — risk low — agent
  Why: T-4163: 103 nags while the gate was still running. The question: "does the stop hook know the gate's state, or does it only know the task's state?" No idea gave the hook a gate-state input.
  Done when: `sampo task finish` runs the gate; the stop hook reads the gate's live state (`running` / `done` / `failed`) and stays silent while `running`; a planted 30-second gate produces zero nags.

- **`sampo pause --until` is a state machine, not a flag** — FIX — 5 — S — risk low — CLI
  Why: T-4165: the user had to manually lift a 10.5-hour pause. The question: "what clears a pause, and can the agent clear it on its own?" No idea made pause self-clearing or gave it multiple exit conditions.
  Done when: `sampo pause --until 01:00` lifts at 01:00, on `sampo resume`, on a user message, or when a blocked task unblocks—whichever comes first; no manual `sampo pause --clear` is needed.

- **Every local-model run leaves a trace the frontier model can read** — FEATURE — 4 — M — risk med — local-model
  Why: The user wants local models to "reach your capability." The missing question: "when a local model fails a task, does the frontier model see *why*, or just the failure?" No idea made the trace a shared artifact.
  Done when: `sampo code --task T-x --local` writes `trace/T-x.local.json` containing the model's reasoning, tool calls, and the verifier's rejection reason; `samo code --task T-x` on the frontier model loads that trace and the reply cites which local trace informed it.

- **wild — The agent runs its own "573-message replay" nightly on its last 24h** — FEATURE — 3 — M — risk med — agent
  Why: The user's audit was done *on* the agent by the agent, but only once. The question: "does the agent replay its own last day to find which steers it would have received if it had thought through the problems?" No idea made the audit self-scheduled.
  Done when: every night, a local-model replay of the last 24 hours produces a `steers-avoided.json` listing each message the agent *would* have received, the root cause, and whether a mechanism now prevents it; the Board shows a live "steers prevented this week" count.

- **wild — The user's next message is a first-class prediction, not a ghost** — FEATURE — 3 — L — risk high — agent
  Why: Existing wild ideas predict the next steer. The deeper question: "can the agent predict the *content* of the user's next message, not just that one is coming, and pre-stage the fix?" The 97% figure means the agent already had the answer.
  Done when: before sending a reply, the agent runs a one-shot local-model prediction of the user's next 1–3 messages with confidence; if a predicted message matches a known steer class and the agent's current reply would trigger it, the reply is rewritten to pre-empt it and the Board shows "pre-empted: 'screen still broken' (confidence 0.82)."

- **wild — Sampo files its own "I was wrong" task the moment a user message contradicts its last claim** — FEATURE — 4 — S — risk low — reliability
  Why: The 54 "fixed" steers happened because the agent reported done without checking. The question: "when a user message contradicts the agent's previous claim, does the agent file a self-contradiction task immediately, or wait for the next brainstorm?" No idea made contradiction auto-file.
  Done when: user types "screen still broken" after the agent said "fixed"; Sampo immediately files `T-new: CONTRADICTION: claimed fixed, user says broken, evidence: <link to user msg>` and the reply leads with "I was wrong, here is the real check."
