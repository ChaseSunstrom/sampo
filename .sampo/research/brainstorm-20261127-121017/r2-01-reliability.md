# Brainstorm — lens: reliability

- **Drain the runner before a restart** — FEATURE — value 4 — effort S — risk low — category: runner lifecycle
  Why: the runner's exit kills every live builder, and restarts land onto unlanded code (T-7195, T-7409). A drain verb stops new lane starts, lets in-flight lands finish, then stops.
  Done when: `sampo drain` with three lanes running leaves zero killed builders and zero half-moved trunk refs after restart.

- **Key each land step by lane and tip sha** — FIX — value 5 — effort M — risk med — category: land idempotence
  Why: a land that dies mid-step leaves lanes "not started" or half-merged. Assumption: the land steps can be separated cleanly. Keying each step by (lane, tip) lets a rerun skip finished work.
  Done when: killing the land after each step and rerunning yields exactly one merge commit per lane.

- **Compare-and-swap the shared run state** — FIX — value 5 — effort M — risk med — category: state integrity
  Why: T-7259's gapped bool overwrote T-7148's gapped dict in `_run_pool`. Every writer carries a revision and refuses a stale write instead of clobbering.
  Done when: two writers racing on one state file yield one success and one visible conflict, never a silent overwrite.

- **Clear stale git locks and orphan worktrees before each land** — CLEAN — value 3 — effort S — risk low — category: git hygiene
  Why: 22 lanes hold dirty worktrees, and leftovers keep merged lanes alive. A stale `index.lock` from a dead process would block every later land. Both are removed with a logged reason.
  Done when: a planted stale lock and orphan worktree are cleared, the reason is logged, and the next land succeeds.

- **Write state through temp file, fsync and rename** — FIX — value 3 — effort S — risk low — category: crash safety
  Why: a runner killed mid-write can leave unparsable state, which orphans lanes. Assumption: state is written in place today.
  Done when: `kill -9` injected across 1,000 writes never leaves an unparsable state file.

- **Kill the whole process group on any child timeout** — FIX — value 4 — effort S — risk low — category: child processes
  Why: `claude -p` lens children can outlive their timeout and keep a lane held. Kill the group, reap it, and record the exit reason.
  Done when: a child that ignores SIGTERM and forks a grandchild is fully gone within the deadline, with no zombies left.

- **Fingerprint the toolchain and pause on drift** — FEATURE — value 3 — effort S — risk low — category: environment
  Why: git, python, the claude CLI and the local model server all change under the runner. A fingerprint taken at start names any drift, and the runner pauses rather than landing on a different toolchain.
  Done when: changing the git version between passes pauses the next pass with the named drift, and it resumes after `sampo accept-env`.

- **Measure every hard-coded limit against its outcomes** — CLEAN — value 3 — effort M — risk low — category: tuning
  Why: RECOVERIES_MAX = 2, EXCEPTION_TRIES = 3, the 45-minute cooldown, the 5 s lock wait, the 8k brief cap and runner width 16/32 were all set on one machine. A nightly job compares each to its recorded outcomes and flags any limit the data contradicts.
  Done when: each limit has a row with its measured value, and the job fails when a limit sits outside its measured band.

- **Show a scar count on every lane card** — FEATURE — value 3 — effort S — risk low — category: observability
  Why: the Board shows a lane's state but not how many restarts, refusals and manual touches it took to reach it. A scar count makes a repeatedly hand-fixed lane visible at a glance.
  Done when: a lane refused twice and resumed once shows "3 scars" with the three causes in its tooltip.

- **Wild — Let a standby runner on the LAN box take over on heartbeat loss** — FEATURE — value 3 — effort L — risk high — category: failover
  Why: the lease covers one host only. Wild: a standby claims the held lanes when the primary's heartbeat stops, with fencing so a revived primary cannot double-land.
  Done when: killing the primary mid-pass has the standby land the same lanes within two minutes, with no duplicate merge.

- **Wild — Bisect a red trunk automatically to name the lane that broke it** — FEATURE — value 4 — effort M — risk med — category: diagnosis
  Why: red trunk is currently diagnosed by hand from logs. Wild: when the gate goes red, the runner bisects the recent landed lanes itself and files the culprit with its evidence.
  Done when: a planted bad lane among 40 landed lanes is named in at most 8 test runs, with the failing test attached.

- **Wild — Run a nightly chaos pass on a scratch clone and leave a morning receipt** — FEATURE — value 3 — effort M — risk low — category: resilience proof
  Why: fault drills exist but report nothing the user sees. Wild: overnight the runner kills, stalls and starves itself on a scratch clone, then leaves a morning list of faults survived and any it did not.
  Done when: a receipt lists each injected fault, its recovery time, and pass or fail, and a missed recovery files a task.

Answer to an earlier question: the fixed numbers are the ones listed in the RECOVERIES_MAX, EXCEPTION_TRIES, cooldown, lock-wait, brief-cap and width entries above, and each stops being right when machine load, model, or usage pace changes.

Next question: which land steps write to shared state outside the lane, and how many of those writes currently skip the project lock?
Next question: what does the runner do with a lane whose builder is alive but silent, and how long is that allowed before anything acts?
