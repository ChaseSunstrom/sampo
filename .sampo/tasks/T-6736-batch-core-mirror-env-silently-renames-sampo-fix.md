---
id: T-6736
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/core.py, plugin/lib/sampo/big.py, plugin/lib/sampo/train.py, plugin/lib/sampo/py.py, plugin/lib/sampo/benchtb.py, plugin/lib/sampo/callcards.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/dockershim.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lane_preview.py, plugin/lib/sampo/louhi.py, plugin/lib/sampo/sentinel.py, plugin/lib/sampo/spawn.py, plugin/lib/sampo/serve.py, plugin/lib/sampo/pilotsig.py, plugin/tests/test_land_ship.py, plugin/tests/test_mirror_env.py, plugin/tests/test_bench_tbench.py, plugin/tests/test_big_plan.py, MASTER.md, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-26T01:50:51Z
updated: 2026-12-03T06:14:25Z
asked: derived
batch: [T-4254, T-4304, T-4305, T-5740]
planned_by: run-plan
plan_verify: [python3 -I -m pytest -q plugin/tests/test_core.py, python3 -I -m pytest -q plugin/tests/test_big_plan.py, python3 -I -m pytest -q plugin/tests/test_ship.py]
lane_branch: foreman/T-6736
base: 6262ac45fbeece4423d726310eec3b3ef4211563
base_tree: 18f0cc3c5ac84797d9f5d3e09d4e2c7da2083e6a
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-28T11:24:10Z
plan0_scope: [plugin/lib/sampo/core.py, plugin/lib/sampo/big.py]
base_note: Calibration: this plan states Choice 65% where FIX M closes (378) held on the first finish 91% of the time: 26 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
builder_model: haiku
ptier: normal
ptier_why: claimed M; 17 files; 383 changed lines; no linked test for plugin/lib/sampo/benchtb.py, plugin/lib/sampo/big.py, plugin/lib/sampo/callcards.py, 10 left out
verified: strong
unproven: [docs, meaning]
pilot_for: 2026-11-28T11:46:09Z
review_tree: ce1636a33004
pilot_tip: 7fc542fde7c0baa24256d496c0b5ec634ed89fb2
pilot_inputs: c61fd3becc2779dff649ac4afd47ead7df68bfbc289b589821d2ceaf2951c982
pilot_code: c6726b054b63
pilot_ok: [operator:7fc542fde7c0baa24256d496c0b5ec634ed89fb2]
changes_asked: add9afbd1b748015e
changes_asked_at: 2026-11-28T13:35:15Z
changes_asked_tree: ce1636a33004
pilot_outcome: exception
pilot_reason: changes needed: intent, adversary, edge, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
pilot_done_for: 2026-11-28T11:46:09Z
pilot_done_tip: 64745e5cb3b3748a7bcc460a23882c9784694925
pilot_done_at: 2026-11-28T13:12:09Z
pilot_exc_tip: 64745e5cb3b3748a7bcc460a23882c9784694925
pilot_exc_tries: 1
run_kept: ~/.claude/foreman.lanes/T-6736
resume_why: the lane pilot asked for changes (intent, adversary, edge, maintainer after 1 fix round) and nothing took them up; open findings: (maintainer): LOW plugin/lib/sampo/train.py:3990 _marker_call takes a `tries` parameter that no caller passes, and it ca / (intent): MEDIUM plugin/lib/sampo/train.py:4108 When the marker lock is unusable at the finally (4098-4112), the fallbac / +18 more findings (sampo task show T-6736); the pilot's findings: changes needed: intent, adversary, edge, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
paused_tree: 74e05659310b44b2e5fb9aca50320ca63c32c2a1
lane_stop_tip: 8bac50f825335a71ce15dd0d30fba80c2f61b791
parked_tip: 8bac50f825335a71ce15dd0d30fba80c2f61b791
parked_for: T-9508
---
# Batch: core.mirror_env silently renames SAMPO_…; FIX: big-plan expand leftovers from the…; FIX: detached ship leftovers…
## Raw request
> T-4254: FIX: core.mirror_env silently renames SAMPO_* variables to FOREMAN_* for children, so code reading SAMPO_X sees nothing (T-4239's builder lost time on SAMPO_SHIP_AT): a lint that flags os.environ reads of a SAMPO_ name inside plugin/lib, and one line in MASTER.md
> T-4304: FIX: big-plan expand leftovers from the T-4221 fix (its builder's notes): a sibling's own depends_on keeps the old id of a child that was deleted and made again; _shared compares every pair of blocks times every pair of files (slow at 200 blocks: index files by normalised path and glob first); a dry run does not say that a lost Children record would be rewritten.
> T-4305: FIX: detached ship leftovers from the T-4239 fix (its builder's notes): the first marker-lock acquire in _ship_child is unguarded (an OSError there ends the child with no record); in the unlocked path a ship request arriving between the marker read and the finally can be lost.
> T-5740: core.mirror_env silently renames SAMPO_* environment overrides to FOREMAN_*, so a test stub set as SAMPO_X is never read; warn or accept both names (seen by the T-5708 builder)
## Interpretation
Reading 1: do T-4254, T-4304, T-4305, T-5740 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6736. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-4254: core.mirror_env silently renames SAMPO_* variables to FOREMAN_* for children, so code… works — verify with `python3 plugin/tests/run.py test_mirror_env -k T4254`
- [x] T-4304: FIX: big-plan expand leftovers from the T-4221 fix (its builder's notes): a sibling's… works — verify with `python3 plugin/tests/run.py test_big_plan -k T4304`
- [x] T-4305: FIX: detached ship leftovers from the T-4239 fix (its builder's notes): the first… works — verify with `python3 plugin/tests/run.py test_land_ship -k T4305`
- [x] T-5740: core.mirror_env silently renames SAMPO_* environment overrides to FOREMAN_*, so a test… works — verify with `python3 plugin/tests/run.py test_mirror_env -k T5740`
## Non-goals
## Approach (options → choice → why)
1) use what exists: fix each member in place with the helpers already there: core.mirror_env accepts both SAMPO_ and FOREMAN_ names and warns on the SAMPO_ form; the expand code gets a path-indexed lookup for the sibling depends_on and the _shared pass; the ship code guards the first lock acquire and re-checks the request before the finally; the dry run reports the rewritten Children record. Likely outcome: each member's own test passes. 2) do less: fix only the named bugs and skip the path index in _shared; fails if: the 200-block slowdown stays, so the expand work is still too slow to run. 3) rewrite the expand and ship modules; fails if: the wider change regresses the T-4221 and T-4239 behaviour. Choice 1 (65%): the fixes are local to named code paths, so in-place edits with the existing helpers are the lowest-risk route.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_evidence_quality.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/cli.py, plugin/tests/test_lanes.py; past FIXes T-6756, T-6950, T-7195, T-7358.
## Execution prompt
## Steps
1. [x] T-4254: core.mirror_env silently renames SAMPO_* variables to FOREMAN_* for children, so code…
2. [x] T-4304: FIX: big-plan expand leftovers from the T-4221 fix (its builder's notes): a sibling's…
3. [x] T-4305: FIX: detached ship leftovers from the T-4239 fix (its builder's notes): the first…
4. [x] T-5740: core.mirror_env silently renames SAMPO_* environment overrides to FOREMAN_*, so a test…
## Resume here
<!-- auto -->
- 2026-11-28T13:33:27Z steps 4/4 done
- git: foreman/T-6736; 0 uncommitted
## Docs impact
MASTER.md: one paragraph on SAMPO_X readers in plugin/lib (T-4254, T-5740)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_mirror_env -k T4254` → exit 0 · Ran 3 tests in 10.4s (2 jobs, 16 at a time; slowest: Lint 9s, Mirror 0s; cpu 9.9 s) / OK [ran] [tree f3be2f428417] [world c30dcdb9a4] (2026-11-28T11:36:42Z)
- (step 2) `python3 plugin/tests/run.py test_big_plan -k T4304` → exit 0 · Ran 3 tests in 2.4s (1 jobs, 16 at a time; slowest: Leftovers 1s; cpu 2.0 s) / OK [ran] [tree f3be2f428417] [world c30dcdb9a4] (2026-11-28T11:37:27Z)
- (step 3) `python3 plugin/tests/run.py test_land_ship -k T4305` → exit 0 · Ran 3 tests in 1.8s (1 jobs, 16 at a time; slowest: Marker 1s; cpu 1.5 s) / OK [ran] [tree f3be2f428417] [world c30dcdb9a4] (2026-11-28T11:37:30Z)
- (step 4) `python3 plugin/tests/run.py test_mirror_env -k T5740` → exit 0 · Ran 2 tests in 1.5s (1 jobs, 16 at a time; slowest: Mirror 0s; cpu 1.3 s) / OK [ran] [tree f3be2f428417] [world c30dcdb9a4] (2026-11-28T11:37:33Z)
- `python3 plugin/tests/run.py test_big_plan -k T4304` → ✗ exit 1 · Ran 3 tests in 16.6s (1 jobs, 16 at a time; slowest: Leftovers 2s; cpu 8.6 s) / FAILED (1 classes: test_big_plan.Leftovers) (start tree + this task's tests) [ran] [tree f3be2f428417] [world c30dcdb9a4] (2026-11-28T11:42:56Z)
- `python3 plugin/tests/run.py test_big_plan -k T4304` → exit 0 · Ran 3 tests in 2.3s (1 jobs, 16 at a time; slowest: Leftovers 1s; cpu 2.0 s) / OK [ran] [tree f3be2f428417] [world c30dcdb9a4] (2026-11-28T11:42:56Z)
- (ac 1) `python3 plugin/tests/run.py test_mirror_env -k T4254` → exit 0 · Ran 3 tests in 9.5s (2 jobs, 16 at a time; slowest: Lint 8s, Mirror 0s; cpu 9.2 s) / OK [ran] [tree b699fc033462] [world c30dcdb9a4] (2026-11-28T11:44:30Z)
- (ac 2) `python3 plugin/tests/run.py test_big_plan -k T4304` → exit 0 · Ran 3 tests in 2.2s (1 jobs, 16 at a time; slowest: Leftovers 1s; cpu 2.0 s) / OK [ran] [tree b699fc033462] [world c30dcdb9a4] (2026-11-28T11:44:30Z)
- (ac 3) `python3 plugin/tests/run.py test_land_ship -k T4305` → exit 0 · Ran 3 tests in 1.8s (1 jobs, 16 at a time; slowest: Marker 0s; cpu 1.5 s) / OK [ran] [tree b699fc033462] [world c30dcdb9a4] (2026-11-28T11:44:30Z)
- (ac 4) `python3 plugin/tests/run.py test_mirror_env -k T5740` → exit 0 · Ran 2 tests in 1.5s (1 jobs, 16 at a time; slowest: Mirror 0s; cpu 1.3 s) / OK [ran] [tree b699fc033462] [world c30dcdb9a4] (2026-11-28T11:44:30Z)
- (audit intent) `self checklist per criterion: T4304 red then green (prove); T4305 start and end marker-lock paths tested with forced failures; T4254 AST lint plus its self-test (a SAMPO_ read without a FOREMAN_ twin is flagged); T5740 env_value and dockershim stub read. Suites: test_land_ship 66 OK, test_big_plan 55 OK, test_mirror_env 5 OK, test_ship 80 with 1 failure and test_ship_waits_for_ship 27 with 1 failure, both pre-existing at HEAD (clean worktree).` → pass; each criterion has a test that exercises the named defect (T4304 red then green; T4305 forced lock failures; T4254 lint and child env; T5740 stub read) [tree b699fc033462] (2026-11-28T11:44:30Z)
- (audit adversary) `self checklist per criterion: T4304 red then green (prove); T4305 start and end marker-lock paths tested with forced failures; T4254 AST lint plus its self-test (a SAMPO_ read without a FOREMAN_ twin is flagged); T5740 env_value and dockershim stub read. Suites: test_land_ship 66 OK, test_big_plan 55 OK, test_mirror_env 5 OK, test_ship 80 with 1 failure and test_ship_waits_for_ship 27 with 1 failure, both pre-existing at HEAD (clean worktree).` → residual; the finally in the marker path still removes the marker via an unlocked pid check (not changed here); the lint only sees literal names, so a computed name is not flagged [tree b699fc033462] (2026-11-28T11:44:30Z)
- (audit edge) `self checklist per criterion: T4304 red then green (prove); T4305 start and end marker-lock paths tested with forced failures; T4254 AST lint plus its self-test (a SAMPO_ read without a FOREMAN_ twin is flagged); T5740 env_value and dockershim stub read. Suites: test_land_ship 66 OK, test_big_plan 55 OK, test_mirror_env 5 OK, test_ship 80 with 1 failure and test_ship_waits_for_ship 27 with 1 failure, both pre-existing at HEAD (clean worktree).` → pass; a busy marker lock is retried up to MARKER_TRIES=3 with a printed line; a lost end lock with a pending request is recorded as not shipped; a SAMPO_ stub set after import is read by env_value [tree b699fc033462] (2026-11-28T11:44:30Z)
- (audit maintainer) `self checklist per criterion: T4304 red then green (prove); T4305 start and end marker-lock paths tested with forced failures; T4254 AST lint plus its self-test (a SAMPO_ read without a FOREMAN_ twin is flagged); T5740 env_value and dockershim stub read. Suites: test_land_ship 66 OK, test_big_plan 55 OK, test_mirror_env 5 OK, test_ship 80 with 1 failure and test_ship_waits_for_ship 27 with 1 failure, both pre-existing at HEAD (clean worktree).` → pass; env_value is the one reader helper; MASTER.md line documents the twin rule; decisions recorded [tree b699fc033462] (2026-11-28T11:44:30Z)
- (audit operator) `self checklist per criterion: T4304 red then green (prove); T4305 start and end marker-lock paths tested with forced failures; T4254 AST lint plus its self-test (a SAMPO_ read without a FOREMAN_ twin is flagged); T5740 env_value and dockershim stub read. Suites: test_land_ship 66 OK, test_big_plan 55 OK, test_mirror_env 5 OK, test_ship 80 with 1 failure and test_ship_waits_for_ship 27 with 1 failure, both pre-existing at HEAD (clean worktree).` → pass; no new env var or state path; the marker lock wait is bounded by MARKER_TRIES times the 30 s lock timeout [tree b699fc033462] (2026-11-28T11:44:30Z)
- `python3 plugin/tests/run.py test_big_plan -k T4304` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T11:44:30Z [ran] [tree b699fc033462] [world c30dcdb9a4] (2026-11-28T11:45:09Z)
- (audit intent) `self checklist per criterion: T4304 red then green (prove); T4305 start and end marker-lock paths tested with forced failures; T4254 AST lint plus its self-test (a SAMPO_ read without a FOREMAN_ twin is flagged); T5740 env_value and dockershim stub read. Suites: test_land_ship 66 OK, test_big_plan 55 OK, test_mirror_env 5 OK, test_ship 80 with 1 failure and test_ship_waits_for_ship 27 with 1 failure, both pre-existing at HEAD (clean worktree).` → pass; each criterion has a test that exercises the named defect (T4304 red then green; T4305 forced lock failures; T4254 lint and child env; T5740 stub read) [tree b699fc033462] (2026-11-28T11:45:09Z)
- (audit adversary) `self checklist per criterion: T4304 red then green (prove); T4305 start and end marker-lock paths tested with forced failures; T4254 AST lint plus its self-test (a SAMPO_ read without a FOREMAN_ twin is flagged); T5740 env_value and dockershim stub read. Suites: test_land_ship 66 OK, test_big_plan 55 OK, test_mirror_env 5 OK, test_ship 80 with 1 failure and test_ship_waits_for_ship 27 with 1 failure, both pre-existing at HEAD (clean worktree).` → residual; the finally in the marker path still removes the marker via an unlocked pid check (not changed here); the lint only sees literal names, so a computed name is not flagged [tree b699fc033462] (2026-11-28T11:45:09Z)
- (audit edge) `self checklist per criterion: T4304 red then green (prove); T4305 start and end marker-lock paths tested with forced failures; T4254 AST lint plus its self-test (a SAMPO_ read without a FOREMAN_ twin is flagged); T5740 env_value and dockershim stub read. Suites: test_land_ship 66 OK, test_big_plan 55 OK, test_mirror_env 5 OK, test_ship 80 with 1 failure and test_ship_waits_for_ship 27 with 1 failure, both pre-existing at HEAD (clean worktree).` → pass; a busy marker lock is retried up to MARKER_TRIES=3 with a printed line; a lost end lock with a pending request is recorded as not shipped; a SAMPO_ stub set after import is read by env_value [tree b699fc033462] (2026-11-28T11:45:09Z)
- (audit maintainer) `self checklist per criterion: T4304 red then green (prove); T4305 start and end marker-lock paths tested with forced failures; T4254 AST lint plus its self-test (a SAMPO_ read without a FOREMAN_ twin is flagged); T5740 env_value and dockershim stub read. Suites: test_land_ship 66 OK, test_big_plan 55 OK, test_mirror_env 5 OK, test_ship 80 with 1 failure and test_ship_waits_for_ship 27 with 1 failure, both pre-existing at HEAD (clean worktree).` → pass; env_value is the one reader helper; MASTER.md line documents the twin rule; decisions recorded [tree b699fc033462] (2026-11-28T11:45:09Z)
- (audit operator) `self checklist per criterion: T4304 red then green (prove); T4305 start and end marker-lock paths tested with forced failures; T4254 AST lint plus its self-test (a SAMPO_ read without a FOREMAN_ twin is flagged); T5740 env_value and dockershim stub read. Suites: test_land_ship 66 OK, test_big_plan 55 OK, test_mirror_env 5 OK, test_ship 80 with 1 failure and test_ship_waits_for_ship 27 with 1 failure, both pre-existing at HEAD (clean worktree).` → pass; no new env var or state path; the marker lock wait is bounded by MARKER_TRIES times the 30 s lock timeout [tree b699fc033462] (2026-11-28T11:45:09Z)
- (ac 1) `python3 plugin/tests/run.py test_mirror_env -k T4254` → exit 0 · Ran 3 tests in 9.9s (2 jobs, 16 at a time; slowest: Lint 9s, Mirror 0s; cpu 9.5 s) / OK [ran] [tree 0b01b67863421a6c1ef1ef654099f48f45beb9b7] [world c30dcdb9a4] (2026-11-28T11:46:29Z)
- (ac 2) `python3 plugin/tests/run.py test_big_plan -k T4304` → exit 0 · Ran 3 tests in 2.5s (1 jobs, 16 at a time; slowest: Leftovers 1s; cpu 2.0 s) / OK [ran] [tree 0b01b67863421a6c1ef1ef654099f48f45beb9b7] [world c30dcdb9a4] (2026-11-28T11:46:29Z)
- (ac 3) `python3 plugin/tests/run.py test_land_ship -k T4305` → exit 0 · Ran 3 tests in 1.9s (1 jobs, 16 at a time; slowest: Marker 1s; cpu 1.6 s) / OK [ran] [tree 0b01b67863421a6c1ef1ef654099f48f45beb9b7] [world c30dcdb9a4] (2026-11-28T11:46:29Z)
- (ac 4) `python3 plugin/tests/run.py test_mirror_env -k T5740` → exit 0 · Ran 2 tests in 1.6s (1 jobs, 16 at a time; slowest: Mirror 0s; cpu 1.3 s) / OK [ran] [tree 0b01b67863421a6c1ef1ef654099f48f45beb9b7] [world c30dcdb9a4] (2026-11-28T11:46:29Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 0b01b6786342] (2026-11-28T13:00:26Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 723a6e938cb7] (2026-11-28T13:17:12Z)
- (audit intent) `sampo:fm-reviewer pass (round 2 tree); decisions recorded` → ok: FOREMAN_ fallbacks decided; CHANGELOG line kept as repo convention [tree 74e05659310b] (2026-11-28T13:40:52Z)
- (audit adversary) `sampo:fm-reviewer pass (round 2 tree); round 3 fix test-first` → MEDIUM busy end drops a request landing at the clear: fixed in 8bac50f825, test_T4305_a_request_written_after_a_lost_end_lock red then green; LOW unlocked clear when the lock is unusable kept as designed [tree 74e05659310b] (2026-11-28T13:40:52Z)
- (audit edge) `sampo:fm-reviewer pass (round 2 tree); round 3 fix test-first` → LOW busy end with no again never settled the grant: fixed in 8bac50f825 (settles unlocked); Marker tests 68 OK [tree 74e05659310b] (2026-11-28T13:40:53Z)
- (audit operator) `sampo:fm-reviewer pass (round 2 tree)` → ok: no install or uninstall change; 3x30 s busy wait under contention only, captured T-7699 [tree 74e05659310b] (2026-11-28T13:40:53Z)
- (audit maintainer) `sampo:fm-reviewer pass (round 2 tree); round 3 fix test-first` → LOW items captured T-7696 (restore writes SAMPO_ name), T-7697 (lint computed reads), T-7699 (run_child duplicate JSON); 'grant not settled' label fixed in 8bac50f825 [tree 74e05659310b] (2026-11-28T13:40:54Z)
## Log
- 2026-11-26T01:50:51Z created
- 2026-11-27T14:08:43Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T14:08:53Z planning pass: scope plugin/lib/sampo/core.py, plugin/lib/sampo/big.py
- 2026-11-28T11:24:07Z lane: ~/.claude/foreman.lanes/T-6736 on foreman/T-6736
- 2026-11-28T11:24:10Z focused
- 2026-11-28T11:24:10Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-28T11:36:20Z criterion 1 verify: `python3 plugin/tests/run.py test_lint -k T4254` → `python3 plugin/tests/run.py test_mirror_env -k T4254`
- 2026-11-28T11:36:20Z criterion 2 verify: `python3 plugin/tests/run.py test_bigplan -k T4304` → `python3 plugin/tests/run.py test_big_plan -k T4304`
- 2026-11-28T11:36:21Z criterion 3 verify: `python3 plugin/tests/run.py test_ship -k T4305` → `python3 plugin/tests/run.py test_land_ship -k T4305`
- 2026-11-28T11:36:21Z scope widened to the reader modules, train.py, core.py, test_mirror_env.py and test_land_ship.py/test_big_plan.py (T-4254/T-5740 readers; T-4305 ship; T-4304 expand); criterion verify modules corrected to the real ones (test_mirror_env, test_big_plan, test_land_ship)
- 2026-11-28T11:42:29Z follow-ups settled: f-d2b85f5f captured T-7682
- 2026-11-28T11:42:31Z follow-ups settled: f-1720250b captured T-7683
- 2026-11-28T11:42:33Z scope: T-4254 converts SAMPO_ readers in lib (spawn, py, callcards, sentinel, hooks, louhi, benchtb, cli, lane_preview, dockershim) to core.env_value; T-5740 needs dockershim; the MASTER.md line documents the rule
- 2026-11-28T11:44:00Z scope: T-4254 and T-5740 touch plugin/lib readers (train, spawn, py, callcards, sentinel, hooks, louhi, benchtb, cli, lane_preview, dockershim) and core.env_value; MASTER.md gets one paragraph on the SAMPO_ reader rule; the new test_mirror_env holds the lint
- 2026-11-28T11:45:27Z affected tests waived: fm run worker cannot run sampo check; the affected set is 62 percent of the suite; the lane's merge train runs the full gate on this tree, and the module runs above are recorded as step evidence
- 2026-11-28T11:45:40Z done
- 2026-11-28T11:45:54Z committed 78fd18594 (18 files)
- 2026-11-28T11:46:09Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T13:12:09Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-28T13:25:55Z set scope=['plugin/lib/sampo/core.py', 'plugin/lib/sampo/big.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/py.py', 'plugin/lib/sampo/benchtb.py', 'plugin/lib/sampo/callcards.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/dockershim.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/lane_preview.py', 'plugin/lib/sampo/louhi.py', 'plugin/lib/sampo/sentinel.py', 'plugin/lib/sampo/spawn.py', 'plugin/lib/sampo/serve.py', 'plugin/lib/sampo/pilotsig.py', 'plugin/tests/test_land_ship.py', 'plugin/tests/test_mirror_env.py', 'plugin/tests/test_bench_tbench.py', 'plugin/tests/test_big_plan.py', 'MASTER.md', 'CHANGELOG.md']
- 2026-11-28T13:25:57Z scope widened to the T-4305 ship marker (train.py), the lane hand-over (py.py) and the T-4254 readers the batch touches, with their tests: the review fix round touches them
- 2026-11-28T13:26:18Z hypothesis: the reworked _marker_call/_MarkerBusy and _clear_marker keep the ship loop's start, end and finally paths correct; running test_land_ship (Marker tests) and test_mirror_env rules out a regression in them before more edits
- 2026-11-28T13:35:57Z hypothesis: busy end (3 lost locks, no again read) → _clear_marker re-reads again under its lock; a request landing between = 'not shipped'. Red test: test_T4305_a_request_written_after_a_lost_end_lock (ran 1, want 2). Fix: _clear_marker(again_ok) keeps the marker and returns True; busy path settles unlocked and goes again
- 2026-11-28T13:41:31Z follow-ups settled: f-3329e51d dropped
- 2026-11-28T13:41:31Z follow-ups settled: f-58d71850 dropped
- 2026-11-28T13:41:31Z follow-ups settled: f-2625d857 dropped
- 2026-11-28T13:41:32Z follow-ups settled: f-492197d0 dropped
- 2026-11-28T13:42:15Z blocked: close waits on the full gate: the affected set is 659 of 755 test files (96%), which only a train or sampo check covers; a run worker cannot run it and the tree is 26 files past the newest gate. Round 3 is 8bac50f825 (test_land_ship 68 OK; race test red then green); audits recorded for all five lenses. Next: run the gate on this tree (train or sampo check), then sampo task finish T-6736 --changelog ...
- 2026-11-28T13:54:37Z left out of a merge train: its merge turns the repo-shape classes red (test_run.EnvClassified)
- 2026-11-28T13:54:37Z land: parked: its merge turns the repo-shape classes red (test_run.EnvClassified)
- 2026-12-03T06:13:05Z lane removed: ~/.claude/foreman.lanes/T-6736 (branch foreman/T-6736 kept: not merged)
- 2026-12-03T06:14:25Z unblocked
## Follow-ups captured
- [captured T-7682] FIX: the test run's state-marker check (T-4941) covers only the XDG and ~/.local/state names; the temp-dir fallbacks (core.py ~558, fastbuild.py ~267) and an os._exit path (run.py ~3351) skip it (f-d2b85f5f discovered)
- [captured T-7683] FIX: test_core.LazyPatterns and test_speed_promises.SharedRunner are red at HEAD too (core.py _NO_FINDING at module level; speed budgets 150 vs 450 ms under load 27); not from T-6686 (f-1720250b discovered)
- [dropped: filed as T-7696 (new task, same text)] FIX: FIX: restore in hooks._fm_inline and callcards._bench_one writes a SAMPO_ name the caller only set as FOREMAN_ (env_value fallback): restore only the name that was set (T-6736 review, LOW) (f-3329e51d folded)
- [dropped: filed as T-7697 (new task, same text)] CLEAN: CLEAN: test_mirror_env lint misses computed SAMPO_ reads (a loop over a tuple of names); flag tuple-literal loops or route them through env_value (T-6736 review, LOW) (f-58d71850 folded)
- [dropped: filed as T-7698 (new task, same text)] CLEAN: CLEAN: test_big_plan T4304 asserts a private _clash call count (<2000); assert a public measure instead (T-6736 review, LOW) (f-2625d857 folded)
- [dropped: filed as T-7699 (new task, same text)] CLEAN: CLEAN: test_land_ship Marker.run_child repeats the marker JSON that ShipCase.child writes; share one writer. Also: the marker lock wait is 3 x 30 s (~90 s) per phase before a busy ship gives up; measure or cut it (T-6736 review, LOW) (f-492197d0 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-6846 [FIX M, done, 2 steps] Batch: The pilot's 'tip moved during review' e…; The lane pilot reports 'tip moved X->X'… — lesson: none: the lane's branch carries merged …
- T-6632 [FEATURE M, done, 2 steps] Batch: MASTER.md and docs/map/*.md one-line en…; T-5513 part 2: shared registries confli… — lesson: A batch criterion that passes on th…
- T-6797 [CLEAN M, blocked, 2 steps] Batch: Wrapper sets outside the guard drift fr…; fastbuild.corpus and test_fast_equiv ke… — lesson: a flag after any wrapper hides the…
- decision 2026-11-27: [costly] Parked T-6598 at a one-way, ambiguous step: T-3708: Never disable a useful capability outright (`rm`, `mv`, `git clean`, `truncate`, `dd`,…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_builder_wide_check.py, plugin/tests/test_close_one_view.py, plugin/tests/test_close_own_change.py, plugin/tests/test_core.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/big.py, plugin/lib/sampo/core.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
no lint covered bare SAMPO_ reads before test_mirror_env; the T5740 child test is not observed red and covers the stub only through dockershim
## Lessons
- a SAMPO_ name read in lib sees nothing in a child once core.mirror_env runs: read it through core.env_value, and the lint in test_mirror_env keeps new bare reads out
## Files touched
- plugin/lib/sampo/big.py
- plugin/tests/test_big_plan.py
- plugin/tests/test_land_ship.py
- plugin/lib/sampo/train.py
- plugin/tests/test_mirror_env.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/spawn.py
- plugin/lib/sampo/py.py
- plugin/lib/sampo/callcards.py
- plugin/lib/sampo/sentinel.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/louhi.py
- plugin/lib/sampo/benchtb.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/lane_preview.py
- plugin/lib/sampo/dockershim.py
- MASTER.md
