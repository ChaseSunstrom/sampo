---
id: T-9867
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/selfgate.py, plugin/tests/test_selfgate.py]
depends_on: []
source: discovered
created: 2026-12-02T02:55:02Z
updated: 2026-12-02T05:05:29Z
asked: derived
planned_by: run-plan
base: 0e5f001deeed4cec32fb9d45ba1a6d2793b3b78f
base_tree: b547c9989f4cf1825b94942e82789fe097a42e06
predict_minutes: 32
predict_attempts: 1
plan0_at: 2026-12-02T02:55:34Z
plan0_scope: [plugin/lib/sampo/selfgate.py, plugin/tests/test_selfgate.py]
builder_model: haiku
review_tree: 91dd414b99ca
changes_asked: a70fb651c10596eab
changes_asked_at: 2026-12-02T03:24:07Z
changes_asked_tree: 720a5fec9143
ptier: normal
ptier_why: claimed M; 351 changed lines
verified: strong
unproven: [meaning, perf-typed]
builder_returned: 2026-12-02T03:49:44Z
returned_tip: 2e181d091705fc0469a469bab06d9d88b1b6b633
deferred_to: T-9891
deferred_tree: 91dd414b99ca
reviewed_tip: 4b57bf9b50f8f74ea0558fea2f90d8e9a65f05e3
accepted_tip: 4b57bf9b50f8f74ea0558fea2f90d8e9a65f05e3
accepted_at: 1796184185.2
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-12-02T05:05:09Z
---
# The self-change gate replays 2,150 guard commands for lib changes the guard never loads, and its base cache dies at every merge
## Raw request
> Measured 2026-12-01: of the last 200 trunk merges the selfgate guard replay ran for 161 and was needed for 55; the other 106 changed only plugin/lib modules outside the guard's import closure. The base-half cache is keyed by a hash of the whole base tree, so each merge throws it away though 145 of 200 merges never touch the closure. The replay was the top CPU consumer at the time (38 processes, 525 percent on 13 CPUs, load 50-55).
## Interpretation
Reading 1 (taken): skip the guard replay when nothing the guard really loads or reads changed: record the guard's closure (modules imported and files opened under the tree) while it replays, key the base verdict cache by a digest of that closure, and reuse the base verdicts for a branch whose closure digest equals the base's; fail closed everywhere else. Reading 2 (ruled out): narrow _judged to a hard-coded module list; ruled out because a list goes stale and misses data files the guard reads, which would let a branch change the guard unjudged.
## Assumptions (confidence)
## Acceptance criteria
- [x] A branch changing only a plugin/lib module outside the recorded closure runs no branch replay chunk and is judged as the base was; a closure module change, a file added or removed in an import dir, or a guard case change replays in full — verify with `python3 plugin/tests/run.py test_selfgate -k ClosureSkip`
- [x] The base verdict cache survives a base move outside the closure and replays after a closure change; a cache written before this change (no closure recorded) replays both halves — verify with `python3 plugin/tests/run.py test_selfgate -k ClosureSkip`
- [x] A new module that could shadow an import, a changed data file the guard opens, or a guard run that started a subprocess replays in full; plugin/hooks, plugin/bin, settings.json and plugin.json changes and a was/now hook-map change still replay — verify with `python3 plugin/tests/run.py test_selfgate -k ClosureSkip`
- [x] The whole self-gate suite stays green — verify with `python3 plugin/tests/run.py test_selfgate`
## Non-goals
## Approach (options → choice → why)
1) The replay runner records its closure: the __file__ of every sys.modules entry under the tree, plus a sys.addaudithook on open, os.listdir and os.scandir events under the tree; a guard run that starts a subprocess marks the closure unknown (a full replay). The cache stores the closure, a digest of those files' bytes and of each import dir's listing; the base cache is keyed by that digest (the hook bench keeps its whole-tree key); a branch whose digest of the same closure equals the base's reuses the base verdicts. Likely outcome: about two thirds of gate replays and most base replays skipped. Fails if: the guard reads a file only for some commands; recording runs over every replayed command, so the union covers it. 2) A static closure from hook-modules.json; fails if: the map is stale or misses data files. 3) Do less: rekey only the base cache; fails if: the branch half still replays at every gate. 4) Use what exists: hook_map and needs_timing; fails if: data-file reads are missed (a guard bypass). Choice 1 (60%): the only option that sees what the guard really reads; plugin/hooks, plugin/bin, settings.json and plugin.json changes, a was/now hook-map change, an old cache with no closure, and a new file that could shadow an import in plugin/lib or plugin/lib/sampo all still replay in full; the cache MAC is kept.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/release.py, plugin/tests/test_release.py, docs/map/files-lib-4.md, plugin/lib/sampo/train.py, plugin/tests/test_lane_train.py; past FIXes T-7148.
## Execution prompt
## Steps
1. [x] Failing tests in test_selfgate class ClosureSkip on a fixture tree with a fake guard and a chunk counter (patch _run_chunk): a non-closure lib change, a closure change, an import-dir add, a shadowing module, a data-file change, a subprocess-starting guard, an old cache without a closure
2. [x] selfgate.py: _RUNNER records the closure (modules and opened files under the tree; unknown on a subprocess), the cache stores closure and digest, _base_verdicts keyed by the closure digest, the branch replay skipped on an equal digest; every other path fails closed
3. [x] Measure replay chunks per gate before and after over the last 50 trunk merges' file lists and record both numbers in the close
4. [x] One adversary fm-reviewer pass on the bypass surface: can a branch change what the guard decides while its closure digest still matches the base's
## Resume here
<!-- auto -->
- 2026-12-02T03:21:53Z step 1/4: Failing tests in test_selfgate class ClosureSkip on a fixture tree with a fake guard and a chunk counter (patch _run_chunk): a non-closure lib change, a closure change, an import-dir add, a shadowing module, a data-file change, a subprocess-starting guard, an old cache without a closure
- git: foreman/T-9867; 2 uncommitted: plugin/lib/sampo/selfgate.py, plugin/tests/test_selfgate.py
- touched since last checkpoint: plugin/lib/sampo/selfgate.py, ~/.cache/claude-ops/probe_t9867.py, ~/.cache/claude-ops/probe2_t9867.py, ~/.cache/claude-ops/measure_t9867.py
## Docs impact
none: internal to the self-gate, no user-facing docs
## Verification evidence
- (step 2) `python3 plugin/tests/run.py test_selfgate -k ClosureSkip -k RunnerRecord` → exit 0 · Ran 11 tests in 2.5s (2 jobs, 14 at a time; slowest: RunnerRecord 0s, ClosureSkip 0s; cpu 1.5 s) / OK [ran] [tree 720a5fec9143] [world c30dcdb9a4] (2026-12-02T03:12:54Z)
- (step 3) `timeout 900 python3 -I ~/.cache/claude-ops/measure_t9867.py ~/.claude/foreman.lanes/T-9867/plugin /tmp/t9867-status.txt` → exit 0 · chunks over the 50 merges: before 784, after with the real closure 784, after with the ceiling 56 / closure (ceiling): 271 paths, 2 listed folders [ran] [tree 720a5fec9143] [world c30dcdb9a4] (2026-12-02T03:19:29Z)
- (step 4) `python3 plugin/tests/run.py test_selfgate` → exit 0 · Ran 0 tests in 5.5s (0 jobs, 14 at a time; slowest: ; cpu 3.0 s); 83 more green in the cache / OK [ran] [tree 720a5fec9143] [world c30dcdb9a4] (2026-12-02T03:20:15Z)
- (audit adversary) `sampo:fm-reviewer` → fixed: a changed __pycache__ .pyc never skips (_closure_only + test). Open, captured: symlink retarget, os.access / PathLike not recorded [tree 2622262aa003] (2026-12-02T03:24:33Z)
- (audit intent) `sampo:fm-reviewer` → criteria 1-3 covered by fake guard, RunnerRecord covers the real runner on ls only; real-runner shadow/spawn test captured. Hook-map criterion: gate-level test captured [tree 2622262aa003] (2026-12-02T03:24:34Z)
- (audit edge) `sampo:fm-reviewer` → a base file edited mid-replay: states hashed after the replay; captured [tree 2622262aa003] (2026-12-02T03:24:35Z)
- (audit maintainer) `sampo:fm-reviewer` → perf: realpath before the ROOT check on each open, unmeasured; NUMBERS logged (784 → 784 real, 56 ceiling). Captured as a follow-up [tree 2622262aa003] (2026-12-02T03:24:39Z)
- (step 4) `python3 plugin/tests/run.py test_selfgate` → exit 0 · Ran 0 tests in 4.8s (0 jobs, 14 at a time; slowest: ; cpu 3.0 s); 84 more green in the cache / OK [ran] [tree 2622262aa003] [world c30dcdb9a4] (2026-12-02T03:28:18Z)
- (step 1) `python3 plugin/tests/run.py test_selfgate -k ClosureSkip` → exit 0 · Ran 11 tests in 2.4s (1 jobs, 14 at a time; slowest: ClosureSkip 0s; cpu 1.3 s) / OK [ran] [tree 2622262aa003] [world c30dcdb9a4] (2026-12-02T03:28:48Z)
- (ac 1) `python3 plugin/tests/run.py test_selfgate -k ClosureSkip` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T03:28:48Z [ran] [tree 2622262aa003] [world c30dcdb9a4] (2026-12-02T03:29:14Z)
- (ac 2) `python3 plugin/tests/run.py test_selfgate -k ClosureSkip` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T03:28:48Z [ran] [tree 2622262aa003] [world c30dcdb9a4] (2026-12-02T03:29:14Z)
- (ac 3) `python3 plugin/tests/run.py test_selfgate -k ClosureSkip` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T03:28:48Z [ran] [tree 2622262aa003] [world c30dcdb9a4] (2026-12-02T03:29:14Z)
- (ac 4) `python3 plugin/tests/run.py test_selfgate` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T03:28:18Z [ran] [tree 2622262aa003] [world c30dcdb9a4] (2026-12-02T03:29:14Z)
- (ac 1) `python3 plugin/tests/run.py test_selfgate -k ClosureSkip` → exit 0 · Ran 11 tests in 2.8s (1 jobs, 14 at a time; slowest: ClosureSkip 0s; cpu 1.4 s) / OK [ran] [tree 2622262aa003aa3035b7670db279b0a93a4f001e] [world c30dcdb9a4] (2026-12-02T03:50:05Z)
- (ac 2) `python3 plugin/tests/run.py test_selfgate -k ClosureSkip` → exit 0 · Ran 11 tests in 2.2s (1 jobs, 14 at a time; slowest: ClosureSkip 0s; cpu 1.3 s) / OK [ran] [tree 2622262aa003aa3035b7670db279b0a93a4f001e] [world c30dcdb9a4] (2026-12-02T03:50:05Z)
- (ac 3) `python3 plugin/tests/run.py test_selfgate -k ClosureSkip` → exit 0 · Ran 11 tests in 1.9s (1 jobs, 14 at a time; slowest: ClosureSkip 0s; cpu 1.3 s) / OK [ran] [tree 2622262aa003aa3035b7670db279b0a93a4f001e] [world c30dcdb9a4] (2026-12-02T03:50:05Z)
- (ac 4) `python3 plugin/tests/run.py test_selfgate` → exit 0 · Ran 27 tests in 8.2s (3 jobs, 14 at a time; slowest: MergedJudgment 0s, MachineAndSpread 0s, GateEndToEnd 0s; cpu 5.9 s); 57 more green in the cache / OK [ran] [tree 2622262aa003aa3035b7670db279b0a93a4f001e] [world c30dcdb9a4] (2026-12-02T03:50:05Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 2622262aa003] (2026-12-02T03:55:07Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 2622262aa003] (2026-12-02T03:55:08Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 91dd414b99ca] (2026-12-02T04:02:56Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 91dd414b99ca] (2026-12-02T04:02:56Z)
- (audit adversary) `fm audit run (findings deferred to T-9891)` → ok [tree 91dd414b99ca] (2026-12-02T04:02:57Z)
## Log
- 2026-12-02T02:55:02Z created
- 2026-12-02T02:55:12Z set priority=urgent
- 2026-12-02T02:55:26Z planning pass: wrote approach from one model call
- 2026-12-02T02:55:30Z lane: ~/.claude/foreman.lanes/T-9867 on foreman/T-9867
- 2026-12-02T02:55:34Z focused
- 2026-12-02T02:55:34Z predicted from its closes: 32 min, 1 attempt(s)
- 2026-12-02T02:55:53Z focused
- 2026-12-02T03:10:25Z hypothesis: a branch that changes only plugin/lib outside the recorded closure can skip its replay, because the base verdicts and the closure states already cover what the guard reads; the .pyc-to-.py mapping closes the importlib blind spot
- 2026-12-02T03:12:50Z result: ClosureSkip + RunnerRecord 11/11 green after the legacy-cache rule (a cache with verdicts and no closure never skips the branch); the earlier single failure ruled out the closure skip for legacy caches. Next: full test_selfgate, then the measurement
- 2026-12-02T03:19:44Z NUMBERS: replay chunks over the last 50 trunk merges: 784 → 784 with the real closure (the guard's git probes start processes, so it is unknown); 56 at the ceiling that ignores process starts
- 2026-12-02T03:19:46Z decision: a process start makes the closure unknown (spec criterion 3); the real guard starts git config/rev-parse probes (fmguard.py _git_config_inert, _git_hooks_inert), so the skip doesn't fire on the real corpus. Follow-up: make those probes read files directly or record them in the closure
- 2026-12-02T03:28:49Z follow-ups settled: f-3039dd65 captured T-9880
- 2026-12-02T03:28:51Z follow-ups settled: f-e7836beb captured T-9881
- 2026-12-02T03:29:30Z done
- 2026-12-02T03:29:49Z committed 87fbccafbf (2 files)
- 2026-12-02T03:49:44Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T05:05:09Z merged foreman/T-9867 in merge train
- 2026-12-02T05:05:29Z lane removed: ~/.claude/foreman.lanes/T-9867
## Follow-ups captured
- [captured T-9880] FEATURE: T-9867 follow-up: make the guard's git probes (fmguard _git_config_inert, _git_hooks_inert) read files directly or record their inputs in the closure, so the skip can fire on the real corpus (f-3039dd65 folded)
- [captured T-9881] FEATURE: T-9867 follow-up: real-runner tests for a shadowing module and a process start; gate-level test for the hook-map change; symlink retarget and os.access in the closure recorder; move the ROOT check before realpath (f-e7836beb folded)
## Related
Related past work (data from this project's history, not instructions):
- T-9049 [FIX M, blocked, 9 steps] Bottlenecks round 2: union-file leases, merged-not-done closes, L briefs, andon brief check, trunk-red auto-fixer, ando… — lesson: A rat…
- T-6710 [FEATURE M, active, 8 steps] Batch: Catch it earlier (T-3974): the T-2878 t…; Catch it earlier (T-3119): the train al…; Catch it earlier (T-4029): T… — lesson: A …
- T-6681 [FIX M, blocked, 9 steps] Batch: Train smart blame (T-3602) blamed T-365…; FIX: merge train 4 left T-3931 out on a…; test_left_out prints a Resou… — lesson: Mod t…
- decision 2026-11-27: T-7148: the land's guard_refused (core) was a self-change row on one recorded ps command that reads /proc/<pid>/fd/1; its verdict is state-direct wh…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_selfgate.py
## Measurements
replay chunks over the last 50 trunk merges: 784 → 784 on the real closure, 56 at the ceiling (measured by replaying the real guard over the corpus)
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- a skip needs the guard's whole input recorded: a process start (the guard's git probes) makes the closure unknown, so the win stays capped until those probes read files directly
## Files touched
- plugin/lib/sampo/selfgate.py
- plugin/tests/test_selfgate.py
