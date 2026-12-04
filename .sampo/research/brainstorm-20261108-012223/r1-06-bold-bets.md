# Brainstorm — lens: bold bets

- **Publish a daily Almanac of calibrated failure odds** — FEATURE — value 4 — effort M — risk low — category: user value
  Why: assumption: the ledger holds enough history for base rates. The user hand-closed merged lanes and hand-restarted the live server on 2026-11-08, so they act on surprises, not on forecasts.
  Done when: `sampo almanac` prints at least 5 named risks (train red, ship lag, usage limit, stale sessions, state growth) each with a probability and its evidence. A backtest over the last 30 days gets a Brier score below the always-base-rate forecast.

- **Register every copy-holder and its refresh trigger** — FIX — value 5 — effort M — risk med — category: reliability
  Why: three asks share one shape. The live page server served old code, a running session never learned a new skill, and a session kept the old plugin name. Each is a long-lived holder of derived state with no declared source or refresh.
  Done when: a lint fails the build when a new cache, server or session snapshot lacks a registry entry naming its source of truth and refresh event. The registry lists at least the live page, the session skills list, the plugin cache and the hook caches.

- **Build an expiry horizon for every time-bound grant** — FEATURE — value 4 — effort S — risk low — category: reliability
  Why: the steers describe grants "set on one task and spent on use", push grants, Kalevala's session caps and an auto-update check. Nothing lists what lapses when, and a lapse mid-night stalls the tower silently.
  Done when: `sampo expiries` lists every token, grant, lease and TTL sorted by ETA. A seeded item expiring in 3 days files a task and shows on the doctor line.

- **Forecast run-out dates for every growing quantity** — PERFORMANCE — value 3 — effort S — risk low — category: observability
  Why: the map shows `.sampo/research` at 2836 files, `.sampo/tasks` at 2418 and the archive at 1206. Cache reads are 12 billion tokens a week and the inbox is at 325 items. Nothing extrapolates any of them.
  Done when: each tracked series (disk, files, inbox, ledger bytes, context median) gets a fitted trend and an ETA to its budget. One ETA under 14 days files exactly one task, and a replayed fixture proves it.

- **Write a hostile changelog for the next host release** — FEATURE — value 5 — effort M — risk med — category: reliability — wild
  Why: Claude Code dropped its 5-hour window and the user, not Sampo, caught that SESSION_K's rationale had died. A tool-less child that sees only Sampo's assumption register could write the plausible next host changes in advance.
  Done when: each invented change (renamed hook field, new event, removed limit, skill hot-reload) becomes a contract test plus a shim stub. The exam scores how many of the next real release's breakages it named beforehand.

- **Score anticipation by who noticed first** — FEATURE — value 4 — effort M — risk low — category: observability
  Why: the user's own words list at least 8 hand-found incidents on 2026-11-07/08, and the first noticer is not recorded for any of them.
  Done when: every incident carries `first_noticed_by: sampo | ci | user | nobody`. The scorecard shows the Sampo-first share, and replaying the 2026-11-07/08 incidents gives a baseline below 100%.

- **Mine a co-failure graph and pre-stage the second failure** — FEATURE — value 4 — effort M — risk low — category: reliability
  Why: failures cascade in the pack. A usage limit leads to timeouts booked at the cap, which leads to a tower held after two failures, and unmerged lanes block builders. Each is currently found separately.
  Done when: the ledger yields a directed graph with lag and conditional probability. When a primary failure fires, Sampo checks its top 2 successors immediately, and a replay of the 11-07 train stall shows the check beating the user's discovery.

- **Break the circuit on a failure count the forecast did not expect** — SECURITY — value 4 — effort M — risk med — category: reliability
  Why: Kalevala rounds spend real money unattended, and a session that files nothing already counts as failed. The caps are fixed numbers and are not tied to what the round was predicted to do.
  Done when: each round records a predicted failure rate and spend before it starts. It aborts when the observed value exceeds 3× the prediction, and a planted sabotage fixture trips the abort in under one wave.

- **Plant a faulty twin inside the exam repos** — FEATURE — value 3 — effort M — risk low — category: developer experience
  Why: the exam must separate foresight from luck. A scenario holds a latent defect whose symptom only appears after a specified later event (clock jump, rename, second lane). The scenario is graded on whether Sampo warned before the event.
  Done when: at least 6 delayed-symptom scenarios exist, 2 of them held out. A do-nothing arm scores 0 and a warn-everything arm is penalised by a false-alarm cost.

- **Show the almanac as a phone card with a one-tap "prepare" action** — FEATURE — value 3 — effort S — risk low — category: devices
  Why: assumption: the user is often away while unattended work runs. The risk is only useful if they can act from the lock screen.
  Done when: a push card shows the top risk, its evidence and a button that files or runs the prepared fix. A rendered fixture shows at most 3 lines with no scroll.

- **Hold a live game day on the real system with a blast cap** — SECURITY — value 4 — effort L — risk high — category: reliability — wild
  Why: assumption: twin tests miss real wiring. The 11-08 incidents were all in live state (live server, running sessions, lane counts). Once a week, one signed, reversible fault is injected into the real unattended system under a hard cap.
  Done when: the fault is logged with an undo, and the grade is whether Sampo detected and healed it before the morning card. A kill phrase aborts it in under 5 seconds.

- **Seal a headline-futures envelope each week** — FEATURE — value 3 — effort S — risk low — category: delight — wild
  Why: a tool-less child writes 5 dated headlines of what will go wrong next week, hashed and committed. At week's end each is opened and graded as hit, miss or surprise-uncovered.
  Done when: the Sunday card shows hits and misses beside the Almanac's numeric forecast, and a lens whose headlines keep missing loses its slot.

- **Make the anticipation exam run itself on spare cycles** — FEATURE — value 4 — effort L — risk med — category: agents — wild
  Why: the exam currently depends on someone running it. A tower session builds a new delayed-symptom scenario from each new incident and files it only if a cold arm fails it first.
  Done when: every closed FIX with a "first noticed by user" tag yields one candidate scenario within a day. The held-out share stays fixed at one third, and the writer never sees the grader's key.

Next question: Which of the past incidents would a purely statistical forecaster have caught, and which needed reading the code, so we know where a model is worth its tokens?
Next question: What false-alarm rate does the user actually tolerate before they stop reading the Almanac, and is that recorded anywhere?
