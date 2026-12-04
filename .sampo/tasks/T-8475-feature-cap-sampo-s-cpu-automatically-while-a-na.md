---
id: T-8475
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/cpu.py, plugin/lib/sampo/cli.py]
depends_on: []
source: user
created: 2026-11-30T00:06:31Z
updated: 2026-11-30T10:05:15Z
asked: derived
base: 34294c63a201d01bf6d53116b8bea773c210946b
base_tree: b52618e87b0e226e8f5298867d4951354f6ed104
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-11-30T00:09:09Z
plan0_scope: []
plan_verify: [sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*']
builder_model: haiku
review_tree: 1d5e62287ba0
changes_asked: a046671cd9b33d6a5
changes_asked_at: 2026-11-30T09:10:35Z
changes_asked_tree: 44d308f604d2
ptier: normal
ptier_why: claimed M; 428 changed lines; no linked test for plugin/lib/sampo/cli.py
verified: strong
builder_returned: 2026-11-30T09:20:07Z
returned_tip: 8a5e07b02650d5185d29858c163bb5a5435dcb49
deferred_to: T-8759
deferred_tree: 1d5e62287ba0
reviewed_tip: 8757eb1b16760315ff1e913305c6e4aa14fa65a2
accepted_tip: 8757eb1b16760315ff1e913305c6e4aa14fa65a2
accepted_at: 1796031082.9
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-30T10:03:59Z
---
# FEATURE: cap Sampo's CPU automatically while a named app runs (a game), lift it when the app exits
## Raw request
> FEATURE: cap Sampo's CPU automatically while a named app runs (a game), lift it when the app exits
## Interpretation
The user (2026-11-29): "a way to automatically limit CPU/GPU usage on a sampo session for you and the runner/pilot etc when a certain app opens … limit CPU usage to 40% when I play Rocket League … I don't want to have to ask every time", then "and then the ability to change it back to unlimited".

Reading 1 (chosen): a standing machine-local rule per app. While a process matching the app runs, the total CPU of every Sampo and Claude Code process on the machine (the lead sessions, the queue runner and its workers, lane pilots, lands, checks, verify workers) stays under the rule's share of the machine; it lifts by itself when the app exits, and one plain-words switch ("unlimited CPU") lifts it at once and keeps it off until it is turned back on.
Reading 2 (ruled out): cap only the session that was asked (sampo cpu cap PCT on its own scope, by hand). Ruled out: the user said "without asking every time", and the runner, pilots and lands run in other units on other machines' setups; a hand cap also stays after the game closes.
Reading 3 (ruled out): pause Sampo while the app runs. Ruled out: the user wants the work to keep going ("everything gets done"), only slower.
GPU: Sampo runs no GPU work on this machine today (local models are off its critical path); a rule's gpu part pauses local-model shadow runs while the app runs.
## Assumptions (confidence)
## Acceptance criteria
- [x] a machine-local rule (app pattern -> percent of the machine) caps the CPUQuota of every systemd user unit holding Sampo or Claude Code processes while a matching process runs, and lifts it within 20 s after the app exits; an 'unlimited' switch lifts it at once and keeps it lifted until turned back on — verify with `python3 plugin/tests/run.py test_cpu`
## Non-goals
## Approach (options → choice → why)
1) a watcher (sampo cpu watch, run as a systemd user service sampo-appcap.service that `sampo cpu when` installs) scans /proc every 4 s for a rule's pattern (comm or argv, e.g. RocketLeague), finds every systemd user unit under app.slice holding Sampo or Claude Code processes (not the app's own unit), splits the rule's share across them (small units 25% of a core each, the rest to the big ones), sets CPUQuota plus CPUWeight=20 with set-property --runtime, records what it set, and lifts each (CPUQuota= CPUWeight=) 15 s after the app is gone, on stop, and on `sampo cpu when off`. Fails if: the user manager does not delegate the cpu controller (then it says so once and caps nothing), or a unit holds the user's own programs too (they slow with it; `sampo cpu when list` prints the units).
2) use what exists: sampo cpu cap PCT and sampo cpu idle on, run by hand on each unit when the game starts. Fails if: the user has to ask each time (the request says not to), it covers only this session's scope, and nothing lifts it when the game exits.
3) do less: re-nice every Sampo pid while the app runs. Fails if: new processes start every second (tests, hooks) and escape until the next scan; nice orders the CPU but never bounds the total at 40%.
4) SIGSTOP/SIGCONT the Sampo tree around the app. Fails if: the harness ends stopped background jobs, and the work stops instead of slowing.
5) move Sampo into its own slice at session start and cap the slice. Fails if: units already running (tmux scope, services) cannot move; it helps only later sessions. Kept as a follow-up.
Choice 1 (80%): it bounds the total with cgroups (exact, no signals), needs no asking, lifts by itself, and covers every unit Sampo runs in. The lead's ops version (~/.cache/claude-ops/scripts/appcap.py, rules in ~/.config/sampo/appcap.json) runs now; the lane moves it into plugin/lib/sampo/cpu.py with rules in sampo profile and tests on fixture /proc and cgroup trees.
## Risks and rollback
Blast radius (sampo graph blast): unknown, no co-change history for plugin/lib/sampo/cpu.py.
## Execution prompt
## Steps
1. [x] sampo cpu when APP PCT / sampo cpu when off|on|list: rules in sampo profile; a watcher (systemd user service, any harness) that scans /proc, splits the quota across the Sampo units, sets a low CPUWeight while the app runs, and lifts on exit, on stop and on 'unlimited'; plain words mapped in sampo which and the rules; tests on fixture /proc and cgroup trees
## Resume here
<!-- auto -->
- 2026-11-30T09:08:42Z steps 1/1 done
- git: foreman/T-8475; 3 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/cpu.py, plugin/tests/test_cpu.py
- touched since last checkpoint: plugin/tests/test_cpu.py, plugin/lib/sampo/cpu.py
- ruled out: slices (never capped), game's own unit (never capped)
## Docs impact
plugin/lib/sampo/cpu.py module docstring now documents when, off/on and the watcher (T-8475); no other docs changed
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_cpu 2>&1 | tail -80` → ✗ exit 1 · Ran 74 tests in 79.2s (32 jobs, 16 at a time; slowest: AtStart 1s, Meter 1s, App 1s; cpu 49.2 s; waited 35 s of 79 s wall for a slot (45%), 332 s summed over jobs); 13 more green in the cache / FAILED (1 classes: test_cpu.App) [ran] [tree d120d882c72a] [world c30dcdb9a4] (2026-11-30T08:57:47Z)
- (step 1) `python3 plugin/tests/run.py test_cpu` → exit 0 · Ran 21 tests in 35.9s (7 jobs, 16 at a time; slowest: CpuPerLane 2s, CpuOrigin 0s, Scorecard 0s; cpu 29.5 s); 66 more green in the cache / OK [ran] [tree 9f51843dd5f2] [world c30dcdb9a4] (2026-11-30T09:03:33Z)
- (step 1) `python3 plugin/tests/run.py test_cpu` → exit 0 · Ran 55 tests in 47.3s (12 jobs, 16 at a time; slowest: CpuPerLane 2s, AtStart 1s, Meter 1s; cpu 38.4 s; waited 12 s of 47 s wall for a slot (25%), 88 s summed over jobs); 32 more green in the cache / OK [ran] [tree 44d308f604d2] [world c30dcdb9a4] (2026-11-30T09:04:29Z)
- (step 1) `python3 plugin/tests/run.py test_cpu` → exit 0 · Ran 59 tests in 98.1s (12 jobs, 16 at a time; slowest: CpuPerLane 2s, AtStart 1s, App 1s; cpu 39.7 s; waited 63 s of 98 s wall for a slot (64%), 253 s summed over jobs); 32 more green in the cache / OK [ran] [tree 9ea764a82b8c] [world c30dcdb9a4] (2026-11-30T09:13:34Z)
- (audit intent) `sampo:fm-reviewer` → Reviewed the brief against the diff: rule per app (sampo cpu when APP PCT) caps every Sampo user unit at PCT while the app runs; lifted 15 s after exit; sampo cpu when off/on for the unlimited switch; watcher unit installed. Medium gaps (all-small split leaves total under PCT; pinning not done) are recorded as decisions or captured (T-8747). Intent met for step 1. [tree 9ea764a82b8c] (2026-11-30T09:14:13Z)
- (audit adversary) `sampo:fm-reviewer` → Found and fixed a when-off-during-tick race (override re-read before save) and a blank app name matching every process (now refused). Open: argv substring match can cap a non-Sampo process whose arguments name foreman (captured T-8745); ExecStart unquoted (captured T-8746). Exec surface is fixed systemctl argv, no shell. [tree 9ea764a82b8c] (2026-11-30T09:14:14Z)
- (audit edge) `sampo:fm-reviewer` → Watcher with no rules is a no-op (no scan, no write); unit carries FOREMAN_STATE/FOREMAN_HOME; grace measured from last sighting; units sorted; cap, lift, unlimited and the state folder covered by tests. NUMBERS: none: the change adds no cost to any path but the watcher, which does no scan without a rule. [tree 9ea764a82b8c] (2026-11-30T09:14:14Z)
- (ac 1) `python3 plugin/tests/run.py test_cpu` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T09:13:34Z [ran] [tree 9ea764a82b8c] [world c30dcdb9a4] (2026-11-30T09:14:35Z)
- (audit edge) `sampo:fm-reviewer intent/adversary/edge over the diff; test_cpu green (Ran 59 tests, OK, after the review fixes); the App race, blank-name, state-folder and no-rules cases each have a test` → no-rules watcher is a no-op; state folder carried into the unit [tree 9ea764a82b8c] (2026-11-30T09:14:35Z)
- (ac 1) `python3 plugin/tests/run.py test_cpu` → exit 0 · Ran 68 tests in 62.5s (12 jobs, 16 at a time; slowest: CpuPerLane 2s, AtStart 1s, App 1s; cpu 39.4 s; waited 25 s of 62 s wall for a slot (40%), 179 s summed over jobs; left free slots to others: a priority run 4 s of 62 s wall); 23 more green in the cache / OK [ran] [tree ae30b51c372780100d87ba1cc11ac51c49cd2eec] [world c30dcdb9a4] (2026-11-30T09:21:12Z)
- (ac 1) `python3 plugin/tests/run.py test_cpu` → exit 0 · Ran 63 tests in 74.2s (12 jobs, 16 at a time; slowest: CpuPerLane 2s, AtStart 2s, Meter 1s; cpu 44.6 s; waited 33 s of 74 s wall for a slot (44%), 201 s summed over jobs; left free slots to others: a priority run 5 s of 74 s wall); 32 more green in the cache / OK [ran] [tree 1d5e62287ba0af9d0ff4f84a4a30d8b27db825cf] [world c30dcdb9a4] (2026-11-30T09:29:07Z)
- (audit intent) `fm audit run (findings deferred to T-8759)` → ok [tree 1d5e62287ba0] (2026-11-30T09:31:17Z)
- (audit adversary) `fm audit run (findings deferred to T-8759)` → ok [tree 1d5e62287ba0] (2026-11-30T09:31:18Z)
- (audit edge) `fm audit run (findings deferred to T-8759)` → ok [tree 1d5e62287ba0] (2026-11-30T09:31:20Z)
## Log
- 2026-11-30T00:06:31Z created
- 2026-11-30T00:06:36Z guard authorization added: system
- 2026-11-30T00:09:09Z focused
- 2026-11-30T00:09:09Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-11-30T00:27:27Z hypothesis: the watcher's idle+pin edits compile, auto picks CPUs 4-7,12-15 on this 8-core SMT box, and weight_ok stops the revert to CPUWeight=20 (probe: appcap_probe.py + one live tick)
- 2026-11-30T00:29:25Z steer: a quota alone stutters the game (RenderingThread waited 43%); the watcher now sets CPUWeight=idle and pins every thread of the capped units to the upper half of the cores with SMT siblings (sched_setaffinity; cpuset not delegated), unpins on lift; waits fell to 4%. The port must keep: idle weight (compare cpu.idle, a numeric CPUWeight clears it), per-tick pin of new threads, unpin only threads still on the pinned set, pin spec auto|list|off per rule. Probes: scratchpad appcap_probe.py (pure) + appcap_lift_probe.py (live scope).
- 2026-11-30T00:58:46Z paused: focus moved to T-8484
- 2026-11-30T00:59:13Z focused
- 2026-11-30T01:05:32Z paused: focus moved to T-8486
- 2026-11-30T08:52:40Z planning pass: scope plugin/lib/sampo/cpu.py, plugin/lib/sampo/cli.py
- 2026-11-30T08:52:43Z lane: ~/.claude/foreman.lanes/T-8475 on foreman/T-8475
- 2026-11-30T08:52:43Z focused
- 2026-11-30T09:00:10Z hypothesis: app cap = scan /proc for rule match, cap Sampo units at pct share via set-property, lift after 15 s grace; ruled out: slices (never capped), game's own unit (never capped)
- 2026-11-30T09:14:55Z done
- 2026-11-30T09:15:08Z committed 8d19b63cf8 (4 files)
- 2026-11-30T09:20:07Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T09:31:21Z speed note: 2 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/cpu.py: r = subprocess.run([exe, "--user", "set-property", "--runtime", unit, f"CPUQuot…; plugin/lib/sampo/cpu.py: r = subprocess.run([ctl, "--user", *args], capture_output=True, text=True, time… (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-11-30T10:03:59Z merged foreman/T-8475 in merge train
- 2026-11-30T10:05:15Z lane removed: ~/.claude/foreman.lanes/T-8475
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7060 [FEATURE M, blocked, 4 steps] Sentinel: the lead knows of a pipeline breakage within seconds, at no token cost while healthy — lesson: Test fixtures must name the…
- T-5444 [FIX M, blocked, 2 steps] NOW: FIX!: land 100+ finished lanes in under 30 minutes, not days (the user, 2026-11-21:… — lesson: When a later safety net (the behind …
- T-7026 [FEATURE M, blocked, 6 steps] Local models build real lanes in shadow, one local-vs-Claude parity record, and the site shows the measured results — lesson: The la…
- decision 2026-11-01: [revisited: optional work dropped] [cites: user steer 2026-10-31: (3) Don't stop or skip work for budget, pace or "optional work dropped": wait out …
## Preflight
Changed in scope since this was planned (2026-11-30): plugin/lib/sampo/cli.py; re-ground the plan against them before editing
## Lessons
- A grace is measured from the last sighting, so a test's clock must start there, not at the call that removed the app
## Files touched
- plugin/lib/sampo/cpu.py
- plugin/lib/sampo/cli.py
- plugin/tests/test_cpu.py
