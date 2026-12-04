# Brainstorm — lens: blind spots

Reading the blind-spot list (T-4161–T-4171) through my lens: each is a class of "the system assumed a boundary the user crossed." The recurring shape is **an input arriving from a channel the system doesn't model** (mid-turn, remote, queued), **a counter counting its own noise as signal**, and **a control that can't clear itself.** The question I ask of the whole project: *for every place Sampo reads state, whose state, from which surface, and does it know when it's stale?* Most of the 4161–4165 fixes are single-instance; the class is still open.

- **Model every inbound channel as a steer source, not just "typed at the prompt"** (FIX) — 5 — M — low — input-surface
  Why: T-4161 (mid-turn `queued_command` = 56–64% of messages uncounted) is one instance. The class: JARVIS sync, remote-box steers, hook-injected commands, and `queued_command` all arrive outside the turn boundary the miner assumes. Nothing enumerates "where does a user intent enter?"
  Done when: `sampo doctor` lists every inbound channel and shows a captured test-message for each; a new channel is added by editing one registry, not a hook.

- **Count every counter's own noise as a separate class** (FIX) — 5 — S — low — self-noise
  Why: T-4162 (guard parse-gaps counted as risk, 98/146 blocks) is one instance. The class: any internal mechanism that emits "failure"-shaped tokens (parse-fail, timeout, self-ping) contaminates the metrics that govern it. No counter self-reports "I am noisy."
  Done when: each metric emits a `self_noise` field; risk budget, steer density, and cost-per-task all show it; a noisy counter is demoted automatically.

- **Every control the system sets must clear on a condition it named** (FIX) — 5 — M — med — self-clear
  Why: T-4165 (`pause --until` needs user to lift, 10.5h idle) is one instance. T-4163 (Stop hook nags while its own gate runs) is the same: a control holds past its condition. The class: pause, stop, hold, nice-level, risk-step-down all lack an exit predicate.
  Done when: every state-machine transition has a named exit condition and a test that forces it to fire without user input.

- **Staleness is a first-class state, not a bug you discover** (FEATURE) — 4 — M — med — freshness
  Why: T-4169/4171 (agent didn't think, reported "fixed" without looking) and the "check the box" theme: Sampo reasons from a cached view of state. No idea says "when is this reading no longer true?" The class: repo state, settings, sibling-box state, user intent all silently age.
  Done when: every read carries a freshness token; a stale read is refused or re-fetched, and the Board shows "last verified."

- **The remote box is a peer, not a target** (FEATURE) — 4 — L — med — multi-surface
  Why: T-4168/4169 (JARVIS logs, child sessions overseen): the box's own steers and fixes are only discovered by mining 1.2GB of transcripts. The class: any surface the user works on (phone session, JARVIS, a laptop) is blind to the others' state and mistakes. No idea treats "the other machine" as having its own live steer stream.
  Done when: a steer on the box files a task here and vice versa, in real time, without a log-mining pass.

- **The user's nouns are the API contract** (CLEAN) — 4 — M — low — vocabulary
  Why: T-4169's "the box / the bench" and the rename history: Sampo and the user refer to the same thing with different words, and nothing checks they still match. The class: every implicit alias (a "gate," a "lane," a "card") can drift.
  Done when: a `sampo nouns` command maps user vocabulary to system identifiers; a rename or drift is flagged, not silently absorbed.

- **wild — Sampo's silence is a steer** (FEATURE) — 5 — M — med — signal
  Why: The blind-spot list is all about what the user *had to say*. The inverse, unexplored: a place where the user *stopped* saying something the agent expected (re-asks dried up, a steer class vanished, the box went quiet) is itself a signal — either success or that the channel broke. Nobody asks "should this channel be noisy today?"
  Done when: each steer class has an expected-rate baseline; a drop below it files a "channel or fix?" review.

- **wild — Replay the 4161–4165 fixes as a live regression, not a one-time patch** (FIX) — 5 — S — low — verification
  Why: These five are "asks the user had to make." The class: every user-steer is a latent test the system failed once. No idea says the steer history itself is the regression suite that runs on every change. (Earlier brainstorm named "573-message replay" but as a weekly report, not a gate.)
  Done when: each closed steer has a stored probe; `sampo ship` fails if a new diff would have re-triggered it.

- **wild — The blind-spot catalog is user-owned, not Sampo-owned** (FEATURE) — 4 — M — low — ownership
  Why: T-4169/4171: the user had to diagnose their own product. The class: Sampo files its own tasks but the *definition of what a blind spot is* comes from the user, ad hoc. No idea lets the user declare "this class of mistake is a defect" as a standing, machine-checked rule.
  Done when: the user can add a one-line blind-spot rule; Sampo detects the next instance unattended and files it.

- **Second-order: combine "freshness" + "self-noise" + "self-clear" into one liveness probe** (FEATURE) — 4 — M — med — liveness
  Why: The three FIX classes above (stale read, noisy counter, stuck control) all have one root: Sampo can't tell "I am healthy" from "I am silent." A single liveness probe per surface (is this read fresh, is this counter sane, is this control clearable?) collapses three fix classes into one check.
  Done when: `sampo liveness` reports, per surface, fresh/noisy/clearable in one line; any "no" blocks the merge train.

- **Second-order: "channel registry" is the load-bearing abstraction behind T-4161, 4162, 4165** (CLEAN) — 5 — M — low — architecture
  Why: The three most frequent blind-spot asks all reduce to "I assumed one channel but there are several." A single registry — every inbound source, every counter, every control — with freshness/noise/exit fields, is the one structure that makes the next blind spot a data entry, not a new bug.
  Done when: adding a new inbound channel, counter, or control requires only a registry row; `sampo doctor` enumerates all three.

- **wild — Sampo files its own "second ask" before the user sends it** (FEATURE) — 5 — L — high — fore
  Why: The blind-spot list proves the user's *second* message (the correction) is where trust breaks. Nobody asks: can Sampo predict the second message from the first, and act on the prediction *before* it's typed? (Earlier "forecaster" ideas predict the next steer but not the *next* steer of an already-sent message — the correction to what Sampo just claimed.)
  Done when: after any "done" claim, a local model generates the likely correction; if it names a real gap, Sampo revises before replying.

- **Gap: no idea covers "the user's intent across sessions is not the same as in one"** (FEATURE) — 3 — M — med — continuity
  Why: T-4168/4169 and the rename history show intent that was true last session (a setting, a preference, a "the box is X") silently becomes false next session. The class: no idea says "re-derive standing intent per session, don't inherit it."
  Done when: at session start, Sampo re-checks N standing intents against current state and reports which drifted.

Next question: For each of the five 4161–4165 asks, which *other* user surfaces (phone, voice, a second laptop) would have hit the same boundary — and is there a registry that lists all of them?
Next question: Which of Sampo's counters today has no `self_noise` field, and what does its raw "failure" stream look like when its own parse-fails are subtracted?
