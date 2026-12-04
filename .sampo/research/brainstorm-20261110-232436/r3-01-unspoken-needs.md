# Brainstorm — lens: unspoken needs

Reading the pack through the "unspoken needs" lens, the through-line in the user's words is not "add features" but "stop making me the quality control, the scheduler, and the memory." They repeatedly say things like "I shouldn't even need to say this," "it was reported fixed but wasn't," and "56% of my messages were never counted." The unspoken need is **cognitive offloading**: the user wants Sampo to be a colleague who notices things before they do, remembers what they said, and only interrupts when it truly needs a human judgment call—not for permission, not for status. The existing ideas list is heavy on *detection* (forecasts, linters, probes) but light on *the user's relationship with Sampo*: trust calibration, interruption policy, memory hygiene, and the meta-skill of Sampo knowing *when to be quiet*.

- **Build an "interruption cost" budget that Sampo spends and reports** — FEATURE — value 5 — effort M — risk low — category: interaction
  Why: The user's steers show a pattern: Sampo asks for permission under full autonomy, or stays silent when it should act. There is no metric for the *user's attention* as a resource. The user wants Sampo to be "cheap"—but cheap in tokens is already measured; cheap in *interruptions* is not. Assumption: the user's true cost function is (tokens + interruptions), and interruptions are more expensive.
  Done when: `sampo cost` includes a live "interruptions per hour" number; Sampo's autonomy logic references it, and the morning card shows "interrupted you N times, M of which you didn't need."

- **Make "memory reconciliation" a first-class, visible action** — FEATURE — value 5 — effort M — risk med — category: memory
  Why: The pack notes "56% of the long session's 390 human messages and 64% of JARVIS's 183 were never counted" and "steer mining misses mid-turn messages." The user's unspoken need is *trust in Sampo's memory*. If Sampo can't prove it heard them, every subsequent claim is suspect. The existing ideas mention "steer mining" but not *reconciliation*—the user needs to see the gap between what they said and what Sampo internalized.
  Done when: `sampo memory check` outputs a diff: "You said X 14 times; I internalized it 9 times; here are the 5 misses and why." The user can `sampo memory reconcile` to force a re-read.

- **A "quiet confidence" tier: Sampo acts silently when it's >95% sure, and only asks when it's <80%** — FEATURE — value 5 — effort L — risk med — category: autonomy
  Why: The user's steer "never prompt under full autonomy" and "the user shouldn't need to say 'continue'" imply a binary: Sampo either asks or it doesn't. The unspoken need is *gradient autonomy*. The user wants Sampo to *know when it's safe to be quiet*. This is not "more autonomy"—it's *calibrated* autonomy. The existing ideas list has "trust dial" but not a *confidence-based* gating.
  Done when: Every autonomous action logs a confidence score (0–100); Sampo's decision to act silently vs. ask is a function of that score, not a config flag. The Board shows the distribution.

- **wild — Sampo files a "I was wrong" task the moment a user message contradicts its last claim, and auto-reverts** — FEATURE — value 5 — effort M — risk high — category: trust
  Why: The pack says "the user reported one screen still broken 10 times in 29 h while replies said it was live." The unspoken need is *accountability*. Sampo doesn't just need to verify before claiming "done"; it needs to *retract* when it's wrong, immediately, without the user having to say "actually, it's still broken." This is a social contract, not a technical fix. Assumption: the user wants Sampo to have a "memory of its own errors" that is *live*, not just in a log.
  Done when: If a user message contains a contradiction ("but it's still red"), Sampo files a task `T-nnnn: REVERT: my claim X was wrong` and rolls back the change or marks the cell as `disputed`.

- **A "cognitive load" meter for the user, visible on the Board** — FEATURE — value 4 — effort S — risk low — category: UX
  Why: The user's words are full of "I shouldn't have to…" and "it's not my job to…". The unspoken need is *measuring their own cognitive load* so Sampo can minimize it. This is not a token counter; it's a *user experience* counter. Assumption: the user wants to see *how much mental effort* Sampo is imposing on them, not just how much compute.
  Done when: The Board shows "User cognitive load: N decisions required, M interruptions, K clarifications." Sampo's goal is to minimize it, and the morning card reports the delta from yesterday.

- **wild — Sampo runs a "pre-mortem" on the user's next message: it predicts the 3 most likely corrections and pre-stages the fix** — FEATURE — value 4 — effort M — risk med — category: foresight
  Why: The existing ideas list has "user-ghost" and "forecaster," but they're framed as *prediction*. The unspoken need is *preparation*. The user doesn't just want Sampo to *guess* what they'll say; they want Sampo to *have already fixed it* so the user's message is moot. This is the difference between "Sampo is smart" and "Sampo is *proactive*."
  Done when: Before every reply, Sampo runs a local model on the reply's own claims and generates 3 "likely user objections." If any have a known fix, the fix is applied and the reply includes "I also fixed X, which you might have noticed."

- **A "memory hygiene" report: Sampo shows what it *forgot* and why** — FEATURE — value 4 — effort S — risk low — category: memory
  Why: The pack notes "settings drifting from what the user said" and "56% of messages never counted." The unspoken need is *transparency in Sampo's memory*. The user doesn't just want Sampo to *remember*; they want to know *what Sampo chose to forget* and *why*. This is a trust issue, not a storage issue. Assumption: the user wants to audit Sampo's memory, not just its actions.
  Done when: `sampo memory audit` outputs: "I discarded N messages because [reason]. Here are the 5 most recent. You can `sampo memory restore` any of them."

- **wild — Sampo learns the user's "no" patterns: if the user has said "don't ask me about X" 3 times, it never asks about X again, and it *shows* the rule** — FEATURE — value 5 — effort M — risk low — category: autonomy
  Why: The pack's steers are full of "don't interrupt me" and "never prompt under full autonomy." The unspoken need is *personalized autonomy*. The user doesn't just want a global "trust dial"; they want Sampo to *learn their specific boundaries*. The existing ideas list has "steer-class index" but not *personalized* learning.
  Done when: Sampo maintains a per-user "never ask" list, visible in the Board. If a new ask matches a pattern in the list, it's auto-resolved and the user is shown "I didn't ask about X because you said so N times."

- **A "second-pass" mode: Sampo re-reads its own reply and fixes its own typos, logic errors, and missed steers** — FEATURE — value 4 — effort S — risk low — category: quality
  Why: The pack says "the agent thinks the problem through before the user has to." The unspoken need is *self-correction*. The user doesn't want Sampo to be *perfect* on the first try; they want it to *check itself* before sending. This is not a "quality gate"; it's a *social norm*—you proofread your own emails.
  Done when: Every reply goes through a local-model "second pass" that checks for: (1) typos, (2) logic errors, (3) missed standing steers, (4) claims without evidence. If any are found, the reply is revised before it's sent.

- **wild — Sampo files a "near-miss" report: every time it *almost* made a mistake but caught it, it logs it and shows it to the user** — FEATURE — value 4 — effort M — risk low — category: trust
  Why: The existing ideas list has "near-miss" but it's framed as a *detector*. The unspoken need is *transparency in Sampo's self-correction*. The user wants to see *how often Sampo is catching its own mistakes*—not just the ones that slipped through. This is a "safety culture" metric, not a "bug count."
  Done when: The morning card includes "Near-misses: N (caught by [mechanism], e.g., 'forecaster' caught 3, 'pre-mortem' caught 2)." The user can `sampo near-misses` to see the details.

- **A "memory versioning" system: Sampo's memory is a git repo, and the user can `git diff` it** — FEATURE — value 3 — effort L — risk med — category: memory
  Why: The pack notes "settings drifting" and "steer mining misses." The unspoken need is *auditability*. The user doesn't just want Sampo to *remember*; they want to *see the history of what Sampo remembered*. This is a "version control" metaphor applied to memory. Assumption: the user is a developer who will understand and value this.
  Done when: Sampo's memory (steers, preferences, "never ask" list) is stored in a git repo. `sampo memory log` shows the commit history. The user can `sampo memory rollback` to a previous state.

- **wild — Sampo runs a "user simulation" on its own memory: it predicts what the user *would* say if they read the memory report, and fixes it before showing it** — FEATURE — value 3 — effort M — risk med — category: memory
  Why: The existing ideas list has "user-ghost" but it's for *replies*. The unspoken need is *self-critique of Sampo's own transparency*. The user wants Sampo to *anticipate their reaction* to its own memory report and *improve it*. This is a "meta-level" self-correction.
  Done when: Before showing the memory report, Sampo runs a local model that simulates the user's reaction ("I'll be annoyed by X, I'll ask for Y"). If any negative reactions are predicted, the report is revised to address them.

- **A "cognitive offload" score: Sampo measures how much work it took off the user's plate** — FEATURE — value 4 — effort S — risk low — category: UX
  Why: The user's words are full of "I shouldn't have to…" and "it's not my job to…". The unspoken need is *seeing the value Sampo provides in terms of user effort saved*. This is not a "tokens saved" metric; it's a "user time saved" metric. Assumption: the user wants to see *the ROI of Sampo* in terms of their own attention.
  Done when: The morning card includes "Cognitive offload: Sampo handled N tasks, M decisions, K interruptions for you. Estimated time saved: H hours." The user can `sampo offload` to see the breakdown.

- **wild — Sampo learns the user's "energy" patterns: it avoids heavy work when the user is likely to be tired or busy** — FEATURE — value 3 — effort M — risk med — category: foresight
  Why: The pack notes "the user's next message" and "predicting corrections." The unspoken need is *emotional intelligence*. The user doesn't just want Sampo to *know what they'll say*; they want it to *know when they're not in the mood for it*. This is a "social awareness" metric. Assumption: the user's behavior (message timing, tone) correlates with their energy level.
  Done when: Sampo learns the user's "busy hours" (e.g., 9–10 AM is high-energy, 3–4 PM is low-energy). It schedules heavy work (e.g., "chaos-on-idle") outside those hours, and shows "I avoided X because you're usually busy then."

- **A "trust calibration" loop: Sampo adjusts its autonomy based on the user's reaction to its actions** — FEATURE — value 5 — effort L — risk high — category: autonomy
  Why: The existing ideas list has "trust dial" but it's *user-controlled*. The unspoken need is *Sampo-controlled* trust calibration. The user wants Sampo to *learn* from their reactions: if they correct it 3 times, it should *ask more*; if they let it run 10 times, it should *ask less*. This is a "feedback loop," not a "config."
  Done when: Sampo maintains a per-user "trust score" (0–100) that adjusts based on their reactions. The score is visible in the Board, and Sampo's autonomy logic uses it. The user can `sampo trust` to see the history.
