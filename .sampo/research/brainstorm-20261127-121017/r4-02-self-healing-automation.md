# Brainstorm — lens: self-healing automation

- **Break lock cycles by evicting the youngest waiter** — FIX — value 5 — effort M — risk med — category: locks
  Why: the land holds the project lock past 5 s while the runner waits on it, and the runner's exit kills live builders (T-7195). Nothing sees the cycle. The healer should build a wait-for graph over the project lock, suite slot and land, and when a cycle forms, preempt the youngest waiter and file a receipt. Assumption: the lock holder and waiters are recorded.
  Done when: a test with a land holding the lock while the runner waits on it resolves in under 10 s without any builder dying.

- **Widen a denied reviewer's read path once, then re-run** — FIX — value 5 — effort S — risk low — category: pilot reviews
  Why: lens reviewers get Read/Grep silently denied outside their allowed dirs, and the cheap lens then answers "changes needed" (E, T-6296). The denial path is in the child's permission log. The healer should add exactly the denied path to the read allowlist, re-run that lens once, and file a finding if it is denied again.
  Done when: a fixture lens denied on one out-of-scope path is re-run once with that path added and returns a verdict, not "changes needed".

- **Confirm an alarm with a second independent probe before paging** — FEATURE — value 4 — effort S — risk low — category: alarms
  Why: alarms fire on one signal (lane age, lead turn count, landing flatline), so a single noisy sample pages the user. The healer should re-measure through a different path (for example git refs against the state file) and page only when both agree.
  Done when: a fixture where the state file is stale but git shows progress raises no page, and a fixture where both are stale pages once.

- **Repair a non-conforming child reply before counting it lost** — FIX — value 4 — effort S — risk low — category: brainstorm parsing
  Why: one of six lens replies failed with "no ideas in the required format" though it had idea lines (the reliability lens). A local model should reformat the raw reply into the schema, and the parser should validate it. Only a reply that still fails is counted lost.
  Done when: the saved raw reply of the reliability-lens failure parses to at least one idea after repair, and a deliberately garbled reply is still reported lost.

- **Tag every child process and reap survivors by tag** — FIX — value 4 — effort S — risk low — category: process hygiene
  Why: a runner exit kills builders, and a child that double-forks can leave the process group. Each child should carry an environment tag (for example SAMPO_LANE=<id>, with a run epoch). A sweep should kill tagged survivors whose owning runner is gone, and the sweep should be recorded.
  Done when: a child that double-forks is found and killed by the tag sweep after its runner is killed, and the receipt names the lane.

- **Checkpoint every healer and undo it if the check stays red** — FEATURE — value 4 — effort M — risk med — category: safe repair
  Why: 52 lanes need hand closes, and healers that edit lanes can make things worse with no undo. Each healer should take a git-ref checkpoint first, run its post-heal check, and restore the checkpoint automatically when the check stays red. Assumption: lanes are git worktrees, as the pack implies.
  Done when: a healer forced to leave a failing check is rolled back to its checkpoint, the lane's tip is byte-identical to before, and the rollback is logged.

- **Explain lost mod rendering by probing causes in cost order** — FEATURE — value 4 — effort M — risk low — category: mod rendering
  Why: this answers an open question from earlier brainstorms: when the mod stops styling, the cause could be a missing renderer, a load failure, a stale installed version or a host change. Nothing tells them apart. The healer should probe each in order of cost, record which one matched, and apply only the matching fix.
  Done when: four fixtures (renderer missing, load error, stale version, host change) each produce the correct single cause label and fix.

- **Keep a warm standby builder for every pool slot** — PERFORMANCE — value 3 — effort M — risk med — category: builder pool
  Why: when a builder dies, its lane waits for the next runner pass to start a replacement, which adds minutes to a stall (the 16-wide pool). Pre-warming one standby session per slot lets a dead builder be replaced within seconds. Assumption: idle standby sessions cost little.
  Done when: killing a builder mid-lane hands the lane to the standby within 10 s, measured on the pool test.

- **Cap what healing may spend, relative to the work it saves** — FEATURE — value 3 — effort S — risk low — category: cost control
  Why: the standing rule makes cost a first-class goal, and weekly usage is on pace to run out early. Each healer should have a budget as a fraction of the stalled work's measured cost, and it should stop healing when a repair costs more than the stall it fixes.
  Done when: a stall whose estimated cost is below the healer's budget gets no model call, and the receipt shows the skipped heal.

- **Wild — Dream-time repair proposals for yesterday's failed lanes** — FEATURE — value 4 — effort M — risk med — category: overnight repair
  Why: wild. Overnight, the system replays each failed lane in a scratch clone with several candidate repairs proposed by a local model, and keeps only the repairs that turn the lane green and pass a cold review. Results go to a morning sheet as proposals and never land on their own.
  Done when: a fixture failed lane gets a candidate that passes its test in a scratch clone, and the proposal appears on the morning sheet with its diff and no merge.

- **Wild — Share proven repair recipes across the user's machines and projects** — FEATURE — value 4 — effort L — risk high — category: fleet immunity
  Why: wild. A repair that heals a failure signature on one machine (for example a refusal code plus its fix) is exported as a hash-addressed recipe, offered to the user's other machines and projects as a proposal, and applied only after a local check passes. Assumption: recipes contain no private paths or strings, so they must pass the redaction check first.
  Done when: a recipe exported from one fixture repo is applied on a second fixture repo after its local check, and a recipe containing a private path is refused by the redaction check.

- **Wild — Let the healer's own spend fall when the user's weekly budget tightens** — FEATURE — value 3 — effort S — risk low — category: budget-aware healing
  Why: wild. When projected weekly usage nears its limit, the healers switch from model-based repairs to deterministic ones only, and the runner's own loop is the only thing healed by model calls. This keeps the important repairs running without spending what is left.
  Done when: with the budget forced to near-exhaustion in a fixture, a model-based healer is skipped and only the deterministic runner-loop heal runs.

Next question: When a repair succeeds, what evidence proves the original stall cleared for the user and not only for the healer's own check?
Next question: Which healer actions are reversible by a checkpoint and which touch outside state (remote pushes, sent messages, deleted worktrees) that no undo can reach?
