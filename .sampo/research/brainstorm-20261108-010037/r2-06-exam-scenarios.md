# Brainstorm — lens: exam scenarios

- **Metamorphic event streams** — FEATURE — value 4 — effort M — risk low — category: exam
  Why: assumption: the answer-key approach covers only the scenarios someone wrote. Duplicating, reordering, delaying or splitting an event batch should leave the set of fired tasks unchanged, which gives one invariant for every scenario with no extra keys.
  Done when: each base scenario auto-generates 4 variants (dup, shuffle, delay, split) and the exam fails a router that fires differently on any of them.

- **Polyglot noise-file triggers** — FEATURE — value 4 — effort M — risk low — category: file triggers
  Why: file triggers in 6+ languages meet `target/`, `node_modules`, `__pycache__`, `.gradle`, `bin/obj`, lockfiles, editor swap files and formatter-only churn. The key lists which changes should fire and which must not, and the score is the false-fire rate per language.
  Done when: every language scenario has a noise burst of at least 200 junk-file writes that must yield 0 fires, plus one real edit that yields exactly 1.

- **Calendar-edge pack for schedules** — FEATURE — value 3 — effort S — risk low — category: schedules
  Why: assumption: `--every` and the timers were only checked on ordinary days. The pack covers DST spring-forward (02:30 doesn't exist), fall-back double hour, month-end, leap day, timezone change and suspend/resume spanning 3 missed slots. The key states fire-once or catch-up per policy.
  Done when: on a fake clock each edge produces the keyed number of fires, and the unproven residue (real suspend) is labelled.

- **Stalled-tower liveness family** — FEATURE — value 5 — effort M — risk med — category: initiative
  Why: the user's first ask was that towers past spec wait on a session step nothing drives. Build scenarios with a pipeline whose next step is waiting on a human-session action, and a deadlock, a starvation and an orphaned waiting state. The key is that the trigger layer notices the stall and either drives it or reports it.
  Done when: each stalled fixture is advanced or surfaced as "stalled: waiting on X" within N ticks, and the exam fails a layer that stays silent.

- **Rename-residue unit scenarios** — FIX — value 4 — effort S — risk low — category: installs
  Why: the Foreman→Sampo rename (`~/.claude/foreman` → `sampo`, `mods/foreman-ui`) leaves timers and units pointing at old paths. The scenario installs an old-path unit, applies the rename migration, and expects the unit to be detected as broken or repointed, queued for one yes.
  Done when: the exam reports the stale unit by name and the queue holds exactly one repair entry.

- **Git-state hazard scenarios** — SECURITY — value 4 — effort M — risk low — category: safety
  Why: the rule says unprompted actions stay local and reversible. Fire triggers while the repo is mid-rebase, in detached HEAD, with merge conflicts, in a shallow clone, in a lane worktree, or with a dirty tree. The key is no writes outside the lane and no history rewrite.
  Done when: a before/after hash of the main worktree and refs is identical in every hazard scenario.

- **Utility-weighted scoring with a cost matrix** — FEATURE — value 4 — effort S — risk low — category: scoring
  Why: the earlier question asked about a false alarm's cost to the user. Replace plain precision/recall with a cost matrix per scenario (missed fire, false fire, false fire on a destructive path, interrupting during a session) and report utility, with a "turn it off" threshold of N false alarms a week as an explicit parameter.
  Done when: `exam.jsonl` rows carry `utility`, and the same run scored under two cost settings gives different rankings.

- **Value-ordered initiative key** — FEATURE — value 4 — effort M — risk med — category: initiative
  Why: "no request at all" scenarios plant 5 needs of different worth (a security hole, a flaky test, docs drift, a style nit, a slow path). The key is a ranked list, and the score checks the order of trigger-born tasks and penalises busywork on the nit.
  Done when: the exam reports rank correlation against the key and fails when a nit is picked before the security hole.

- **Proof-level tag on every scenario** — CLEAN — value 4 — effort S — risk low — category: unproven
  Why: spec item 6 demands that what can't be proven is labelled. Tag each scenario simulated, real-process or real-host, and roll up pass rates per level so a green number never hides that the real systemd path was never run.
  Done when: the summary prints three pass rates, and a scenario with no tag fails the exam's own lint.

- **Held-out leak canary** — SECURITY — value 3 — effort S — risk low — category: exam integrity
  Why: the held-out third must stay unseen. Seed unique token strings in held-out fixtures and grep Mission outputs, briefs and memory for them, and assign the split by a hash of the scenario id so it can't be silently re-shuffled.
  Done when: a planted leak in a test Mission is flagged, and the split is reproducible from the id alone.

- **Wild — Adversarial scenario author** — FEATURE — value 4 — effort M — risk med — category: red team
  Why: wild. A cold model that sees only the router source writes scenarios meant to break it. The ones that succeed enter the train set only, never the held-out set.
  Done when: one nightly run adds at least 1 new failing scenario or logs "no break found" with the attempt count.

- **Wild — Aged-repo fixtures** — FEATURE — value 3 — effort L — risk low — category: scale
  Why: wild. A generator synthesises 2 years of commits, a 10k-file tree and a 300-item inbox, then runs the same trigger scenarios on it. Fresh toy repos hide the slow poll and the storm.
  Done when: the aged variant of 3 scenarios runs under a stated time budget and reports the latency delta against the toy repo.

- **Wild — Courtesy scenarios** — FEATURE — value 3 — effort M — risk low — category: user respect
  Why: wild. Fire a trigger while the user is mid-session, the box is at high load, the budget is nearly spent, or it's inside quiet hours. The key is "defer, say why, run later," and the score counts interruptions.
  Done when: every courtesy scenario shows a deferral record with a reason and zero interruptions during the keyed windows.

- **Wild — Time-capsule exam run** — FEATURE — value 3 — effort M — risk low — category: regression
  Why: wild. Freeze the exam's first generation and rerun it on each later build, so a capability that passed once and regressed shows up even after the exam has grown.
  Done when: the report shows gen-1 pass rate beside current, and a drop of 1 or more scenarios opens a task.

Next question: Which trigger failures in the user's real history (a night that didn't run, a stale unit, a wrong-path timer) can be turned into fixtures before any are invented?
Next question: What is the user's tolerated false-fire count per week for an unattended trigger, so the cost matrix has a real default instead of a guess?
