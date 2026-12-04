---
id: T-9737
type: FIX
tier: M
status: active
priority: urgent
scope: [plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot_fix.py]
depends_on: []
source: discovered
created: 2026-12-01T23:31:57Z
updated: 2026-12-03T13:05:54Z
asked: derived
builder: 2026-12-02T07:56:35Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/agent-af186bb115d77f823
lane_branch: worktree-agent-af186bb115d77f823
base: 3844b4de3d34b38ef7420fa710c8b8602740703b
base_tree: dabc5ef59526afc4ac6971e4a9e9dd8886688a16
predict_minutes: 36
predict_attempts: 1
plan0_at: 2026-12-02T08:01:38Z
plan0_scope: [plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot_fix.py]
lane_started: 2026-12-02T08:02:16Z
builder_returned: 2026-12-02T08:27:06Z
returned_tip: 7166a5d3b026b7173ebe40f947033d8077f5167d
verify_gaps: []
pilot_for: 2026-12-02T08:27:06Z
lane_passed: {"tree": "64f5b9e1fa3ec496095ba99d50ab1a2c46e05c37", "cmds": ["python3 plugin/tests/run.py test_lanepilot_fix -k PycRace"]}
review_tree: 64f5b9e1fa3e
reviewed_tip: 7166a5d3b026b7173ebe40f947033d8077f5167d
ptier: normal
ptier_why: claimed M; 85 changed lines
accepted_tip: 7166a5d3b026b7173ebe40f947033d8077f5167d
accepted_at: 1796200791.0
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: 2026-12-02T08:27:06Z
pilot_done_tip: 570b4adf5afa48f4a65b9cdcee4bf1dd4ad6f20c
pilot_done_at: 2026-12-02T08:39:53Z
lane_stop: merged 2026-12-02T09:59:40Z
---
# Pilot fix commits are refused over __pycache__ bytecode a later Python run writes into the lane after _clear_junk: 41+ spurious changes_asked
## Raw request
> Pilot fix commits are refused over __pycache__ bytecode a later Python run writes into the lane after _clear_junk: 41+ spurious changes_asked
## Interpretation
Reading 1 (taken): _commit_fix clears the lane's __pycache__ (_clear_junk, T-6194: a fixer could plant bytecode the review and checks would load), then snapshots ignored files; a Python run that starts after the clear (a check, a scan helper, a concurrent worker in the same lane) writes fresh .pyc files from the lane's own sources, which read as 'the fix session left a git-ignored file' and refuse the commit, so the lane goes changes_asked with one fix round spent (41+ refusals over __init__, fmguard, levelcache, loop and doors .pyc). The fix: bytecode under __pycache__ is cleared again right before the ignored-file snapshot and before the review and checks, and is not counted as the session's work; every lane Python run the pilot starts writes no bytecode. Reading 2 (ruled out): exempt all .pyc from the check; ruled out because a planted .pyc outside __pycache__ or one alive when the review runs is exactly T-6194's threat.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A .pyc written under a lane's __pycache__ by a process started after _clear_junk (the source unchanged) does not refuse the fix commit, and no lane __pycache__ file exists when the review and the checks start — verify with `python3 plugin/tests/run.py test_lanepilot_fix -k PycRace`
- [ ] A plain file named like bytecode outside __pycache__, or any other new or edited ignored file, is still refused (T-6194's planted-bytecode guard kept) — verify with `python3 plugin/tests/run.py test_lanepilot_fix -k PycRace`
- [ ] Every Python run the pilot starts in a lane after the fix session (checks, scan, review helpers) runs without writing bytecode into the lane, or the writer is named and fixed — verify with `python3 plugin/tests/run.py test_lanepilot_fix -k PycRace`
## Non-goals
## Approach (options → choice → why)
1. Clear-then-check: in _commit_fix call _clear_pycache(lane) again immediately before _ignored(lane), drop __pycache__/*.pyc entries from `changed` only after that clear succeeded (so none exist when the review and checks start), keep every other ignored file refused; find the writer from the pilot logs and give it PYTHONDONTWRITEBYTECODE; likely outcome: the spurious refusals stop and no bytecode is alive at review time. 2. PYTHONPYCACHEPREFIX outside the lane for every pilot run, so a lane __pycache__ is never read; fails if: a run the pilot does not start (a worker, a hook) still writes there. 3. Do less: only the second clear; fails if: a writer still racing between the clear and _ignored keeps refusing. 4. Use what exists: _clear_pycache and the T-6194 env already exist; no new mechanism; fails if: _clear_pycache refuses a link or a busy file, so a failed clear keeps the refusal. Choice 1 built on 4 (75%); an adversary review for the T-6194 guard.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanepilot.py, CHANGELOG.md, docs/map/ops-1.md, plugin/tests/test_lanes.py, plugin/lib/sampo/lanes.py; past FIXes T-6188, T-6239, T-6496, T-6570, T-6641.
## Execution prompt
## Steps
1. [ ] Failing tests in test_lanepilot_fix class PycRace: a fixture lane where a .pyc appears under __pycache__ between _clear_junk and _ignored (patch a hook between them), refused today; a stray .pyc outside __pycache__ still refused  <- CURRENT
2. [x] lanepilot.py: the second _clear_pycache before _ignored, __pycache__ bytecode dropped from changed only after it, PYTHONDONTWRITEBYTECODE on the writer the pilot logs name
## Resume here
<!-- auto -->
- 2026-12-02T08:03:50Z step 2/2: lanepilot.py: the second _clear_pycache before _ignored, __pycache__ bytecode dropped from changed only after it, PYTHONDONTWRITEBYTECODE on the writer the pilot logs name
- git: worktree-agent-af186bb115d77f823; 2 uncommitted: plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot_fix.py
- touched since last checkpoint: plugin/tests/test_lanepilot_fix.py, plugin/lib/sampo/lanepilot.py
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_fix -k PycRace` → ✗ exit 1 · run.py: no test matches test_lanepilot_fix with -k PycRace [ran] [world c30dcdb9a4] (2026-12-02T07:56:04Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot_fix -k PycRace` → ✗ exit 1 · run.py: no test matches test_lanepilot_fix with -k PycRace [ran] [world c30dcdb9a4] (2026-12-02T07:56:04Z)
- (ac 3) `python3 plugin/tests/run.py test_lanepilot_fix -k PycRace` → ✗ exit 1 · run.py: no test matches test_lanepilot_fix with -k PycRace [ran] [world c30dcdb9a4] (2026-12-02T07:56:04Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_fix -k PycRace` → ✗ exit 1 · Ran 5 tests in 56.9s (1 jobs, 14 at a time; slowest: PycRace 25s; cpu 11.9 s) / FAILED (1 classes: test_lanepilot_fix.PycRace) [ran] [tree 486435b388c3] [world c30dcdb9a4] (2026-12-02T08:03:24Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot_fix -k PycRace` → ✗ exit 1 · Ran 5 tests in 56.9s (1 jobs, 14 at a time; slowest: PycRace 25s; cpu 11.9 s) / FAILED (1 classes: test_lanepilot_fix.PycRace) [ran] [tree 486435b388c3] [world c30dcdb9a4] (2026-12-02T08:03:24Z)
- (ac 3) `python3 plugin/tests/run.py test_lanepilot_fix -k PycRace` → ✗ exit 1 · Ran 5 tests in 56.9s (1 jobs, 14 at a time; slowest: PycRace 25s; cpu 11.9 s) / FAILED (1 classes: test_lanepilot_fix.PycRace) [ran] [tree 486435b388c3] [world c30dcdb9a4] (2026-12-02T08:03:24Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_fix -k PycRace` → exit 0 · Ran 5 tests in 27.9s (1 jobs, 14 at a time; slowest: PycRace 24s; cpu 7.2 s) / OK [ran] [tree 64f5b9e1fa3e] [world c30dcdb9a4] (2026-12-02T08:05:14Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot_fix -k PycRace` → exit 0 · Ran 5 tests in 27.9s (1 jobs, 14 at a time; slowest: PycRace 24s; cpu 7.2 s) / OK [ran] [tree 64f5b9e1fa3e] [world c30dcdb9a4] (2026-12-02T08:05:14Z)
- (ac 3) `python3 plugin/tests/run.py test_lanepilot_fix -k PycRace` → exit 0 · Ran 5 tests in 27.9s (1 jobs, 14 at a time; slowest: PycRace 24s; cpu 7.2 s) / OK [ran] [tree 64f5b9e1fa3e] [world c30dcdb9a4] (2026-12-02T08:05:14Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot_fix -k PycRace` → exit 0 · Ran 5 tests in 27.9s (1 jobs, 14 at a time; slowest: PycRace 24s; cpu 7.2 s) / OK [ran] [tree 64f5b9e1fa3e] [world c30dcdb9a4] (2026-12-02T08:05:14Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_fix -k PycRace` → exit 0 · Ran 5 tests in 21.8s (5 jobs, 14 at a time; slowest: PycRace.test_bytecode_written_after_the_clear_does_not_refuse_the_fix_commit 9s, PycRace.test_a_bytecode_name_outside_pycache_written_in_the_window_still_refuses 6s, PycRace.test_any_other_new_git_ignored_file_in_the_window_still_refuses 5s; cpu 8.7 s; waited 16 s of 22 s wall for a slot (71%), 35 s summed over jobs) / OK [ran] [tree 64f5b9e1fa3ec496095ba99d50ab1a2c46e05c37] [world c30dcdb9a4] (2026-12-02T08:28:21Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot_fix -k PycRace` → exit 0 · Ran 5 tests in 29.3s (5 jobs, 14 at a time; slowest: PycRace.test_bytecode_written_after_the_clear_does_not_refuse_the_fix_commit 11s, PycRace.test_a_git_entry_planted_in_bytecode_in_the_window_refuses_and_stays 7s, PycRace.test_a_bytecode_name_outside_pycache_written_in_the_window_still_refuses 5s; cpu 8.9 s; waited 20 s of 29 s wall for a slot (69%), 57 s summed over jobs) / OK [ran] [tree 64f5b9e1fa3ec496095ba99d50ab1a2c46e05c37] [world c30dcdb9a4] (2026-12-02T08:28:21Z)
- (ac 3) `python3 plugin/tests/run.py test_lanepilot_fix -k PycRace` → exit 0 · Ran 5 tests in 14.9s (5 jobs, 14 at a time; slowest: PycRace.test_bytecode_written_after_the_clear_does_not_refuse_the_fix_commit 10s, PycRace.test_a_git_entry_planted_in_bytecode_in_the_window_refuses_and_stays 6s, PycRace.test_a_bytecode_name_outside_pycache_written_in_the_window_still_refuses 5s; cpu 8.7 s; waited 6 s of 15 s wall for a slot (42%), 13 s summed over jobs) / OK [ran] [tree 64f5b9e1fa3ec496095ba99d50ab1a2c46e05c37] [world c30dcdb9a4] (2026-12-02T08:28:21Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 64f5b9e1fa3e] (2026-12-02T08:39:19Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 64f5b9e1fa3e] (2026-12-02T08:39:21Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 64f5b9e1fa3e] (2026-12-02T08:39:22Z)
## Log
- 2026-12-01T23:31:57Z created
- 2026-12-01T23:32:01Z set priority=urgent
- 2026-12-02T07:56:35Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9737.builder.md
- 2026-12-02T08:01:38Z focused
- 2026-12-02T08:01:38Z predicted from its closes: 36 min, 1 attempt(s)
- 2026-12-02T08:02:09Z focused
- 2026-12-02T09:59:40Z merged worktree-agent-af186bb115d77f823 in merge train
- 2026-12-02T09:59:55Z steps settled (land): step 1 took criterion 1's run (python3 plugin/tests/run.py test_lanepilot_fix -k PycRace)
- 2026-12-02T09:59:56Z land: close refused: T-9737 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-9737, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lane … @ 53340051508a 7166a5d3b0 a9da4fc27f69
- 2026-12-02T12:14:57Z land: close refused: T-9737 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-9737, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lane … @ 53340051508a 7166a5d3b0 9a1e2ad12070
- 2026-12-02T22:11:36Z land: close refused: T-9737 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-9737, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lane … @ 53340051508a 7166a5d3b0 9e8ea7ebf0d7
- 2026-12-03T02:33:30Z land: close refused: T-9737 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-9737, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lane … @ 53340051508a 7166a5d3b0 658827d7068b
- 2026-12-03T04:09:05Z land: close refused: T-9737 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-9737, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lane … @ 53340051508a 7166a5d3b0 d58d8f6f420a
- 2026-12-03T07:05:59Z land: close refused: T-9737 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-9737, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lane … @ 53340051508a 7166a5d3b0 9a0e20653e24
- 2026-12-03T13:05:54Z land: close refused: T-9737 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-9737, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lane … @ 53340051508a 7166a5d3b0 367993d7fef6
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6194 [FIX M, done, 3 steps] Pilot fix rounds never produce a reviewable commit tonight (0 of 9): 4 'made no commit (it changed nothing)' with the fixer's answer discar…
- T-8691 [FIX M, done, 5 steps] FIX: test_builder.Contract.test_lane_rm_ignores_tool_caches and test_hooks.StopOnlyWaits… — lesson: A cache rule has to match the names Sam…
- T-7014 [FIX M, active, 2 steps] Pilot resolver loop: a changes_asked fix round's child reads its own claim as held, exits none, and its tick restarts it (35 resolvers, l…
- decision 2026-12-01: [confidence: 90%] The git-ignored levelcache .pyc is a regenerable CPython bytecode cache, not an input: keep it untracked, commit only source and t…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_baseline_close.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py
## Preflight
Changed in scope since this was planned (2026-12-01): plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot_fix.py; re-ground the plan against them before editing
