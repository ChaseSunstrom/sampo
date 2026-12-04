---
id: T-7061
type: FEATURE
tier: S
status: done
priority: urgent
scope: [plugin/lib/sampo/sentinel.py, plugin/tests/test_sentinel.py, plugin/lib/sampo/serve.py]
depends_on: [T-7060, T-7051]
source: discovered
created: 2026-11-27T01:37:14Z
updated: 2026-11-27T09:05:12Z
asked: derived
builder_model: haiku
lane_branch: foreman/T-7061
base: 78b719df9414a20c715e047b0a1aa5f54c3d5db4
base_tree: 3b918676af52ed3bec0145191a6b483ba01e1ef5
predict_minutes: 24
predict_attempts: 1
plan0_at: 2026-11-27T03:25:07Z
plan0_scope: [plugin/lib/sampo/sentinel.py, plugin/tests/test_sentinel.py, plugin/lib/sampo/serve.py]
ptier: risky
ptier_why: sensitive: plugin/lib/sampo/sandbox.py, plugin/tests/test_sandbox.py, sha1(
verified: strong
unproven: [docs, ui-unshot]
builder_returned: 2026-11-27T08:54:47Z
review_tree: 3234ace59ea2
deferred_to: T-7109
deferred_tree: e434ba71550a
reviewed_tip: 72af57ea4d2c93779d4154362c679f78a3f5729a
accepted_tip: 72af57ea4d2c93779d4154362c679f78a3f5729a
accepted_at: 1795763746.7
pilot_outcome: exception
lane_stop: merged 2026-11-27T09:04:43Z
lane_stop_tip: 72af57ea4d2c93779d4154362c679f78a3f5729a
pilot_reason: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (tip moved during review (lane was at fcb64b600cd4, now fcb64b600cd4); nothing accepted, rerun the pilot); marked changes_asked, not accepted: sampo next names the relay
resume_why: the land parked the lane: merge_conflict
recoveries: [run_unfinished@2026-11-27T08:15:56Z]
pilot_tip: fcb64b600cd48a2ba3135a78c5e7e06e73d36e42
pilot_code: d49b21196a3c
pilot_ok: []
changes_asked: lane-pilot
changes_asked_at: 2026-11-27T09:01:23Z
changes_asked_tree: 
---
# Sentinel service and remedies: sampo sentinel --service on|off|status installs an enabled user unit (Restart=always, survives reboot) reusing serve's unit helpers, and the sentinel restarts a stopped queue runner itself (once per 10 min) before it wakes the lead
## Raw request
> Sentinel service and remedies: sampo sentinel --service on|off|status installs an enabled user unit (Restart=always, survives reboot) reusing serve's unit helpers, and the sentinel restarts a stopped queue runner itself (once per 10 min) before it wakes the lead
## Interpretation
Reading 1: sampo sentinel --service on|off|status installs the T-7060 sentinel as an enabled user unit with Restart=always so it survives reboots and crashes, using the same unit writer, quoting and linger check as fm serve and the T-7051 run unit; and the sentinel's first answer to a stopped queue runner unit is to restart it itself (once per 10 min, ledger row), waking the lead only when that restart fails. Reading 2: a cron @reboot line. Ruled out: no crash restart, no journal.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo sentinel --service on writes an enabled unit with Restart=always whose ExecStart runs sampo sentinel run for the project, a second on while active is refused naming the unit, and off removes it — verify with `python3 plugin/tests/run.py test_sentinel -k Service`
- [x] a stopped runner unit is restarted once per 10 min with a ledger row, and the lead is woken only when the restart fails — verify with `python3 plugin/tests/run.py test_sentinel -k Remedy`
## Non-goals
## Approach (options → choice → why)
1) A unit beside serve's and run's, named from the project slug, ExecStart sampo sentinel run -p SLUG; remedy table keyed by kind (runner inactive: systemctl --user restart, once per 10 min). Fails if: two sentinels per project (refuse when active). 2) Run the sentinel inside sampo run. Fails if: the runner dying is the breakage it must see. 3) A timer per minute. Fails if: not seconds. 4) Do nothing. Fails if: a reboot leaves nothing watching. 5) Use what exists: serve.py's _unit_dir, unit naming, word quoting and linger check, as T-7051 reuses them. Fails if: T-7051 has not landed (depends on it). Choice 1 (85%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] Failing tests first: test_sentinel -k Service, Remedy
2. [x] sentinel.py: service on/off/status through serve's unit helpers; remedy table, restart the runner unit
3. [x] docs: MASTER.md line, CHANGELOG
## Resume here
<!-- auto -->
- 2026-11-27T08:25:14Z steps 3/3 done
- git: foreman/T-7061; 122 uncommitted: CHANGELOG.md, MASTER.md, docs/map/files-lib-2.md, docs/map/files-lib-3.md, docs/map/files-lib-4.md, docs/map/files-lib-5.md, docs/map/files-lib-6.md, docs/map/files-lib-8.md, docs/map/ops-2.md, plugin/cards/_lib/panelkit.py
- touched since last checkpoint: plugin/lib/sampo/sentinel.py, plugin/tests/test_sentinel.py
- ruled out: test_serve RunService failure is find_project=None on this lane (no meta.json), reproduces alone, not from these edits
- failures met: cat: merge_head: no such file or directory; sampo: refused: t-0 not finished: the linked tests are too many to run in a close (affect…; 0. changelog line missing: a lane close needs --changelog "<what changed, for the user>" …
## Docs impact
## Verification evidence
- (step 2) `python3 plugin/tests/run.py test_sentinel -k Service` → exit 0 · Ran 3 tests in 1.1s (1 jobs, 16 at a time; slowest: SentinelService 0s; cpu 0.9 s) / OK [ran] [tree 78ea7caead0e] [world c30dcdb9a4] (2026-11-27T03:34:18Z)
- (step 2) `python3 plugin/tests/run.py test_sentinel -k Remedy` → exit 0 · Ran 10 tests in 1.5s (2 jobs, 16 at a time; slowest: RunnerRemedy 0s, RemedySlot 0s; cpu 1.3 s) / OK [ran] [tree 78ea7caead0e] [world c30dcdb9a4] (2026-11-27T03:34:20Z)
- (step 3) `python3 plugin/tests/run.py test_sentinel` → exit 0 · Ran 50 tests in 20.0s (8 jobs, 16 at a time; slowest: IncidentSentinel 3s, VerifyStrength 1s, SentinelService 0s; cpu 21.0 s) / OK [ran] [tree fcb690d9c2c2] [world c30dcdb9a4] (2026-11-27T03:35:03Z)
- (ac 1) `python3 plugin/tests/run.py test_sentinel -k Service` → exit 0 · Ran 3 tests in 1.6s (1 jobs, 16 at a time; slowest: SentinelService 0s; cpu 1.2 s) / OK [ran] [tree fcb690d9c2c2] [world c30dcdb9a4] (2026-11-27T03:36:11Z)
- (ac 2) `python3 plugin/tests/run.py test_sentinel -k Remedy` → exit 0 · Ran 10 tests in 1.7s (2 jobs, 16 at a time; slowest: RunnerRemedy 0s, RemedySlot 0s; cpu 1.2 s) / OK [ran] [tree fcb690d9c2c2] [world c30dcdb9a4] (2026-11-27T03:36:11Z)
- (step 1) `python3 plugin/tests/run.py test_sentinel` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T03:35:03Z [ran] [tree fcb690d9c2c2] [world c30dcdb9a4] (2026-11-27T03:36:11Z)
- (audit self) `self: re-read the restart remedy (gate, ledger, failed-restart mail), the no-lead and pause paths, the state-key clearing, and the service on/off ownership and refusal checks against the tests. Pre-existing, not from these edits: test_serve RunService fails with find_project None on this lane (no project meta.json); it fails alone too.` → no findings [tree fcb690d9c2c2] (2026-11-27T03:36:11Z)
- `python3 plugin/tests/run.py test_sentinel` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T03:36:11Z [ran] [tree fcb690d9c2c2] [world c30dcdb9a4] (2026-11-27T03:36:52Z)
- (audit self) `self: re-read the restart remedy (gate, ledger, failed-restart mail), the no-lead and pause paths, the state-key clearing, and the service on/off ownership and refusal checks against the tests. Pre-existing, not from these edits: test_serve RunService fails with find_project None on this lane (no project meta.json); it fails alone too.` → no findings [tree fcb690d9c2c2] (2026-11-27T03:36:52Z)
- (audit intent) `fm audit run (findings deferred to T-7109)` → ok [tree e434ba71550a] (2026-11-27T03:42:56Z)
- (audit adversary) `fm audit run (findings deferred to T-7109)` → ok [tree e434ba71550a] (2026-11-27T03:42:57Z)
- (audit edge) `fm audit run (findings deferred to T-7109)` → ok [tree e434ba71550a] (2026-11-27T03:42:57Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 7419766e5e1e] (2026-11-27T07:15:43Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 7419766e5e1e] (2026-11-27T07:15:43Z)
- (step 1) `python3 plugin/tests/run.py test_sentinel` → exit 0 · Ran 4 tests in 24.3s (2 jobs, 16 at a time; slowest: IncidentSentinel 4s, VerifyStrength 1s; cpu 22.3 s); 68 more green in the cache / OK [ran] [tree 898d22363cd6] [world c30dcdb9a4] (2026-11-27T08:27:21Z)
- (step 1) `sampo sentinel --service status` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-7061 / foreman-sentinel-foreman-4a056f.service: not installed [ran] [tree 898d22363cd6] [world c30dcdb9a4] (2026-11-27T08:28:16Z)
- `python3 plugin/tests/run.py test_sentinel` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T08:27:21Z [ran] [tree 898d22363cd6] [world c30dcdb9a4] (2026-11-27T08:28:33Z)
- (audit adversary) `self: re-read the sentinel.py merge against build (no conflict markers; build's pass structure kept, remedy and restart ledger re-added); test_sentinel OK; test_serve: 2 classes red (PlanGate, DeadEndResume), both on build's code, captured as a follow-up on T-6355` → the new exec is systemctl via serve's helpers with list args (no shell); the unit name comes from the registry slug (service_name, runner unit); a restart is refused for a deliberate stop (exit 0 or STOPPED_EXIT 75) or unreadable exit status, and at most one per 600 s via the restart ledger; sandbox.py and test_sandbox.py are build's code, zero diff here [tree 898d22363cd6] (2026-11-27T08:28:33Z)
- (audit self) `self: re-read the sentinel.py merge against build (no conflict markers; build's pass structure kept, remedy and restart ledger re-added); test_sentinel OK; test_serve: 2 classes red (PlanGate, DeadEndResume), both on build's code, captured as a follow-up on T-6355` → no findings [tree 898d22363cd6] (2026-11-27T08:28:33Z)
- `python3 plugin/tests/run.py test_sentinel` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T08:28:33Z [ran] [tree 898d22363cd6] [world c30dcdb9a4] (2026-11-27T08:29:06Z)
- (audit adversary) `self: re-read the sentinel.py merge against build (no conflict markers; build's pass structure kept, remedy and restart ledger re-added); test_sentinel OK; test_serve: 2 classes red (PlanGate, DeadEndResume), both on build's code, captured as a follow-up on T-6355` → the new exec is systemctl via serve's helpers with list args (no shell); the unit name comes from the registry slug (service_name, runner unit); a restart is refused for a deliberate stop (exit 0 or STOPPED_EXIT 75) or unreadable exit status, and at most one per 600 s via the restart ledger; sandbox.py and test_sandbox.py are build's code, zero diff here [tree 898d22363cd6] (2026-11-27T08:29:06Z)
- (audit self) `self: re-read the sentinel.py merge against build (no conflict markers; build's pass structure kept, remedy and restart ledger re-added); test_sentinel OK; test_serve: 2 classes red (PlanGate, DeadEndResume), both on build's code, captured as a follow-up on T-6355` → no findings [tree 898d22363cd6] (2026-11-27T08:29:06Z)
## Log
- 2026-11-27T01:37:14Z created
- 2026-11-27T01:37:40Z set scope=['plugin/lib/sampo/sentinel.py', 'plugin/tests/test_sentinel.py', 'plugin/lib/sampo/serve.py'], depends_on=['T-7060', 'T-7051'], priority=urgent
- 2026-11-27T03:24:59Z lane: ~/.claude/foreman.lanes/T-7061 on foreman/T-7061
- 2026-11-27T03:25:07Z focused
- 2026-11-27T03:25:07Z predicted from its closes: 24 min, 1 attempt(s)
- 2026-11-27T03:25:14Z focused
- 2026-11-27T03:29:47Z step 1 red confirmed (Service: 3 errors, Remedy: 6 errors). Hypothesis: restart remedy gated by ledger (RESTART_GAP_S=600) + no-lead remedy path + seen-clearing limited to state keys satisfies both; testing after implementation
- 2026-11-27T03:33:47Z scope: cli.py widened (the --service flag must be registered on pipewatch; brief scope named only sentinel.py). Ruled out: test_serve RunService failure is find_project=None on this lane (no meta.json), reproduces alone, not from these edits
- 2026-11-27T03:34:42Z scope: MASTER.md and CHANGELOG.md are the brief's step 3 (the scope hook list is stale); cli.py gets the --service flag. Decided 4 defaults via sampo decide. test_sentinel -k Service/Remedy green; test_sentinel 50 green; test_help and test_reliability_tools green
- 2026-11-27T03:37:08Z affected tests waived: affected set is 96% of 732 test files, too large for a close; the full check runs at the lane train on this tree; targeted test_sentinel, test_help and test_reliability_tools were run here
- 2026-11-27T03:37:16Z done
- 2026-11-27T03:37:24Z committed 8ddb89acb (5 files)
- 2026-11-27T03:37:44Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T03:56:29Z left out of a merge train: its merge turns the repo-shape classes red (test_docs.PluginFiles, test_rename_aliases.RenameAliases, test_run.EnvClassified)
- 2026-11-27T03:56:30Z land: parked: its merge turns the repo-shape classes red (test_docs.PluginFiles, test_rename_aliases.RenameAliases, test_run.EnvClassified)
- 2026-11-27T07:36:06Z land: parked: conflicts with foreman/build: plugin/lib/sampo/sentinel.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-11-27T08:28:16Z scope: the merge of foreman/build brings build's files (cli.py, CHANGELOG.md, panelkit, board, sandbox, the rest) into this branch; this task's own edits are sentinel.py, test_sentinel.py and the merge resolution in serve.py/test_serve.py
- 2026-11-27T08:28:20Z surface waived: no lane edit touches board.py, board.js or site/build.py (zero diff against foreman/build); the sentinel's real surface is the CLI, checked by the run 'sampo sentinel --service status' (unit not installed here)
- 2026-11-27T08:29:17Z affected tests waived: affected set is 647 of 737 files (97%) because the merge brings build's whole tree; the full gate is the land train's verify, which runs after this close. Known reds on build's code: test_serve PlanGa
- 2026-11-27T08:29:27Z done
- 2026-11-27T08:54:47Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T09:04:43Z merged foreman/T-7061 in merge train
- 2026-11-27T09:04:45Z lane removed: ~/.claude/foreman.lanes/T-7061 (branch foreman/T-7061 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7051 [FEATURE M, done, 3 steps] Queue runner as a persistent enabled user service that survives a reboot, not a… — lesson: A unit that restarts on failure needs every …
- T-7060 [FEATURE M, done, 4 steps] Sentinel: the lead knows of a pipeline breakage within seconds, at no token cost while healthy — lesson: Test fixtures must name the ki…
- research T-7060-review: What I tried: the brief's four criteria against the diff: each breakage kind reported on its first poll; wake once per kind until absent an hour;…
- decision 2026-11-27: fm run --service turns linger on, so the queue survives logout the way fm serve's unit does
- similar past tasks were M: consider --tier M
- similar finished tasks took 3–4 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_serve.py
## Preflight
Changed in scope since this was planned (2026-11-27): plugin/lib/sampo/serve.py; re-ground the plan against them before editing
## Files touched
- plugin/tests/test_sentinel.py
- plugin/lib/sampo/sentinel.py
- plugin/lib/sampo/cli.py
- MASTER.md
- CHANGELOG.md
- docs/map/files-lib-2.md
- docs/map/files-lib-3.md
- docs/map/files-lib-4.md
- docs/map/files-lib-5.md
- docs/map/files-lib-6.md
- docs/map/files-lib-8.md
- docs/map/ops-2.md
- plugin/cards/_lib/panelkit.py
- plugin/cards/panel-tiles/card.json
- plugin/cards/panel-tiles/check.py
- plugin/cards/panel-tiles/gen.py
- plugin/cards/panel-tiles/tests.json
- plugin/data/cpu_budget.json
- plugin/data/lead-context-budget.json
- plugin/data/targets.json
- plugin/lib/fmcpubudget.py
- plugin/lib/fmrebound.py
- plugin/lib/fmshadow.py
- plugin/lib/sampo/ambient.py
- plugin/lib/sampo/board.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/cost.py
- plugin/lib/sampo/cpubudget.py
- plugin/lib/sampo/eco.py
- plugin/lib/sampo/fixes.py
## Close fields
CHANGELOG: `sampo pipewatch --service on|off|status` runs the pipeline watcher as an enabled user unit that survives a reboot, and the watcher restarts a stopped queue runner itself, at most once per 10 min, waking the lead only when that fails (T-7061)
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
