# Brainstorm — lens: deepen: reliability

- **Blackstart every process from the durable ledger** (wild) — FEATURE — 5 — L — med — reliability
  Why: reboot killed land, 19 builders, queued closes; 60 merged lanes left open; minimal schema: seq, actor, type, state_hash, red_hash, cost. wild
  Done when: kill -9 all Sampo processes at mid-train; sampo boot replays ledger, restores lanes, closes, worktree GC, zero manual commands.

- **Define one Red record for every gate and close** — FIX — 5 — M — low — reliability
  Why: shape cull blamed all 16 lanes for a class red in every subset tree; trunk shape reds found hours later; close gate needs one red source.
  Done when: class red in all subset trees parks 0 lanes, creates one trunk-red event with suspects, and close gate rejects only on that record.

- **Make lanes hermetic by default** — FEATURE — 5 — L — med — build isolation
  Why: shared cargo target and stale mtime binary parked 16 lanes; two checkouts racing made test_fast_equiv.Passthrough flake.
  Done when: two lanes running the same test concurrently on a dirty cache never cross-contaminate; stale mtime fails only the owning lane.

- **Quarantine flakes with evidence before blaming lanes** — FIX — 5 — M — low — flake policy
  Why: one flaky class parked 16 lanes; blame search parked all lanes for a red in every subset tree.
  Done when: flaky class reruns 3 isolated attempts, records cache paths/mtimes, and quarantines without parking lanes whose changed files cannot cause it.

- **Serialize hot modules and parallelize disjoint lanes** — FEATURE — 5 — M — med — scheduler
  Why: 11+ lanes parked on conflicts in cli.py, train.py, lanes.py, core.py; parallel lanes on giant shared modules create avoidable conflicts.
  Done when: a 24h train with 20 cli.py lanes produces 0 conflict parks and merges disjoint lanes in parallel.

- **Age out parked lanes into re-baselined patches** — FIX — 4 — M — low — recovery
  Why: parked lanes and WIP merges accumulated; recovery takes hours, worktrees bloat to 10 GB, stale lanes poison gates.
  Done when: any lane parked >2h auto-converts to a patch or fresh rebase; no human queue edit, no lost commits.

- **Gate all applies through content-hash leases** — FIX — 5 — M — med — apply safety
  Why: restarts dropped queued closes, WIP merge committed conflict markers, bad pid kills hit user; apply path needs idempotent seal/fence/undo.
  Done when: interrupted or duplicated apply replays without double close, refuses stale content hashes, and records an undoable journal.

- **Cut hook state scans to incremental indexes** — PERFORMANCE — 4 — M — low — hook latency
  Why: 368 slow PreToolUse hooks, 73 timeouts skipped notes; stat walk over 3,500 brief files blows up under load; idle 44ms.
  Done when: p95 PreToolUse state stage <150ms under load 40; no card hints skipped because the index missed a brief.

- **Route every failed chore into a replayable dead letter** — FIX — 4 — M — low — recovery
  Why: plan-gate refusals, guard false refusals, typo close fields, restart-dropped closes currently need hand re-queueing or hand close.
  Done when: close failure with a typo enters dead letter, replays after correction, closes without the lead running a manual command.

- **Add a no-lead conformance harness** — FEATURE — 5 — L — med — autonomy
  Why: user said “if I ask you to do something, you should be able to do it without me running a command”; lead spends turns re-queuing, polling.
  Done when: a 100-chore replay launches, reviews, accepts, closes, recovers with 0 manual commands and reports token budgets.

- **Guard every kill site with ownership checks** — SECURITY — 5 — M — low — kill safety
  Why: mocked Popen pid reached os.killpg as 1 and SIGKILLed the user’s desktop session 3x.
  Done when: fault injection of pid 1, invalid pid, or stolen pid at every kill site kills no process outside the lane’s verified process group.

- **Bisect trunk reds by changed-file graph** — FIX — 5 — M — low — trunk red
  Why: conflict markers in cli.py caused SyntaxError and 77 red classes; shape tests not run by touching lanes were found hours later.
  Done when: trunk red within 5 minutes opens a suspect list from changed modules, probes suspect lanes, proposes a fix.

- **Run a weekly Chaos Day with auto-recovery SLOs** (wild) — FEATURE — 5 — L — high — chaos testing
  Why: reboots, disk full, flake storms, guard timeouts, and land restarts all hit in one day; recovery must be tested, not anecdotal. wild
  Done when: injected reboot, disk pressure, flake storm, and kill -9 of land recover within 30 minutes with 0 lost closes, 0 manual commands.

- **Adopt numeric reliability SLOs with auto-shed** (wild) — FEATURE — 4 — M — med — SLO
  Why: earlier questions need a hard per-run/per-day ceiling; scheduler needs a number, not a vibe. Assumption: p95 landed <20 min, 150k tokens/run, 5M/day, 0 parked >2h. wild
  Done when: load-shedder delays new lanes when projected daily tokens exceed ceiling and reports numeric budget burn.

Next question: What numeric ceiling should the SLO governor use—150k tokens/run and 5M/day, or a user-set budget?
Next question: Which chore should the no-lead harness target first: re-queuing parked lanes, plan-gate retries, or hand closes?
