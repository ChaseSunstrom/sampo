# Brainstorm — lens: capability map

- **Drive the lead from one event bus, not per-chore hooks** — FEATURE — 5 — L — med — automation
  Why: the gap names polling lands, closing tasks and re-briefing as the lead's tool calls; the pack shows pieces (lane pilot, SubagentStop, automation intake) but no single scheduler that turns every event into a routed headless job with a deadline. This is the spine every other idea hangs on.
  Done when: with `--drive` on, a builder stop → review → fix → accept → land → close completes with the lead making zero tool calls, and the bus logs each hop with a per-hop budget.

- **Type every stage with a default model and maxTurns at the policy chokepoint** — PERFORMANCE — 5 — M — low — cost
  Why: evidence is explicit — "13 untyped Opus review stages used 101.6 Mtok"; T-5706 adds spawn metrics but no policy that refuses untyped/costly launches. Best-in-class (Claude Code managed settings, agent-teams) gates every spawn by risk.
  Done when: a stage with no agentType/model on Opus is refused, and a nightly report shows untyped launches = 0 with Opus-token cost down vs baseline.

- **Risk-scaled ceremony: pick the shortest safe pipeline per task** — FEATURE — 5 — M — med — process
  Why: the user's own words: "waste money by doing the whole process… why isn't there a faster way?" T-5704 is captured but unbuilt. A complete product selects full review for a protected-core change and a single local check for a doc edit.
  Done when: the same task runs the light path under a doc-only scope and the full path under a protected-core scope, with the choice recorded in the brief.

- **Pre-resolve chores at prompt time from the ledger** — FEATURE — 4 — M — low — cost
  Why: second-order on the card ledger; auto-evidence re-ran 81 identical tests, resume briefs skipped re-reading. Pre-computing the brief's facts (outlines, callers, last commit, evidence) at task-open means the builder never re-reads.
  Done when: a recovered lane's first turn reads zero files its brief already carried, verified by the transcript.

- **A "card, hand, or model" receipt on every close** — FEATURE — 3 — S — low — value
  Why: several ledger ideas measure per card, but the user wants saved *turns* proven, not claimed. A per-task receipt that shows the hand-done equivalent and the counterfactual (no card) is the observable unit of "incredibly cheap."
  Done when: each closed task's close note includes the hand-equivalent line and the measured turn/cost saving.

- **Auto-bisect red trunk to the culprit lane** — FIX — 4 — M — med — reliability
  Why: T-5718 trunk-red blocks closes; the pack has cache reports but nothing that, on red, replays lane diffs and names the offending one. Best-in-class CI (bisect) does this.
  Done when: a planted red in one of three parallel lanes is blamed on the right lane in under N minutes, no lead call.

- **Idle-time work: fill gates, builds and review waits** — FEATURE — 4 — M — low — throughput
  Why: Pillar 1 says "never idle while a gate, build, pipeline or review runs"; no idea so far schedules local-card/brainstorm work into that dead time. Cheap local models (JARVIS) are already free.
  Done when: during a 30-minute build wait, the idle lane completes queued local-model chores and the Board shows zero idle seconds.

- **Compact state that survives compaction and the 180k re-read** — PERFORMANCE — 4 — M — med — cost
  Why: the gap says each chore re-reads ~180k context; the startup-line and short-view ideas trim inputs but the lead's own state (queue, lanes, open evidence) is the repeated payload. A pre-compressed, hash-stamped state card collapses it.
  Done when: after compaction, the lead resumes from one ≤1k-token state card and names its next action with no re-read.

- **Capability-gap board that auto-files every missing cell** — FEATURE — 3 — M — low — completeness
  Why: Pillar 2 demands a best-in-class capability map with "every sensible gap becomes a task"; the many repo/parity ideas above list capabilities but none wires a live grid that opens tasks.
  Done when: `fm doctor` prints the grid with each empty cell a filed task id, and a filled cell removes its task.

- **One `sampo why` for any wait, denial or red** — FEATURE — 3 — S — low — UX
  Why: the gap says the lead "only sees exceptions," and the steers forbid mid-run questions; every exception needs a one-line explanation plus next step or the user is left guessing. Repeated across denial/refusal ideas.
  Done when: every red state, Ward denial and usage wait prints a one-sentence cause and the single next step, verified in the final report.

- **Auto-file a task whenever anything waits on a hand-run command** — FEATURE — 4 — S — low — autonomy
  Why: standing rule "keep working the rest of the queue without waiting for a prompt" and T-5719 "everything automated"; today a hand-only step silently halts the drive. A sentinel that detects "only the user can do this" files it and continues around it.
  Done when: a lane that needs a sudo/manual action is auto-parked, a task opened, and the drive proceeds on the next independent task.

- **Record/replay conformance suite for the unattended path** — SECURITY — 4 — L — med — reliability
  Why: reliability is listed thin and the whole mission is unattended; the wild repo-replay ideas cover rivals, but nothing replays *Sampo's own* headless runs to catch regressions in the automation itself. Best-in-class ships a golden session.
  Done when: a recorded real run replays through the new build and any behavioural diff (a new tool call, a cost spike) fails the suite.

- **wild — Ambient Board as a status lamp** — FEATURE — 2 — M — low — delight
  Why: thin ui/delight + a fully-featured product the user would show others; the Board exists but is polled. An always-on glanceable state (heat = running, fire = review, still = idle) makes "never idle" visible without opening anything.
  Done when: the Board's lamp state matches live run state in the snapshot test, and a stranger can read running/review/idle at a glance.

- **wild — Paste a red CI log and get a lane back** — FEATURE — 4 — M — med — recovery
  Why: the user's own pattern is pasting failures and getting fixes; fully-featured recovery turns any pasted red (CI, compiler, traceback) into a scoped, budgeted, auto-run lane without the lead typing a brief.
  Done when: pasting a real red log opens a lane whose scope matches the failing files and runs headless to green, no lead edit.

- **wild — Local-model reflex: a tiny router that learns which chore to pre-run** — FEATURE — 3 — L — high — autonomy
  Why: several ledger ideas measure; none *learts*. Training a tiny local router on the call ledger to predict the next chore (and pre-warm it) is the "incredibly fast" endgame — zero-lead, zero-delay, free.
  Done when: on a held-out set of real task opens, the router pre-runs the correct top chore for ≥70% with no lead call, on a local model only.
