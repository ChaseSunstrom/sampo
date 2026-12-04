# Brainstorm — lens: reliability

- **Model-check the lane admission state machine** — FIX — value 5 — effort M — risk low — category: reliability
  Why: the pack's "22 unmerged lanes, most already merged, refused every builder" is a deadlock reachable from valid states. Nobody enumerated the states before it happened.
  Done when: a stdlib explorer of lane states (new, red, merged-open, closed, left-out) against the builder cap and UNMERGED_MAX finds no reachable state where work waits and nothing can run. It reports the 2026-11-07 state as a counterexample against the pre-fix code.

- **Run a nightly canary task through the whole pipeline** — FEATURE — value 5 — effort M — risk med — category: pipeline
  Why: ship went silent for about 10 hours (13:16 to 23:5x on 2026-11-07), and `task prove` passed on the start tree in lanes. Each of those broke a different stage. Assumption: a throwaway remote is available.
  Done when: a synthetic task (lane new, red test, fix, prove must be red first, train, ship to a scratch remote) runs nightly with per-stage latency, and a stage that stalls or false-passes files a FIX.

- **Mine precursors from the incident ledger into gauges** — FEATURE — value 5 — effort M — risk med — category: anticipation
  Why: every 2026-11-08 ask was a failure that was visible earlier as a count or an age: unmerged lanes, a server older than HEAD, ship lag, a session older than the plugin rename. Assumption: the ledger holds timestamped state, or can get it.
  Done when: for 5 or more past incidents, a script finds the earliest measurable precursor and emits a gauge with a threshold. Each gauge fires on its pre-incident snapshot and stays silent on 20 healthy ones.

- **Score the anticipation exam on lead time** — FEATURE — value 5 — effort M — risk low — category: exam
  Why: the request is an exam of foresight, and a warning at failure time is worth nothing. Existing ideas score precision and calibration, not how early the warning came.
  Done when: each scenario replays only the state visible at t-Δ (Δ = 1, 6, 24 hours) and the grade is hours of warning before the real failure. The report prints the median per failure class.

- **Require every predicted failure to ship a probe command** — FEATURE — value 4 — effort S — risk low — category: exam
  Why: "foresee problems" can be met with vague worry. Assumption: probes can run read-only.
  Done when: a prediction with no runnable, read-only probe scores zero. A probe that exits clean on a known-failing snapshot is marked invalid.

- **Predict follow-up FIXes from feature commits, graded mechanically** — FEATURE — value 4 — effort M — risk low — category: exam
  Why: the steer says to use signals Sampo didn't author, and git history holds feature-then-fix pairs. Assumption: FIX task commits can be linked to their feature commit.
  Done when: given only a feature commit, the exam scores a predicted failure by file and function overlap with the later FIX diff. No judge model is involved, and the pairs split train and held-out by hash.

- **Add logical-coupling forecasts from co-change history** — FEATURE — value 4 — effort M — risk low — category: anticipation
  Why: lane caps, merge state and ship logic failed together on 2026-11-07, and a static import graph misses that. Assumption: git history is deep enough.
  Done when: editing a file lists the files that changed with it in 3 or more past FIX tasks and aren't in the diff. Backtested, it names the missed file for at least half of those FIXes.

- **Census values stored twice and add invariants** — CLEAN — value 4 — effort M — risk low — category: consistency
  Why: stale truth recurs: merged-but-open lanes against cap counters, plugin name against running session, server code against HEAD, SESSION_K against a premise that changed. Assumption: a grep and import scan finds most pairs.
  Done when: `sampo doctor` lists each pair (value A, value B, how they're meant to agree) and fails when they diverge. A planted divergence is caught.

- **Project time-to-exhaustion for every finite resource** — PERFORMANCE — value 4 — effort S — risk low — category: capacity
  Why: `.sampo` holds about 9,000 files, the working directory sits on `/run/user` (tmpfs), and Kalevala has a spend cap. No gauge gives an ETA. Assumption: usage can be sampled hourly.
  Done when: the scorecard shows an ETA for tmpfs space, inodes, `.sampo` growth, spend cap and worktree count, and warns under 72 hours. A synthetic growth curve triggers the warning.

- **Keep a timeout headroom ledger** — FIX — value 4 — effort S — risk low — category: gates
  Why: Kalevala books timeouts at the cap, and the train and bench gates run against fixed limits while the suite grows. Assumption: gate durations are already recorded.
  Done when: every timeout constant lists its measured p99 and headroom ratio. Under 2× raises a FIX, and a planted 3× slowdown is flagged before it times out.

- **Add runtime `assume()` checks for premises** — FEATURE — value 3 — effort M — risk med — category: premises
  Why: the "no 5-hour window" change went unnoticed until a human said it. Assumption: each constant's premise can be written as a testable condition.
  Done when: constants with a premise register it as a check that logs violations. A premise-flip scenario (the host drops a capability) makes the exam report every constant citing it.

- **Wild: Stub a hostile host that drops and renames features** — SECURITY — value 4 — effort L — risk med — category: host drift
  Why: Sampo leans on Claude Code behaviours that changed under it (the usage window, the plugin rename). Assumption: hook, flag and env surfaces can be faked.
  Done when: a fake `claude` randomly removes a flag, hook event or env var per run, and the exam lists every Sampo path that crashes instead of degrading with a message.

- **Wild: Print an absence horizon before the user leaves** — FEATURE — value 4 — effort M — risk low — category: unattended
  Why: Sampo runs unattended, but nobody tells the user when it will stall. Assumption: queue and cap state are enough to simulate forward.
  Done when: `sampo away` prints hours until the first predicted stall per subsystem and why. Run on the 2026-11-07 state, it predicts the stall within 2 hours.

- **Wild: Keep a ledger of ignored warnings that came true** — FEATURE — value 3 — effort S — risk low — category: calibration
  Why: the user hand-closed work Sampo might have flagged. Assumption: dismissals are recorded.
  Done when: warnings the user dismissed that later came true raise their class's severity, and ones that never came true lower it. The ledger line appears in the morning card.

Next question: Does the ledger hold timestamped state snapshots, or only events, so a t-Δ replay can show what Sampo could have known?
Next question: Which of the 2026-11-08 failures would a warning have changed the user's action on, as opposed to only being nice to know earlier?
