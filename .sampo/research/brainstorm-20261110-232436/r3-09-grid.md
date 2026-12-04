# Brainstorm — lens: grid

Surfaces: web UI (Board), CLI (`sampo`/`fm`), the drive (session loop), hooks/guard, local model lanes, the JARVIS box (remote), the merge train, the morning card, idle/overnight, the 9-panel Board. Actors: the user, the frontier agent, a local model, an unattended run, a remote box.

Failure modes per cell: missing (no probe), wrong (false "done"), slow (idle/queue), unsafe (parse-gap counted as risk), unclear (user can't see why).

- **Probe every done-claim against the real surface before it ships** (cell: agent×wrong, CLI×wrong) — SECURITY — value 5 — effort M — risk low — category: verification
  Why: 54 steers were "fixed" reported while the web UI was still broken (T-4157, the pack's largest root); no live probe gates the claim.
  Done when: a `sampo ship` of a task whose done-claim has no passing live probe (web load, exit code) is refused and the task reopens.

- **Count guard parse-gaps as a separate counter, never as risk** (cell: guard×unsafe, agent×wrong) — FIX — value 5 — effort S — risk low — category: reliability
  Why: 98 of 146 JARVIS blocks were parse gaps, not dangers (T-4162), and the risk budget stepped autonomy down on them.
  Done when: `fm exam scorecard` reports parse-gaps and real-risk as two numbers, and a parse-gap no longer lowers the autonomy tier.

- **Auto-lift `sampo pause --until` on the condition it paused for** (cell: CLI×slow, unattended×unclear) — FIX — value 5 — effort S — risk low — category: control
  Why: "pause until 1 am" idled the session 10.5 h and needed the user to lift it (T-4165); the pause is a flag, not a state machine.
  Done when: a `--until 01:00` pause clears itself at 01:00 with one log line, no user message required.

- **Pre-stage the user's next steer and show it on the Board** (cell: agent×missing, web UI×unclear) — FEATURE — value 4 — effort L — risk med — category: foresight, wild
  Why: ~70% of steers repeat something already said; a local model on the 573-message history can forecast the next one (assumption: enough signal in one user's corpus).
  Done when: the Board shows a "forecast" line, and a 10-run replay shows it pre-staged a fix for at least 3 of 5 held-out steers.

- **Verify the real web surface, not the log, before "fixed"** (cell: web UI×wrong, agent×wrong) — FIX — value 5 — effort M — risk med — category: verification
  Why: the docked pane and screen broke 10 times in 29 h while replies said "live" (T-1217, T-4157); the log and the rendered UI disagree.
  Done when: a "fixed" claim touching a surface is blocked until a headless render of that surface matches the claimed state.

- **Classify every re-ask as miss vs status-poll** (cell: user×unclear, agent×wrong) — FEATURE — value 4 — effort S — risk low — category: trust
  Why: a re-ask means "this missed" or "checking progress" (left-over question); the agent can't tell, so it re-answers and loses trust.
  Done when: a re-ask within N turns of an unchanged claim is answered with the original evidence plus a status, not a new answer.

- **Local-model best-of-N with a hard verifier for S/M tasks** (cell: local model×slow, unattended×wrong) — FEATURE — value 4 — effort L — risk med — category: cost, performance
  Why: the user wants local models to "reach your capability" cheaply for all sessions (pack session-find); N local runs + verifier cuts frontier spend.
  Done when: a held-out S task set shows local best-of-N passing at ≥ frontier pass-rate − 10% at ≤ 1/5 the cost.

- **Reconcile live settings to what the user said, not memory** (cell: CLI×wrong, agent×wrong) — FIX — value 4 — effort M — risk med — category: settings
  Why: "settings drifting from what the user said" is a named root (session-find); memory holds a preference, nothing enforces it.
  Done when: a drift check compares on-disk settings to the standing-intent source each session start and files a reconcile task on mismatch.

- **Check sibling boxes for the same bug before "done"** (cell: remote box×missing, agent×wrong) — FEATURE — value 4 — effort M — risk med — category: reliability
  Why: the JARVIS box fixed bugs the user reported twice (T-4166, JARVIS box's 9d09d60c); nothing probes the remote for the same class.
  Done when: before "shipped", a remote probe runs the task's verify command on the JARVIS box and a mismatch blocks the close.

- **Treat idle as a bug: heartbeat starts work or says why** (cell: unattended×slow, agent×missing) — FEATURE — value 4 — effort S — risk low — category: autonomy
  Why: "idle until told continue" is a named root (session-find); the agent waits instead of asking why it's stopped.
  Done when: after 10 min idle with ready tasks, the drive either starts a lane or logs one sentence of why it can't, with no user "continue".

- **Generalize one steer to its class and tripwire the class** (cell: agent×missing, user×wrong) — FEATURE — value 4 — effort M — risk med — category: learning
  Why: ~70% of steers repeat; a steer should become a class rule applied at decision time (session-find, left-over question).
  Done when: a second occurrence of a steer class is caught by the class rule before the user types it, counted on the reliability scorecard.

- **A "trust dial" that explains every autonomous act** (cell: user×unclear, web UI×unclear) — FEATURE — value 3 — effort M — risk low — category: delight, wild
  Why: full autonomy without visibility is the user's unasked fear; a dial that narrates each unattended act makes trust visible.
  Done when: the Board lists each autonomous act with a one-line why, and setting the dial lower makes the next act require confirmation.

- **Speculative user-ghost pre-computation of the reply** (cell: agent×wrong, local model×slow) — FEATURE — value 3 — effort L — risk high — category: foresight, wild
  Why: before any reply, a local model simulates the user's next message from the reply's own claims; if a gap shows, the reply is revised (assumption: a small model can catch the claim gap cheaply).
  Done when: on a 20-reply sample, the ghost flags a gap in ≥ 5 replies that a human would also flag, at < 1 s each.

- **Make "I don't know" a first-class state, not a failure** (cell: agent×unclear, user×unclear) — FEATURE — value 3 — effort S — risk low — category: trust
  Why: reporting "fixed" without knowing (largest steer root) is the failure; an explicit "unverified, here's why" state costs trust nothing and catches the miss.
  Done when: a done-claim with no probe is rendered as "unverified" on the Board and the morning card, never "fixed".

- **A "near-miss" receipt filed the moment Sampo catches its own would-be steer** (cell: agent×missing, unattended×wrong) — FEATURE — value 3 — effort M — risk med — category: reliability, wild
  Why: the user wants Sampo to find problems "before I do"; a near-miss receipt proves the mechanism fired before the user typed, and feeds the scorecard.
  Done when: each caught near-miss is filed with the steer it preempted, and the weekly "you didn't have to say that" count rises with it.

Cells left empty:
- **web UI×slow** — no evidence of a slow render path in the pack; a perf idea here would be ungrounded.
- **local model×unsafe** — local models have no guard path yet in the pack (no evidence), so no unsafe cell.
- **remote box×slow** — no latency data on the JARVIS box in the pack.
- **user×unsafe** — the user holds no guard; unsafe is always the agent/guard side.
- **hooks×missing** — hooks exist (Stop, guard); a missing-hooks cell would just duplicate the verification ideas above.

Next question: Does the JARVIS box run the same done-claim probe and parse-gap counter as this machine, or is the remote still a blind cell the morning card can't see?
Next question: Which fixed caps (wave size, breaker thresholds, SESSION_K) were measured versus guessed, and would the box's own latency data overturn any of them?
