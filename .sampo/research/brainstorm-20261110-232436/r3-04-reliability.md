# Brainstorm — lens: reliability

- **Make the merge train the reliability spine** (capability map) — FEATURE — value 5 — effort L — risk med — category: performance/reliability
  Why: The Board shows the merge train running at the gate, but no idea yet treats *merge order* as a reliability signal. A green main that is *sequentially* safe (every landed task leaves the tree in a state where the next task’s tests pass) is a stronger guarantee than “CI green at this commit.” Evidence: T-1231 “Foreman beats Claude Code on the duel” is deferred; the train exists but isn’t scored for cumulative safety.
  Done when: `sampo train replay` runs the last N landed tasks in order on a clean checkout and reports “tree stayed green throughout” or names the first commit that broke it.

- **Score every landed task for “would it survive a cold restart?”** (capability map) — FEATURE — value 4 — effort M — risk low — category: reliability
  Why: The long-session analysis found “fixed” was reported without checking the real thing (54 steers). A cold-restart probe kills the session, re-runs the task’s verify command from a fresh context, and only then marks done. This is the *strongest* version of “require fresh evidence” but scoped to the moment of landing, not every reply.
  Done when: a task closed with `--cold` passes its verify command in a new shell with no session state; the task’s evidence record includes the cold-run exit code.

- **Treat “the user is waiting” as a SLO violation with an alarm** (capability map) — FEATURE — value 5 — effort M — risk low — category: performance
  Why: The user’s words: “the user reported one screen still broken 10 times in 29 h.” The idle gap (T-4157: 10.5 h idle) is a reliability failure *for the user*, not just for the agent. A live “time since last user-visible progress” counter that alarms at 10 min (configurable) turns silence into a first-class failure state.
  Done when: the Board panel 7 (Sampo’s state) shows a live “last progress: X min ago” counter; at the alarm threshold, the next heartbeat either starts work or files a `samo pause --until` with a reason.

- **Every guard refusal is logged with a “next step” suggestion** (capability map) — FIX — value 4 — effort S — risk low — category: developer experience
  Why: T-4162: 98 of 146 blocks were parse-gaps, not dangers. T-4164: a self-matching pgrep/pkill refusal was hit 106 times in one session. The guard *knows* it refused; it should also know the minimal rewrite. This turns a dead-end into a one-step recovery.
  Done when: every guard refusal in the session log includes a `suggestion:` line naming the exact command that would have passed, or “no known rewrite.”

- **Measure “steer density” as a live health metric** (capability map) — FEATURE — value 5 — effort M — risk low — category: reliability
  Why: The user typed 573 messages, ~210 steers, ~70% repeats. Steer density (steers per finished task) is the single number that captures “is the agent thinking through the problem before I do?” A live counter on the Board, with a 7-day trend, makes the core complaint measurable and trackable.
  Done when: the Board shows “steers/task: X.X (7d: ↑/↓)”; a regression alarm fires when the 7-day mean crosses 2.0.

- **wild — Sampo runs a “chaos session” nightly: it replays yesterday’s session on a local model and counts how many steers it would have prevented** (capability map) — FEATURE — value 4 — effort L — risk med — category: reliability
  Why: The user asked for “massive improvements … not just simple things.” A local-model replay of the actual session is the *only* way to measure whether the new mechanisms (pre-flight, steer-class injection, cold-restart) actually *would have* caught the 54 “fixed without checking” moments. It’s a held-out test set built from the user’s own pain.
  Done when: `sampo chaos --replay` produces a report: “Yesterday: 54 steer-risk moments. With current mechanisms: 41 caught. Net: 13 prevented.” The number moves with each mechanism added.

- **wild — “Trust decay” detector: if the same class of steer appears 3 times in 7 days, Sampo files a *meta-task* to find why the existing mechanism failed** (capability map) — FEATURE — value 5 — effort M — risk low — category: reliability
  Why: The user said “keep improving on them.” A steer-class that repeats 3× means the *mechanism* for that class is broken, not just the instance. Filing a meta-task forces Sampo to diagnose its own diagnosis. This is the “agents of agents” lens applied to reliability: the system debugs its own failure modes.
  Done when: 3 steers of class “verify-before-done” in 7 days → Sampo files `T-n: why does the cold-restart probe miss class X?` with the 3 steer lines as evidence.

- **wild — The user’s 573 messages become a *regression test suite*: every new mechanism must pass “would it have prevented steer #k?” for a random sample of 20 past steers** (capability map) — FEATURE — value 5 — effort L — risk med — category: reliability
  Why: The user’s own words are the ground-truth dataset. Treating them as a *test suite* (not just a log to mine) means every reliability improvement is validated against real pain before it ships. This is the “distil frontier traces” idea turned backward: the user *is* the frontier.
  Done when: `sampo test --steers` runs a new mechanism against 20 random past steers and reports pass/fail; the gate for landing the mechanism is ≥15/20.

- **Make “the other machine” a first-class probe before any “shipped” claim** (capability map) — FIX — value 4 — effort S — risk low — category: security/reliability
  Why: T-4165 (JARVIS box commits) and the “one state across machines” steer. If Sampo says “shipped,” it should mean *on all machines the user runs it on*, not just this one. A cross-machine probe before the ship gate closes that gap.
  Done when: `samo ship` runs the verify command on the JARVIS box (or its last-known-good state) before declaring the task shipped; a mismatch blocks the ship with a diff.

- **Every “done” claim includes a *falsification sentence*: “This would be wrong if …”** (capability map) — FEATURE — value 4 — effort S — risk low — category: reliability
  Why: The 54 “fixed without checking” steers are the root. Requiring a falsification sentence forces the agent to name the specific condition under which its claim is false, which is the *minimal* check that distinguishes “I ran the test” from “I verified the real thing.” It’s one sentence, zero extra turns.
  Done when: every task close in the ledger includes a `falsify:` line; a cold-read Haiku check flags any close missing it.

- **The Board’s “Sampo’s state” panel shows a live *reasoning trace*, not just a status** (capability map) — FEATURE — value 4 — effort M — risk med — category: developer experience
  Why: The user asked for “your ability to think, reason, find issues before I do.” The Board currently shows *what* Sampo is doing, not *how it’s thinking*. A one-line live trace (“Checking if T-4161’s fix covers mid-turn messages…”) makes the agent’s reasoning *visible* and therefore *auditable* in real time.
  Done when: panel 7 on the Board shows a scrolling one-line trace of the current reasoning step; the line updates at most once per 5 seconds.

- **A “reliability scorecard” that maps every mechanism to the steer-class it stops** (capability map) — FEATURE — value 4 — effort M — risk low — category: reliability
  Why: The session found “detectors that only print a line … changed nothing.” A scorecard that says “cold-restart stops 34 of 54 verify-before-done steers” makes each mechanism *load-bearing* and measurable. If a mechanism stops zero steers, it’s dead weight.
  Done when: `samo scorecard` prints a table: mechanism × steer-class × count; the top 3 mechanisms are named in the morning card.

- **wild — Sampo files its own “I was wrong” task the moment a user message contradicts its last claim, with the contradiction as evidence** (capability map) — FEATURE — value 5 — effort S — risk low — category: reliability
  Why: The user’s core complaint: “it not thinking through the problem.” If Sampo *detects* its own error (user message contradicts last claim) and *files a task* with the exact contradiction, it turns the user’s correction into a *first-class failure* in the system, not just a log line. This is the “self-matching refusal” idea applied to claims.
  Done when: a user message that contradicts the last `done:` claim triggers an automatic `samo task add --type self-miss` with the two lines as evidence.

- **Make the *absence* of a steer a signal: if a task that historically generated steers completes with zero, flag it for review** (capability map) — FEATURE — value 3 — effort S — risk low — category: reliability
  Why: Inverse signal. If a task type (e.g., “fix UI bug”) historically produced 5 steers per run and this run produced 0, either the fix is genuinely better *or* the verification was skipped. The absence is a *risk*, not a success.
  Done when: `samo check --inverse` flags any task whose steer count is < 0.3× its 30-day median; the flag appears in the morning card.

- **wild — “Steer entropy” as a complexity proxy: high-entropy steer sequences mean the problem is harder; route them to the frontier model, low-entropy to local** (capability map) — FEATURE — value 4 — effort M — risk med — category: performance/reliability
  Why: The user asked for “cost” improvements. Not all tasks are equally hard. Steer entropy (Shannon entropy of the steer-class distribution over the last N tasks) is a *live* complexity signal. High entropy → frontier model; low → local model. This makes routing *adaptive*, not size-based.
  Done when: `samo route` uses the last 10 tasks’ steer-class entropy to choose the model; the Board shows the current entropy value.

Next question: Which of the 54 “verify-before-done” steers were caused by the *same* mechanism failing (e.g., cold-restart probe not running) vs. *different* mechanisms each failing once? The answer determines whether the reliability scorecard needs per-mechanism counts or per-steer counts.
Next question: Does the “chaos session” replay need the *full* session transcript, or would the steer lines + task close lines be sufficient? The answer determines the storage footprint and whether the replay can run on the JARVIS box without pulling 1.2 GB of transcripts.
