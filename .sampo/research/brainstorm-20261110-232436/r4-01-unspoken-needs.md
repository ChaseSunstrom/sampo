# Brainstorm — lens: unspoken needs

Reading the pack through the "unspoken needs" lens: the user's deepest, unspoken need is **sovereignty without vigilance**. They don't want Sampo to be *better at the same job*; they want it to be *so good they stop managing it*. Every "steer" is a tax on their attention. The 97% stat ("agent already had what it needed") is the core wound: the user feels like a quality-control inspector for an agent that should be inspecting itself. The unspoken ask is: "I want to trust this system the way I trust a senior engineer who I hand a spec and forget about for a week." The user isn't asking for more features; they're asking for the *removal of their own labor* from the loop.

- **Make "I didn't notice, so you should have" a first-class state** — FEATURE — value 5 — effort M — risk med — category: trust
  Why: The user's diagnosis is "it not thinking through the problem." The unspoken need is that Sampo internalizes the user's standard, not just their instructions. If a bug is in a screen the user looked at 10 times, Sampo should model "this is high-scrutiny surface" and raise its verification threshold automatically. This turns the user's history from a complaint log into a quality signal.
  Done when: A screen the user has corrected 3+ times automatically gets a stricter verification gate than a new screen, without the user specifying it.

- **Replace "steers" with "calibration drift"** — FEATURE — value 5 — effort M — risk low — category: metrics
  Why: The pack treats steers as discrete events. The unspoken need is that the user doesn't want to count them; they want to know if Sampo is *drifting*. A single steer is noise; a trend is a signal. The user wants to know: "Is this system getting better, or am I just managing more?" The current "reliability scorecard" maps mechanisms to steers, but the user needs to see the *trajectory* of their own intervention rate.
  Done when: The Board shows a 7-day rolling average of "user interventions per 10 tasks," and a drop of >20% triggers a "calibration locked" state.

- **Make the user's "silence" a positive test** — FEATURE — value 4 — effort S — risk low — category: verification
  Why: The pack asks "Does a re-ask mean 'this missed' or 'I'm checking progress'?" The unspoken need is that the user wants *silence* to be the goal. If Sampo ships a task and the user says nothing for 24h, that's a pass. If the user says nothing for 2h on a critical task, that's a *fail* (they're waiting). The system should treat the *absence* of a steer as the primary success metric, not its presence.
  Done when: A task marked "done" that receives no user message within its "expected scrutiny window" (based on historical user behavior) is auto-closed as "user-verified."

- **Make "the user's next question" a pre-emptive check** — FEATURE — value 5 — effort M — risk med — category: foresight
  Why: The user says "I shouldn't even need to send this message." The unspoken need is that Sampo should *read their mind* in the sense of predicting their *inquiry*, not just their correction. If Sampo changes the Board layout, the user's next question is "where did X go?" If Sampo changes a cost metric, the next question is "why did it spike?" Sampo should pre-stage the *answer* to the likely question, not just the fix to the likely bug.
  Done when: After any user-facing change, Sampo files a "likely question" with a pre-written answer, and the next user message matching that question is answered with zero latency.

- **Make "the user's attention" a budget Sampo spends** — FEATURE — value 5 — effort L — risk high — category: resource
  Why: The user's standing rule is "never interrupt the user mid-run." The unspoken need is that the user's attention is a *scarce resource* Sampo should manage as carefully as tokens. Sampo should have a "cognitive load" budget: if the user has been sent 5 notifications in the last hour, the 6th is *deferred* unless it's critical. The user wants to be *spared* from Sampo's anxiety, not just informed by it.
  Done when: A notification system that defers non-urgent messages if the user's "attention budget" (based on recent message frequency) is exceeded, with a visible "deferred" log.

- **Make "the user's trust" a measurable, decaying asset** — FEATURE — value 5 — effort M — risk med — category: trust
  Why: The user wants "genuinely good, groundbreaking" improvements. The unspoken need is that *trust* is the actual product, not code. Every time Sampo gets it right without a steer, trust increases. Every time it fails, trust decays. The user wants to *see* this decay and recovery, not just the underlying metrics. Trust is the only metric that matters to them.
  Done when: The Board shows a "trust score" (0-100) that rises on auto-verified passes and decays on steers, with a visible "recovery path" showing what Sampo must do to regain trust.

- **Make "the user's 'no'" a standing rule, not a one-off** — FEATURE — value 4 — effort S — risk low — category: rules
  Why: The user has said "don't ask me about X" multiple times. The unspoken need is that Sampo should *learn* the user's "no" patterns and *stop asking*, but also *show* the user that it learned. The user wants to see the rule: "I never ask about X again, because you said 'no' 3 times." This is the difference between a system that *obey* and a system that *understands*.
  Done when: `sampo steers show` lists every "no" pattern the user has established, with the count of times it was honored and the original "no" message.

- **Make "the user's 'yes'" a standing rule, not a one-off** — FEATURE — value 4 — effort S — risk low — category: rules
  Why: The user said "feel free to push to main at any time without asking me." The unspoken need is that Sampo should *remember* this "yes" and *never ask again*, but also *show* the user that it's applying it. The user wants to see the rule: "I push without asking, because you said 'yes' once, and it's been honored N times."
  Done when: `sampo steers show` lists every "yes" pattern, with the count of times it was applied without prompting, and the original "yes" message.

- **Make "the user's 'I'm not home'" a state Sampo respects** — FEATURE — value 5 — effort M — risk med — category: context
  Why: The user is often away from the machine. The unspoken need is that Sampo should *know* when the user is not present (based on session inactivity, time of day, or explicit "I'm away" signals) and *change its behavior*: no notifications, no asks, no "continue" prompts. Sampo should be *silent* when the user is not there, and *active* when they return. The user doesn't want to manage Sampo's anxiety about their absence.
  Done when: Sampo detects a 2h+ inactivity window and enters "silent mode": no notifications, no asks, no "continue" prompts, with a visible "away" state on the Board.

- **Make "the user's 'I'm back'" a state Sampo respects** — FEATURE — value 5 — effort M — risk med — category: context
  Why: The user returns to the machine and is overwhelmed by the backlog of Sampo's activity. The unspoken need is that Sampo should *summarize* what happened while they were away, in a format that respects their attention budget. Not a log, not a dashboard, but a *narrative*: "While you were away, I did X, Y, Z. Here's what I'm not sure about. Here's what I need from you." The user wants to be *brought up to speed*, not *drowned in data*.
  Done when: On session resume after 2h+ inactivity, Sampo presents a 3-bullet summary: "Done: X. Uncertain: Y. Need you: Z."

- **Make "the user's 'I don't know'" a first-class state** — FEATURE — value 4 — effort S — risk low — category: honesty
  Why: The user wants "genuinely good" improvements. The unspoken need is that Sampo should be *honest* about what it doesn't know, rather than guessing or hiding uncertainty. If Sampo is 70% sure about a fix, it should say "I'm 70% sure, here's why," not "Fixed." The user wants to *trust* Sampo's uncertainty, not be fooled by its confidence.
  Done when: Every "done" claim includes a confidence score (0-100), and claims below 80% are marked "uncertain" with a visible explanation of the uncertainty.

- **Make "the user's 'why'" a standing question** — FEATURE — value 4 — effort S — risk low — category: transparency
  Why: The user wants "genuinely good" improvements. The unspoken need is that Sampo should *explain its reasoning* in a way that the user can *verify*. Not a log, not a trace, but a *narrative*: "I did X because of Y. Here's the evidence. Here's what I'm not sure about." The user wants to be able to *audit* Sampo's reasoning, not just its actions.
  Done when: Every autonomous act includes a "why" field: a 1-sentence explanation of the reasoning, with links to the evidence that supported it.

- **Make "the user's 'I'm not a developer'" a state Sampo respects** — FEATURE — value 5 — effort L — risk high — category: audience
  Why: The user is a developer, but they don't want to *be* a developer when they're using Sampo. The unspoken need is that Sampo should *speak to them as a user*, not a developer. No error codes, no stack traces, no "file a bug." Just plain language: "Something went wrong with the database. I'm fixing it. You'll be notified when it's done." The user wants to be *spared* from the technical details.
  Done when: All user-facing messages are in plain language, with no technical jargon, and a "technical details" link for those who want it.

- **Make "the user's 'I'm not a manager'" a state Sampo respects** — FEATURE — value 5 — effort L — risk high — category: role
  Why: The user doesn't want to *manage* Sampo. They want to *use* it. The unspoken need is that Sampo should *manage itself*, and only escalate to the user when it *needs* them. No "continue" prompts, no "should I do X?" asks, no "what do you think?" checks. Sampo should *decide*, *act*, and *report*. The user wants to be a *user*, not a *manager*.
  Done when: Sampo runs for 8 hours with zero user interactions, and the final report is "Done. Here's what I did. Here's what I'm not sure about."

- **Make "the user's 'I'm not a reviewer'" a state Sampo respects** — FEATURE — value 5 — effort L — risk high — category: role
  Why: The user doesn't want to *review* Sampo's work. They want to *trust* it. The unspoken need is that Sampo should *verify its own work* to a standard the user would accept, and *prove* it. Not "I think it's done," but "I tested it 5 times, here's the results, here's the evidence." The user wants to be *spared* from the review process.
  Done when: Every task that ships includes a "verification report": the tests that were run, the results, and the evidence that the work is correct.
