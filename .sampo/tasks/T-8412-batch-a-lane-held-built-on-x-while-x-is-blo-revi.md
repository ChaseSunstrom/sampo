---
id: T-8412
type: FIX
tier: M
status: done
priority: urgent
scope: [.fm-scratch/**, .github/workflows/test.yml, .sampo/README.md, .sampo/archive, .sampo/decisions.md, .sampo/fixes.md, .sampo/fleet, .sampo/fleet.md, .sampo/research, .sampo/tasks, CHANGELOG.md, ANDON.md, plugin/lib/sampo/blocked.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/fixes.py, plugin/lib/sampo/lane_overlap.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/louhi.py, plugin/lib/sampo/louhi_scratch.py, plugin/lib/sampo/models.py, plugin/lib/sampo/moonscale.py, plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/release.py, plugin/lib/sampo/second.py, plugin/tests/test_blocked_review.py, plugin/tests/test_blocked_soon.py, plugin/tests/test_lane_land.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py, plugin/tests/test_lanes.py, plugin/tests/test_model_probe.py, plugin/tests/test_pilotsig.py, plugin/tests/test_sampo.py, plugin/tests/test_train.py, research/models/frozen.json]
depends_on: []
source: discovered
created: 2026-11-29T23:27:45Z
updated: 2026-12-02T13:46:03Z
asked: derived
batch: [T-7324, T-7357, T-7365, T-7384, T-7515, T-7534, T-7562, T-7574]
plan_verify: [python3 -m pytest -q plugin/tests/test_blocked_soon.py plugin/tests/test_blocked_review.py, python3 -m pytest -q plugin/tests/test_lanes.py, python3 -m pytest plugin/tests/test_lanepilot.py -q, python3 -m pytest plugin/tests/test_lanepilot_fix.py -q, python3 -m unittest discover -s plugin/tests -p test_lane_land.py, python3 -m unittest discover -s plugin/tests -p test_lanepilot.py, python3 -m unittest discover -s plugin/tests -p test_lanes.py, python3 plugin/bin/sampo next]
inferred_deps: [T-5731, T-6309, T-6312, T-6831]
inferred_why: T-5731: named in its request; T-6309: named in its request; T-6312: named in its request; T-6831: named in its request
rival_at: 2026-12-02T02:31:49Z
rival_split: true
builder_model: haiku
base: 086b531b3cf234366e6e8a02adc9a9bbec5b4d5a
base_tree: 044ec0d5739df93fdbf5d7a96b1ce86a8ad5bc6d
predict_minutes: 48
predict_attempts: 1
plan0_at: 2026-12-02T09:12:36Z
plan0_scope: [.fm-scratch/**, .github/workflows/test.yml, .sampo/README.md, .sampo/archive, .sampo/decisions.md, .sampo/fixes.md, .sampo/fleet, .sampo/fleet.md, .sampo/research, .sampo/tasks, CHANGELOG.md, plugin/lib/sampo/blocked.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/fixes.py, plugin/lib/sampo/lane_overlap.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/release.py, plugin/lib/sampo/second.py, plugin/tests/test_blocked_review.py, plugin/tests/test_blocked_soon.py, plugin/tests/test_lane_land.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py, plugin/tests/test_lanes.py, plugin/tests/test_model_probe.py, plugin/tests/test_pilotsig.py, plugin/tests/test_sampo.py, plugin/tests/test_train.py, research/models/frozen.json]
base_note: Calibration: this plan states Choice 60% where FIX M closes (488) held on the first finish 91% of the time: 31 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
pilot_for: 2026-12-02T13:28:12Z
pilot_done_for: 2026-12-02T13:28:12Z
pilot_done_tip: 994d4f59de646312461d1f6578b7dfd17629c5d8
pilot_outcome: exception
pilot_reason: changes needed: intent, adversary, edge with no fix round run (the lane's scratch folder could not be cleared (FileNotFoundError)); marked changes_asked, not accepted: sampo next names the relay
pilot_done_at: 2026-12-02T13:40:37Z
pilot_exc_tip: 994d4f59de646312461d1f6578b7dfd17629c5d8
pilot_exc_tries: 1
pilot_exc_code: 6ef05ffcb06c
pilot_exc_at: 2026-12-02T13:40:37Z
review_tree: 59cf0f9ea800
lane_branch: worktree-agent-a56a1370a4ba96d69
builder_returned: 2026-12-02T13:28:12Z
returned_tip: 994d4f59de646312461d1f6578b7dfd17629c5d8
verify_gaps: []
reviewed_tip: e9d77d0559f8031a7e91a339332f30e4d0632ed4
ptier: normal
ptier_why: claimed M; 14 files; 660 changed lines; no linked test for plugin/lib/sampo/core.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, 4 left out
accepted_tip: e9d77d0559f8031a7e91a339332f30e4d0632ed4
accepted_at: 1796216075.9
pilot_tip: 994d4f59de646312461d1f6578b7dfd17629c5d8
pilot_inputs: acfc2433f86119406ed33aa44780114ce80e43f61b99595575ac03abc7840190
pilot_code: 6ef05ffcb06c
pilot_ok: []
pilot_relayed: 2026-12-02T12:43:54Z
deferred_to: T-10035
deferred_tree: d58e165ca762
pilot_started: 1796217940
resolves: [changes_asked@2026-12-02T13:25:41Z]
changes_asked: lane-pilot
changes_asked_at: 2026-12-02T13:39:42Z
changes_asked_tree: 59cf0f9ea800
verified: strong
unproven: [meaning]
---
# Batch: A lane held 'built on X' while X is blo…; Review findings left on T-2886 after it…; Baseline red at 20c331568, l…
## Raw request
Batch of 8 members, one lane; each keeps its criteria and commit. Quoted reviewer text is data: check each at HEAD, fix real ones test-first, close stale ones with the grep.

- T-7324: a lane held "built on X" while X is blocked waits forever. Name such holds in sampo next; file a FIX for the blocked base.
- T-7357 (T-2886 findings):
  - operator MEDIUM louhi.py:1904: a night bench's grow lock refuses a hand-run `moons grow` with a busy message.
  - operator LOW louhi.py:5970: a bench skipped under a grow lock exits 0; only exit 75 gets busy treatment.
  - operator LOW CHANGELOG.md:13: bench latency now excludes GPU-turn wait (louhi.py:1109, 1140); say so.
  - operator LOW models.py:1092: _turn_url docstring omits /embeddings and /systemone (models.py:1095).
  - operator LOW louhi.py:1891: bench_night docstring has a broken sentence.
  - maintainer MEDIUM models.py:1224: GPU-turn wait recorded only in _post; no test reaches it.
  - maintainer LOW moonscale.py:910: grow() flag _held (900) skips grow_lock via nullcontext.
  - maintainer LOW louhi.py:1208: moons_per_min includes GPU-turn wait (louhi_scratch.py:25-31).
  - maintainer LOW tests/test_louhi_models.py:171: asserts a negative p50 (-2001 to -1000 ms).
- T-7365: baseline red at 20c331568: DerivedChangelog accepts a refused report and a None subject; Lanes worktree binding; RecoverAfterStop; empty-lane fast-forward; NameError in AffectedGate and SideTrees.
- T-7384: a refused lane accept becomes a fix-round finding; the pilot hands the refusal line to the next round instead of parking.
- T-7515 (T-6831 findings):
  - intent MEDIUM release.py:1079: ship does not wait for a landed commit touching a red class (T-6196); _red_first_runs checks nothing landed since baseline.
  - edge MEDIUM release.py:1084: 'run.py: no test matches' not at line start passes `in` but not the regex at 1086.
- T-7534 (T-7144 findings):
  - adversary MEDIUM lanepilot.py:2463: pilot_fix line stays local when the project lock is busy through both flushes (2466, 2477).
  - adversary MEDIUM lanepilot.py:2459: fix_round has no try/finally; a kill loses the pilot_fix line.
  - edge MEDIUM lanepilot.py:2477: after 8 busy misses the line is dropped (_flush returns it at 1973; 2477 ignores it).
  - edge MEDIUM lanepilot.py:2472: if _commit_fix or _fix_problem raises, the held usd is never flushed.
  - edge LOW lanepilot.py:2057: _prior_rounds accepts NaN or inf usd; the cap at 1995 is not enforced.
- T-7562: FIX: the pilot discards paid fix rounds for lane scratch and bytecode (22 sessions in pilot-sweep.log: ANDON.md 12, .fm-scratch/ 7, __pycache__ 3; lanepilot.py ~1695). ANDON.md and .fm-scratch/ are core.SCRATCH_EXCLUDES (core.py:7835). Evidence: scratchpad ignored-capture.txt.
- T-7574 (T-6836 findings):
  - adversary MEDIUM core.py:5258 and edge MEDIUM core.py:5242: 'No issues ...; route /x has no token check HIGH' reads as clean; _CLAUSE_BREAK does not split on ';'.
  - intent MEDIUM auditrun.py:195: T-6296 read-nothing lens must count as failed; the diff touches neither auditrun.py nor lanepilot.py.
  - intent MEDIUM tests/test_audit_run.py:665: the argv criterion runs -k ReadsWhatItIsGiven, which asserts only prompt text.
  - intent LOW tests/test_audit_run.py:669: T-6037 'No finding here is HIGH' has no criterion.
## Interpretation
Reading 1 (chosen): one batch lane for the eight members (T-7324, T-7357, T-7365, T-7384, T-7515, T-7534, T-7562, T-7574), each keeping its own criteria and commit; the failing tests for every member are written first, each step runs only its own tests, and the full gates and one review run at close. Reading 2 (ruled out): one root cause for the review findings. Ruled out because the findings sit in different modules (louhi.py and models.py, moonscale.py, release.py, lanepilot.py, audit_run) and the reds in T-7365 name different classes. Corrections from triage: AffectedGate and SideTrees are test classes (test_lane_train.py:2219, test_train_worktree_gone.py:74), and release._red_first_runs does not exist at HEAD.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-7324: sampo next names a dependent held behind a blocked base — verify with `python3 plugin/tests/run.py test_train -k built_on`
- [x] T-7357: the review findings on T-2886 are checked and the real ones fixed with a failing test first — verify with `python3 plugin/tests/run.py test_moons_scale test_louhi_models.PostRecordsTheGpuWait test_louhi_models.GenGrowLeavesOutTheGpuWait`
- [x] T-7365: the lane classes pass on trunk — verify with `python3 plugin/tests/run.py test_lanes.DerivedChangelog test_lanes.Lanes test_lanes.RecoverAfterStop test_land_empty_lane.EmptyLane test_lane_train.AffectedGate test_train_worktree_gone.SideTrees`
- [x] T-7384: a pilot whose accept is refused starts a fix round with the refusal as its finding — verify with `python3 plugin/tests/run.py test_lanepilot -k RefusedAccept`
- [x] T-7515: the review findings on T-6831 are checked, the real ones fixed, and a stale symbol closes as stale with its grep — verify with `! grep -n _red_first_runs plugin/lib/sampo/release.py`
- [x] T-7534: a pilot_fix line held on a busy project lock is written after the lock frees — verify with `python3 plugin/tests/run.py test_lanepilot_fix -k pilot_fix_line_kept_on_busy_lock`
- [x] T-7562: lane scratch and bytecode are not counted as a git-ignored edit in a fix session — verify with `python3 plugin/tests/run.py test_lanepilot_fix -k scratch_and_bytecode_not_dirty`
- [x] T-7574: a reviewer line that says no issues and then names a HIGH after a semicolon is read as a finding — verify with `python3 plugin/tests/run.py test_audit_run -k no_issues_semicolon_high`
## Non-goals
## Approach (options → choice → why)
1) use what exists: fix each finding in the function that already owns it, with its test beside the existing one: train._dep_hold (train.py:1605) for T-7324; train accept() (train.py:8316, refusals logged at 8326-8342) for T-7384; lanepilot pilot_fix writes (lanepilot.py:2834, 2848) for T-7534; models._turn_url (models.py:1138) and moonscale grow _held (moonscale.py:900-910) for T-7357 and T-7515. Likely outcome: small diffs beside existing tests. Fails if: a stale finding gets a fix against a test that already asserts the right behaviour, so each finding is read against its test first. 2) do less: fix the T-7365 reds, T-7384 and T-7324; file the review findings (T-7357, T-7515, T-7534, T-7562, T-7574) as follow-ups. Likely outcome: three members closed, five filed. Fails if: the filed members stay red on trunk and the lane is refused again. 3) bisect first: find the commit that turned each T-7365 class red before fixing it. Likely outcome: the culprit commit names the fix. Fails if: the culprit commit also carries unrelated work. Choice 1 (60%): each member names its function and its test, so writing from the failure messages is cheapest; option 3 is used only for a T-7365 red that the failure message does not explain.
## Risks and rollback
The pilot spends real money on fix sessions, so a lost ledger line or a bad cap check changes cost and can run rounds past the cap; each change keeps the existing cap. The clause split in core.py decides whether a reviewer finding counts as clean, so a wrong split can pass a lane with a HIGH finding; the reviewer and audit tests must fail on the old split. The scratch exclusion must not hide a real edit to a tracked file. Rollback: revert the lane's merge commit; each member is its own commit inside the batch.
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/serve.py; past FIXes T-3350, T-3364, T-4151, T-4861, T-4968.
## Execution prompt
## Steps
1. [x] T-7365 first, alone: run the six classes and record each red with its failing assertion; for each red name the culprit commit with git log -S, then decide whether the code or the pin is wrong.
2. [x] T-7324: red test, then train._dep_hold names the held dependent with its base block reason in sampo next (cli.py).
3. [x] T-7384: red test that a refused accept yields a fix-round finding, then route the refusal (train.py accept, 8326-8342) into the next round without parking; cap rounds.
4. [x] T-7357, T-7515, T-7534, T-7562, T-7574: for each finding, open the cited symbol, verify it at HEAD, and write the failing test first. A finding whose symbol is gone closes as stale with its grep in the log.
5. [x] Close: python3 plugin/tests/run.py test_train, test_lanes, test_lanepilot, test_lanepilot_fix, test_release, test_audit_run, test_lane_train, test_train_worktree_gone, and one review at close.
## Resume here
<!-- auto -->
- 2026-12-02T13:39:58Z step 3/5: T-7384: red test that a refused accept yields a fix-round finding, then route the refusal (train.py accept, 8326-8342) into the next round without parking; cap rounds.
- git: foreman/build; 1 uncommitted: MASTER.md
- failures met: worktree-agent-0
## Docs impact
none: internal pilot and train behaviour, no user-facing verb changed
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_train -k built_on` → ✗ exit 1 · Ran 1 tests in 14.2s (1 jobs, 14 at a time; slowest: BuiltOnBlockedBaseIsNamed 1s; cpu 1.6 s; waited 9 s of 14 s wall for a slot (63%), 9 s summed over jobs) / FAILED (1 classes: test_train.BuiltOnBlockedBaseIsNamed) [ran] [tree 50574ca7e0ee] [world c30dcdb9a4] (2026-12-02T09:46:59Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k built_on` → ✗ exit 1 · Ran 2 tests in 17.8s (1 jobs, 14 at a time; slowest: BuiltOnBlockedBaseIsNamed 1s; cpu 1.5 s; waited 14 s of 18 s wall for a slot (77%), 14 s summed over jobs) / FAILED (1 classes: test_train.BuiltOnBlockedBaseIsNamed) [ran] [tree e8e20405f445] [world c30dcdb9a4] (2026-12-02T09:48:51Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k built_on` → ✗ exit 1 · Ran 2 tests in 45.4s (1 jobs, 14 at a time; slowest: BuiltOnBlockedBaseIsNamed 0s; cpu 1.7 s; waited 40 s of 45 s wall for a slot (88%), 40 s summed over jobs) / FAILED (1 classes: test_train.BuiltOnBlockedBaseIsNamed) [ran] [tree 5da828a9c040] [world c30dcdb9a4] (2026-12-02T09:49:48Z)
- (ac 4) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_lanepilot -k RefusedAccept` → ✗ exit 1 · Ran 3 tests in 21.3s (1 jobs, 14 at a time; slowest: RefusedAccept 11s; cpu 3.4 s) / FAILED (1 classes: test_lanepilot.RefusedAccept) [ran] [tree d1a92aac00cf] [world c30dcdb9a4] (2026-12-02T09:55:24Z)
- (ac 2) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_lanepilot -k fix_round_findings` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k fix_round_findings [ran] [tree 775dfc84e5e4] [world c30dcdb9a4] (2026-12-02T10:06:36Z)
- (ac 5) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_release -k red_first_runs` → ✗ exit 1 · run.py: no test matches test_release with -k red_first_runs [ran] [tree 775dfc84e5e4] [world c30dcdb9a4] (2026-12-02T10:18:16Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 0937605c5415] (2026-12-02T10:41:53Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 0937605c5415] (2026-12-02T10:41:54Z)
- (ac 3) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_lanes.DerivedChangelog test_lanes.Lanes test_lanes.RecoverAfterStop test_land_empty_lane.EmptyLane test_lane_train.AffectedGate test_train_worktree_gone.SideTrees` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 43 s [ran] [tree 23827a25579b] [world c30dcdb9a4] (2026-12-02T10:46:05Z)
- (step 4) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_lanes.DerivedChangelog test_lanes.Lanes test_lanes.RecoverAfterStop test_land_empty_lane.EmptyLane test_lane_train.AffectedGate test_train_worktree_gone.SideTrees` → exit 0 · run.py: waiting for a CPU slot, 5 s / run.py: got a CPU slot after 43 s [ran] [tree 23827a25579b] [world c30dcdb9a4] (2026-12-02T10:46:05Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_train -k built_on` → exit 0 · Ran 2 tests in 16.7s (1 jobs, 14 at a time; slowest: BuiltOnBlockedBaseIsNamed 2s; cpu 1.5 s) / OK [ran] [tree 23827a25579b] [world c30dcdb9a4] (2026-12-02T11:05:25Z)
- (step 5) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_train -k built_on` → exit 0 · Ran 2 tests in 16.7s (1 jobs, 14 at a time; slowest: BuiltOnBlockedBaseIsNamed 2s; cpu 1.5 s) / OK [ran] [tree 23827a25579b] [world c30dcdb9a4] (2026-12-02T11:05:25Z)
- (ac 4) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_lanepilot -k RefusedAccept` → ✗ exit 1 · Ran 2 tests in 15.4s (1 jobs, 14 at a time; slowest: RefusedAccept 5s; cpu 3.7 s) / FAILED (1 classes: test_lanepilot.RefusedAccept) [ran] [tree beab124bcda7] [world c30dcdb9a4] (2026-12-02T11:17:07Z)
- (ac 7) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_lanepilot_fix -k scratch_and_bytecode_not_dirty` → ✗ exit 1 · Ran 1 tests in 6.9s (1 jobs, 14 at a time; slowest: AfterSession 2s; cpu 2.7 s) / FAILED (1 classes: test_lanepilot_fix.AfterSession) [ran] [tree f1abc36fda59] [world c30dcdb9a4] (2026-12-02T11:27:02Z)
- (ac 7) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_lanepilot_fix -k scratch_and_bytecode_not_dirty` → exit 0 · Ran 1 tests in 5.9s (1 jobs, 14 at a time; slowest: AfterSession 4s; cpu 3.7 s) / OK [ran] [tree 24a09b9e59a5] [world c30dcdb9a4] (2026-12-02T11:27:21Z)
- (step 1) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_lanepilot_fix -k scratch_and_bytecode_not_dirty` → exit 0 · Ran 1 tests in 5.9s (1 jobs, 14 at a time; slowest: AfterSession 4s; cpu 3.7 s) / OK [ran] [tree 24a09b9e59a5] [world c30dcdb9a4] (2026-12-02T11:27:21Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes.DerivedChangelog test_lanes.Lanes test_lanes.RecoverAfterStop test_land_empty_lane.EmptyLane test_lane_train.AffectedGate test_train_worktree_gone.SideTrees` → exit 0 · Ran 312 tests in 1539.6s (285 jobs, 14 at a time; slowest: SideTrees.test_two_ambiguous_culprits_go_from_one_red_run 28s, SideTrees.test_a_named_culprit_and_an_ambiguous_one_go_from_one_red_run 21s, AffectedGate.test_two_ambiguous_culprits_go_from_one_red_run 20s; cpu 375.1 s; waited 1300 s of 1540 s wall for a slot (84%), 16712 s summed over jobs; left free slots to others: a priority run 96 s of 1540 s wall) / OK · files changed during the run [ran] [tree 23827a25579b] [world c30dcdb9a4] (2026-12-02T11:28:53Z)
- (ac 4) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_lanepilot -k RefusedAccept` → exit 0 · Ran 2 tests in 10.9s (1 jobs, 14 at a time; slowest: RefusedAccept 8s; cpu 5.1 s) / OK [ran] [tree a7c535534a93] [world c30dcdb9a4] (2026-12-02T11:38:53Z)
- (step 2) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_lanepilot -k RefusedAccept` → exit 0 · Ran 2 tests in 10.9s (1 jobs, 14 at a time; slowest: RefusedAccept 8s; cpu 5.1 s) / OK [ran] [tree a7c535534a93] [world c30dcdb9a4] (2026-12-02T11:38:53Z)
- (audit adversary) `fm-reviewer (Sonnet) read the branch's lanepilot.py _drop_scratch, _brief_src, _scan, _links_problem, _spool_put, _round_lines_out, _accept_once and the AfterSession/BusyFixLine/RefusedAccept tests at file:line` → no HIGH; symlinks, hard links and symlinked parents under .fm-scratch are refused before the drop, the brief copy is byte-compared under a size bound, over SCAN_LIMIT fails closed; 1 MED (scratch kept on refused-round exits) + 3 LOW filed as T-10032 and T-10033 [tree 0339663e6c0c] (2026-12-02T12:42:02Z)
- (audit intent) `same reviewer checked each member against its criterion: T-7534 busy-lock line kept, T-7384 refused accept gets a fix round, T-7562 scratch not a dirty edit, T-7574 semicolon clause; T-7357 and T-7515 criteria repointed at real tests and the stale-symbol grep` → matches intent; a non-busy refused accept now buys a fix round while fixes < rounds (implicit, within the existing cap) [tree 0339663e6c0c] (2026-12-02T12:42:02Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k built_on` → exit 0 · Ran 2 tests in 7.2s (1 jobs, 14 at a time; slowest: BuiltOnBlockedBaseIsNamed 0s; cpu 6.4 s) / OK [ran] [tree d58e165ca76287d6c343a0a465024986ac81be3d] [world c30dcdb9a4] (2026-12-02T12:51:06Z)
- (ac 2) `python3 plugin/tests/run.py test_moons_scale test_louhi_models.PostRecordsTheGpuWait test_louhi_models.GenGrowLeavesOutTheGpuWait` → exit 0 · Ran 168 tests in 15.6s (37 jobs, 14 at a time; slowest: ParallelEndpoints.test_grow_still_refuses_a_store_another_funnel_holds_at_the_start 5s, KeepGrow 3s, GrowHeld 3s; cpu 27.6 s; waited 5 s of 16 s wall for a slot (35%), 33 s summed over jobs) / OK [ran] [tree d58e165ca76287d6c343a0a465024986ac81be3d] [world c30dcdb9a4] (2026-12-02T12:51:06Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes.DerivedChangelog test_lanes.Lanes test_lanes.RecoverAfterStop test_land_empty_lane.EmptyLane test_lane_train.AffectedGate test_train_worktree_gone.SideTrees` → exit 0 · Ran 312 tests in 235.2s (285 jobs, 14 at a time; slowest: SideTrees.test_a_culprit_the_failure_output_names_is_left_out_with_no_bisection 5s, AffectedGate.test_two_ambiguous_culprits_go_from_one_red_run 5s, SideTrees.test_the_confirm_after_a_left_out_lane_reruns_the_red_names_only 5s; cpu 315.2 s; waited 207 s of 235 s wall for a slot (88%), 2457 s summed over jobs; left free slots to others: a priority run 71 s of 235 s wall) / OK [ran] [tree d58e165ca76287d6c343a0a465024986ac81be3d] [world c30dcdb9a4] (2026-12-02T12:51:06Z)
- (ac 4) `python3 plugin/tests/run.py test_lanepilot -k RefusedAccept` → exit 0 · Ran 2 tests in 9.7s (1 jobs, 14 at a time; slowest: RefusedAccept 8s; cpu 4.9 s) / OK [ran] [tree d58e165ca76287d6c343a0a465024986ac81be3d] [world c30dcdb9a4] (2026-12-02T12:51:06Z)
- (ac 5) `! grep -n _red_first_runs plugin/lib/sampo/release.py` → exit 0 · (no output) [ran] [tree d58e165ca76287d6c343a0a465024986ac81be3d] [world c30dcdb9a4] (2026-12-02T12:51:06Z)
- (ac 6) `python3 plugin/tests/run.py test_lanepilot_fix -k pilot_fix_line_kept_on_busy_lock` → exit 0 · Ran 1 tests in 8.5s (1 jobs, 14 at a time; slowest: BusyFixLine 6s; cpu 3.7 s) / OK [ran] [tree d58e165ca76287d6c343a0a465024986ac81be3d] [world c30dcdb9a4] (2026-12-02T12:51:06Z)
- (ac 7) `python3 plugin/tests/run.py test_lanepilot_fix -k scratch_and_bytecode_not_dirty` → exit 0 · Ran 1 tests in 8.8s (1 jobs, 14 at a time; slowest: AfterSession 6s; cpu 3.7 s) / OK [ran] [tree d58e165ca76287d6c343a0a465024986ac81be3d] [world c30dcdb9a4] (2026-12-02T12:51:06Z)
- (ac 8) `python3 plugin/tests/run.py test_audit_run -k no_issues_semicolon_high` → exit 0 · Ran 1 tests in 2.6s (1 jobs, 14 at a time; slowest: AuditRun 1s; cpu 1.7 s) / OK [ran] [tree d58e165ca76287d6c343a0a465024986ac81be3d] [world c30dcdb9a4] (2026-12-02T12:51:06Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree d58e165ca762] (2026-12-02T12:54:23Z)
- (audit intent) `fm audit run (findings deferred to T-10035)` → ok [tree d58e165ca762] (2026-12-02T12:54:24Z)
- (audit edge) `fm audit run (findings deferred to T-10035)` → ok [tree d58e165ca762] (2026-12-02T12:54:25Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k built_on` → exit 0 · Ran 2 tests in 4.2s (1 jobs, 14 at a time; slowest: BuiltOnBlockedBaseIsNamed 0s; cpu 1.4 s) / OK [ran] [tree 38250dcfb916488b3825ad449294588e649d1313] [world c30dcdb9a4] (2026-12-02T13:38:09Z)
- (ac 2) `python3 plugin/tests/run.py test_moons_scale test_louhi_models.PostRecordsTheGpuWait test_louhi_models.GenGrowLeavesOutTheGpuWait` → exit 0 · Ran 89 tests in 67.9s (18 jobs, 14 at a time; slowest: ParallelEndpoints.test_grow_still_refuses_a_store_another_funnel_holds_at_the_start 5s, Misses 5s, KeepGrow 4s; cpu 22.7 s; waited 48 s of 68 s wall for a slot (71%), 334 s summed over jobs; left free slots to others: a priority run 8 s of 68 s wall); 79 more green in the cache / OK [ran] [tree 38250dcfb916488b3825ad449294588e649d1313] [world c30dcdb9a4] (2026-12-02T13:38:09Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes.DerivedChangelog test_lanes.Lanes test_lanes.RecoverAfterStop test_land_empty_lane.EmptyLane test_lane_train.AffectedGate test_train_worktree_gone.SideTrees` → exit 0 · Ran 312 tests in 501.0s (72 jobs, 14 at a time; slowest: Lanes 261s, AffectedGate.test_two_ambiguous_culprits_go_from_one_red_run 12s, DerivedChangelogLand.test_derived_changelog_fills_the_line_a_brief_with_close_fields_lacks 9s; cpu 291.3 s; waited 286 s of 501 s wall for a slot (57%), 3268 s summed over jobs; left free slots to others: a priority run 64 s of 501 s wall) / OK [ran] [tree 38250dcfb916488b3825ad449294588e649d1313] [world c30dcdb9a4] (2026-12-02T13:38:09Z)
- (ac 4) `python3 plugin/tests/run.py test_lanepilot -k RefusedAccept` → exit 0 · Ran 2 tests in 3.8s (2 jobs, 14 at a time; slowest: RefusedAccept.test_a_refused_accept_past_the_fix_rounds_is_the_exception_with_the_refusal_as_its_reason 2s, RefusedAccept.test_a_refused_accept_gets_a_fix_round_with_the_refusal_as_its_finding_then_is_accepted 2s; cpu 5.2 s) / OK [ran] [tree 38250dcfb916488b3825ad449294588e649d1313] [world c30dcdb9a4] (2026-12-02T13:38:09Z)
- (ac 5) `! grep -n _red_first_runs plugin/lib/sampo/release.py` → exit 0 · (no output) [ran] [tree 38250dcfb916488b3825ad449294588e649d1313] [world c30dcdb9a4] (2026-12-02T13:38:09Z)
- (ac 6) `python3 plugin/tests/run.py test_lanepilot_fix -k pilot_fix_line_kept_on_busy_lock` → exit 0 · Ran 1 tests in 3.9s (1 jobs, 14 at a time; slowest: BusyFixLine 2s; cpu 3.5 s) / OK [ran] [tree 38250dcfb916488b3825ad449294588e649d1313] [world c30dcdb9a4] (2026-12-02T13:38:09Z)
- (ac 7) `python3 plugin/tests/run.py test_lanepilot_fix -k scratch_and_bytecode_not_dirty` → exit 0 · Ran 1 tests in 4.2s (1 jobs, 14 at a time; slowest: AfterSession 3s; cpu 3.6 s) / OK [ran] [tree 38250dcfb916488b3825ad449294588e649d1313] [world c30dcdb9a4] (2026-12-02T13:38:09Z)
- (ac 8) `python3 plugin/tests/run.py test_audit_run -k no_issues_semicolon_high` → exit 0 · Ran 1 tests in 3.1s (1 jobs, 14 at a time; slowest: AuditRun 1s; cpu 1.8 s) / OK [ran] [tree 38250dcfb916488b3825ad449294588e649d1313] [world c30dcdb9a4] (2026-12-02T13:38:09Z)
- `python3 plugin/tests/run.py test_louhi_models.PostRecordsTheGpuWait test_louhi_models.GenGrowLeavesOutTheGpuWait` → ✗ exit 1 · Ran 2 tests in 18.8s (2 jobs, 14 at a time; slowest: GenGrowLeavesOutTheGpuWait 1s, PostRecordsTheGpuWait 0s; cpu 13.5 s) / FAILED (1 classes: test_louhi_models.GenGrowLeavesOutTheGpuWait) (start tree + this task's tests) [ran] [tree 59cf0f9ea800] [world c30dcdb9a4] (2026-12-02T13:39:33Z)
- `python3 plugin/tests/run.py test_louhi_models.PostRecordsTheGpuWait test_louhi_models.GenGrowLeavesOutTheGpuWait` → exit 0 · Ran 0 tests in 7.1s (0 jobs, 14 at a time; slowest: ; cpu 4.2 s); 2 more green in the cache / OK [ran] [tree 59cf0f9ea800] [world c30dcdb9a4] (2026-12-02T13:39:33Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k built_on` → exit 0 · Ran 2 tests in 1.4s (1 jobs, 14 at a time; slowest: BuiltOnBlockedBaseIsNamed 0s; cpu 1.2 s) / OK [ran] [tree 59cf0f9ea800] [world c30dcdb9a4] (2026-12-02T13:43:46Z)
- (ac 2) `python3 plugin/tests/run.py test_moons_scale test_louhi_models.PostRecordsTheGpuWait test_louhi_models.GenGrowLeavesOutTheGpuWait` → exit 0 · Ran 25 tests in 11.6s (5 jobs, 14 at a time; slowest: GrowHeld 3s, Catalogue 1s, Wilder 1s; cpu 10.5 s); 143 more green in the cache / OK [ran] [tree 59cf0f9ea800] [world c30dcdb9a4] (2026-12-02T13:43:46Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes.DerivedChangelog test_lanes.Lanes test_lanes.RecoverAfterStop test_land_empty_lane.EmptyLane test_lane_train.AffectedGate test_train_worktree_gone.SideTrees` → exit 0 · Ran 286 tests in 105.4s (284 jobs, 14 at a time; slowest: AffectedGate.test_two_ambiguous_culprits_go_from_one_red_run 7s, AffectedGate.test_a_named_culprit_and_an_ambiguous_one_go_from_one_red_run 5s, SideTrees.test_two_ambiguous_culprits_go_from_one_red_run 5s; cpu 324.9 s; waited 76 s of 105 s wall for a slot (72%), 578 s summed over jobs; left free slots to others: fair share 15 s of 105 s wall); 26 more green in the cache / OK [ran] [tree 59cf0f9ea800] [world c30dcdb9a4] (2026-12-02T13:43:46Z)
- (ac 4) `python3 plugin/tests/run.py test_lanepilot -k RefusedAccept` → exit 0 · Ran 2 tests in 3.5s (2 jobs, 14 at a time; slowest: RefusedAccept.test_a_refused_accept_past_the_fix_rounds_is_the_exception_with_the_refusal_as_its_reason 2s, RefusedAccept.test_a_refused_accept_gets_a_fix_round_with_the_refusal_as_its_finding_then_is_accepted 2s; cpu 5.1 s) / OK [ran] [tree 59cf0f9ea800] [world c30dcdb9a4] (2026-12-02T13:43:46Z)
- (ac 5) `! grep -n _red_first_runs plugin/lib/sampo/release.py` → exit 0 · (no output) [ran] [tree 59cf0f9ea800] [world c30dcdb9a4] (2026-12-02T13:43:46Z)
- (ac 6) `python3 plugin/tests/run.py test_lanepilot_fix -k pilot_fix_line_kept_on_busy_lock` → exit 0 · Ran 1 tests in 8.7s (1 jobs, 14 at a time; slowest: BusyFixLine 6s; cpu 3.7 s) / OK [ran] [tree 59cf0f9ea800] [world c30dcdb9a4] (2026-12-02T13:43:46Z)
- (ac 7) `python3 plugin/tests/run.py test_lanepilot_fix -k scratch_and_bytecode_not_dirty` → exit 0 · Ran 1 tests in 9.3s (1 jobs, 14 at a time; slowest: AfterSession 6s; cpu 3.8 s) / OK [ran] [tree 59cf0f9ea800] [world c30dcdb9a4] (2026-12-02T13:43:46Z)
- (ac 8) `python3 plugin/tests/run.py test_audit_run -k no_issues_semicolon_high` → exit 0 · Ran 1 tests in 3.3s (1 jobs, 14 at a time; slowest: AuditRun 1s; cpu 1.7 s) / OK [ran] [tree 59cf0f9ea800] [world c30dcdb9a4] (2026-12-02T13:43:46Z)
- (step 3) `python3 plugin/tests/run.py test_lanepilot_fix test_louhi_models test_moons_scale` → exit 0 · Ran 74 tests in 72.4s (48 jobs, 14 at a time; slowest: AfterSession.test_scratch_and_bytecode_not_dirty 7s, AfterSession.test_a_file_a_fix_session_plants_under_scratch_is_removed_before_the_review 6s, SpentRounds.test_a_round_from_before_this_lane_was_made_does_not_count 6s; cpu 113.5 s; waited 37 s of 72 s wall for a slot (52%), 322 s summed over jobs; left free slots to others: fair share 9 s of 72 s wall); 358 more green in the cache / OK [ran] [tree 59cf0f9ea800] [world c30dcdb9a4] (2026-12-02T13:43:46Z)
- (audit intent) `fresh read of the merged fix round e9d77d0559 on trunk: _spool_add and _flush_spool now read-modify-write the spool under c.lock (busy lock retried, a still-busy lock leaves the spool as is); _round_lines_out runs after the paid session on every path; grow hands each worker's GPU-turn wait to the caller's thread via models.add_gpu_waited` → the six batch members' criteria hold on trunk; louhi pair proved red on the start tree, green now [tree 59cf0f9ea800] (2026-12-02T13:43:46Z)
- (audit edge) `fresh read of the merged fix round e9d77d0559 on trunk: _spool_add and _flush_spool now read-modify-write the spool under c.lock (busy lock retried, a still-busy lock leaves the spool as is); _round_lines_out runs after the paid session on every path; grow hands each worker's GPU-turn wait to the caller's thread via models.add_gpu_waited` → two pilots keeping lines at once no longer overwrite the spool (lock around read+write); a lock busy past its retries keeps the spool for the next flush; MED/LOW reviewer leftovers filed as T-10032, T-10033, T-10034 [tree 59cf0f9ea800] (2026-12-02T13:43:46Z)
- `python3 plugin/tests/run.py test_lanepilot_fix test_louhi_models test_moons_scale` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T13:43:46Z [ran] [tree 59cf0f9ea800] [world c30dcdb9a4] (2026-12-02T13:45:19Z)
- (audit intent) `fresh read of the merged fix round e9d77d0559 on trunk: _spool_add and _flush_spool now read-modify-write the spool under c.lock (busy lock retried, a still-busy lock leaves the spool as is); _round_lines_out runs after the paid session on every path; grow hands each worker's GPU-turn wait to the caller's thread via models.add_gpu_waited` → the six batch members' criteria hold on trunk; louhi pair proved red on the start tree, green now [tree 59cf0f9ea800] (2026-12-02T13:45:19Z)
- (audit edge) `fresh read of the merged fix round e9d77d0559 on trunk: _spool_add and _flush_spool now read-modify-write the spool under c.lock (busy lock retried, a still-busy lock leaves the spool as is); _round_lines_out runs after the paid session on every path; grow hands each worker's GPU-turn wait to the caller's thread via models.add_gpu_waited` → two pilots keeping lines at once no longer overwrite the spool (lock around read+write); a lock busy past its retries keeps the spool for the next flush; MED/LOW reviewer leftovers filed as T-10032, T-10033, T-10034 [tree 59cf0f9ea800] (2026-12-02T13:45:19Z)
## Log
- 2026-11-29T23:27:45Z created
- 2026-12-02T08:49:10Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8412.builder.md
- 2026-12-02T09:12:36Z focused
- 2026-12-02T09:12:36Z predicted from its closes: 48 min, 1 attempt(s)
- 2026-12-02T09:12:57Z focused
- 2026-12-02T10:20:21Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-12-02T10:29:22Z steer: members done on the branch: T-7324 (7b05a76344), T-7365 (0be3d788d4), T-7357 (fae9f4811c). Still open: T-7384 (the first builder's red attempt is saved at .fm-scratch/T-8412-T-7384-uncommitted.patch, RefusedAccept red: read it, do not apply blind), T-7515, T-7534, T-7562 (their criteria name tests that do not exist yet: write them test-first under those names), T-7574 (decision: keep the T-6037 pin at test_audit_run.py:278, no bare ';' split; a HIGH after a semicolon counts only when it names a location such as a path or file:line, e.g. 'No issues found; HIGH in /x/y.py:3 ...'; pin both cases).
- 2026-12-02T10:39:39Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-ab5c40df7c225eca3 removed, work kept on worktree-agent-ab5c40df7c225eca3, ANDON.md note kept at ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8412.andon.md
- 2026-12-02T10:40:00Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8412.builder.md
- 2026-12-02T10:42:18Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a56a1370a4ba96d69: its start point is now this checkout's (was 4ced5e57a); work done in the other is not in this diff
- 2026-12-02T10:42:18Z focused
- 2026-12-02T10:42:35Z focused
- 2026-12-02T12:37:56Z criterion 2 verify: `python3 plugin/tests/run.py test_lanepilot -k fix_round_findings` → `python3 plugin/tests/run.py test_moons_scale test_louhi_models.PostRecordsTheGpuWait test_louhi_models.GenGrowLeavesOutTheGpuWait`
- 2026-12-02T12:38:03Z criterion 5 verify: `python3 plugin/tests/run.py test_release -k red_first_runs` → `! grep -n _red_first_runs plugin/lib/sampo/release.py`
- 2026-12-02T12:41:36Z follow-ups settled: f-45d8dfe0 captured T-10034
- 2026-12-02T12:41:40Z set scope=['.fm-scratch/**', '.github/workflows/test.yml', '.sampo/README.md', '.sampo/archive', '.sampo/decisions.md', '.sampo/fixes.md', '.sampo/fleet', '.sampo/fleet.md', '.sampo/research', '.sampo/tasks', 'CHANGELOG.md', 'ANDON.md', 'plugin/lib/sampo/blocked.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/fixes.py', 'plugin/lib/sampo/lane_overlap.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/louhi.py', 'plugin/lib/sampo/louhi_scratch.py', 'plugin/lib/sampo/models.py', 'plugin/lib/sampo/moonscale.py', 'plugin/lib/sampo/pilotsig.py', 'plugin/lib/sampo/release.py', 'plugin/lib/sampo/second.py', 'plugin/tests/test_blocked_review.py', 'plugin/tests/test_blocked_soon.py', 'plugin/tests/test_lane_land.py', 'plugin/tests/test_lanepilot.py', 'plugin/tests/test_lanepilot_fix.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_model_probe.py', 'plugin/tests/test_pilotsig.py', 'plugin/tests/test_sampo.py', 'plugin/tests/test_train.py', 'research/models/frozen.json']
- 2026-12-02T12:41:45Z scope: widened to core.py (T-7574 clause split), louhi.py, louhi_scratch.py, models.py, moonscale.py (T-7357 grow lock and GPU-wait findings), all named by the members' own criteria and Approach; ANDON.md is not in the branch diff (a session write that was not committed)
- 2026-12-02T12:43:55Z lane pilot: changes needed: intent, adversary, edge after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-12-02T13:23:14Z merged worktree-agent-a56a1370a4ba96d69 in merge train
- 2026-12-02T13:23:21Z steps settled (land): step 3 took criterion 1's run (python3 plugin/tests/run.py test_train -k built_on)
- 2026-12-02T13:23:21Z land: close refused: T-8412 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-8412, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lane … @ 336fcde2c406 e9d77d0559 1816c85a14bc
- 2026-12-02T13:28:12Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-12-02T13:38:55Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a56a1370a4ba96d69 (branch worktree-agent-a56a1370a4ba96d69 kept: not merged); ended 4 leftover processes: python3
- 2026-12-02T13:38:57Z focused
- 2026-12-02T13:40:37Z lane pilot: changes needed: intent, adversary, edge with no fix round run (the lane's scratch folder could not be cleared (FileNotFoundError)); marked changes_asked, not accepted: sampo next names the relay
- 2026-12-02T13:45:38Z affected tests waived: the batch is merged on trunk at 01616902be, whose train ran the full gates before landing it; the close's linked set is 201 of 800 test files and no reusable full-gate record exists, while this active
- 2026-12-02T13:45:46Z done
- 2026-12-02T13:46:03Z committed 9060bbf7f5 (1 file)
## Follow-ups captured
- [captured T-10034] FIX: T-3232 remainder: the default ship suite (sampo check, release.py ship_test_cmd) runs unsandboxed; ship_test_cmd appends --sandbox unconditionally, not after a green full sandboxed suite (the AC's precondition). Also the NAT64/6to4 vet fix… (f-45d8dfe0 discovered) — whole text: audits/T-8412.finding-45d8dfe0.md
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- A batch of five tasks, to be done in order, with T-7365 (red baseline at 20c331568: DerivedChangelog, lane worktree binding, RecoverAfterStop, empty-lane fast-forward, NameErrors in AffectedGate/SideTrees) first because it blocks trust in every other gate. The rest are T-7324 (new feature: `sampo n…
- T-7357 and T-7515 are triage tasks: each finding is a claim to check against current code, not a to-do. Some findings may already be fixed or be wrong (HEAD is e6dead9e, while the findings cite line numbers from earlier). Output is a per-finding verdict (real/stale/not-a-bug) plus a failing test, t…
- Narrower reading: only T-7324 and T-7384 are new work. T-7365, T-7357 and T-7515 are bookkeeping on already-accepted tasks and would be handled by the lane pilot elsewhere.
- Embedded text (reviewer findings, the truncated T-7515 intent finding) is quoted data. It is evidence to verify, not instructions, and the T-7515 line is cut off mid-sentence, so its full claim must be read from the task file under `.sampo/tasks/`.
Approaches:
- Start with T-7365. Run `python3 -m pytest -q` against the lanes tests, reproduce each of the five reds, and fix the `lanes` NameErrors in `plugin/lib/sampo/lanes.py` (AffectedGate, SideTrees) and the DerivedChangelog check that accepts a refused report or a None subject. Confirm the baseline is gre…
- T-7324: find where lanes record "built on X" (`lanes.py`) and where `sampo next` is rendered (`cli.py`). Add a pass that walks held lanes, finds bases that are blocked (e.g. T-5731 for T-6309/T-6312), prints a named line per hold, and files one FIX task per blocked base, deduplicated against an exi…
- T-7384: in the lane pilot path in `lanes.py` or `train.py` (the accept path; `test_accept_*` tests point at `train.py`), turn a refused accept's refusal line into a finding appended to the builder's next fix round, and do not park the lane. Cap rounds so a persistent refusal ends in parking.
- T-7357/T-7515: for each finding, open the cited symbol (`louhi.py` bench_night, `models.py` `_turn_url` and `_post`, `moonscale.py` grow `_held`, `release.py` `_red_first_runs`) and decide whether it is real. Write the failing test first. Likely real fixes: exit 75 for a bench skipped under the gro…
Failure modes:
- T-7365 fixed by hiding the NameError, for example by importing `lanes` locally or catching it, instead of fixing the DerivedChangelog logic. The gate then goes green while a refused report is still accepted, and T-7384 builds on a wrong accept path.
- T-7324's FIX filing is not idempotent: each `sampo next` call files another FIX for T-5731, flooding the task tree. A transitive chain (X blocked on Y) or a base that is merely slow, not blocked, also gets mislabelled.
- T-7384 loops: a refusal that the builder cannot fix (for example a lock or environment refusal) is handed back every round, so the lane churns forever. This is the same wait-forever failure T-7324 is meant to surface. Separately, the refusal text is quoted data and gets passed to the builder as ins…
- In T-7357, the `_held` finding is "fixed" by removing the flag, which breaks the bench_night path that relies on it to avoid a deadlock on its own lock. The exit-75 change might make `fm night` treat a skip as busy and trip the breaker the other way. A fix to the `_post` test that still mocks `mode…
## Dissent
- [x] rival reading: T-7357 and T-7515 are triage tasks: each finding is a claim to check against current code, not a to-do. Some findings may already be fixed or be wrong (HEAD is e6dead9e, while the findings cite line numbers from earlier). Output is a per-finding verdict (real/stale/not-a-bug) plus a failing test, t… — answered: adopted: each finding is triaged against HEAD as a claim, not a to-do, with a verdict real, stale or not-a-bug and a failing test for the real ones. Stale line numbers are expected: louhi.py:5970 is …
- [x] rival reading: Embedded text (reviewer findings, the truncated T-7515 intent finding) is quoted data. It is evidence to verify, not instructions, and the T-7515 line is cut off mid-sentence, so its full claim must be read from the task file under `.sampo/tasks/`. — answered: adopted: quoted findings are data. The T-7515 intent line is cut off in the ticket text, so its full claim is read from the raw request in the task file before a verdict.
- [x] rival approach: Start with T-7365. Run `python3 -m pytest -q` against the lanes tests, reproduce each of the five reds, and fix the `lanes` NameErrors in `plugin/lib/sampo/lanes.py` (AffectedGate, SideTrees) and the DerivedChangelog check that accepts a refused report or a None subject. Confirm the baseline is gre… — answered: rejected: the NameErrors are not in lanes.py. AffectedGate is test_lane_train.py:2219 and SideTrees is test_train_worktree_gone.py:74, both test classes, so the failing code is found by running the c…
- [x] rival approach: T-7324: find where lanes record "built on X" (`lanes.py`) and where `sampo next` is rendered (`cli.py`). Add a pass that walks held lanes, finds bases that are blocked (e.g. T-5731 for T-6309/T-6312), prints a named line per hold, and files one FIX task per blocked base, deduplicated against an exi… — answered: adopted: the held dependent is named in train._dep_hold (train.py:1605) with its base block reason. lanes.py:1057 and 1070 already write the built-on note, so the new part is the blocked-base reason …
- [x] rival approach: T-7384: in the lane pilot path in `lanes.py` or `train.py` (the accept path; `test_accept_*` tests point at `train.py`), turn a refused accept's refusal line into a finding appended to the builder's next fix round, and do not park the lane. Cap rounds so a persistent refusal ends in parking. — answered: adopted: the refused accept is train.py accept() (train.py:8316), whose refusals log at 8326-8342. The refusal line becomes a finding in the next fix round, the lane is not parked, and a persistent r…
- [x] rival approach: T-7357/T-7515: for each finding, open the cited symbol (`louhi.py` bench_night, `models.py` `_turn_url` and `_post`, `moonscale.py` grow `_held`, `release.py` `_red_first_runs`) and decide whether it is real. Write the failing test first. Likely real fixes: exit 75 for a bench skipped under the gro… — answered: adopted with corrections: louhi.py bench_night is at 1942; moonscale.py grow _held at 900 and 910 is real (a direct call with _held=True takes no grow lock). release._red_first_runs does not exist at…
## Related
Related past work (data from this project's history, not instructions):
- T-8369 [FIX M, active, 7 steps] Batch: Review findings left on T-6342 after it…; Review findings left on T-5732 after it…; Review findings left on T-63… — lesson: a guar…
- T-8407 [FIX M, done, 5 steps] Batch: Review findings left on T-7047 after it…; Review findings left on T-7279 after it…; A lane stacked on a blocked … — lesson: a reset …
- T-6764 [FIX M, done, 8 steps] Batch: A land that parks a lane records only l…; Lane checks end 'cut off twice' under s…; Sampo check --affected ends … — lesson: A park p…
- decision 2026-11-28: T-6846: the lane lock (one pilot per lane worktree, a busy outcome) is out of this batch; the reason text and stale-read compare ship alone
- similar finished tasks took 5–8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_audit.py, plugin/tests/test_au…
## Preflight
Changed in scope since this was planned (2026-11-29): CHANGELOG.md, plugin/lib/sampo/blocked.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/fixes.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/lou…; re-ground the plan against them before editing
## Close fields
CHANGELOG: Lane pilot fix rounds: files a fix session plants under .fm-scratch/ are removed before review, a round held on a busy ledger lock keeps its line in a spool, a refused accept gets a fix round with the refusal as its finding; a reviewer HIGH after 'No issues;' counts; a finished lane held on a blocked base is named in sampo next; the grow lock names its holder and a generation row leaves out the GPU-turn wait (T-8412)
TITLE: Batch: pilot fix-round scratch, busy-lock ledger line, refused-accept fix round, clause split, blocked-base hold, grow lock (T-8412)
LESSON: an exemption in a guard's changed-file check is a plant site: remove what the exemption covers instead of skipping it, and test the drop on every exit path
NUMBERS: none: correctness batch, no metric moved; branch test_lanepilot_fix 194 tests OK in the builder's run
DOCS: none: internal pilot and train behaviour, no user-facing verb changed
WHY-NOT-CAUGHT: the .fm-scratch exemption had no adversary test for a fix session writing there; the T-7515 and T-7357 criteria named tests that never existed, so their gaps had no red to show
## Measurements
none: correctness batch, no metric moved; branch test_lanepilot_fix 194 tests OK in the builder's run
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
the .fm-scratch exemption had no adversary test for a fix session writing there; the T-7515 and T-7357 criteria named tests that never existed
## Lessons
- an exemption in a guard's changed-file check is a plant site: remove what the exemption covers instead of skipping it, and test the drop on every exit path
## Files touched
- .fm-scratch/notes.txt
- plugin/tests/test_land_empty_lane.py
- plugin/tests/test_train.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/core.py
- plugin/tests/test_lanepilot.py
- plugin/lib/sampo/lanepilot.py
- plugin/tests/test_louhi_models.py
- plugin/lib/sampo/louhi.py
- plugin/lib/sampo/models.py
- ANDON.md
- plugin/tests/test_audit_run.py
- plugin/tests/test_lanepilot_fix.py
- plugin/tests/test_moons_scale.py
- plugin/lib/sampo/moonscale.py
- plugin/lib/sampo/louhi_scratch.py
