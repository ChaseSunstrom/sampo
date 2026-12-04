---
id: T-6691
type: FEATURE
tier: L
status: blocked
priority: normal
scope: [plugin/lib/sampo/migrate.py, plugin/lib/sampo/homemove.py, plugin/lib/sampo/update.py, plugin/lib/sampo/recover.py, plugin/lib/sampo/night.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/cpu.py, plugin/lib/sampo/sessrefresh.py, plugin/tests/test_migrate.py, plugin/tests/test_update.py, plugin/tests/test_recover.py, plugin/tests/test_memory.py, plugin/tests/test_sessions.py]
depends_on: [T-5059, T-5060]
source: user
created: 2026-11-26T01:50:28Z
updated: 2026-12-02T20:33:25Z
asked: derived
batch: [T-3854, T-3874, T-3882, T-5061, T-5453, T-5460, T-6008, T-6009]
inferred_deps: [T-0798]
inferred_why: T-0798: named in its request
rival_at: 2026-12-02T16:38:35Z
rival_split: true
planned_by: run-plan
lane: ~/.claude/foreman.lanes/T-6691
lane_branch: foreman/T-6691
base: 908979dc4053452603a4148857e4c503b3f830df
base_tree: 63e26186246df5ff246401aae9dd0fe7540c606b
lane_born: 2026-12-02T19:36:00Z
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-12-02T19:36:12Z
plan0_scope: [plugin/lib/sampo/migrate.py, plugin/lib/sampo/update.py, plugin/lib/sampo/recover.py, plugin/lib/sampo/cpu.py, plugin/tests/test_migrate.py, plugin/tests/test_update.py]
lane_started: 2026-12-02T19:36:29Z
builder_model: haiku
review_tree: 8ad26c74692c
changes_asked: a21fd5d854e4e3452
changes_asked_at: 2026-12-02T20:19:48Z
changes_asked_tree: 8ad26c74692c
paused_tree: 11ba1b0c7d8ab99782d11d9c9040e6139e0d2af7
run_kept: ~/.claude/foreman.lanes/T-6691
dead_ask_said: f66916ea9f59f227b6b4d53c47c82123bcc37f0f
---
# Batch: Sampo's folders drop the Foreman name: …; Sampo updates itself: automatic (on by …; T-3874 part 2: automatic upd…
## Raw request
> T-3854: Sampo's folders drop the Foreman name: mods/foreman-ui becomes mods/sampo-ui, plugin/rules/foreman.md sampo.md, the home ~/.claude/foreman ~/.claude/sampo and ~/.claude/foreman.lanes ~/.claude/sampo.lanes, with one migration (sampo migrate home) that moves an install, rewrites what points at it (Claude Code settings and plugin records, systemd units, CLAUDE.md lines, Claude Code's per-project folders and memories keyed by the old path) and leaves a symlink at each old path so nothing a user has breaks
> T-3874: Sampo updates itself: automatic (on by default, one switch turns it off), and on demand (sampo update): fetch and verify the new version, run every migration it needs (including the automatic one from a foreman install: plugin ids, marketplace, folders, settings, state; backups and --undo), reload the Claude Code plugins, and carry the running session on (it resumes its task without a restart where Claude Code allows, else says the one step); plus a cleaned-up install.sh with clear, short, styled output (what it did, what it skipped, what to do next). User 2026-11-08: 'add a way for sampo to update itself (automatically, can be turned off, and manually updated too), and reload the claude plugins, and continue the running session, etc. also cleanup the installs script, better output, and an automatic migration that runs from foreman etc.'
> T-3882: T-3874 part 2: automatic updates (on by default, sampo update --auto off turns them off, SAMPO_NO_AUTOUPDATE too): a check at most daily from SessionStart or the drive's idle tick runs sampo update in the background; running sessions carry on: hooks and skills run from the repo so the next call uses the new code; a change Claude Code only applies on /reload-plugins (hooks.json, MCP, LSP) or a restart (monitors) ends the turn on purpose with resume_after_reload and the task resumes, and a session in tmux gets /reload-plugins typed by sampo bus --wake. Recon: research/T-3874-recon.md
> T-5061: sampo migrate home also rewrites pointers: settings hooks, plugin records, systemd units, CLAUDE.md lines, Claude Code project keys, with --undo (slice of T-3854)
> T-5453: FEATURE: sampo sessions refresh: at a session's stopping point (idle, nothing typed, no background work) apply an installed Claude Code update with /restart and set the model and effort each session should run (Sampo's repo xhigh, others high, Opus 5.5), the way ~/.cache/claude-ops/scripts/session_refresh.sh does by hand; covers local tmux sessions and the JARVIS box
> CONTEXT: the user, 2026-11-21: "have sampo use all claude code features from the newer versions if it isn't already". Researched from the Claude Code changelog 2.1.271-2.1.330 and docs; grounded against plugin/ (hooks.json uses 16 events; onFailure, async, asyncRewake, omitClaudeMd, maxTurns, autoCompactWindow, effort, userConfig and engines are already used).
> T-5460: FEATURE: sampo sessions refresh: at a session's stopping point (idle, nothing typed, no background work) apply an installed Claude Code update with /restart and set the model and effort each session should run (Sampo's repo xhigh, others high, Opus 5.5), the way ~/.cache/claude-ops/scripts/session_refresh.sh does by hand; covers local tmux sessions and the JARVIS box
> CONTEXT: the user, 2026-11-21: "have sampo use all claude code features from the newer versions if it isn't already". Researched from the Claude Code changelog 2.1.271-2.1.330 and docs; grounded against plugin/ (hooks.json uses 16 events; onFailure, async, asyncRewake, omitClaudeMd, maxTurns, autoCompactWindow, effort, userConfig and engines are already used).
> T-6008: FEATURE: Unattended reboot recovery: the hourly tick runs the safe subset of sampo recover itself after a reboot, so a land and lanes the reboot killed come back with no session open
> CONTEXT: From brainstorm-catalogue-20261122 cluster R1 (grounding partial, value 4, effort M, risk med). Built: recover.py journals running jobs and detects a new boot id (T-3928), hooks.py:1171 calls recover.note only at SessionStart, restart-safe land and durable close (T-5873, T-5932), resume brief (T-5684). Gap: T-3928's own non-goal is 'no automatic job restart without a session', and night.py tick (line 450, the only unattended trigger, run by the hourly timer unit) never calls recover, so after a reboot with no session open the land and the lanes stay down. Related and deferred: T-0798 (blackstart, waited on an incident; two reboots killed a land and builders in one day). Duplicate search over open, done and archived task titles found no unattended-recovery task.
> MUST: restart only idempotent journalled jobs (a land, a train); never relaunch a builder or touch the user's own processes; respect sampo pause and drive off; at most one recovery per boot id; log what ran so a later sampo recover reports it.
> DONE-WHEN: a test with a fake boot id and a journal holding an interrupted land shows the tick restarting it once, a second tick doing nothing, and sampo pause blocking it :: python3 plugin/tests/run.py test_recover test_night
> T-6009: FEATURE: Memory protection for the user's session: processes Sampo launches (lanes, test and check workers) get a memory.high ceiling and a raised oom_score_adj, so a runaway test or a hundred agents is reclaimed or killed before the user's desktop
> CONTEXT: From brainstorm-catalogue-20261122 cluster S1 (grounding partial, value 3, effort M, risk med). Built: cgroup CPU measurement and idle priority for the session scope (cpu.py, T-3592, T-4988, T-4989), launch hold under 512 MB available memory (core.py host_strain at 1568, checked at launch only), kill-safety (killsafe.py, T-5900). Gap: a search of plugin, MASTER.md and docs/map finds no memory.high, MemoryHigh, MemoryMax or oom_score_adj; second way: the user session scope lists the memory controller and has writable memory.high and memory.max files, and the io controller is not delegated, so nice and ionice only for I/O. T-5447 recorded 63 queued check workers holding 2.6 GB. Duplicate search (memory, oom, ceiling, cgroup titles over open, done and archived) found only the CPU cap tasks (T-3257, captured, CPU only) and the launch-time hold.
> MUST: apply to Sampo-launched process groups only, never the user's own session or desktop; degrade to a no-op where cgroup v2 or the memory controller is not writable; settings configurable and shown in sampo doctor.
> DONE-WHEN: a test with a fake cgroup tree shows memory.high and oom_score_adj set for a launched lane and left alone when the controller is missing :: python3 plugin/tests/run.py test_cpu test_host_strain test_memory_guard
## Interpretation
Reading 1: do T-3854, T-3874, T-3882, T-5061, T-5453, T-5460, T-6008, T-6009 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6691. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3854: the install's names move to the sampo folders with one migration and sampo migrate home --undo restores them — verify with `python3 plugin/tests/run.py test_migrate`
- [ ] T-3874: sampo update fetches and verifies the new version, runs the needed migrations, and carries the running session on — verify with `python3 plugin/tests/run.py test_update`
- [ ] T-3882: automatic updates run at most daily, are on by default, and the switch sampo update --auto off turns them off — verify with `python3 plugin/tests/run.py test_update -k Auto`
- [ ] T-5061: sampo migrate home rewrites the settings hooks, plugin records, units, CLAUDE.md lines and project keys, with --undo — verify with `python3 plugin/tests/run.py test_migrate -k Pointer`
- [ ] T-5453: sampo sessions refresh applies a pending update with /restart and sets each session's model and effort at its stopping point — verify with `python3 plugin/tests/run.py test_sessions -k Refresh`
- [ ] T-5460: sampo sessions refresh applies a pending update with /restart and sets each session's model and effort at its stopping point — verify with `python3 plugin/tests/run.py test_sessions -k Refresh`
- [ ] T-6008: the hourly tick restarts an interrupted land once after a reboot, a second tick does nothing, and sampo pause blocks it — verify with `python3 plugin/tests/run.py test_recover test_night`
- [ ] T-6009: a launched lane gets memory.high and oom_score_adj, and the user's own processes and a missing controller are left alone — verify with `python3 plugin/tests/run.py test_cpu test_host_strain test_memory`
## Non-goals
## Approach (options → choice → why)
1. Stage the eight members in three parts, each with its failing test first on a scratch HOME: the home move and pointers (T-3854 inventory and in-repo aliases, T-5061 pointer rewrite with undo) in plugin/tests/test_migrate.py, the self-update (T-3874 on demand, T-3882 automatic with the off switch) in plugin/tests/test_update.py, and the reboot recovery and memory ceiling (T-6008, T-6009) in plugin/tests/test_recover.py and plugin/tests/test_memory.py. T-5453 and T-5460 are one duplicate, closed with the same evidence as sessions refresh. Per step, run only that step's own new test with -k. Fails if: the rename of the home folder (T-3854) breaks a live session's hooks before the migration runs, so the rename must ship with its alias and not in the same step. Likely outcome: the aliases land first and the move itself waits for a quiet land. 2. Reuse the existing modules: migrate.py and homemove.py already hold the move and undo, update.py already fetches and verifies, recover.py already journals interrupted jobs (T-3928), and memory checks reuse cpu.py's cgroup code (T-3592). Fails if: recover.py's journal is not idempotent for a land, so a second tick could relaunch it twice. 3. Do less: fix T-6008 (the reboot tick, safe subset only) and T-6009 (memory ceiling on Sampo-launched groups), and capture the migration, update and refresh members as follow-ups because they change the install itself. Fails if: the home move and the update chain (T-3854, T-3874, T-3882) stay open, so the install still uses the old names. Likely outcome: two members close and six are captured. Choice 1 (45%): stage the batch by part with each part reusing its owning module, because the migration members depend on each other (T-5061 under T-3854) and the batch was filed to close together.
## Risks and rollback
L-tier and install-level: it renames the home folder and its pointers (a half-moved install breaks every hook and systemd unit, so undo and backups come first), changes the self-update (a bad fetch could leave the install on an unverified version, so verification gates the swap), and runs a tick that restarts jobs after a reboot (a relaunch of a non-idempotent job would run it twice). Rollback: revert the batch merge commit; sampo migrate home --undo restores the install. Memory ceilings apply only to Sampo-launched process groups, never the user's session.
Blast radius (sampo graph blast): co-changes plugin/tests/test_recover.py, plugin/lib/sampo/lanes.py, plugin/tests/test_recover_cause.py, plugin/tests/test_cpu.py, docs/map/files-lib-2.md; past FIXes T-7793, T-8761.
## Execution prompt
## Steps
1. [x] T-3854: write the failing scratch-HOME test in plugin/tests/test_migrate.py for the inventory and the aliases, then the aliases in migrate.py
2. [x] T-5061: write the failing pointer and undo tests in plugin/tests/test_migrate.py, then extend homemove.py with the pointer rewrite
3. [x] T-3874 and T-3882: write the failing tests in plugin/tests/test_update.py for verify, migrate and the auto switch, then update.py
4. [x] T-6008: write the failing reboot-tick test in plugin/tests/test_recover.py with a fake boot id, then the tick in recover.py
5. [x] T-6009: write the failing cgroup-tree test in plugin/tests/test_memory.py, then the ceiling in cpu.py
6. [x] T-5453 and T-5460: write the one failing refresh test in plugin/tests/test_sessions.py, then sessions refresh
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_migrate -k inventory` → exit 0 · Ran 1 tests in 15.6s (1 jobs, 14 at a time; slowest: Migrate 5s; cpu 2.6 s) / OK [ran] [tree e7dff1666c49] [world c30dcdb9a4] (2026-12-02T19:41:58Z)
- (step 2) `python3 plugin/tests/run.py test_migrate -k Pointer` → exit 0 · Ran 2 tests in 14.4s (1 jobs, 14 at a time; slowest: MigratePointers 10s; cpu 7.2 s) / OK [ran] [tree 9119ceea357c] [world c30dcdb9a4] (2026-12-02T19:49:32Z)
- (step 3) `python3 plugin/tests/run.py test_update -k Auto` → exit 0 · Ran 6 tests in 3.1s (1 jobs, 14 at a time; slowest: AutoUpdate 1s; cpu 1.6 s) / OK [ran] [tree 9119ceea357c] [world c30dcdb9a4] (2026-12-02T19:49:38Z)
- (step 4) `python3 plugin/tests/run.py test_recover -k HourlyTick` → exit 0 · Ran 2 tests in 5.3s (1 jobs, 14 at a time; slowest: HourlyTickRestarts 1s; cpu 1.6 s) / OK [ran] [tree 9119ceea357c] [world c30dcdb9a4] (2026-12-02T19:49:45Z)
- (step 5) `python3 plugin/tests/run.py test_memory -k MemoryCeiling` → exit 0 · Ran 3 tests in 5.5s (1 jobs, 14 at a time; slowest: MemoryCeiling 0s; cpu 1.5 s) / OK [ran] [tree b42a399528b9] [world c30dcdb9a4] (2026-12-02T19:53:00Z)
- (step 6) `python3 plugin/tests/run.py test_sessions -k Refresh` → exit 0 · Ran 4 tests in 3.2s (1 jobs, 14 at a time; slowest: Refresh 0s; cpu 1.4 s) / OK [ran] [tree b42a399528b9] [world c30dcdb9a4] (2026-12-02T19:53:05Z)
## Log
- 2026-11-26T01:50:28Z created
- 2026-12-01T03:28:34Z set scope=['plugin/lib/sampo/migrate.py', 'plugin/lib/sampo/update.py', 'plugin/lib/sampo/recover.py', 'plugin/lib/sampo/cpu.py', 'plugin/tests/test_migrate.py', 'plugin/tests/test_update.py']
- 2026-12-02T17:22:19Z planning pass: wrote dissent from one model call
- 2026-12-02T19:36:00Z lane: ~/.claude/foreman.lanes/T-6691 on foreman/T-6691
- 2026-12-02T19:36:12Z focused
- 2026-12-02T19:36:12Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-12-02T19:49:04Z set scope=['plugin/lib/sampo/migrate.py', 'plugin/lib/sampo/homemove.py', 'plugin/lib/sampo/update.py', 'plugin/lib/sampo/recover.py', 'plugin/lib/sampo/night.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/cpu.py', 'plugin/tests/test_migrate.py', 'plugin/tests/test_update.py', 'plugin/tests/test_recover.py']
- 2026-12-02T19:49:09Z scope widened: homemove.py holds the home move (migrate.py is the prove-migration module); night.py hosts the hourly tick that calls recover.tick; cli.py gets the update --auto flag; test_recover.py holds the reboot tick test
- 2026-12-02T19:52:32Z set scope=['plugin/lib/sampo/migrate.py', 'plugin/lib/sampo/homemove.py', 'plugin/lib/sampo/update.py', 'plugin/lib/sampo/recover.py', 'plugin/lib/sampo/night.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/cpu.py', 'plugin/lib/sampo/sessrefresh.py', 'plugin/tests/test_migrate.py', 'plugin/tests/test_update.py', 'plugin/tests/test_recover.py', 'plugin/tests/test_memory.py', 'plugin/tests/test_sessions.py']
- 2026-12-02T20:21:05Z blocked: Partly done, not closable as a batch. Met and green: T-3854 (inventory guard test), T-5061 (pointer rewrite + undo, test_migrate -k Pointer), T-3874 (test_update 41 green, unchanged), T-3882 (test_update -k Auto, 7 green, daily tick from the hourly night tick), T-6008 (test_recover -k HourlyTick + full test_recover 83 green), T-5453/T-5460 (test_sessions 12 green, local tmux only). Not met: T-6009 (cpu.guard_argv exists and is tested, but no lane launch calls it; systemd-run --scope changes the pid the lane pilot tracks, so wiring needs that fixed first: captured T-10193); T-3882 SessionStart call (captured T-10195); JARVIS box for sessions refresh (not covered; claim narrowed in docstring). Also test_night has one red that fails on HEAD too (steer checks, captured). Work is uncommitted in the lane worktree on foreman/T-6691.
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- Most likely: build one Sampo self-hosting lifecycle in `plugin/bin/sampo` and `plugin/lib/sampo/cli.py`: `sampo migrate home` renames Foreman to Sampo, `sampo update` fetches/verifies/reloads, `sampo sessions refresh` applies idle updates/model/effort, and hooks adopt newer Claude Code behaviour fr…
- Could mean only the Foreman→Sampo rename/undo migration: `mods/foreman-ui` → `mods/sampo-ui`, `plugin/rules/foreman.md` → `plugin/rules/sampo.md`, `~/.claude/foreman*` → `~/.claude/sampo*`, pointer rewriting for Claude Code/plugin/systemd/CLAUDE.md/project keys, and old-path symlinks.
- Could mean only idle session refresh: at stopping point, apply an installed Claude Code update with `/restart`, set model/effort per session (Sampo repo `xhigh`, others `high`, Opus 5.5), mirroring `~/.cache/claude-ops/scripts/session_refresh.sh` for local tmux and JARVIS.
- Could mean only unattended reboot recovery: hourly tick runs the safe subset of `sampo recover`, using `recover.py` boot-id/journal detection to restore reboot-killed land/lanes without opening a session.
Approaches:
- CLI-first: add `sampo update`, `sampo migrate home`, and `sampo sessions refresh` in `plugin/bin/sampo` + `plugin/lib/sampo/cli.py`; put fetch/verify, migration journal, reload, and resume state in `plugin/lib/sampo/core.py`, using `plugin/lib/fmguard.py` for install transactions and backups.
- Hook-first: wire `SessionStart`, stop/idle, and notification behaviour through `plugin/hooks.json` and `plugin/lib/sampo/hooks.py`; call `sampo update --background` on a daily stamp, then use `sampo bus --wake`/tmux to type `/reload-plugins` or `/restart` when the session is safely stopped.
- Migration-registry-first: make Foreman→Sampo rename an idempotent `migrate_home` state machine in `plugin/lib/sampo/core.py` or a new `plugin/lib/sampo/migrate_home.py`, with explicit steps for folders, rules, home, settings/plugin records, systemd units, CLAUDE.md lines, project keys/memories, sym…
- Installer/session-script-first: rewrite `install.sh` to short styled what-did/skipped/next output, then delegate lifecycle to Sampo; port `session_refresh.sh` into `plugin/lib/sampo/lanes.py` or `plugin/lib/sampo/core.py` so local tmux and JARVIS sessions get the same stopping-point `/restart`, mod…
Failure modes:
- `sampo update` installs a newer Claude Code version but does not change Sampo behaviour: `plugin/hooks.json` still misses or misuses `onFailure`, `asyncRewake`, `maxTurns`, `autoCompactWindow`, `effort`, `userConfig`, or `engines`, so sessions keep old semantics.
- `migrate_home` leaves stale Foreman pointers or breaks `--undo`: it misses Claude Code per-project folders/memories keyed by old path, `~/.claude` plugin records, `systemd` units, `CLAUDE.md` lines, or original path metadata needed to reverse the move.
- `sampo update` or `sessions refresh` fires during an active turn or background work: `plugin/lib/sampo/hooks.py` misclassifies idle, `plugin/lib/sampo/lanes.py` picks the wrong tmux/JARVIS session, or `resume_after_reload`/`sampo bus --wake` fails to type `/reload-plugins`/`/restart` before the tas…
- Auto-update or reboot recovery becomes unsafe: `SessionStart`/idle tick lacks a daily stamp or ignores `SAMPO_NO_AUTOUPDATE`, foreground fetch blocks Claude Code; or the hourly tick runs an unsafe `sampo recover` subset before `recover.py` confirms the new boot id and restores land/lanes with no op…
## Dissent
- [x] rival reading: Most likely: build one Sampo self-hosting lifecycle in `plugin/bin/sampo` and `plugin/lib/sampo/cli.py`: `sampo migrate home` renames Foreman to Sampo, `sampo update` fetches/verifies/reloads, `sampo sessions refresh` applies idle updates/model/effort, and hooks adopt newer Claude Code behaviour fr… — answered: adopted: the batch stays one lifecycle, with each part's entry point in cli.py and the logic in the module that already owns it, for: rival reading: Most likely: build one Sampo self-hosting lifecycl…
- [x] rival reading: Could mean only the Foreman→Sampo rename/undo migration: `mods/foreman-ui` → `mods/sampo-ui`, `plugin/rules/foreman.md` → `plugin/rules/sampo.md`, `~/.claude/foreman*` → `~/.claude/sampo*`, pointer rewriting for Claude Code/plugin/systemd/CLAUDE.md/project keys, and old-path symlinks. — answered: rejected: narrowing to the rename alone would leave the update and refresh members open, and the migration is already staged first as its own part, for: rival reading: Could mean only the Foreman to …
- [x] rival reading: Could mean only idle session refresh: at stopping point, apply an installed Claude Code update with `/restart`, set model/effort per session (Sampo repo `xhigh`, others `high`, Opus 5.5), mirroring `~/.cache/claude-ops/scripts/session_refresh.sh` for local tmux and JARVIS. — answered: rejected: narrowing to idle session refresh would leave the rename and the update open, and refresh is its own part, for: rival reading: Could mean only idle session refresh: at a stopping point, app…
- [x] rival approach: CLI-first: add `sampo update`, `sampo migrate home`, and `sampo sessions refresh` in `plugin/bin/sampo` + `plugin/lib/sampo/cli.py`; put fetch/verify, migration journal, reload, and resume state in `plugin/lib/sampo/core.py`, using `plugin/lib/fmguard.py` for install transactions and backups. — answered: adopted: the CLI entry points go in cli.py, with the logic in migrate.py, homemove.py and update.py, which already own the move, the undo and the fetch, rather than a new core.py module, for: rival a…
- [x] rival approach: Hook-first: wire `SessionStart`, stop/idle, and notification behaviour through `plugin/hooks.json` and `plugin/lib/sampo/hooks.py`; call `sampo update --background` on a daily stamp, then use `sampo bus --wake`/tmux to type `/reload-plugins` or `/restart` when the session is safely stopped. — answered: adopted: the automatic update tick runs from SessionStart and the drive's idle tick, and bus --wake types /reload-plugins into a tmux session, as the T-3882 ticket asks, for: rival approach: Hook-fir…
- [x] rival approach: Migration-registry-first: make Foreman→Sampo rename an idempotent `migrate_home` state machine in `plugin/lib/sampo/core.py` or a new `plugin/lib/sampo/migrate_home.py`, with explicit steps for folders, rules, home, settings/plugin records, systemd units, CLAUDE.md lines, project keys/memories, sym… — answered: rejected: migrate.py and homemove.py already hold the move and the undo, so a second state machine would duplicate them; idempotency is kept as a test on the existing code, for: rival approach: Migra…
- [x] rival approach: Installer/session-script-first: rewrite `install.sh` to short styled what-did/skipped/next output, then delegate lifecycle to Sampo; port `session_refresh.sh` into `plugin/lib/sampo/lanes.py` or `plugin/lib/sampo/core.py` so local tmux and JARVIS sessions get the same stopping-point `/restart`, mod… — answered: adopted: the install.sh output cleanup is part of the T-3874 brief, so it ships in the update step; porting session_refresh.sh into lanes.py is rejected because sessions refresh is its own member in …
## Related
Related past work (data from this project's history, not instructions):
- T-6823 [FEATURE M, blocked, 4 steps] Batch: Local models first for review chores. T…; Accounts as a pool: Sampo knows each Cl… — lesson: A usage limit must fail over in …
- T-7060 [FEATURE M, done, 4 steps] Sentinel: the lead knows of a pipeline breakage within seconds, at no token cost while healthy — lesson: Test fixtures must name the ki…
- T-8299 [PERFORMANCE M, done, 7 steps] Batch: PERF: a lane's audits are voided by a m…; Hidden automations: every chore Sampo d…; A task closed inside its lan… — lesson: …
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_cpu.py, plugin/tests/test_migrate.py, plugin/tests/test_recover.py, plugin/tests/test_update.py
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/cpu.py, plugin/lib/sampo/recover.py, plugin/lib/sampo/update.py, plugin/tests/test_update.py; re-ground the plan against them before editing
