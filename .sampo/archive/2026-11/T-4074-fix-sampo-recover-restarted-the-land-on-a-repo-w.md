---
id: T-4074
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/recover.py, plugin/tests/test_recover.py, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-09T14:46:45Z
updated: 2026-11-09T16:43:36Z
base: d94739fbc7e77328aec2fe2fcd22c9c5cbefcb6d
base_tree: 5492514d14d9967ef95cbfcb157c76d0566ec188
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-09T15:27:51Z
plan0_scope: [plugin/lib/sampo/recover.py, plugin/tests/test_recover.py, CHANGELOG.md]
verified: strong
lane_stop: merged 2026-11-09T16:41:19Z
lane_verified: c65c2bb506b6beff26819ed509a800f26588a2c6
---
# FIX: sampo recover restarted the land on a repo with lost objects (the 2026-11-09 reboot, T-4073): check the repo's connectivity first and hold every restart until it is whole; and set T-3727's core.fsync on Sampo's repo, which existing installs only got from sampo setup
## Raw request
> FIX: sampo recover restarted the land on a repo whose build branch pointed at an empty loose object (11 lost in the 2026-11-09 reboot, T-4073), and the main checkout's files and index sat at the pre-train commit: recover should run a connectivity check first, rebuild a lost ref tip from its parents (a train merge is re-mergeable), refresh a checkout left behind HEAD, and hold the land until the repo is whole; T-3727 covers empty worktree files and core.fsync only
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] recover on a repo where git fsck --connectivity-only fails restarts nothing, keeps the interrupted jobs listed for the next run and names what fsck found — verify with `python3 plugin/tests/run.py test_recover`
- [x] recover sets core.fsync on Sampo's own repo when it is missing and says so — verify with `python3 plugin/tests/run.py test_recover`
## Non-goals
Rebuilding a lost ref tip and refreshing a checkout left behind HEAD stay by hand: git can't tell a lost merge's tree or a person's uncommitted work from a stale checkout; recover names the damage instead (T-4073 did the repair by hand)
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red tests in test_recover: a damaged repo holds the restart; recover sets core.fsync
2. [x] recover runs the connectivity check before any restart and ensure_fsync on the home repo
## Resume here
## Docs impact
none: recover's docstring and its report line
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_recover -k lost_object -k core_fsync` → ✗ exit 1 · Ran 2 tests in 9.4s (1 jobs, 16 at a time; slowest: Recover 0s; cpu 0.7 s) / FAILED (1 classes: test_recover.Recover) [ran] [tree b8e25ee36918] [world 3c28630d6b] (2026-11-09T15:29:32Z)
- (step 1) `python3 plugin/tests/run.py test_recover -k lost_object -k core_fsync` → exit 0 · Ran 2 tests in 106.2s (1 jobs, 16 at a time; slowest: Recover 0s; cpu 0.8 s) / OK [ran] [tree 01de2e3cc124] [world 3c28630d6b] (2026-11-09T15:33:14Z)
- (step 2) `python3 plugin/tests/run.py test_recover` → exit 0 · Ran 18 tests in 290.8s (3 jobs, 16 at a time; slowest: Recover 1s, LaneRecovery 1s, Recover 0s; cpu 5.5 s) / OK [ran] [tree 01de2e3cc124] [world 3c28630d6b] (2026-11-09T15:38:05Z)
- (ac 1) `python3 plugin/tests/run.py test_recover` → exit 0 · Ran 4 tests in 28.5s (2 jobs, 16 at a time; slowest: LaneRecovery 1s, Recover 0s; cpu 2.4 s); 14 more green in the cache / OK [ran] [tree 01de2e3cc124] [world 3c28630d6b] (2026-11-09T15:38:35Z)
- (ac 2) `python3 plugin/tests/run.py test_recover` → exit 0 · Ran 4 tests in 46.4s (2 jobs, 16 at a time; slowest: LaneRecovery 1s, Recover 0s; cpu 2.3 s); 14 more green in the cache / OK [ran] [tree 01de2e3cc124] [world 3c28630d6b] (2026-11-09T15:39:22Z)
- `python3 plugin/tests/run.py test_recover -k lost_object -k core_fsync` → ✗ exit 1 · Ran 2 tests in 47.5s (1 jobs, 16 at a time; slowest: Recover 0s; cpu 3.3 s) / FAILED (1 classes: test_recover.Recover) (start tree + this task's tests) [ran] [tree 01de2e3cc124] [world 3c28630d6b] (2026-11-09T15:40:14Z)
- `python3 plugin/tests/run.py test_recover -k lost_object -k core_fsync` → exit 0 · Ran 2 tests in 3.2s (1 jobs, 16 at a time; slowest: Recover 0s; cpu 0.7 s) / OK [ran] [tree 01de2e3cc124] [world 3c28630d6b] (2026-11-09T15:40:14Z)
- (ac 1) `python3 plugin/tests/run.py test_recover` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T15:39:22Z [ran] [tree 01de2e3cc124] [world 3c28630d6b] (2026-11-09T15:40:18Z)
- (ac 2) `python3 plugin/tests/run.py test_recover` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T15:39:22Z [ran] [tree 01de2e3cc124] [world 3c28630d6b] (2026-11-09T15:40:18Z)
- (audit edge) `self: read the diff: recover() sets core.fsync on foreman_home through T-3727's py.ensure_fsync, then runs damaged(p) (git fsck --connectivity-only --no-dangling, 300 s cap) and on a failure returns with one 'left' line before any restart, lock or merge step, so the journal entries stay and recovered-boot is not written; cmd_recover reports the fsync change; test_recover is green` → no git repo, git missing or fsck past 300 s: '' and recover proceeds as before (unknown is not damage); a second run after the repair restarts the held jobs; fsync already set: False, no line; FOREMAN_HOME not a repo: False [tree 01de2e3cc124] (2026-11-09T15:40:18Z)
- (audit adversary) `self: read the diff: recover() sets core.fsync on foreman_home through T-3727's py.ensure_fsync, then runs damaged(p) (git fsck --connectivity-only --no-dangling, 300 s cap) and on a failure returns with one 'left' line before any restart, lock or merge step, so the journal entries stay and recovered-boot is not written; cmd_recover reports the fsync change; test_recover is green` → fsck runs on the project's own root with fixed arguments, no input reaches the command; ensure_fsync only writes core.fsync=objects,reference,index (safer writes), and when FOREMAN_HOME sits inside another repo it sets that repo's core.fsync, the same reach sampo setup already had [tree 01de2e3cc124] (2026-11-09T15:40:18Z)
- (audit self) `self: read the diff: recover() sets core.fsync on foreman_home through T-3727's py.ensure_fsync, then runs damaged(p) (git fsck --connectivity-only --no-dangling, 300 s cap) and on a failure returns with one 'left' line before any restart, lock or merge step, so the journal entries stay and recovered-boot is not written; cmd_recover reports the fsync change; test_recover is green` → no findings [tree 01de2e3cc124] (2026-11-09T15:40:18Z)
- (step 1) `python3 plugin/tests/run.py test_recover -k lost_object -k core_fsync` → exit 0 · Ran 2 tests in 0.5s (1 jobs, 16 at a time; slowest: Recover 0s; cpu 0.5 s) / OK [ran] [tree 2521a5eb2834] [world 3c28630d6b] (2026-11-09T15:50:05Z)
- (step 2) `python3 plugin/tests/run.py test_recover` → exit 0 · Ran 18 tests in 2.5s (3 jobs, 16 at a time; slowest: Recover 1s, LaneRecovery 0s, Recover 0s; cpu 2.9 s) / OK [ran] [tree 2521a5eb2834] [world 3c28630d6b] (2026-11-09T15:50:08Z)
- (ac 1) `python3 plugin/tests/run.py test_recover` → exit 0 · Ran 4 tests in 1.3s (2 jobs, 16 at a time; slowest: LaneRecovery 0s, Recover 0s; cpu 1.3 s); 14 more green in the cache / OK [ran] [tree 2521a5eb2834] [world 3c28630d6b] (2026-11-09T15:50:10Z)
- (ac 2) `python3 plugin/tests/run.py test_recover` → exit 0 · Ran 4 tests in 1.3s (2 jobs, 16 at a time; slowest: LaneRecovery 0s, Recover 0s; cpu 1.3 s); 14 more green in the cache / OK [ran] [tree 2521a5eb2834] [world 3c28630d6b] (2026-11-09T15:50:11Z)
- `python3 plugin/tests/run.py test_recover -k lost_object -k core_fsync` → ✗ exit 1 · Ran 2 tests in 2.1s (1 jobs, 16 at a time; slowest: Recover 0s; cpu 1.9 s) / FAILED (1 classes: test_recover.Recover) (start tree + this task's tests) [ran] [tree 2521a5eb2834] [world 3c28630d6b] (2026-11-09T15:50:15Z)
- `python3 plugin/tests/run.py test_recover -k lost_object -k core_fsync` → exit 0 · Ran 2 tests in 0.6s (1 jobs, 16 at a time; slowest: Recover 0s; cpu 0.5 s) / OK [ran] [tree 2521a5eb2834] [world 3c28630d6b] (2026-11-09T15:50:15Z)
- (audit edge) `self: read the diff: recover() sets core.fsync on foreman_home through T-3727's py.ensure_fsync, then runs damaged(p) (git fsck --connectivity-only --no-dangling, 300 s cap) and on a failure returns with one 'left' line before any restart, lock or merge step, so the journal entries stay and recovered-boot is not written; cmd_recover reports the fsync change; test_recover is green` → no git repo, git missing or fsck past 300 s: '' and recover proceeds as before (unknown is not damage); a second run after the repair restarts the held jobs; fsync already set: False, no line; FOREMAN_HOME not a repo: False [tree 2521a5eb2834] (2026-11-09T15:50:17Z)
- (audit adversary) `self: read the diff: recover() sets core.fsync on foreman_home through T-3727's py.ensure_fsync, then runs damaged(p) (git fsck --connectivity-only --no-dangling, 300 s cap) and on a failure returns with one 'left' line before any restart, lock or merge step, so the journal entries stay and recovered-boot is not written; cmd_recover reports the fsync change; test_recover is green` → fsck runs on the project's own root with fixed arguments, no input reaches the command; ensure_fsync only writes core.fsync=objects,reference,index (safer writes), and when FOREMAN_HOME sits inside another repo it sets that repo's core.fsync, the same reach sampo setup already had [tree 2521a5eb2834] (2026-11-09T15:50:17Z)
- (audit self) `self: read the diff: recover() sets core.fsync on foreman_home through T-3727's py.ensure_fsync, then runs damaged(p) (git fsck --connectivity-only --no-dangling, 300 s cap) and on a failure returns with one 'left' line before any restart, lock or merge step, so the journal entries stay and recovered-boot is not written; cmd_recover reports the fsync change; test_recover is green` → no findings [tree 2521a5eb2834] (2026-11-09T15:50:17Z)
## Log
- 2026-11-09T14:46:45Z created
- 2026-11-09T14:49:17Z also: T-3727's core.fsync was merged 2026-11-08 but only sampo setup applies it (py.ensure_fsync), so this install still ran without it at the 2026-11-09 reboot; a merged one-time setup step must reach existing installs (SessionStart or doctor --repair), and the heal must cover a checkout left at an older commit, not only emptied files
- 2026-11-09T15:27:39Z planned from capture
- 2026-11-09T15:27:43Z lane: ~/.claude/foreman.lanes/T-4074 on foreman/T-4074
- 2026-11-09T15:27:51Z focused
- 2026-11-09T15:27:51Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-09T15:55:29Z done
- 2026-11-09T15:55:38Z committed a00c0bb6f (1 file)
- 2026-11-09T16:41:19Z merged foreman/T-4074 in merge train
- 2026-11-09T16:41:22Z lane removed: ~/.claude/foreman.lanes/T-4074
- 2026-11-09T16:43:36Z verified: the full suite is green on afc6581d4, which contains c65c2bb50
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4073 [FIX S, done, 1 steps] FIX: after the 2026-11-09 reboot, 11 loose git objects are empty (among them T-4071's fix commit 5205a5b47), so every git command here fail…
- T-3727 [FIX M, active, 4 steps] Crash recovery. A reboot at 14:48 right after a merge train left 37 files the train had…
- T-3726 [FIX S, done, 1 steps] Restore the 37 files a reboot left empty in the main checkout (Sampo's cli.py, core.py, the live page, tests: everything the last train mer…
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
- similar finished tasks took 1–1 steps
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_recover.py
## Close fields
CHANGELOG: sampo recover runs git fsck --connectivity-only first and restarts nothing while the repo is broken (the interrupted jobs stay listed for the run after the repair), and sets core.fsync on Sampo's own repo, which installs that never reran sampo setup lacked (T-4074)
TITLE: recover holds restarts on a broken repo and sets core.fsync (T-4074)
LESSON: a recovery step that restarts writers must first check the store they write to is whole
NUMBERS: the 2026-11-09 reboot left 11 empty loose objects; fsck --connectivity-only takes about 1.2 s on this 9,306-file repo
DOCS: none: recover's docstring and its report line
## Measurements
the 2026-11-09 reboot left 11 empty loose objects; fsck --connectivity-only takes about 1.2 s on this 9,306-file repo
## Why not caught
recover's tests never broke the repo itself, only journals, locks and leases; T-3727's fsync was wired into setup alone
## Lessons
- a recovery step that restarts writers must first check the store they write to is whole
## Plan gaps
- failed first: step 1 red tests in test_recover: a damaged repo holds the restart; recover sets core.fsync
## Files touched
- plugin/lib/sampo/recover.py
- plugin/tests/test_recover.py
