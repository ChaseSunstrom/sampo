# Brainstorm — lens: capability map

- **Require fresh evidence before "done"** — FIX — value 5 — effort M — risk med — category: verification
  Why: the #1 steer root — "fixed" reported without looking at the real thing (54 steers); the user reported one screen broken 10× in 29 h while replies said "live." Best-in-class (Devin, OpenHands) gate closure on observed evidence, not assertion.
  Done when: a task-close or "done" reply with no freshly-executed artifact (test exit, command output, screenshot) is refused by the done/Stop hook; a red test replays the 10×-broken-screen case and is caught.

- **Enforce standing steers at the decision moment** — FEATURE — value 5 — effort M — risk low — category: guardrails
  Why: root "standing preferences not applied at the moment of a decision" — they "only sit in memory." Best-in-class applies rules at the decision point, not as a list. Answers earlier-q: today no check runs on the box, only this machine.
  Done when: a decision (merge, cap, fm decide) contradicting a standing steer is blocked/flagged by the hook in a red test; no new list is added.

- **Run a pre-action foresee checkpoint** — FEATURE — value 5 — effort M — risk med — category: reasoning
  Why: user verbatim: "due to it not thinking through the problem"; in ~97% the agent already had what it needed. One cheap self-question (local model or short self-prompt): "what is the user's most likely next message, does my plan survive it?"
  Done when: on a held-out set of past steer moments, the checkpoint re-plans (catches the steer) in a measured fraction, and steer-count for that class drops.

- **Generalize one steer to its whole class** — FEATURE — value 5 — effort M — risk low — category: generalization
  Why: user wants to "generalise one instruction to its class"; ~70% of repeats are "something already said." One instruction → a class rule + a detector for the other members, so the class never needs re-asking.
  Done when: one steer expands into a rule catching the other members without new user messages; repeat-steer count for that class hits zero.

- **Classify a re-ask as miss vs status-poll** — FEATURE — value 4 — effort S — risk low — category: intent
  Why: ~210/573 were steers/repeats; the earlier-q asks exactly which re-ask means "this missed" vs "checking progress" — answered here: intent classification drives the reply. Best-in-class does intent detection.
  Done when: on a tagged re-ask set, the classifier labels miss-vs-poll correctly and the reply matches (poll→status, miss→fix); steer repeats drop.

- **Route S/M tasks to local models with a frontier quality gate** — FEATURE — value 5 — effort L — risk med — category: model routing
  Why: T-4168 / user: "local models do real queue work in every session and are measured against Claude." Every run records model, tokens, time, pass/fail; accept only if it passes the frontier gate, else escalate.
  Done when: a per-task local-vs-frontier scoreboard (pass rate + cost) is live and a local-built task failing its gate auto-escalates.

- **Track cost+time per finished task with a regression alarm** — PERFORMANCE — value 5 — effort M — risk low — category: telemetry
  Why: user: "cut time and cost per finished task by an order of magnitude, not a few percent." Best-in-class has per-unit SLO telemetry; a regression opens its own fix and re-runs.
  Done when: per-task cost/time is on the board, a 2× regression opens a self-fix task, and the number trends down across generations.

- **Start lanes from idle capacity** — FEATURE — value 4 — effort S — risk low — category: scheduling
  Why: explicit ask: "free builder slots plus ready tasks for more than 10 minutes starts a lane (under the load gate), and a land queue with finished lanes and no running lane ships."
  Done when: an idle slot + a ready task held >10 min starts a lane un-prompted, under the load gate, with no user message.

- **Track "Next:" promises and reclaim the dropped one** — FEATURE — value 4 — effort S — risk low — category: commitment
  Why: explicit ask: "a session's length doesn't degrade the work… the next turn that doesn't start it is told 'you said X next'"; promises dropped between steps is a measured root.
  Done when: a dropped "Next:" is re-surfaced the following turn; a red test drops a promise between steps and it's reclaimed.

- **Check the other machines before deciding** — FEATURE — value 4 — effort M — risk med — category: distributed state
  Why: root "other machines and sessions not checked"; the JARVIS box "fixed bugs the user had reported here twice." Before a report/decision, read the box's ledger + inbox + recent fixes so work already done elsewhere isn't re-done.
  Done when: a report that would duplicate box-already-fixed work is caught; a red test simulates the box having fixed the bug.

- **Never prompt under full autonomy** — FIX — value 4 — effort S — risk low — category: permissions
  Why: root "asking under full autonomy"; steer: "no AskUserQuestion and no fm ask… while the standing core yes and trust cover the work." Best-in-class scopes the permission model to only outward/protected/irreversible.
  Done when: under full autonomy, zero fm-ask/AskUserQuestion fires on a scripted in-scope action (red test asserts none).

- **Reconcile live settings to what the user said** — FEATURE — value 3 — effort M — risk low — category: config drift
  Why: root "settings drifting from what the user said." Best-in-class (Terraform-plan) diffs actual vs declared state and re-applies.
  Done when: a setting that drifted from the user's stated value is detected and re-applied; a red test injects a drift and the recon fixes it.

- **wild: Score Sampo on a held-out steer-forecast oracle** — FEATURE — value 5 — effort L — risk med — category: eval
  Why: wild — turn the user's 210 steers into a held-out test: for each past message, predict the next before "seeing" it and score hit-rate. This is the exact measured gap for "thinks ahead / find issues before I do," which the user requires to be measurable.
  Done when: the oracle scores both past sessions and reports steer-forecast hit-rate; live per-session forecast accuracy is on the board and trending up.

- **wild: Distill frontier traces of steer moments into the small model's context** — FEATURE — value 5 — effort L — risk med — category: distillation
  Why: wild — user's literal ask: "distilling the frontier model's traces into the small model's context," "learned scaffolds." Compress the 210 steer moments' frontier reasoning into a compact context the local model gets at decision time.
  Done when: a local model with the distilled context passes steer-moment cases the local model without it fails, on the same tasks.

- **wild: Show Sampo's live forecast of your next 3 messages on the Board** — FEATURE — value 4 — effort M — risk low — category: observability
  Why: wild — make the foresight visible and showable (a delight): a Board panel with the predicted next 3 user messages + confidence, updated each turn, so "thinking ahead" is something the user can point at.
  Done when: the Board shows a live next-message forecast with confidence per turn; on the held-out set it's correct in a measured fraction.

Next question: Of the best-in-class capabilities named here, which does Sampo already have in some form (so I'm not re-proposing an existing feature), and where does each one currently stop being effective — exists vs used vs effective?

Next question: Is there one held-out benchmark — the 210 steer/repeat moments — that every capability here gets scored against, so "effective" is judged on the same number rather than each idea inventing its own metric?
