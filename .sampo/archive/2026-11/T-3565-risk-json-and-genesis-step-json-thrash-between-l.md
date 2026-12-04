---
id: T-3565
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: [CHANGELOG.md, .fm-scratch/**, .sampo/archive, .sampo/decisions.md, .sampo/fixes.md, .sampo/fleet, .sampo/fleet.md, .sampo/README.md, .sampo/research, .sampo/tasks, scripts/probe-plugin-rename.sh, plugin/lib/sampo/core.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/risk.py, plugin/lib/sampo/rune.py, plugin/tests/test_doctor.py, plugin/tests/test_genesis.py, plugin/tests/test_risk.py]
depends_on: []
source: discovered
created: 2026-11-07T00:57:29Z
updated: 2026-11-07T11:54:31Z
base: b74c79ee40d568d568f3cff035196b492c8bca35
base_tree: 24b02858d4a160eebf2e29d6391ce43c1c2ed3a8
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-07T01:01:52Z
plan0_scope: []
lane_stop: merged 2026-11-07T06:27:29Z
lane_verified: be2a2fd9651ce21597cbd5ac0e4e9365a98f5fc7
verified: strong
unproven: [perf-typed]
---
# risk.json and genesis-step.json thrash between lane and main processes: risk._counts…
## Raw request
> PERFORMANCE: risk.json and genesis-step.json thrash between lane and main processes: risk._counts keys git on .git/logs/HEAD, None in a worktree (its .git is a file), and rune.health keys on rune.py's own mtime, which differs per lane checkout; so each side rewrites the other's cache on every call (git log / step() each time) and moves the project state folder the pane watches (found in T-3542: fm ui from a lane rewrote both on every run)
## Interpretation
Reading 1 (chosen): both caches live in the shared project state folder but key on per-checkout facts (risk: <root>/.git/logs/HEAD, None in a linked worktree and a different reflog per worktree; rune.health: rune.py's mtime), so a lane and main overwrite each other's file every call; make the keys agree when the inputs agree and write only on change. Reading 2 (ruled out): stop lanes from writing state at all; lanes legitimately need the risk budget and health line, and their own git history differs from main's.
## Assumptions (confidence)
## Acceptance criteria
- [x] a linked worktree's reflog keys risk's git count, and main and a lane alternating calls stop rewriting risk.json once both are cached — verify with `nice -n 10 python3 plugin/tests/run.py test_risk`
- [x] rune.health from two checkouts holding the same rune.py shares one genesis-step.json key: no recompute, no rewrite — verify with `nice -n 10 python3 plugin/tests/run.py -k health test_genesis`
## Non-goals
## Approach (options → choice → why)
1) Skip the cache in lanes: likely outcome no thrash, fails if: lanes still run git log and step() (~80 ms) every call. 2) Per-checkout cache files: fails if: N lanes make N files and the pane still sees new files churn. 3) One file, keys fixed: risk resolves the worktree's real git dir for the reflog and keeps one git entry per checkout root ({root: [size, mtime_ns, rev]}); rune.health keys on rune.py's content hash (memoized by stat) instead of its mtime; likely outcome: writes only when an input moves. 4) use what exists: c.git_root and the risk.json cache already exist; lanes.py and doctor read a .git file's gitdir: line the same way; fails if: no shared helper returns a worktree's git dir, so this alone changes nothing. Choice 3 (85%): smallest diff that fixes both root causes and keeps the caches' savings in lanes.
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing tests: lane key + alternating no-rewrite for risk, same-content rune.py shares the health key
2. [x] fix risk._counts: real git dir for the reflog, per-checkout git entries, write only on change
3. [x] fix rune.health: key on rune.py's content hash
4. [x] measure rewrites/min before and after with 2+ checkouts
5. [x] doctor-cache.json: key on doctor.py's and each SKILL.md's content, not mtimes and the plugin path (coordinator steer)
## Resume here
## Docs impact
the lane diff carries its own doc edits (merged as reviewed); a CHANGELOG line is added here
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py -k 'stop_rewriting_each_others_cache or across_checkouts_of_the_same_code' test_risk test_genesis` → ✗ exit 2 · [names ...] / run.py: error: -k matches a substring of test ids; repeat -k for each pattern (-k test_guard -k test_cli) [ran] [tree 5357cfdb2828] [world 2f1906870a] (2026-11-07T01:02:32Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py -k stop_rewriting_each_others_cache -k across_checkouts_of_the_same_code test_risk test_genesis` → ✗ exit 1 · Ran 2 tests in 56.4s (2 jobs, 16 at a time; slowest: GenesisHealth 1s, Risk 0s) / FAILED (2 classes: test_genesis.GenesisHealth, test_risk.Risk) [ran] [tree 5357cfdb2828] [world 2f1906870a] (2026-11-07T01:03:32Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_risk` → exit 0 · Ran 13 tests in 7.2s (1 jobs, 16 at a time; slowest: Risk 3s) / OK [ran] [tree f2a6e490164b] [world 2f1906870a] (2026-11-07T01:04:21Z)
- (step 3) `nice -n 10 python3 plugin/tests/run.py -k GenesisHealth test_genesis` → exit 0 · Ran 5 tests in 41.3s (1 jobs, 16 at a time; slowest: GenesisHealth 3s) / OK [ran] [tree f2a6e490164b] [world 2f1906870a] (2026-11-07T01:05:03Z)
- (step 4) `/tmp/claude-1000/-home-~--claude-foreman/46d2c60e-5e7f-5a7c-8611-d13c130ac8c2/scratchpad/t3565/bench.sh ~/.claude/foreman.lanes/T-3565/plugin after 20` → exit 0 · 195 /tmp/claude-1000/-home-~--claude-foreman/46d2c60e-5e7f-5a7c-8611-d13c130ac8c2/scratchpad/t3565/bench-after/state/projects/proj-4947f8/genesis-step.json / 640 /tmp/claude-1000/-home-~--clau [ran] [tree f2a6e490164b] [world 2f1906870a] (2026-11-07T01:09:16Z)
- (step 5) `nice -n 10 python3 plugin/tests/run.py -k another_checkout_of_the_same_code test_doctor` → ✗ exit 1 · Ran 1 tests in 19.0s (1 jobs, 16 at a time; slowest: ScanCache 0s) / FAILED (1 classes: test_doctor.ScanCache) [ran] [tree c25566879f9a] [world 2f1906870a] (2026-11-07T01:11:13Z)
- (step 5) `nice -n 10 python3 plugin/tests/run.py test_doctor test_risk -k GenesisHealth test_genesis` → ✗ exit 1 · run.py: no test matches test_doctor, test_risk with -k GenesisHealth [ran] [tree c1ca508c9d5c] [world 2f1906870a] (2026-11-07T01:11:41Z)
- (step 5) `nice -n 10 python3 plugin/tests/run.py test_doctor test_risk` → exit 0 · Ran 134 tests in 7.1s (47 jobs, 16 at a time; slowest: ViewsRepair 5s, Risk 4s, LockProbe 4s) / OK [ran] [tree c1ca508c9d5c] [world 2f1906870a] (2026-11-07T01:11:52Z)
- (audit self) `builder lane reviewed by one fm-reviewer before merge; its should-level findings fixed by the builder in a further round and committed; merged diff re-read at merge` → no open findings [tree 0b0adac198ba] (2026-11-07T11:54:02Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_risk` → exit 0 · Ran 13 tests in 1.6s (1 jobs, 16 at a time; slowest: Risk 1s) / OK [ran] [tree 0b0adac198ba] [world 2f1906870a] (2026-11-07T11:54:09Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py -k health test_genesis` → exit 0 · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: GenesisHealth 0s) / OK [ran] [tree 0b0adac198ba] [world 2f1906870a] (2026-11-07T11:54:09Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py -k stop_rewriting_each_others_cache -k across_checkouts_of_the_same_code test_risk test_genesis` → exit 0 · Ran 2 tests in 0.6s (2 jobs, 16 at a time; slowest: GenesisHealth 0s, Risk 0s) / OK [ran] [tree 0b0adac198ba] [world 2f1906870a] (2026-11-07T11:54:09Z)
- (audit intent) `lane review before merge, review findings fixed in a further round; self audit after the merge` → one fm-reviewer checked each criterion against its test before merge; FIX FIRST items were fixed and committed by the builder [tree 0b0adac198ba] (2026-11-07T11:54:09Z)
- (audit edge) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the reviewer's edge findings were fixed in the builder's further round or captured [tree 0b0adac198ba] (2026-11-07T11:54:09Z)
- (audit adversary) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the lane's own diff had one fm-reviewer pass before merge (security-focused where it touched the guard or hooks); the other security-sensitive hits are .sampo/ sync-mirror task notes from the 63f19d902 mirror move (state text, no code), which the commit secret scan covers [tree 0b0adac198ba] (2026-11-07T11:54:09Z)
## Log
- 2026-11-07T00:57:29Z created
- 2026-11-07T01:01:17Z planned: it has criteria and steps
- 2026-11-07T01:01:33Z criterion 2 verify: `nice -n 10 python3 plugin/tests/run.py test_rune_health` → `nice -n 10 python3 plugin/tests/run.py -k health test_genesis`
- 2026-11-07T01:01:34Z lane: ~/.claude/foreman.lanes/T-3565 on foreman/T-3565
- 2026-11-07T01:01:51Z focused
- 2026-11-07T01:01:52Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-07T01:10:53Z steer: fold doctor-cache.json (same lane/main pattern) into this lane
- 2026-11-07T06:27:29Z merged foreman/T-3565 in merge train
- 2026-11-07T07:00:26Z verified: green on be2a2fd96; test_kalevala.KalevalaWatch failed only inside the full suite, green alone (flaky)
- 2026-11-07T11:54:02Z set scope=['CHANGELOG.md', '.fm-scratch/**', '.sampo/archive', '.sampo/decisions.md', '.sampo/fixes.md', '.sampo/fleet', '.sampo/fleet.md', '.sampo/README.md', '.sampo/research', '.sampo/tasks', 'scripts/probe-plugin-rename.sh', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/doctor.py', 'plugin/lib/sampo/risk.py', 'plugin/lib/sampo/rune.py', 'plugin/tests/test_doctor.py', 'plugin/tests/test_genesis.py', 'plugin/tests/test_risk.py']
- 2026-11-07T11:54:02Z scope: widened at merge to the reviewed lane's own diff (be2a2fd96), the CHANGELOG line this close adds, the builder's gitignored .fm-scratch files, and .sampo/** (the sync mirror moved from .foreman/ in 63f19d902), and scripts/probe-plugin-rename.sh (an untracked stray copy T-3549 removed between closes; a base taken before that counts its removal)
- 2026-11-07T11:54:27Z done
- 2026-11-07T11:54:29Z committed 58a6b07b5 (1 file)
- 2026-11-07T11:54:31Z lane removed: ~/.claude/foreman.lanes/T-3565; dropped: merged and closed
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2742 [FEATURE L, done, 9 steps] Rename Foreman to Sampo (SAMPO.md): sampo CLI, Smith, Rune, Moons, Louhi, Underworld and Ward, with every old name kept as an alias; a …
- T-3297 [PERFORMANCE L, done, 4 steps] PERF part 1: one slot pool for every test run on the machine, a fork server for the tests' fm calls, a perf bench, and a builder ce…
- T-2766 [FEATURE M, done, 3 steps] sampo's verbs, SAMPO_* env and the Sampo-Task trailer (T-2742 step 2): smith, rune, moons, louhi, underworld and ward run silently as t…
- decision 2026-11-07: T-3542: fm ui's cache key leaves out derived state files (risk.json, genesis-step.json) that lanes rewrite several times a second, with a 10 s stale…
## Measurements
rewrites/min with main + 2 lanes (sampo risk + sampo state looped per side, mtime changes counted): risk.json 663 → 2, genesis-step.json 471 → 0; rounds per side 166–182 → 191–211
## Lessons
- A cache file in shared state must key only on inputs that are the same for every checkout reading it, and keep separate entries for inputs that really differ per checkout, such as each worktree's HEAD.
## Plan gaps
- added late: doctor-cache.json: key on doctor.py's and each SKILL.md's content, not mtimes and the plugin path (coordinator steer)
- failed first: step 1 failing tests: lane key + alternating no-rewrite for risk, same-content rune.py shares the health k…
- failed first: step 5 doctor-cache.json: key on doctor.py's and each SKILL.md's content, not mtimes and the plugin path (…
## Files touched
- CHANGELOG.md
- plugin/lib/sampo/core.py
- plugin/lib/sampo/doctor.py
- plugin/lib/sampo/risk.py
- plugin/lib/sampo/rune.py
- plugin/tests/test_doctor.py
- plugin/tests/test_genesis.py
- plugin/tests/test_risk.py
