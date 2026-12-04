# Brainstorm — lens: unspoken needs

## Unspoken needs

The user keeps saying "I shouldn't have to tell you." Every steer is a tax on their attention they want eliminated. The deepest need isn't a feature; it's *the agent earning the right to act without being told*, and *making its mistakes invisible*. Below, ideas ranked by how much user-attention-tax they remove.

- **Self-clear the gap between "exists" and "effective" before the user does** — FIX — value 5 — effort M — risk med — category: reliability
  Why: Session findings: "Sampo has many features already… the gap is between exists, used and effective." 54 steers came from "fixed" reported without checking the real thing. The user will want Sampo to close the loop *itself* before a claim is sent, not after the complaint.
  Done when: every "done/fixed" claim in a logged session is preceded by a fresh probe of the real artifact, and a replay shows zero "still broken" re-asks.

- **Answer the question before it's typed, then show the answer** — FEATURE — value 5 — effort M — risk med — category: foresight
  Why: In ~97% of cases the agent already had what it needed (a command away). The need behind "find problems before I do" is: the user shouldn't have to *ask*. The existing "forecaster" idea predicts the next message; this goes a step past — it *acts* on it and shows the result so the user skips the turn entirely.
  Done when: on a held-out session, Sampo pre-stages and surfaces the answer to N/10 of the user's actual follow-ups before they're typed.

- **Generalize a steer into a standing rule + auto-check in the same turn** — FEATURE — value 5 — effort S — risk low — category: learning
  Why: Standing rule already mandates "every steer becomes a rule plus an automatic check." But 70% of steers were repeats of something already said — meaning one-off generalization isn't happening. The unspoken need: one instruction should *retire the whole class*.
  Done when: after one steer, the same message typed three more times produces zero new steers, and `fm decide --check` names the check that caught it.

- **Make a re-ask a verdict, not a repeat prompt** — FEATURE — value 4 — effort S — risk low — category: reliability
  Why: The left question "does a re-ask mean 'this missed' or 'checking progress'?" is unanswered. The user's unspoken need: the agent should *know which* and behave differently (evidence vs. status). A re-ask is the cheapest signal of a trust failure.
  Done when: a re-ask is classified miss-vs-poll in the log, and miss-answers always carry fresh evidence.

- **One state, everywhere: the box, the bench, the session** — FEATURE — value 4 — effort M — risk med — category: continuity
  Why: "Treat 'my agent' as one state across machines" is listed, but the deeper unspoken need is *continuity of the user's mental model*. The user types "the box" / "the bench" as if one thing. They don't want to re-establish context per machine or per session restart.
  Done when: a session resumed on a different machine resumes mid-task with the same open claims and promises, no re-explanation.

- **Report only on what you can prove; name what you can't** — FIX — value 5 — effort S — risk low — category: trust
  Why: "Report only after an observation, not a claim" is listed, but the unspoken need is the *inverse*: the agent should *admit the gap* rather than bluff. "I don't know" as a first-class state covers this, but the need is specifically about *not claiming what isn't verified*.
  Done when: a claim with no fresh probe is refused or labeled "unverified" in-session, and no "fixed" claim ships on a stale log line.

- **The user should never need to say "continue"** — FIX — value 5 — effort S — risk low — category: autonomy
  Why: "The idle gap: Sampo waits for 'continue'" is listed. The unspoken need: idleness *is* the bug. The user wants motion without being a metronome. This is a reliability fix, not a feature.
  Done when: across a long session, the count of user "continue"/"go on" messages drops to near zero, with the heartbeat naming *why* when it can't act.

- **Collapse the decision at the moment it matters, not at session start** — FEATURE — value 4 — effort M — risk med — category: context
  Why: "Inject the governing standing steer at the moment of the decision" is listed, but the unspoken need is deeper: the agent's *state* should be coherent at decision time. Standing preferences "not applied at the moment of a decision" is a named root cause.
  Done when: a decision made 200 turns in still respects a steer issued at turn 3, verified by a held-out scenario.

- **The user's attention is the budget; spend it on judgment, not on checking** — FEATURE — value 4 — effort M — risk med — category: value
  Why: The request's real demand ("find issues before I do, so I don't need to send this message") is: *minimize the number of times the user has to verify the agent*. Every unspoken need reduces to: fewer messages, less re-asking, fewer "is it really done?" checks.
  Done when: a before/after session shows the user's verification-type messages (is it done? does X work? still broken?) reduced by a measurable fraction.

- **wild — Sampo carries the user's unspoken intent as a live constraint, not a doc** — FEATURE — value 5 — effort M — risk high — category: foresight
  Why: The standing-intent rule exists but sits "under gen-0." The unspoken need: the user's *implicit* intent (speed, cost, "I shouldn't have to say this") should be a *live probe* on every decision, not a file. This generalizes "compress standing intent into a single probe."
  Done when: a probe runs on every L+ decision and a hold-out session shows decisions that would have needed a steer are pre-empted.

- **wild — Sampo learns the shape of the user's next complaint from the last one** — FEATURE — value 4 — effort M — risk high — category: learning
  Why: "Fine a local model on the user's 573 messages to predict their next message" is listed, but the unspoken need is narrower and more valuable: predict the *class of the next correction* (a repeat? a new demand? a status check?) so the agent pre-stages the right response.
  Done when: a classifier predicts the class of the next user message at reply time with measurable accuracy on a held-out tail.

- **wild — A "quiet mode" that pre-emptively resolves the user's known re-asks before they're typed** — FEATURE — value 4 — effort M — risk med — category: value
  Why: The user's deepest ask is "I shouldn't even need to say this." The unspoken need: a mode where Sampo *watches* for the exact patterns the user historically re-asks (is it done? still broken? why idle?) and resolves them *proactively*, so the message never appears.
  Done when: in quiet mode, the count of the user's historical re-ask patterns in a session drops by a large margin versus the same session without it.

- **wild — The user gets a "trust receipt": what Sampo did without being told, and why it's safe** — FEATURE — value 3 — effort S — risk low — category: trust
  Why: Full autonomy creates a hidden cost: the user can't trust what happened in the gaps. The unspoken need: when Sampo acts on idle or foresight, the user needs a *receipt* proving the action was within grant and verified — otherwise autonomy erodes trust faster than it saves time.
  Done when: every autonomous act in a session has a one-line receipt (what, why-within-grant, verified-how) retrievable by the user.

- **wild — Sampo files a "near-miss" the moment it catches its own would-be steer** — FEATURE — value 4 — effort S — risk low — category: learning
  Why: "Sampo files its own regression the user would have reported" is listed. The unspoken need: the *moment* Sampo's pre-flight catches a would-be mistake is the most valuable training signal — it should be logged, classified, and fed back so the *same* class doesn't recur.
  Done when: each caught near-miss produces a file + a class tag, and a replay shows the class's recurrence rate dropping.

Next question: How does the user *want* to be interrupted in the gaps — does "never prompt" mean "never ask" or "never ask about things already granted" (the two are very different)?
Next question: Is there a floor below which Sampo should *never* act autonomously (a "never touch" list), or is the only floor the standing intent itself?
