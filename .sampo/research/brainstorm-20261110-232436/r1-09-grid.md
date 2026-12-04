# Brainstorm — lens: grid

Surfaces: web UI (Board, `sampo watch --web`), CLI (`fm`/`sampo`), desktop tray, hooks/gates (Stop, evidence, guard), merge train/ship, remote JARVIS box, unattended rounds, local-model lanes. Actors: user, agent (frontier), local models, other agents (JARVIS), unattended run.

- **Verify the real surface before reporting "fixed" (web UI)** — FIX — 5 — M — low — verify
  Why: T-4157: 54 steers, one screen "broken" reported 10× in 29h while replies said live. A headless render of the exact pane the task names must pass before a close line is filed.
  Done when: a task whose evidence lacks a live-surface check cannot mark closed; a deliberately broken pane blocks the close.
- **Replay the user's last message as the next-turn gate (agent)** — FEATURE — 5 — M — med — thinking
  Why: "the agent thinks the problem through before the user has to." Before acting/replying, one short self-question names what the user will say next and what evidence would prove it wrong.
  Done when: on held-out scenarios, re-ask steers drop measurably vs baseline.
- **Local models build S/M tasks in lanes, scored vs Claude (local-model actor)** — FEATURE — 5 — L — med — local
  Why: "use local models… measure their performance." Every S/M task run by a local model records model, cost, tokens, pass/fail; a scorecard compares to frontier.
  Done when: at least one S/M task passes a lane on a local model with the scorecard line present.
- **Surface a live cost/time-per-task number on the Board (web UI)** — FIX — 4 — S — low — cost
  Why: "cut time and cost per finished task by an order of magnitude." The Board already shows CPU-by-kind; add seconds/tokens per closed task, rolling.
  Done when: Board shows per-task cost that matches the ledger for a sample task.
- **Generalize one steer to its class, then apply at decision time (agent)** — FEATURE — 4 — M — med — thinking
  Why: root cause "standing preferences not applied at the moment of a decision." A steer is expanded to its class (steer-expansion exam exists) and re-checked when a new decision touches that class.
  Done when: a preference is applied without the user re-stating it in a new decision.
- **Stale blocks re-checked hourly, then unblocked or re-dated (unattended run)** — FIX — 4 — S — low — unattended
  Why: user-asked feature; T-2996/T-3005/T-3007/T-3123 sit blocked. Each blocker is re-tested (task done? GPU free?) and the task unblocked or re-dated.
  Done when: a blocked task whose blocker clears is auto-unblocked within an hour.
- **Idle capacity starts a lane; land queue ships finished lanes (unattended run)** — FEATURE — 4 — M — med — unattended
  Why: user-asked; free slots + ready tasks >10min starts a lane under the load gate; finished lanes with no running lane enter the land queue.
  Done when: with no user prompt, an idle slot spawns a lane for a ready task and lands it.
- **Unshipped >6h ships on green main, tells why on red (unattended run)** — FIX — 4 — S — med — ship
  Why: user-asked; selfcheck.py:25 only prints. Past 6h green → `sampo ship`; red → notify with why.
  Done when: an unshipped task on green main is shipped unattended within the window.
- **Risk budget counts only real dangers, not guard parse-gaps (agent/CLI)** — FIX — 4 — S — low — safety
  Why: T-4162: 98 of 146 blocks were parse gaps, counted as risk ("106 of 6"), stepping autonomy down. Parse refusals are excluded from the risk count.
  Done when: a parse-gap refusal no longer lowers the autonomy budget.
- **Self-matching refusal is caught once, not hit again (agent)** — FIX — 3 — S — low — safety
  Why: T-4164: self-matching pgrep/pkill refusal recurs (106 lines, then 3 more). A refusal that names its own rewrite is deduped so the agent doesn't re-hit it.
  Done when: a self-referential refusal appears at most once per session.
- **`sampo pause --until` lifts itself (CLI)** — FIX — 3 — S — low — unattended
  Why: T-4165: "pause until 1am" needed the user to lift it; session idled 10.5h. On expiry the pause auto-lifts and work resumes.
  Done when: a pause ends at its time with no user action and the next task starts.
- **Mid-turn messages are counted as steers (hooks)** — FIX — 4 — S — low — steering
  Why: T-4161: 56%/64% of mid-turn queued_command messages were never counted. Steer hooks capture mid-turn attachments.
  Done when: a message typed mid-turn is recorded as a steer in the ledger.
- **wild — The Board becomes a "trust dial" that explains every autonomous act (web UI)** — FEATURE — 5 — M — med — delight
  Why: user distrusts unverified "fixed." Each auto-act (ship, lane, unblock) is logged with its evidence and confidence; the Board shows a live trust score the user can zero.
  Done when: every unattended act on the Board links to its evidence and a confidence line.
- **wild — "Forecaster" predicts the next steer and pre-stages the fix (agent)** — FEATURE — 4 — M — high — thinking
  Why: in ~97% the agent already had what it needed. A cheap local-model pass predicts the user's next 3 messages; if it predicts a known steer-class, the fix is staged (not yet shipped) so the user's message finds it done.
  Done when: on held-out scenarios, a predicted steer is already addressed before the user types it.
- **wild — Distill frontier traces into local-model context on real tasks (local-model actor)** — FEATURE — 4 — L — high — local
  Why: "keep improving… so [local models] reach your capability." Capture frontier-model reasoning traces from closed tasks, condense into scaffolds a local model loads for the same class, then A/B on real tasks.
  Done when: a local model passes a task class using a distilled scaffold at a measured frontier-parity rate.

Left empty: desktop-tray × missing (T-0325 blocked on libappindicator; no other signal); remote-JARVIS × wrong (the box is a source of mines, not a live failure cell to fix here).

Next question: For the "verify the real surface" gate, which surfaces (Board pane, terminal UI, ship receipt) need a live-render check, and what's the cheapest headless render available today?
Next question: Does the local-model scorecard need a fixed held-out task corpus, and which closed tasks are safe to replay unattended?
