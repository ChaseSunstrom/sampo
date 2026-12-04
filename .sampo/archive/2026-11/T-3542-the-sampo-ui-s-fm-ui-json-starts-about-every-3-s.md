---
id: T-3542
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: [CHANGELOG.md, .fm-scratch/**, .sampo/archive, .sampo/decisions.md, .sampo/fixes.md, .sampo/fleet, .sampo/fleet.md, .sampo/README.md, .sampo/research, .sampo/tasks, scripts/probe-plugin-rename.sh, docs/map/files-lib-2.md, docs/map/files-lib-3.md, docs/map/ops-1.md, docs/map/ops-2.md, mods/foreman-ui/hooks/register.tsx, mods/foreman-ui/tests/foreman-ui.test.tsx, mods/foreman-ui/types/index.d.ts, plugin/lib/sampo/watch.py, plugin/tests/helpers.py, plugin/tests/test_ui_cache.py, plugin/tests/test_ui_signals.py]
depends_on: []
source: user
created: 2026-11-06T22:04:58Z
updated: 2026-11-07T11:55:01Z
group: hook, doctor and UI speed
base: b74c79ee40d568d568f3cff035196b492c8bca35
base_tree: 24b02858d4a160eebf2e29d6391ce43c1c2ed3a8
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-07T00:38:21Z
plan0_scope: []
lane_stop: merged 2026-11-07T06:27:29Z
lane_verified: 6b67b37782c6e18cde8478952bdae72d9567fb8a
verified: strong
unproven: [docs, meaning, perf-typed, ui-unshot]
---
# The Sampo UI's fm ui --json starts about every 3 s and uses most of a core each time…
## Raw request
> PERFORMANCE: the Sampo UI's fm ui --json starts about every 3 s and uses most of a core each time (78% CPU in a 16:25 sample): cache its JSON by the state files' mtimes and refresh only what changed; measure its CPU per minute before and after
## Interpretation
Reading 1 (chosen): fm ui --json (the foreman-ui mod's poll, every ~2-3 s while any tool call runs: each tool.complete marks it dirty) rebuilds the whole view (~0.74 s CPU) even when no project input moved; a repeat run with unchanged inputs should return the stored JSON so CPU per minute drops, output staying what a fresh build prints. Reading 2 (ruled out): make every build incremental part by part so even a changed ledger rebuilds cheaply — the cost is spread over ~12 parts whose inputs (ledger, briefs, meta) move together, so it is a rewrite of the view for a partial gain.
## Assumptions (confidence)
## Acceptance criteria
- [x] a second fm ui --json with unchanged inputs is served from the cache, and a touched state file or brief makes it rebuild — verify with `nice -n 10 python3 plugin/tests/run.py test_ui_cache`
- [x] the existing fm ui view and band-signal tests still pass — verify with `nice -n 10 python3 plugin/tests/run.py test_ui test_ui_signals`
## Non-goals
- A gated CPU-per-minute check: it depends on host load, so it is measured by hand before and after (N=10 consecutive runs and a 60 s run at the mod's 2 s cadence) and reported in the Numbers, not asserted by a test.
## Approach (options → choice → why)
1) Whole-view cache keyed by the stat of every top-level project-state entry, the view's own watch paths and git HEAD, with a 10 s TTL bounding clocks and unkeyed globals (events.jsonl, bus, lane commits); stored under the project's cache/ subfolder so its write never moves the watched folder. Likely outcome: hits on every poll a read-only tool call or a second session causes; ~0.74 s → ~0.1 s CPU on a hit. Fails if: a view input changes in place without moving any stat (an in-place rewrite in the same tick) — bounded by the TTL. 2) Per-part caches keyed per input. Fails if: ledger/briefs/meta move together, so the parts miss together; many keys to get right. 3) use what exists: the mod already skips fm when its watch paths are still (marks) and watch._kept keeps slow lines 120 s; extend that keyed idea to the whole view (this is option 1's base). Likely outcome: same as 1 if extended; fails if: kept as is, since the mod is dirtied by every tool call anyway. 4) do less: drop the mod's isDirty on every tool.complete. Fails if: a change outside the watch paths (lane commit, trust) waits 30 s; one session only. Choice 1 (80%): biggest cut per run for the least code; also move the _kept files into cache/ so fm ui stops waking its own poll. Tests disable the cache by env unless they test it.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Failing test: test_ui_cache (hit on unchanged inputs, miss on a touched state file, a saved brief, and an expired TTL)
2. [x] Cache the view in watch.cmd_ui keyed by state stats + HEAD with a TTL; move _kept files under cache/
3. [x] Measure N=10 runs and a 60 s mod-cadence run before/after; run the ui tests
## Resume here
## Docs impact
the lane diff carries its own doc edits (merged as reviewed); a CHANGELOG line is added here
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_ui_cache` → ✗ exit 1 · Ran 3 tests in 28.2s (1 jobs, 16 at a time; slowest: UiCache 2s) / FAILED (1 classes: test_ui_cache.UiCache) [ran] [tree e97eaef876fa] [world 2f1906870a] (2026-11-07T00:39:52Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_ui_cache test_ui test_ui_signals` → exit 0 · Ran 61 tests in 40.8s (18 jobs, 16 at a time; slowest: UiView 21s, CloseOut 2s, UiCache 2s) / OK [ran] [tree 82e101e4b8fa] [world 2f1906870a] (2026-11-07T00:44:17Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_ui_cache test_ui test_ui_signals test_design_surfaces test_verbs_nopipe` → exit 0 · Ran 91 tests in 7.5s (45 jobs, 16 at a time; slowest: ClosedPipe 7s, Xray 4s, UiView.test_today_done_counts_tasks_closed_today 2s) / OK [ran] [tree df4c6b230cdc] [world 2f1906870a] (2026-11-07T00:56:56Z)
- (step 3) `python3 /tmp/claude-1000/-home-~--claude-foreman/46d2c60e-5e7f-5a7c-8611-d13c130ac8c2/scratchpad/bench_ui.py ~/.claude/foreman.lanes/T-3542/plugin/bin/fm ~/.claude/foreman 10 0` → exit 0 · N=10 gap=0.0s span=3.3s wall/run=333ms cpu/run=329ms cpu total=3.29s [ran] [tree df4c6b230cdc] [world 2f1906870a] (2026-11-07T00:57:17Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_ui_cache` → exit 0 · Ran 3 tests in 1.1s (1 jobs, 16 at a time; slowest: UiCache 1s) / OK [ran] [tree df4c6b230cdc] [world 2f1906870a] (2026-11-07T00:57:18Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py test_ui test_ui_signals` → exit 0 · Ran 61 tests in 3.7s (35 jobs, 16 at a time; slowest: UiView.test_today_done_counts_tasks_closed_today 3s, UiView.test_cards_get_queue_progress_inbox_age_latency_and_the_last_check 2s, GoalSignal 2s) [ran] [tree df4c6b230cdc] [world 2f1906870a] (2026-11-07T00:57:22Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_ui_cache test_ui test_ui_signals` → exit 0 · Ran 62 tests in 25.2s (38 jobs, 16 at a time; slowest: UiView.test_today_done_counts_tasks_closed_today 2s, GoalSignal 2s, UiView.test_unproven_count_and_top_kind_ride_in_the_view_model 1s) / OK [ran] [tree 969a884fc790] [world 2f1906870a] (2026-11-07T01:09:06Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_ui_cache` → exit 0 · Ran 4 tests in 25.2s (1 jobs, 16 at a time; slowest: UiCache 2s) / OK [ran] [tree 969a884fc790] [world 2f1906870a] (2026-11-07T01:09:32Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py test_ui test_ui_signals` → exit 0 · Ran 62 tests in 68.8s (35 jobs, 16 at a time; slowest: UiView.test_today_done_counts_tasks_closed_today 3s, UiView.test_the_view_carries_budget_bench_research_and_the_tasks_ledger 3s, UiCache 2s) / OK [ran] [tree 969a884fc790] [world 2f1906870a] (2026-11-07T01:10:41Z)
- (step 2) `nice -n 10 claude plugin test mods/foreman-ui` → exit 0 · 0 fail / Ran 177 tests across 6 files. [46.20s] [ran] [tree 969a884fc790] [world 2f1906870a] (2026-11-07T01:11:28Z)
- (audit self) `builder lane reviewed by one fm-reviewer before merge; its should-level findings fixed by the builder in a further round and committed; merged diff re-read at merge` → no open findings [tree 935894f33d09] (2026-11-07T11:54:32Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_ui_cache` → exit 0 · Ran 12 tests in 1.1s (9 jobs, 16 at a time; slowest: UiCache 1s, UiCadence.test_a_ledger_rolled_and_grown_back_past_the_offset_is_read_whole 0s, UiCadence.test_a_ref_only_in_packed_refs_and_worktrees_ [ran] [tree 935894f33d09] [world 2f1906870a] (2026-11-07T11:54:40Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py test_ui test_ui_signals` → exit 0 · Ran 70 tests in 3.1s (36 jobs, 16 at a time; slowest: UiCadence 1s, UiView.test_today_done_counts_tasks_closed_today 1s, Run 1s) / OK [ran] [tree 935894f33d09] [world 2f1906870a] (2026-11-07T11:54:40Z)
- (audit intent) `lane review before merge, review findings fixed in a further round; self audit after the merge` → one fm-reviewer checked each criterion against its test before merge; FIX FIRST items were fixed and committed by the builder [tree 935894f33d09] (2026-11-07T11:54:40Z)
- (audit edge) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the reviewer's edge findings were fixed in the builder's further round or captured [tree 935894f33d09] (2026-11-07T11:54:40Z)
- (audit adversary) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the lane's own diff had one fm-reviewer pass before merge (security-focused where it touched the guard or hooks); the other security-sensitive hits are .sampo/ sync-mirror task notes from the 63f19d902 mirror move (state text, no code), which the commit secret scan covers [tree 935894f33d09] (2026-11-07T11:54:40Z)
## Log
- 2026-11-06T22:04:58Z created
- 2026-11-07T00:37:46Z planned: it has criteria and steps
- 2026-11-07T00:37:49Z lane: ~/.claude/foreman.lanes/T-3542 on foreman/T-3542
- 2026-11-07T00:38:19Z focused
- 2026-11-07T00:38:21Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-07T00:57:41Z numbers: 10 back-to-back fm ui --json: 814-1163 ms CPU/run → 168-221 ms (two alternating rounds, same checkout path, load ~30-37 on 16 cores); 30 runs at the pane's 2 s cadence beside 40+ active lanes: 1244 → 917 ms CPU/run (15 of 29 kept; misses were ledger/meta/tasks moves); a kept run ~0.11 s profiled. Discovered T-3565 (risk.json/genesis-step.json lane-vs-main thrash).
- 2026-11-07T06:27:29Z merged foreman/T-3542 in merge train
- 2026-11-07T07:08:44Z verified: the full suite is green on 6b67b3778
- 2026-11-07T11:54:32Z set scope=['CHANGELOG.md', '.fm-scratch/**', '.sampo/archive', '.sampo/decisions.md', '.sampo/fixes.md', '.sampo/fleet', '.sampo/fleet.md', '.sampo/README.md', '.sampo/research', '.sampo/tasks', 'scripts/probe-plugin-rename.sh', 'docs/map/files-lib-2.md', 'docs/map/files-lib-3.md', 'docs/map/ops-1.md', 'docs/map/ops-2.md', 'mods/foreman-ui/hooks/register.tsx', 'mods/foreman-ui/tests/foreman-ui.test.tsx', 'mods/foreman-ui/types/index.d.ts', 'plugin/lib/sampo/watch.py', 'plugin/tests/helpers.py', 'plugin/tests/test_ui_cache.py', 'plugin/tests/test_ui_signals.py']
- 2026-11-07T11:54:32Z scope: widened at merge to the reviewed lane's own diff (6b67b3778), the CHANGELOG line this close adds, the builder's gitignored .fm-scratch files, and .sampo/** (the sync mirror moved from .foreman/ in 63f19d902), and scripts/probe-plugin-rename.sh (an untracked stray copy T-3549 removed between closes; a base taken before that counts its removal)
- 2026-11-07T11:54:57Z done
- 2026-11-07T11:54:59Z committed dff579e62 (1 file)
- 2026-11-07T11:55:01Z lane removed: ~/.claude/foreman.lanes/T-3542; dropped: merged and closed
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3297 [PERFORMANCE L, done, 4 steps] PERF part 1: one slot pool for every test run on the machine, a fork server for the tests' fm calls, a perf bench, and a builder ce…
- T-2914 [FEATURE M, done, 3 steps] Meaning is planned, not labelled after: a user's M or L plan names each clause of their request that no criterion checks before work st…
- T-2915 [FEATURE M, done, 4 steps] MASTER.md opens whole in one Read: each over-long section moves to docs/map shards, MASTER.md keeps a one-line-per-entry index with lin…
- decision 2026-11-05: [costly] Parked T-3006 at a one-way, ambiguous step: failing tests with a fake model: the state message, the deliberate trigger, the check-before-ed…
## Measurements
fm ui --json CPU per run: 814–1163 → 168–221 ms over 10 back-to-back runs, and 1244 → 917 ms over 30 runs at the pane's 2 s rate during heavy lane activity (RUSAGE_CHILDREN, load 30–37 on 16 cores)
## Lessons
- A cache key that includes a folder's mtime breaks whenever a sibling cache file is rewritten; key on the source files and keep caches in a subfolder, never next to what a watcher stats.
## Plan gaps
- failed first: step 1 Failing test: test_ui_cache (hit on unchanged inputs, miss on a touched state file, a saved brief, …
## Files touched
- CHANGELOG.md
- docs/map/files-lib-2.md
- docs/map/files-lib-3.md
- docs/map/ops-1.md
- docs/map/ops-2.md
- mods/foreman-ui/hooks/register.tsx
- mods/foreman-ui/tests/foreman-ui.test.tsx
- mods/foreman-ui/types/index.d.ts
- plugin/lib/sampo/watch.py
- plugin/tests/helpers.py
- plugin/tests/test_ui_cache.py
- plugin/tests/test_ui_signals.py
