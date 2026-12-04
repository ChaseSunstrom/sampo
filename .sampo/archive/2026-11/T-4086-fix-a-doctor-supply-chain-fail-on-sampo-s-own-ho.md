---
id: T-4086
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/doctor.py, plugin/tests/test_supply_delta.py, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-09T15:43:37Z
updated: 2026-11-09T16:43:36Z
base: d94739fbc7e77328aec2fe2fcd22c9c5cbefcb6d
base_tree: 5492514d14d9967ef95cbfcb157c76d0566ec188
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-09T15:50:43Z
plan0_scope: [plugin/lib/sampo/doctor.py plugin/tests/test_supply_delta.py CHANGELOG.md]
verified: strong
lane_stop: merged 2026-11-09T16:41:19Z
lane_verified: 535ffd255025b2e06bc11f6ed821b6769df0c60e
---
# FIX: a doctor supply-chain FAIL on Sampo's own hooks (T-3742 added…
## Raw request
> FIX: a doctor supply-chain FAIL on Sampo's own hooks (T-3742 added PreModelSwitch/PostModelSwitch through a reviewed land) turned the build base red and stopped a whole land (18 lanes, 0 trains, 2026-11-09): a hook change that arrives as a commit of the installed checkout, merged by a land, should be accepted with it, not left for doctor --accept-supply by hand
## Interpretation
Sampo's own plugin (sampo@sampo at FOREMAN_HOME/plugin, sampo-ui at mods/foreman-ui) is installed from the checkout the land merges into, so every reviewed hook change it lands trips the supply check meant for third-party updates, and the FAIL turns the build base red. Reading 1: accept a change that is committed in Sampo's own checkout (it came through a gated land or a task close). Reading 2 (ruled out): skip Sampo's own plugin entirely: an uncommitted edit to its hooks would then go unseen.
## Assumptions (confidence)
## Acceptance criteria
- [x] 1. A hook change in a plugin whose install path is inside Sampo's own git checkout (FOREMAN_HOME), committed and with that path clean, passes the supply check and becomes the baseline; the same change left uncommitted is still held (FAIL) — verify with `python3 plugin/tests/run.py test_supply_delta -k own_checkout`
## Non-goals
## Approach (options → choice → why)
1. Accept committed changes of plugins inside FOREMAN_HOME's clean checkout in _check_supply. likely outcome: lands never stop on their own hooks; fails if: a commit is made by hand outside a land (same trust as the checkout itself).
2. Use what exists: have sampo lane land run doctor --accept-supply after each merge. likely outcome: works for lands; fails if: a task close in main or a pull adds the hook (still FAIL), and it accepts third-party changes too.
3. do less: downgrade the FAIL to WARN for Sampo's own plugin. fails if: an uncommitted tamper is only a warning.
Choice 1 (85%): narrowest: the commit is the review, a dirty tree still holds.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Red test: test_a_committed_change_in_sampos_own_checkout_is_accepted_and_a_dirty_one_held
2. [x] doctor._check_supply: plugin ids whose every install path lies in FOREMAN_HOME's git checkout and is clean are accepted with their change (baseline updated), never held
## Resume here
## Docs impact
none: the check's docstring
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_supply_delta -k own_checkout` → ✗ exit 1 · Ran 1 tests in 12.5s (1 jobs, 16 at a time; slowest: SupplyDelta 0s; cpu 0.7 s) / FAILED (1 classes: test_supply_delta.SupplyDelta) [ran] [tree 946434dd79fd] [world 3c28630d6b] (2026-11-09T15:53:16Z)
- (step 1) `python3 plugin/tests/run.py test_supply_delta -k own_checkout` → exit 0 · Ran 1 tests in 1.0s (1 jobs, 16 at a time; slowest: SupplyDelta 0s; cpu 0.7 s) / OK [ran] [tree 3f018cdff906] [world 3c28630d6b] (2026-11-09T15:54:21Z)
- (step 2) `python3 plugin/tests/run.py test_supply_delta` → exit 0 · Ran 1 tests in 9.0s (1 jobs, 16 at a time; slowest: FindNeeds 0s; cpu 3.9 s); 56 more green in the cache / OK [ran] [tree 3f018cdff906] [world 3c28630d6b] (2026-11-09T15:54:31Z)
- (ac 1) `python3 plugin/tests/run.py test_supply_delta -k own_checkout` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: SupplyDelta 0s; cpu 0.7 s) / OK [ran] [tree 3f018cdff906] [world 3c28630d6b] (2026-11-09T15:54:34Z)
- `python3 plugin/tests/run.py test_supply_delta -k own_checkout` → ✗ exit 1 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: SupplyDelta 0s; cpu 2.1 s) / FAILED (1 classes: test_supply_delta.SupplyDelta) (start tree + this task's tests) [ran] [tree 3f018cdff906] [world 3c28630d6b] (2026-11-09T15:54:38Z)
- `python3 plugin/tests/run.py test_supply_delta -k own_checkout` → exit 0 · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: SupplyDelta 0s; cpu 0.5 s) / OK [ran] [tree 3f018cdff906] [world 3c28630d6b] (2026-11-09T15:54:38Z)
- (step 1) `python3 plugin/tests/run.py test_supply_delta -k own_checkout` → exit 0 · Ran 1 tests in 23.5s (1 jobs, 16 at a time; slowest: SupplyDelta 0s; cpu 0.8 s) / OK [ran] [tree 3f018cdff906] [world 3c28630d6b] (2026-11-09T15:55:16Z)
- (step 2) `python3 plugin/tests/run.py test_supply_delta` → exit 0 · Ran 0 tests in 2.9s (0 jobs, 16 at a time; slowest: ; cpu 2.2 s); 57 more green in the cache / OK [ran] [tree 3f018cdff906] [world 3c28630d6b] (2026-11-09T15:55:20Z)
- (ac 1) `python3 plugin/tests/run.py test_supply_delta -k own_checkout` → exit 0 · Ran 1 tests in 23.7s (1 jobs, 16 at a time; slowest: SupplyDelta 0s; cpu 0.8 s) / OK [ran] [tree 3f018cdff906] [world 3c28630d6b] (2026-11-09T15:55:44Z)
- `python3 plugin/tests/run.py test_supply_delta -k own_checkout` → ✗ exit 1 · Ran 1 tests in 63.6s (1 jobs, 16 at a time; slowest: SupplyDelta 0s; cpu 3.3 s) / FAILED (1 classes: test_supply_delta.SupplyDelta) (start tree + this task's tests) [ran] [tree 3f018cdff906] [world 3c28630d6b] (2026-11-09T15:58:06Z)
- `python3 plugin/tests/run.py test_supply_delta -k own_checkout` → exit 0 · Ran 1 tests in 76.2s (1 jobs, 16 at a time; slowest: SupplyDelta 0s; cpu 0.8 s) / OK [ran] [tree 3f018cdff906] [world 3c28630d6b] (2026-11-09T15:58:06Z)
- (ac 1) `python3 plugin/tests/run.py test_supply_delta -k own_checkout` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T15:58:06Z [ran] [tree 3f018cdff906] [world 3c28630d6b] (2026-11-09T15:58:11Z)
- (audit edge) `self: read the diff: _own_committed is asked only once a plugin's entry differs from the baseline (no git call on a quiet run); an id is Sampo's own only when FOREMAN_HOME is a git checkout's root and every install path of the id lies inside it with git status --porcelain empty for that path (untracked files count as dirty); a git failure (None) is not clean; taken entries update the baseline and are named in the PASS line; test_supply_delta is green (57)` → FOREMAN_HOME not a repo or a subfolder of one: nothing taken; an id with one install inside and one outside: held; an ignored file (node_modules, __pycache__) changed in Sampo's tree: taken, as git sees no change; a third-party change in the same run: still FAIL, Sampo's own entry updated alongside [tree 3f018cdff906] (2026-11-09T15:58:11Z)
- (audit adversary) `self: read the diff: _own_committed is asked only once a plugin's entry differs from the baseline (no git call on a quiet run); an id is Sampo's own only when FOREMAN_HOME is a git checkout's root and every install path of the id lies inside it with git status --porcelain empty for that path (untracked files count as dirty); a git failure (None) is not clean; taken entries update the baseline and are named in the PASS line; test_supply_delta is green (57)` → a writer who can commit to Sampo's checkout can already change its guard and hooks directly, so the commit adds no reach; the check's target, a plugin cache or marketplace update, never lives in FOREMAN_HOME and is held as before; a dirty edit to Sampo's hooks stays held [tree 3f018cdff906] (2026-11-09T15:58:11Z)
- (audit self) `self: read the diff: _own_committed is asked only once a plugin's entry differs from the baseline (no git call on a quiet run); an id is Sampo's own only when FOREMAN_HOME is a git checkout's root and every install path of the id lies inside it with git status --porcelain empty for that path (untracked files count as dirty); a git failure (None) is not clean; taken entries update the baseline and are named in the PASS line; test_supply_delta is green (57)` → no findings [tree 3f018cdff906] (2026-11-09T15:58:11Z)
## Log
- 2026-11-09T15:43:37Z created
- 2026-11-09T15:47:18Z set tier=S, scope=['plugin/lib/sampo/doctor.py plugin/tests/test_supply_delta.py CHANGELOG.md']
- 2026-11-09T15:47:20Z planned: it has criteria and steps
- 2026-11-09T15:49:57Z lane: ~/.claude/foreman.lanes/T-4086 on foreman/T-4086
- 2026-11-09T15:50:43Z focused
- 2026-11-09T15:50:43Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-09T15:54:50Z set scope=['plugin/lib/sampo/doctor.py', 'plugin/tests/test_supply_delta.py', 'CHANGELOG.md']
- 2026-11-09T16:11:13Z done
- 2026-11-09T16:41:19Z merged foreman/T-4086 in merge train
- 2026-11-09T16:41:23Z lane removed: ~/.claude/foreman.lanes/T-4086
- 2026-11-09T16:43:36Z verified: the full suite is green on afc6581d4, which contains 535ffd255
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3406 [FIX M, done, 1 steps] Sampo lane train can never pass in this repo: its gates run in a scratch worktree, where… — lesson: none: a reviewed builder lane; its less…
- T-3297 [PERFORMANCE L, done, 4 steps] PERF part 1: one slot pool for every test run on the machine, a fork server for the tests' fm calls, a perf bench, and a builder ce…
- T-3625 [FIX M, done, 2 steps] Test isolation: run.py hands each test class the caller's environment, so an operator… — lesson: An operator switch set for a runner is par…
- decision 2026-11-08: [outward] Accepted the supply chain delta that made the base red (land stopped 07:52 UTC): sampo@sampo and sampo-ui@sampo are this repo's own plugin…
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx
## Close fields
CHANGELOG: sampo doctor's supply check takes a change to a plugin installed from Sampo's own git checkout as the new baseline once it is committed there (a land's merge, a task's close) and names it; an uncommitted edit there, and any third-party plugin's change, is still held. A reviewed hook change (T-3742) no longer turns the build red and stops a land (T-4086)
TITLE: Sampo's own committed plugin changes pass the supply check (T-4086)
LESSON: a guard aimed at outside updates must know which installs are the project's own gated output, or it blocks the project on its own reviewed work (twice: 2026-11-08 and 2026-11-09)
NUMBERS: two lands stopped (18 lanes, 0 trains on 2026-11-09); two hand accepts
DOCS: none: the check's docstring
## Decision
A committed change in a clean install tree inside FOREMAN_HOME's own checkout is taken as the supply baseline; dirty trees and third-party plugins are held as before.
## Measurements
two lands stopped (18 lanes, 0 trains on 2026-11-09); two hand accepts
## Why not caught
test_supply_delta's plugins all lived in a cache folder; none was installed from Sampo's own checkout, where every hook change arrives through a land
## Lessons
- a guard aimed at outside updates must know which installs are the project's own gated output, or it blocks the project on its own reviewed work (twice: 2026-11-08 and 2026-11-09)
## Plan gaps
- failed first: step 1 Red test: test_a_committed_change_in_sampos_own_checkout_is_accepted_and_a_dirty_one_held
## Files touched
- plugin/lib/sampo/doctor.py
- plugin/tests/test_supply_delta.py
