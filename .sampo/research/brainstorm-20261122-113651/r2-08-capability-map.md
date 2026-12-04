# Brainstorm — lens: capability map

- **Prove 10x with a shadow benchmark** — FEATURE — value 5 — effort M — risk low — category: validation
  Why: The pack’s target is "10x cheaper than CC" and "lands faster," but no idea above instruments that claim. Without a dual-run rig comparing Sampo vs. vanilla Claude Code on identical tasks (tokens, wall-clock, first-try rate), every other optimization is unverified. The pack’s "Tonight's measured evidence" is the only data, and it’s Sampo-only.
  Done when: `sampo bench task` runs the same brief through CC and Sampo in parallel, emits a CSV with tokens/cost/wall-clock/first-try-per-stage, and flags regressions >10%.

- **Per-stage cost ledger with live burn dashboard** — FEATURE — value 5 — effort S — risk low — category: cost observability
  Why: The pack says "59% of weekly limit used, projected 199% by Wednesday" and "make cheap a number," but no idea ships a *visible* per-stage (plan, build, review, land) token/cost meter that updates in real time. Without it, the user can’t see where the 2.2%/h burn actually lives, and load-shedding is blind.
  Done when: The Board shows a live bar per stage with cumulative tokens and $, and `sampo cost` prints a table by stage, model, and lane for the last 24h.

- **Token-budget-aware scheduler with per-lane caps** — FEATURE — value 5 — effort M — risk med — category: cost control
  Why: The pack’s focus areas include "cost and token usage" and "10x cheaper," but no idea above implements a hard per-lane token cap that triggers load-shedding (drop to local model, reduce maxTurns, or pause) before the weekly limit is breached. The 199% projection is a fire without a sprinkler.
  Done when: Each lane has a `token_budget` field; when spend hits 80%, the scheduler auto-degrades to JARVIS local model for remaining stages and logs the downgrade.

- **First-try rate as a first-class metric** — FEATURE — value 5 — effort S — risk low — category: one-shot measurement
  Why: The user’s verbatim ask is "make everything more one shot so stuff doesn’t need to keep going back and forth." The pack measures "2-4 rounds" for security fixes and "3-4 refused rounds per M plan," but no idea tracks *first-try success rate* per task type (plan, build, review, land) as a KPI on the Board. Without it, "one-shot" is a vibe.
  Done when: The Board shows a first-try % per stage (e.g., "Plan: 68% first-try, Build: 41% first-try"), updated from event bus data, with a 7-day trend line.

- **Recovery SLO and drill** — FEATURE — value 4 — effort M — risk med — category: breakage prevention
  Why: The pack says "machine rebooted twice this morning; each reboot killed the land, every builder (19 lanes of unsaved work)" and "recovery is one `sampo recover` but every builder must be relaunched by the lead, which re-reads its brief from scratch." No idea above defines a *measured* recovery time SLO (e.g., "all lanes green within 5 min of `sampo recover`") or runs a regular drill. "Nothing takes hours to recover" is a goal without a test.
  Done when: `sampo drill reboot` kills all processes, runs `sampo recover`, and times until all lanes are green; the result is logged and a >5-min result files a task.

- **Per-lane resource domain isolation** — FEATURE — value 4 — effort M — risk med — category: stability
  Why: The pack says "load ~40 on 16 CPUs: 368 slow PreToolUse hooks" and "Disk fell to 2.6 GB free once from cargo caches" and "65 GB of kith lane folders under a 91 GB cap while the disk has 5 GB free." No idea above isolates each lane’s CPU, memory, and disk in a cgroup or namespace so one lane’s cargo cache doesn’t starve the disk or the hook path. This is the missing *operational* capability for "nothing silently breaks."
  Done when: Each lane runs in a cgroup with a 25% CPU cap, 4 GB memory cap, and 5 GB disk quota; `sampo doctor` shows per-lane resource usage and alerts at 80%.

- **Guard false-deny tracking with appeal path** — FEATURE — value 4 — effort S — risk low — category: developer experience
  Why: The pack says "scripts written to dodge guard false refusals" and "Bash guard reads > inside a single-quoted awk program as a redirect into Sampo state: awk '{if ($2>m)m=$2}' was refused as a write to state/m." No idea above logs every guard denial with a reason, tracks the false-deny rate, and gives the user a one-click appeal or override. Without it, the user writes workarounds instead of fixing the guard.
  Done when: `sampo guard denials --last 24h` lists every denial with command, reason, and a "false?" toggle; false denies are logged as card requests.

- **Idle-time work orchestrator** — FEATURE — value 4 — effort M — risk low — category: throughput
  Why: The pack says "fill gates, builds and review waits" is an idea above, but no idea implements the *orchestration*: a daemon that monitors gate/build/review waits and fills them with independent chores (card generation, test flake re-runs, disk care, log compaction) on the local model. This is the missing *scheduling* capability for "as much as automated as possible."
  Done when: During a 15-min gate wait, the orchestrator launches at least 2 idle chores on JARVIS and logs their completion; `sampo idle` shows the last 10 idle chores and their wall-clock savings.

- **Crash-resumable `sampo card grow --drain`** — FEATURE — value 3 — effort S — risk low — category: reliability
  Why: The pack says "the land restarts itself after each train that changes its own modules; a restart dropped queued closes (60 merged lanes left open, 10 GB of worktrees)." No idea above makes the close queue and worktree leases durable (journal/append-only log) so a restart replays them. This is the missing *durability* capability for "nothing takes hours to recover."
  Done when: Kill the land mid-close; `sampo recover` replays the close journal and all 60 lanes close with no manual intervention; worktrees are reaped.

- **Per-repo verification scope detection** — FEATURE — value 4 — effort M — risk med — category: generality
  Why: The pack says "every improvement must work for any repo, any project and any harness" and "the headless resolver's allowed test command comes from the project (its check/test commands from sampo's project profile)." No idea above auto-detects a repo’s test/lint/verify commands from zero config (package.json, Cargo.toml, pyproject.toml, Makefile, CI workflows) and scopes the gate to *changed* files. Without it, Sampo is fragile to new repos.
  Done when: `sampo init` on a fresh clone detects the test command and scopes the gate to changed files; no manual config required.

- **Model-tier router with per-gate acceptance table** — FEATURE — value 5 — effort M — risk med — category: cost optimization
  Why: The pack says "local models on the JARVIS box (Qwen 27B and 35B class) are free and unlimited; Claude only where it is needed" and "no Claude-model benchmarks." No idea above ships a router that, for each gate (plan, build, review, land), picks the cheapest model that passes the gate’s acceptance bar, based on a *measured* per-model acceptance table (not a guess). This is the missing *routing* capability for "10x cheaper."
  Done when: `sampo model route` shows, for each gate, the selected model and its measured pass rate; changing the router re-runs the gate on the new model.

- **Replay conformance suite for unattended path** — FEATURE — value 4 — effort M — risk med — category: validation
  Why: The pack says "record/replay conformance suite for the unattended path" is an idea above, but no idea implements the *suite*: record a full task end-to-end (events, tool calls, verdicts), then replay it on a new build and require identical verdicts. Without it, "provable zero-touch" is a slogan.
  Done when: `sampo conformance replay task` runs a recorded task on the current build and diffs the verdict log; any diff fails CI.

- **Per-lane circuit breaker with automatic quarantine** — FEATURE — value 4 — effort S — risk low — category: breakage prevention
  Why: The pack says "one flaky class (two checkouts sharing one cargo target dir, stale binary by mtime) parked 16 lanes" and "the blame search parked every lane for a class red in all subset trees." No idea above implements a per-lane circuit breaker that, after 3 consecutive flakes or reds, quarantines the lane (stops it, files a task, releases its resources) instead of parking the whole train. This is the missing *isolation* capability for "nothing silently breaks."
  Done when: A lane with 3 consecutive reds is auto-quarantined; the train proceeds with the remaining lanes; `sampo lanes` shows the quarantined lane with a link to the filed task.

- **wild — Cost duelist: run two pipeline versions on the same task** — FEATURE — value 5 — effort L — risk high — category: optimization
  Why: The pack says "10x cheaper than CC" and "make cheap a number," but no idea above *competes* against the current pipeline. A "duelist" runs the same task through (a) the current Sampo and (b) a proposed change (e.g., new model tier, new card, new ceremony), measures the cost/first-try/wall-clock delta, and only merges the change if it wins. This is the missing *competitive* capability for "optimization" — without it, every change is unverified.
  Done when: `sampo duel --feature X` runs the task on both branches and emits a cost/first-try/wall-clock delta; X is only merged if the delta is negative (cheaper/faster).

- **wild — Self-hosting dogfood loop: Sampo runs its own backlog overnight** — FEATURE — value 5 — effort L — risk high — category: autonomy
  Why: The pack says "all things sampo does for improvements shouldn't just be specific to sampo but all repos and projects" and "make everything more one shot." No idea above makes Sampo *run its own improvement backlog overnight* (pick the top 3 tasks from its own queue, run them through its own pipeline, land them, and report). This is the missing *self-improvement* capability for "as much as automated as possible" — without it, Sampo is a tool, not a system.
  Done when: At 2 AM, Sampo picks the top 3 tasks from its own queue, runs them through its full pipeline (plan→build→review→land), and posts a morning digest with the results; the user only reviews the digest.

- **wild — Ambient "cost lamp" in the statusline** — FEATURE — value 3 — effort S — risk low — category: delight
  Why: The pack says "make cheap a number" and "show the one thing only they can do, once, then stay silent." No idea above adds a one-line cost lamp to the statusline (e.g., "🔥 68% of weekly budget, 42 min to landed, 2 lanes parked") that updates in real time. This is the missing *at-a-glance* capability for "cost as a first-class, spendable budget" — without it, the user has to open the Board to see the burn.
  Done when: The statusline shows a one-line cost/state summary that updates every 30s; the user can read it without touching the keyboard.
