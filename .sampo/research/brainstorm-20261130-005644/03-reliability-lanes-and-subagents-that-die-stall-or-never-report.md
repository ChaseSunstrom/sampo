# Brainstorm — lens: reliability: lanes and subagents that die, stall or never report

- **Stamp every lane death with a cause code when it happens** — FIX — value 5 — effort S — risk low — category: reliability
  Why: 381 builder reports never returned (205 tasks), and the pack can't say whether these were context cutoffs or tool errors. Earlier rounds left this question open, and the right recovery depends on the answer.
  Done when: a test that kills a fake builder by context limit, tool error, API 5xx and SIGKILL records four distinct `death_cause` values, and no unreturned lane in the ledger has a null cause.

- **Route recovery by death cause, never a blind full restart** — FEATURE — value 5 — effort M — risk med — category: reliability
  Why: a dead lane restarts its whole brief today.
  - Transient API errors: retry the same model from its checkpoint.
  - Context cutoff: split the remaining work.
  - Repeated tool error: write a dead-end ledger row, then retry once.
  Done when: replaying the 381 deaths through the router gives no "restart brief" action for any cause except "unknown", and unknown stays under 5%.

- **Preempt the context cutoff: force commit and report at 80% of window** — FEATURE — value 5 — effort S — risk low — category: reliability
  Why: assumption that most of the 381 are cutoffs (subagents run at 55k per call, and thinking re-reads 451M). A builder that reports at 80% never dies silent.
  Done when: a synthetic builder whose context grows past 80% always emits a committed tip plus a schema-valid partial report before it ends.

- **Deliver reports through a file outbox with an ack, not the return message** — FIX — value 4 — effort S — risk low — category: reliability
  Why: 381 lost reports. The return channel is the single point of loss. The builder writes `outbox/<lane>.json` atomically, the lead reads and acks it, and an unacked outbox is re-delivered.
  Done when: a test kills the agent after the outbox write but before its final message, and the lead still closes the lane with that report.

- **Detect stalls by progress fingerprint, not by liveness** — FEATURE — value 4 — effort S — risk low — category: reliability
  Why: 20 to 22 lanes are parked past 2 h and 315 items wait at ship. A live process that hasn't changed its HEAD, test result or edit set in N minutes is stalled. Name it stalled and act on it.
  Done when: a lane looping on the same read for 15 minutes is flagged `stalled` with its last fingerprint, while a slow but committing lane is not.

- **Supervise lanes with a deterministic supervisor tree, not lead polling** — FEATURE — value 4 — effort M — risk med — category: reliability
  Why: 366 lead turns were started by an agent finishing and 145 by monitor events, each at about 110k cache read. Timeouts, restarts and backoff are plain rules, Erlang style: one-for-one restart with a max of 2 restarts per hour. The lead is woken only when the supervisor gives up.
  Done when: in a replayed day, lane deaths that the supervisor recovers produce zero lead turns.

- **Salvage a dead lane's tip into a report before anyone retries** — FEATURE — value 4 — effort S — risk low — category: reliability
  Why: dead lanes discard committed work. A reaper reads the worktree's commits, test logs and touched files, and builds a salvage report so the retry starts from that state.
  Done when: for a killed lane with 3 commits, the retry's first turn sees those commits listed and does not redo them (no duplicate hunks in its diff).

- **Fence lane leases with a token so a zombie lane can't write after takeover** — SECURITY — value 4 — effort S — risk low — category: reliability
  Why: assumption that restarts and per-site resume (already filed) create two writers for one lane. Every write and commit carries a monotonically increasing lease token, and stale tokens are refused.
  Done when: a test revives an old builder after reassignment, and its commit and report are refused with `stale_lease`.

- **Make lane start idempotent on task plus base tree** — FIX — value 3 — effort S — risk low — category: reliability
  Why: crash-retry loops can double-spawn. Keying the spawn makes a repeat dispatch a no-op that returns the existing lane.
  Done when: dispatching the same task twice within 1 minute yields one worktree and one builder process.

- **Send thrice-dead lanes to a dead-letter queue with a one-line diagnosis** — FEATURE — value 4 — effort S — risk low — category: reliability
  Why: 63 lanes returned but did not land in 24 h, and 64 tasks hold 72% of 4,730 gate refusals. Lanes that keep failing drain lead turns. After 3 deaths or refusals of the same cause, the lane is parked with its cause and evidence, and the lead stops spending on it.
  Done when: no task in the ledger has more than 3 consecutive same-cause failures without a `dead_letter` row.

- **Kill builders at random points in CI and assert no lost work** — FIX — value 4 — effort M — risk low — category: reliability
  Why: there is no evidence that any death path is tested. This covers SIGKILL during edit, commit, test run and report write.
  Done when: a CI chaos job with 50 random kills ends with zero orphan worktrees, zero lost commits and every lane either landed or dead-lettered.

- **Record tool I/O so a dead lane replays to its death point with no model calls** — PERFORMANCE — value 4 — effort M — risk med — category: reliability — **wild**
  Why: re-reads cost 294.8M (Read), 106.7M (grep) and 106.0M (sed). A resumed lane is fed its cached tool results as one compact transcript instead of re-reading.
  Done when: a resumed lane's Read, grep and sed tokens before its first new edit are under 10% of the dead run's tokens.

- **Forecast lane death from the context-growth slope and split before it happens** — FEATURE — value 3 — effort M — risk med — category: reliability — **wild**
  Why: assumption that deaths correlate with steep context growth. The forecaster fits tokens per turn after 5 turns and splits remaining sites when the projected total exceeds the window.
  Done when: on a backtest over the 381 deaths, the forecaster flags at least 60% of cutoff deaths at least 5 turns before they happen, with a false-positive rate under 10%.

- **Fly a black-box recorder in every subagent and file repeat crash shapes as tasks** — FEATURE — value 3 — effort S — risk low — category: observability — **wild**
  Why: there is no record of the final calls before a death. Each subagent keeps a ring buffer of its last 20 tool calls, dumped on death. When the same tail appears 3 times, a FIX task is auto-filed.
  Done when: three seeded deaths with the same final tool error produce exactly one filed task citing all three dumps.

- **Run a hot standby for lanes in high-death classes** — FEATURE — value 3 — effort M — risk med — category: reliability — **wild**
  Why: the p90 time to land is 179 h, and deaths add full retry latency. For lane classes whose death rate is above 20%, a Haiku standby tails the checkpoint and takes over within a minute.
  Done when: for those classes, median time from death to resumed progress drops below 2 minutes, and standby spend stays at or below 5% of class spend.

Next question: Of the 381 unreturned reports, how many lanes had already committed work that passed its tests? That is the salvage value the pack can't show.
Next question: What is the time from lane death to the lead noticing, and how many lead turns does each death cost before recovery starts?
