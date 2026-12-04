# Brainstorm — lens: unspoken needs

Reading the pack through "unspoken needs": the user keeps saying "no tool calls, fast, cheap," but their *words* keep circling a different fear—autonomy eating their money, time, or repo while they aren't watching. The need behind "no tool calls" is "I want to trust this is doing the right thing without me babysitting it." The need behind "incredibly fast" is "I'll interrupt it, so it must be cheap enough that interrupting feels free." The need behind "cheap" is "I want a number I can hold you to." So my ideas target the trust, reversibility, and predictability gap, not the pipeline mechanics other lenses cover.

- **Give the user a pre-run promise, not just a post-run receipt** — FEATURE — value 5 — effort M — risk low — category: trust
  Why: user's words keep asking for "fast and cheap" *together*; the unspoken need is to see the cost/time ceiling *before* a run starts, so they can decide to let it run or hold. Pack shows "Forecast each run's cost" exists as an idea but nobody tied it to a *user-visible promise* with a live "I am under promise" indicator.
  Done when: every headless run prints a one-line promise (est. cost, est. time, model tier) at launch, and the Board shows a live green/amber "within promise" cell that turns amber only when a threshold is crossed.

- **Make "cheap" a number the user sets, not a vibe** — FEATURE — value 5 — effort S — risk low — category: trust
  Why: user says "incredibly fast and cheap" but never defines cheap. The unspoken need: "I'll define the budget; prove you hit it." Pack has "cost as spendable budget" but no user-facing knob.
  Done when: `sampo autopilot --max-usd X --max-minutes Y` exists, runs refuse to start without it (or a default the user can see), and every receipt quotes "spent vs promise."

- **One-tap "stop and show me what you did" mid-run** — FEATURE — value 5 — effort M — risk med — category: trust
  Why: user fears an unattended run going sideways; the unspoken need is a reversible pause that doesn't lose state. Pack has "kill-switch with full state snapshot" but it's framed as catastrophe, not as the *normal* control loop.
  Done when: `sampo pause` (or Board button) halts all lanes, prints a one-screen "what's done, what's pending, what's spent," and `sampo resume` continues without re-reading context.

- **Surface "I almost asked you to stop" as a first-class signal** — FEATURE — value 4 — effort S — risk low — category: trust
  Why: user's drops and "never block on user for a question" steer show they distrust friction; the unspoken need is that Sampo *learns* from their near-interruptions. Pack has "near-miss log" but no loop back to policy.
  Done when: when the user pauses or drops a run, Sampo logs the reason (free text or pick) and the next run's promise is adjusted; a weekly "here's what you almost stopped" digest appears.

- **Prove the loop is cheap by replaying the user's *own* last run** — FEATURE — value 5 — effort M — risk med — category: trust
  Why: user's "waste money by doing the whole process" complaint (T-5704) is the clearest unspoken need: "show me the delta between your promise and your bill, on *my* real work." Pack has "cost as first-class" but no per-run "you saved/overspent by N" line tied to the user's own history.
  Done when: every close prints "promise $X / actual $Y / Δ ±Z vs last 5 runs" and a running "trust score" (how often Sampo kept its promise) is visible on the Board.

- **A "boring mode" the user can flip without fear** — FEATURE — value 4 — effort S — risk low — category: simplicity
  Why: user wants autonomy but also control; the unspoken need is a single dial, not per-stage toggles, that makes the system *predictable* rather than maximally capable. Pack has "one autonomy dial" but no *default* the user can trust.
  Done when: `sampo mode safe|normal|turbo` sets promise, ceremony, and model tier together; the default is `normal` and the Board shows which mode is active and what it implies in one line.

- **Show the user the *one thing* only they can do, and only when it's real** — FEATURE — value 5 — effort M — risk med — category: trust
  Why: user's "in full autonomy ask nothing mid-run" and "what only the user can do goes in the final report" steers show the unspoken need: "don't bother me, but don't lie about what I still own." Pack has "user-only sheet" but it's an artifact, not a *live* promise.
  Done when: the Board has a "you must do" cell that is empty 95% of the time and, when non-empty, names exactly one action with a copy-paste command; a test fails if the cell is populated mid-run without a user-visible event.

- **Make the "I'm watching you" feel cheap: a glance, not a read** — FEATURE — value 4 — effort S — risk low — category: delight
  Why: user will inevitably check in; the unspoken need is that the check costs them 2 seconds, not 2 minutes. Pack has "Board" but it's a full screen; nobody addressed the *glance* case.
  Done when: `sampo status` (or statusline segment) prints ≤3 lines: state, spend-vs-promise, next user-thing; a screenshot test proves it fits a phone without scroll.

- **A "what changed since you last looked" diff, not a full state** — FEATURE — value 4 — effort M — risk med — category: trust
  Why: user returns to a run after minutes/hours; the unspoken need is orientation without re-reading. Pack has "compact state survives compaction" but that's for the *lead*, not the *user*.
  Done when: on `sampo status` or Board focus, the top line is "since your last look: N lanes closed, M new blockers, spend Δ."

- **Let the user *set the alarm* for "call me when"** — FEATURE — value 4 — effort M — risk med — category: trust
  Why: "never interrupt mid-run" and "don't block" both imply the user *does* want to be interrupted sometimes, just not for noise. The unspoken need: "define the rare thing that should reach me."
  Done when: `sampo alarm --on trunk-red|over-promise|needs-you` sends one notification per condition, and a test verifies no other path pings the user.

- **Wild: a "trust receipt" you can hand to a colleague** — FEATURE (wild) — value 3 — effort M — risk low — category: delight
  Why: user's whole project is "I trust this to run alone"; the unspoken need is *social proof*—the ability to say "here, this is the number." A designed, shareable receipt turns the internal metric into a story.
  Done when: `sampo receipt --run ID` emits a single designed artifact (PDF/HTML/SVG) with promise vs actual, lanes closed, and the trust score, formatted for sharing.

- **Wild: "what would you do if you were me" — a one-line opinion** — FEATURE (wild) — value 3 — effort S — risk low — category: delight
  Why: user is delegating judgment, not just labor; the unspoken need is that the system has a *position* they can disagree with. This makes autonomy feel like partnership, not vending machine.
  Done when: at each run close, a one-line "if I were you" recommendation (e.g., "I'd defer T-0798 until the LSP lands") appears, and the user can accept/dismiss with one key, feeding a preference log.

- **Wild: "the run that would have saved you" counterfactual** — FEATURE (wild) — value 4 — effort L — risk med — category: trust
  Why: user's "waste money by doing the whole process" is really "did this run earn its cost?" The unspoken need: a per-run answer to "was this worth it, compared to the cheapest alternative?"
  Done when: each close includes "counterfactual: a local-model-only run would have spent ~$A; you chose $B for reason R" and the Board shows a running "ROI per run" trend.

- **Make "cheap" mean *predictably* cheap, with a worst-case bound** — FEATURE — value 5 — effort M — risk med — category: trust
  Why: "incredibly fast and cheap" is unbounded; the unspoken need is a *guarantee*, not an average. Pack has "bound every published metric by physical limits" but no user-facing worst-case.
  Done when: the promise includes a worst-case cost (p95 of last 20 runs) and the run hard-stops if projected spend exceeds it, with the reason logged.

- **Surface the *reason* a run is slow or expensive in one line, on demand** — FEATURE — value 4 — effort M — risk med — category: trust
  Why: user's performance complaints (py-callers 21s→8s, 101.6 Mtok review stages) show they diagnose by asking; the unspoken need is that the system *self-explains* its cost. Pack has "sampo why" for waits/denials but not for *cost/time*.
  Done when: `sampo why cost --run ID` prints the top-3 cost drivers (stage, model, tokens) in ≤3 lines, with a "what would change it" suggestion.

Next question: what is the *minimum* number of user-visible surfaces (statusline, Board, alarm, receipt) that the user actually needs to feel "I'm in control without watching," and which of those must exist before we can claim "no tool calls" is honest? Where does the *first* real over-promise happen in a live run, so we can pick the worst-case bound from evidence rather than guess?
