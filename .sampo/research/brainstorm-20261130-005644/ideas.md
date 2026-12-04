# Ideas by round (deduplicated titles; details in the lens files; "near T-…" names a finished task that shares most of an idea's words)
Ideas: 42 distinct (the bullets under Round, Deepened and Cross-bred; the tallies below are counts, not ideas)

## Round 1
- Stamp every lane with a stage clock from done to trunk — near T-4950 (done): FIX: test_bench_hooks.StageBench gates the hook's stage-clo…
- Give each stage a time budget, and move a lane to its fallback path when it breaches
- Land the green prefix of a lane's commits and file the rest — near T-5912 (done): The land never spends its train time re-closing leftovers t…
- Quarantine refusal hot spots after the third refusal of the same gate
- Keep waiting lanes rebased continuously so conflicts surface while context is warm
- Drain the 315-item ship backlog with one amnesty pass
- Age lanes in the ready queue so the oldest jumps ahead — near T-3796 (done): Sampo lane land orders the lanes it trains by brief id, so …
- Route each returned-not-landed lane by its return reason, with a deadline — near T-6101 (done): Haiku is the default Claude model everywhere Sampo picks on…
- Scale reviewer concurrency with ship-queue depth
- Show each lane's landing ETA at done, and explain every miss in the morning receipt
- Wild: Give the ship queue its own merge-captain agent and take landing away from the lead
- Wild: Land low-blast-radius lanes first and review them after, with automatic revert on a finding
- Wild: Rebuild a lane from its brief on today's trunk once it is 24 h old, and race the rebuild against the rescue
- Hand each lane's whole lifecycle to the runner at dispatch; the lead hears only typed exceptions
- Give each lane a disposable steward session; the global lead sees only cross-lane events
- Replace Bash-string `fm` commands with typed tools whose arguments are enums
- Answer exceptions by picking a letter from a ≤300-token card — near T-2788 (done): Sampo's theme is the illustrated forge (12-forge-illustrate…
- Memoize every lead read by state hash and answer "unchanged since turn N" — near T-6815 (done): Batch: `sampo digest` ends with one `cards:` l…; `sampo gra…
- Run routine lead turns on Haiku; escalate to the planner model only on cards outside the table
- Publish lead tokens per landed lane nightly and ratchet it — near T-5950 (done): sampo cost --per-lane: tokens per landed lane split lead, b…
- Refuse a lead wake for a lane that already has a pending runner action
- Land the decision log, not the conversation: each lead decision writes one line, and the next turn loads only lines since its last decision
- Batch exception cards across lanes into one turn every N minutes — near T-6770 (done): Batch: T-3949 measure: after 100 builder and r…; RESEARCH: …
- Run a night with zero lead turns as a control
- Learn a decision table from 20,934 logged lead turns and serve it before any model call — near T-6815 (done): Batch: `sampo digest` ends with one `cards:` l…; `sampo gra…
- Let lanes settle footprint clashes peer-to-peer through a deterministic arbiter
- Bill each lane in lead-attention credits and park any lane that exceeds 3
- Stamp every lane death with a cause code when it happens — near T-6104 (done): Sampo lane recover counts a returned Claude builder as aliv…
- Route recovery by death cause, never a blind full restart
- Preempt the context cutoff: force commit and report at 80% of window
- Deliver reports through a file outbox with an ack, not the return message
- Detect stalls by progress fingerprint, not by liveness
- Supervise lanes with a deterministic supervisor tree, not lead polling
- Salvage a dead lane's tip into a report before anyone retries
- Fence lane leases with a token so a zombie lane can't write after takeover
- Make lane start idempotent on task plus base tree — near T-1845 (done): FIX: fm task prove names the changed non-test files it copi…
- Send thrice-dead lanes to a dead-letter queue with a one-line diagnosis
- Kill builders at random points in CI and assert no lost work — near T-0679 (done): Milestone: Features — Resilience, state and simplicity
- Record tool I/O so a dead lane replays to its death point with no model calls — near T-4838 (done): T-3157 part 4: the calling-card authoring loop: card reques…
- Forecast lane death from the context-growth slope and split before it happens
- Fly a black-box recorder in every subagent and file repeat crash shapes as tasks
- Run a hot standby for lanes in high-death classes

## New ideas per lens
- landing latency: builder done to on trunk in under 2 hours for every lane: 13
- the lead's own cost: cut lead turns and context per landed lane by 10x: 14
- reliability: lanes and subagents that die, stall or never report: 15

## Coverage (ideas per category)
- reliability 16
- performance 8
- observability 2
- user value 2
- agents 2
- simplicity 2
- delight 1
- cost 1
Thin (0-1 ideas): security, privacy, ui, devices, developer experience, docs, delight
