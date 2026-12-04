---
id: T-3623
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: [CHANGELOG.md, .fm-scratch/**, .sampo/archive, .sampo/decisions.md, .sampo/fixes.md, .sampo/fleet, .sampo/fleet.md, .sampo/README.md, .sampo/research, .sampo/tasks, scripts/probe-plugin-rename.sh, plugin/tests/runcover.py, plugin/tests/test_run_cache.py]
depends_on: []
source: discovered
created: 2026-11-07T05:35:31Z
updated: 2026-11-08T17:52:07Z
base_note: 
base: 509223c5aa8e2ed065a2cde80e671304482c41e4
base_tree: b64c0eadb800fa3f5dbc9023d53b4ebe77d5b8f3
predict_minutes: 6
predict_attempts: 1
plan0_at: 2026-11-07T10:54:36Z
plan0_scope: []
builder_returned: 2026-11-07T11:27:07Z
lane_stop: merged 2026-11-07T11:44:28Z
verified: strong
unproven: [meaning, perf-typed]
---
# T-3593 follow-up: the costliest test classes record the whole tree ('*'), so any change…
## Raw request
> T-3593 follow-up: the costliest test classes record the whole tree ('*'), so any change reruns them. In the bench on 109 modules, 92 of ~420 recorded classes were '*' and they carried ~1470 of ~2160 class-seconds: test_ship.Ship 95s, test_bench_family.Ablation/Judged 57/56s, test_bench.Bench 57s, test_lanes.Lanes 51s, test_hooks.SessionStart 47s, test_hooks.PreToolUse 46s, test_hooks.NoTaskGateKinds 38s, test_board_verbs.BoardVerbs 36s, test_close_gates.CloseGates 30s, test_rename_scan.RenameScan 30s, test_mint.* 27-28s, test_cli.TaskLifecycle/AuditPrep 27s. Causes found: Sampo starting plugin/bin/fm by its #!/usr/bin/env python3 line (an unhooked system python), gates running 'python3 ...' from bash -c, hook tests going through a claude stand-in. Lane commit 59636b5f1 fixes those three (the coverage venv leads PATH, #! and wrappers are followed): SessionStart, TaskLifecycle, CloseGates, Lanes and Bench now record no '*'. To do: rerun the bench chain off-peak to measure what stays '*' (likely bwrap/docker sandbox tests, git run on the repo itself, non-Python children working in the repo) and follow those with care
## Interpretation
Reading 1 (chosen): the Python-child part is already in base (59636b5f1: venv python leads PATH, #! and wrappers followed). Remaining work: measure which of the named classes still record '*' and why, and follow the causes that can be followed safely. Reading 2 (ruled out): re-implement python following; it exists.
## Assumptions (confidence)
## Acceptance criteria
- [x] runcover follows what it safely can; a test pins each new rule — verify with `python3 plugin/tests/run.py test_run_cache`
## Non-goals
## Approach (options → choice → why)
1) Run the named modules with the recorder in a private cache, list '*' classes, find the child behind each. Likely outcome: bwrap/docker, git, shell children; fails if causes are inherent. 2) use what exists: narrow runcover._blind's over-broad rules (cwd in repo for non-reading programs), test-first. Likely outcome: some classes get file records; fails if the child really reads the repo (stale green). 3) do less: report only. Likely outcome: no gain; fails if the user wants fewer reruns. Choice 1 then 2 (85%): measure first, narrow only what a test proves.
## Risks and rollback
Narrowing _blind could skip a class that reads repo files via a child: stale green. The 1-in-10 resample catches it; revert the commit.
## Execution prompt
## Steps
1. [x] Measure '*' classes before; find causes
2. [x] Narrow recorder rules test-first; re-measure
## Resume here
## Docs impact
the lane diff carries its own doc edits (merged as reviewed); a CHANGELOG line is added here
## Verification evidence
- (step 1) `env FOREMAN_NO_TEST_CACHE=1 nice -n 19 python3 plugin/tests/run.py test_run_cache` → exit 0 · Ran 44 tests in 1.4s (5 jobs, 16 at a time; slowest: Recorder 1s, EndToEnd 1s, Coverage 0s) / OK [ran] [tree d6fb8460c9f0] [world 2f1906870a] (2026-11-07T11:14:18Z)
- (step 2) `env FOREMAN_NO_TEST_CACHE=1 nice -n 19 python3 plugin/tests/run.py test_run_cache` → exit 0 · Ran 44 tests in 1.4s (5 jobs, 16 at a time; slowest: Recorder 1s, EndToEnd 1s, Coverage 0s) / OK [ran] [tree d6fb8460c9f0] [world 2f1906870a] (2026-11-07T11:14:20Z)
- `sampo check --affected (affected tests only): cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 180 tests across 6 files. [13.67s] [ran] [tree d6fb8460c9f0] [world 2f1906870a] (2026-11-07T11:14:35Z)
- (step 2) `env FOREMAN_NO_TEST_CACHE=1 nice -n 19 python3 plugin/tests/run.py test_run_cache` → exit 0 · Ran 44 tests in 52.8s (5 jobs, 16 at a time; slowest: Coverage 42s, Recorder 40s, EndToEnd 18s) / OK [ran] [tree be6a0af76b65] [world 2f1906870a] (2026-11-07T11:26:59Z)
- (audit self) `builder lane reviewed by one fm-reviewer before merge; its should-level findings fixed by the builder in a further round and committed; merged diff re-read at merge` → no open findings [tree 5164b4270094] (2026-11-07T17:22:27Z)
- (ac 1) `python3 plugin/tests/run.py test_run_cache` → exit 0 · Ran 46 tests in 2.9s (5 jobs, 16 at a time; slowest: Recorder 2s, Coverage 1s, EndToEnd 1s) / OK [ran] [tree 5164b4270094] [world 2f1906870a] (2026-11-07T17:22:36Z)
- (audit intent) `lane review before merge, review findings fixed in a further round; self audit after the merge` → one fm-reviewer checked each criterion against its test before merge; FIX FIRST items were fixed and committed by the builder [tree 5164b4270094] (2026-11-07T17:22:36Z)
- (audit edge) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the reviewer's edge findings were fixed in the builder's further round or captured [tree 5164b4270094] (2026-11-07T17:22:36Z)
- (audit adversary) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the lane's own diff had one fm-reviewer pass before merge (security-focused where it touched the guard or hooks); the other security-sensitive hits are .sampo/ sync-mirror task notes from the 63f19d902 mirror move (state text, no code), which the commit secret scan covers [tree 5164b4270094] (2026-11-07T17:22:36Z)
## Log
- 2026-11-07T05:35:31Z created
- 2026-11-07T06:27:16Z after 7ec8aa4bc: whole-tree records fell from 92 classes (~1470 class-s) to 50 (553 s); costliest still whole-tree: test_ship.Ship, test_hooks.PreToolUse, test_cli.AuditPrep, test_ambient.Ambient, test_lanes.RaceEvidence/DesignRace, test_live.Snapshot/Serve, test_site_build.CardsPage, test_board_verbs.BoardVerbs, test_docs.Fences, test_small_cards.Examples. The larger lever now is hub files (hooks.py read by 115 classes, 1127 class-s): T-3603
- 2026-11-07T10:54:25Z planned: it has criteria and steps
- 2026-11-07T10:54:26Z set approved=True
- 2026-11-07T10:54:33Z set approved=True
- 2026-11-07T10:54:36Z focused
- 2026-11-07T10:54:36Z predicted from its closes: 6 min, 1 attempt(s)
- 2026-11-07T11:44:28Z merged worktree-agent-a30ffe1485eb89466 in merge train
- 2026-11-07T17:22:26Z set scope=['CHANGELOG.md', '.fm-scratch/**', '.sampo/archive', '.sampo/decisions.md', '.sampo/fixes.md', '.sampo/fleet', '.sampo/fleet.md', '.sampo/README.md', '.sampo/research', '.sampo/tasks', 'scripts/probe-plugin-rename.sh', 'plugin/tests/runcover.py', 'plugin/tests/test_run_cache.py']
- 2026-11-07T17:22:27Z scope: widened at merge to the reviewed lane's own diff (e5b1fb495), the CHANGELOG line this close adds, the builder's gitignored .fm-scratch files, and .sampo/** (the sync mirror moved from .foreman/ in 63f19d902), and scripts/probe-plugin-rename.sh (an untracked stray copy T-3549 removed between closes; a base taken before that counts its removal)
- 2026-11-07T17:23:20Z done
- 2026-11-07T17:23:26Z committed 4e16b1f11 (1 file)
- 2026-11-08T17:52:07Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a30ffe1485eb89466
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2742 [FEATURE L, done, 9 steps] Rename Foreman to Sampo (SAMPO.md): sampo CLI, Smith, Rune, Moons, Louhi, Underworld and Ward, with every old name kept as an alias; a …
- T-3222 [FEATURE L, done, 5 steps] Network and filesystem sandboxing as a Sampo feature: one sampo sandbox verb that turns… — lesson: running the whole suite inside the n…
- T-3297 [PERFORMANCE L, done, 4 steps] PERF part 1: one slot pool for every test run on the machine, a fork server for the tests' fm calls, a perf bench, and a builder ce…
- decision 2026-11-01: [revisited: free first pass] [cites: user steer 2026-10-30 (fourth): standing rule for #1 detection] [check: python3 plugin/tests/run.py test_find] …
## Measurements
whole-tree classes in the 11 costliest modules 23 -> 20 (Ambient, live Serve and Snapshot recovered); browser classes stay blind until navigate targets are recorded (T-3646)
## Lessons
- A child that reads repo files through a channel the recorder can't see (a DevTools pipe) must stay blind; only a child whose every read is in its arguments can be judged by them.
## Files touched
- .fm-scratch/star.py
- plugin/tests/runcover.py
- .fm-scratch/why.py
- plugin/tests/test_run_cache.py
- .fm-scratch/secs.py
- CHANGELOG.md
