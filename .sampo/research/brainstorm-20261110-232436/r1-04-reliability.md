# Brainstorm — lens: reliability

Reliability lens: the pack’s own evidence is brutal. Sampo *said* “fixed” 54 times without looking; a pause lifted itself and idled 10.5h; the Stop hook nagged 103× while the gate was still running; the risk budget counted parse failures as danger (106/6); a self-matching pgrep refusal repeated 106 lines in one session, 3 more the next. The user’s core complaint is that exists ≠ used ≠ effective. So reliability here means **mechanisms that close the loop and hold their own state**, measured by which steer stops.

- **Report only after an observation, not a claim** (FIX) — value 5 — effort M — risk med — category: verification
  Why: T-4157’s largest root: “fixed” reported without checking the real thing; a user reported one screen broken 10× in 29h while replies said it was live. Every “done/fixed/landed” claim gets a mandatory live probe (the real file, the real URL, the real test module) whose exit code is attached before the message is allowed to exit.
  Done when: in a scripted session, a fix that does not actually change the target is rejected and the user is told the probe failed; zero “live” claims without an attached observation.

- **One state machine for pause/stop/hold, self-clearing** (FIX) — value 5 — effort M — risk low — category: state
  Why: T-4165: `pause --until 1am` needed the user to lift it; scripts around it were refused; session idled ~10.5h. One object owns paused/running/gated and its own timer lifts itself, announcing each transition; no external script can wedge it.
  Done when: `sampo pause --until T` in a test lifts at T, resumes work, and emits a transition event, with no user action.

- **Guard reasons are typed, and parse-failures stop counting as risk** (FIX) — value 4 — effort S — risk low — category: safety
  Why: T-4162: “106 of 6”; 98 of 146 blocks were parse gaps, not dangers, and autonomy was stepped down wrongly. The guard emits a structured `reason` enum; only genuine danger reasons move the risk budget; `unparseable` is logged, never counted.
  Done when: a session full of unparseable refusals shows risk budget unchanged and the count labelled parse-gap.

- **Stop hook goes quiet while its own gate is running** (FIX) — value 4 — effort S — risk low — category: noise
  Why: T-4163: nagged 103× while the gate that produces the evidence was still running. The hook checks the gate’s in-flight state and suppresses until it resolves, then fires once.
  Done when: a task whose gate is running produces zero mid-gate nags and exactly one final signal.

- **Refusal memory: a refused command and its named rewrite are never re-hit** (FIX) — value 4 — effort M — risk med — category: loops
  Why: T-4164: the self-matching pgrep/pkill refusal returned 106 lines in one session, 3 more in the next session’s first 2 minutes. Refusals are stored with their suggested fix; a re-try of the identical or self-matching form is blocked once, pointing at the fix, instead of looping.
  Done when: replaying a session with a repeated refusal shows one block + pointer, not N retries.

- **Mid-turn (queued_command) messages are steers and are counted** (FIX) — value 4 — effort S — risk low — category: capture
  Why: T-4161: 56% of one session’s 390 messages and 64% of JARVIS’s 183 arrived mid-turn and were never counted by mining or hooks. The steer hook keys off the event, not the turn boundary, so `queued_command` attachments are classified like typed steers.
  Done when: a session with N mid-turn messages reports N in the steer count, not 0.

- **Every long-horizon run replays its planted faults** (FEATURE) — value 5 — effort L — risk med — category: resilience
  Why: the standing long-horizon tier already defines forced compaction, killed session, usage-limit pause, misleading test. Make the suite re-run those faults automatically on every capability before it is scored, so a regression is caught by the harness, not by the user.
  Done when: a capability that loses a task under an injected killed-session fails the suite before the user ever sees it.

- **Cross-session promise ledger: a “Next:” is a contract** (FEATURE) — value 5 — effort M — risk med — category: continuity
  Why: user words: “each reply’s ‘Next:’ is recorded and the next turn that doesn’t start it is told ‘you said X next’”; promises dropped between steps. A persistent ledger records each promise; the next turn checks it and, if unstarted, surfaces it before answering.
  Done when: a scripted two-turn session that skips a stated next action receives the “you said X next” reminder automatically.

- **The local model is promoted by measured agreement, not by vibes** (FEATURE) — value 5 — effort L — risk med — category: cost
  Why: user wants local models to “reach your capability … measured on real tasks against the frontier model … cut time and cost by an order of magnitude.” Each task the local model does is scored against the frontier result; a local model earns a task class only when its agreement over N held-out tasks crosses a bar, and loses it if it drops.
  Done when: the fleet shows per-class local-model win-rates against the frontier, and a class reassigns automatically on a measured drop.

- **wild: Sampo self-simulates the user before acting** (FEATURE) — value 5 — effort M — risk high — category: foresight
  Why: 97% of the time the agent already had what it needed; the user shouldn’t send the message. Before each action, a cheap local pass predicts the user’s next 2–3 messages (the ones that would steer it) and checks the plan against them; a collision blocks or re-plans. Measured by the steer rate per task dropping.
  Done when: on the held-out session corpus, predicted-then-avoided steers exceed actual-user steers by a margin, and the per-task steer count falls.

- **wild: a “lie detector” that replays every done-claim against the repo state** (FEATURE) — value 4 — effort M — risk med — category: verification
  Why: “fixed” without checking is the biggest root. A background pass takes each closed “fixed/landed” task, re-runs its real probe against current repo state, and flags any that no longer hold (a regression, a wrong close, a lie).
  Done when: an injected closed-but-broken task is flagged by the replay within one cycle.

- **wild: Sampo files its own regression the user would have reported** (FEATURE) — value 4 — effort L — risk high — category: autonomy
  Why: user: “find issues/problems before I do … this is something I shouldn’t even need to say.” After each change, a free (zero-token) pass diffs behaviour against the user’s standing intent and the recent steer history; a predicted repeat-steer becomes a filed task with a proposed fix before it can happen again.
  Done when: on the JARVIS corpus, N of the historically user-reported regressions are pre-filed as tasks before a user message.

- **Reliability scorecard: which steer stopped, per mechanism** (FEATURE) — value 4 — effort S — risk low — category: measurement
  Why: the pack says every idea must name which steer stops and which number moves. One card maps each mechanism above to its target steer count and trend, so “effective” is a number, not a claim.
  Done when: the card shows, per mechanism, the steer class it targets and the before/after count, updating on new sessions.

- **wild: chaos-on-idle — Sampo attacks itself when nothing else runs** (FEATURE) — value 3 — effort M — risk high — category: resilience
  Why: idle capacity is a real feature in the pack. When lanes are free and load is low, Sampo runs its own fault-injection suite against itself (kill its session, corrupt its ledger, inject a misleading test) to prove its recovery paths hold, rather than sitting idle.
  Done when: an idle window produces a self-chaos report with recovery pass/fail per fault.

- **wild: a “what-would-the-user-see” replay for the morning card** (FEATURE) — value 3 — effort S — risk med — category: trust
  Why: earlier question: what would the user notice first if the morning card lied? Before the card is written, replay the exact user-visible sequence (last task, last claim, last error) and assert each line is backed by an observation, not a stored claim.
  Done when: a card line that references an unverified “done” is stripped or flagged before the card ships.

Next question: For the promise-ledger and lie-detector, what is the authoritative “real thing” for each task type (file diff, URL, test module, UI pixel), and is there a single probe interface the whole repo already exposes I can call without writing per-type checkers?
Next question: Which of the five T-416x failures already have a free (zero-token) arm I can build the replay/detector on today, versus which need a model, so I can sequence the cheap-first fix funnel?
