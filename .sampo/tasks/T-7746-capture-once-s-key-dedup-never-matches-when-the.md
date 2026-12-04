---
id: T-7746
type: FIX
tier: M
status: active
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-28T19:55:33Z
updated: 2026-12-03T19:04:22Z
asked: derived
inferred_deps: [T-7711]
inferred_why: T-7711: named in its request
builder: 2026-12-03T18:29:39Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_9d2a4fda-4f5-76
lane_branch: worktree-wf_9d2a4fda-4f5-76
base: edfdf46c8314fb0fd09d10b4fb57d0263822e213
base_tree: e7c9c1531afd618580bcf1a82cb45749b7ac1752
predict_minutes: 57
predict_attempts: 1
plan0_at: 2026-12-03T18:45:05Z
plan0_scope: []
lane_started: 2026-12-03T18:45:28Z
reviewed_tip: 2a601378d62e689c231d3d86e10736b5a3a9c081
ptier: normal
ptier_why: claimed M; 102 changed lines; no linked test for plugin/lib/sampo/eco.py
accepted_tip: 2a601378d62e689c231d3d86e10736b5a3a9c081
accepted_at: 1796324662.8
---
# capture_once's key dedup never matches when the key is not a line of the text: the…
## Raw request
> FIX: capture_once's key dedup never matches when the key is not a line of the text: the train's trunk-red capture keys on the sorted class set but writes them unsorted, so one red set filed 12 urgent duplicates on 2026-11-28 (T-7711..T-7744, one trigger_key). Match on a stored key hash (meta), and the train capture sets trunk_red so pm_inherited's owner check finds it; close the duplicates
## Interpretation
Reading 1 (chosen): eco.capture_once(key=...) only finds an earlier capture when the key is a whole line of its raw request; the train's trunk-red capture (train._trunk_red_capture) keys on the sorted class set but its text lists the classes in call order and truncated (joinmore), so the key line is not in the text and every land filed a new urgent task (12 on 2026-11-28, T-7711..T-7744, now dropped). Fix: store a hash of the key in the brief meta and match on it (the line match stays for older briefs); trunk_red_file also stamps meta trunk_red = the sorted classes so lanes._pm_trunk_red's owner check and train._fix_open find the task. Closing the duplicates is already done (T-7711..T-7745 dropped). Reading 2 (ruled out): fold every trunk-red capture into one repo-wide task regardless of class set, because that is the separate plan of T-7772/T-9975 (changed or larger sets); this task keeps one task per class set and fixes only why the same set missed.
## Assumptions (confidence)
## Acceptance criteria
- [ ] capture_once with a key finds an earlier capture by a stored key hash (meta), so a repeat whose text does not hold the key as a line (classes written unsorted) joins it and files no second task — verify with `python3 plugin/tests/run.py test_trunk_red_capture -k KeyHash`
- [ ] trunk_red_file stamps meta trunk_red = the sorted class set on the task it files or joins, so lanes._pm_trunk_red's owner check and train._fix_open find it — verify with `python3 plugin/tests/run.py test_trunk_red_capture -k OwnerMeta`
- [ ] Existing key-line dedup, capture_once and trunk-red capture tests still pass — verify with `python3 plugin/tests/run.py test_trunk_red_capture && python3 plugin/tests/run.py test_triggers && python3 plugin/tests/run.py test_recovery_ladder`
## Non-goals
## Approach (options → choice → why)
Option 1: add meta capture_key = a hash of the key (trials.key_hash with a prefix, set for every source, not only triggers outside NO_TRIAL) in capture_once and match b.meta['capture_key'] as well as the key line; trunk_red_file sets meta trunk_red to sorted(classes) through the same mutate as the plan. likely outcome: a repeat of the same set joins whatever its text order, and the owner check works for the train path. Option 2: use-what-exists: the stored trigger_key meta already hashes the key, but it is absent for the NO_TRIAL sources and is the trial_key when one is given, so reusing it would break for those; likely outcome: wrong match for a trial_key caller and no match for discovered captures. Option 3: do-less: make the two callers write the key as the first line of their text; fails if: any other capture_once caller whose key is not in its text (key= callers in test_triggers, trials, ci) repeats the bug, and a truncated key line still misses. Option 4: sort the classes in the text and key everywhere; fails if: a class set over 8 names is cut by joinmore, so the line still differs from the key. Choice 1 (80%): a stored hash makes the key independent of the text for every caller, and the line match keeps briefs filed before it deduping.
## Risks and rollback
Blast radius (sampo graph blast): co-changes CHANGELOG.md, plugin/lib/sampo/serve.py, plugin/lib/sampo/concerns.py, plugin/tests/test_concerns_repeat.py, plugin/lib/sampo/lanes.py; past FIXes T-10254, T-6833.
## Execution prompt
## Steps
1. [ ] Write the failing KeyHash and OwnerMeta tests in plugin/tests/test_trunk_red_capture.py first (unsorted classes called twice with text that lacks the key line; a pre-change brief holding only the key line still matches; trunk_red meta is the sorted set)
2. [ ] In eco.capture_once stamp meta capture_key (a hash of the key, for every source) and match on it as well as the line; in eco.trunk_red_file set meta trunk_red to the sorted classes on the filed or joined task; scope plugin/lib/sampo/eco.py and plugin/tests/test_trunk_red_capture.py  <- CURRENT
3. [ ] Run test_trunk_red_capture, test_triggers, test_recovery_ladder, test_lane_train and test_trials, then the gates once at close
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_trunk_red_capture -k KeyHash` → ✗ exit 1 · run.py: no test matches test_trunk_red_capture with -k KeyHash [ran] [world c30dcdb9a4] (2026-12-03T18:29:28Z)
- (ac 2) `python3 plugin/tests/run.py test_trunk_red_capture -k OwnerMeta` → ✗ exit 1 · run.py: no test matches test_trunk_red_capture with -k OwnerMeta [ran] [world c30dcdb9a4] (2026-12-03T18:29:28Z)
- `python3 plugin/tests/run.py test_trunk_red_capture -k KeyHash` → ✗ exit 1 · Ran 5 tests in 29.7s (1 jobs, 16 at a time; slowest: KeyHash 1s; cpu 7.3 s; waited 19 s of 30 s wall for a slot (63%), 19 s summed over jobs) / FAILED (1 classes: test_trunk_red_capture.KeyHash) (start tree + this task's tests) [ran] [tree 39ea14c5e110] [world c30dcdb9a4] (2026-12-03T19:04:05Z)
- `python3 plugin/tests/run.py test_trunk_red_capture -k KeyHash` → exit 0 · Ran 5 tests in 23.3s (1 jobs, 16 at a time; slowest: KeyHash 1s; cpu 1.6 s; waited 20 s of 23 s wall for a slot (86%), 20 s summed over jobs) / OK [ran] [tree 39ea14c5e110] [world c30dcdb9a4] (2026-12-03T19:04:05Z)
- (audit intent) `builder self-review at tip 2a601378d6; lead check: trunk merged (already up to date), criteria re-run in the lane` → test_trunk_red_capture KeyHash 5 ok, OwnerMeta 3 ok; full module 14 ok, test_triggers 29 ok, test_recovery_ladder 7 ok; task prove red then green; diff matches the three criteria [tree 39ea14c5e110] (2026-12-03T19:04:12Z)
- (audit adversary) `builder self-review at tip 2a601378d6; lead check: trunk merged, criteria re-run in the lane` → read eco.py diff: key hash is a fixed-prefix digest used only for equality match; no exec, secrets, guard code touched; no secfindings section [tree 39ea14c5e110] (2026-12-03T19:04:13Z)
- (audit edge) `builder self-review at tip 2a601378d6; lead check: trunk merged, criteria re-run in the lane` → pre-change briefs without capture_key still match by key line; unsorted repeat joins; closed owner not re-stamped; tests pass [tree 39ea14c5e110] (2026-12-03T19:04:13Z)
## Log
- 2026-11-28T19:55:33Z created
- 2026-12-03T18:29:39Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-7746.builder.md
- 2026-12-03T18:45:05Z focused
- 2026-12-03T18:45:05Z predicted from its closes: 57 min, 1 attempt(s)
- 2026-12-03T18:45:21Z focused
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7772 [FIX M, planned, 4 steps] FIX: trunk-red self-capture files a new task per land for the same red set (17+ 'Trunk…
- T-9171 [FIX M, planned, 4 steps] FIX: eco.capture_once returns a closed FIX with the same trunk-red key (include_archive…
- T-9975 [FIX M, planned, 5 steps] Batch: FIX: trunk-red self-capture files a new…; Trunk red: test_guard_option_inventory.…; Trunk red: test_guard_option… (part 1/2)
- decision 2026-12-02: [confidence: 80%] T-7772: fold existing trunk-red duplicates by running the fold once live (24 dropped), keep the 29 cut-line captures open
