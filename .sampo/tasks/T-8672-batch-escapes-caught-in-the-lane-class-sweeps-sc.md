---
id: T-8672
type: FIX
tier: L
status: blocked
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/workflowlint.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot_fix.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cli.py, plugin/tests/test_verify_check.py, plugin/tests/test_close_affected.py, plugin/tests/test_lanes.py, plugin/tests/test_lanepilot.py, plugin/tests/test_shape.py, plugin/tests/test_contract.py]
depends_on: []
source: user
created: 2026-11-30T06:40:26Z
updated: 2026-12-01T15:47:10Z
asked: derived
batch: [T-8636, T-8612, T-8637, T-8638, T-8665, T-8667]
planned_by: run-plan
rival_at: 2026-11-30T08:33:15Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_defect_classes, python3 -m unittest plugin.tests.test_lanepilot_trigger]
lane: ~/.claude/foreman.lanes/T-8672
lane_branch: foreman/T-8672
base: 84d5d47c3815a5c23dd7c37aa322df69c44d46b6
base_tree: f4ad622ef4893269e8a0347bb036ecaec9f31315
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-30T09:39:00Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/workflowlint.py]
lane_started: 2026-11-30T09:39:03Z
builder_model: haiku
recoveries: [run_unfinished@2026-11-30T10:39:06Z]
run_kept: ~/.claude/foreman.lanes/T-8672
paused_tree: dfb7bdbe0e5f4f60cb90de352af152ae2bb9146e
inferred_deps: [T-3105, T-3739, T-5796, T-6710, T-6722]
inferred_why: T-3105: named in its request; T-3739: named in its request; T-5796: named in its request; T-6710: named in its request; T-6722: named in its request
parked_tip: 9652d5352f5aacc799c3ba7e214acdaba69add42
parked_for: T-9557
---
# Batch: escapes caught in the lane: class sweeps, scanner registry, drift lints
## Raw request
> T-8636: FIX: Fix rounds sweep the class: each round lists the sibling and caller sites it checked, so round 2 does not find the same kind of defect next door
>   17,344 findings in round 2 or later over 280 tasks: edge 3,301, docs/CHANGELOG 2,964, security 1,343, unswept siblings or callers 921, untested claims 740, re-implemented helpers 443; 723 of 955 fix rounds were followed by another changes_asked.
>   Cause: the fixer brief (lanepilot.py fix prompt) lists the findings only; nothing asks for the callers (sampo graph blast / sampo sym) or same-shape sites, nor checks the report names them.
>   Fix: the fix brief carries the blast set of each finding's file and the grep of the finding's pattern; the fixer's report must list each site checked with keep or fix; the pilot refuses a fix report with no sweep list; docs/CHANGELOG lines are drafted mechanically before round 1.
>   Overlaps: T-6843 T-8379 T-8420 T-7544 T-8427.
> CONTEXT: The user asked on 2026-11-29: "And not just failures, but everything, why things took so long, weren't caught, or done quicker, and for cheaper, etc." Mined: the ledger since 2026-11-22 for time (where task hours go), cost (every recorded USD row), escapes (defects a later task found) and rework (repeat rounds, refusals, edits after start). Classes already covered by open tasks got data notes there; the items below are the classes no open task covers. Fix the class, not the instance.
> DONE-WHEN: a fix brief names the callers and same-shape sites, and a fix report without a sweep list is sent back without a paid re-review :: python3 plugin/tests/run.py test_lanepilot_fix
> T-8612: FIX: Verify commands are checked when the brief is written: a selector that collects no test is refused then, not at close
>   "-k" matching no test about 175+ events (train.py:7691, core.py:3376); "nothing to check yet" 243 (fixed by T-6023, T-7910, T-7044 and T-8380; stale briefs T-3105 and T-3739 remain); "linked tests too many" 99 (cli.py:2682, _close_limit cli.py:2590-2605 refuses a hand close instead of deferring it).
>   Fix: a collect-only run at task new and plan time; rewrite the stale briefs; past the link limit a hand close defers to the train instead of refusing.
>   Overlaps: T-7425 T-8419 T-3645 T-8440.
> CONTEXT: The user asked on 2026-11-29: "Can all coand failures, agent failures, review failures, be entirely mined in detail and have batch task fixes so stuff like them stops happening, but not 1-1, just genuinely all issues." Mined: the ledger since 2026-11-22 (23,386 lens findings, 4,713 tripwire flags, every command, agent and review failure event), grouped by root cause. Each item below is one class: fix the class, not the instance, and fold the overlapping tasks it names into it.
> DONE-WHEN: task new with a -k that matches nothing is refused and names the nearest tests :: python3 plugin/tests/run.py test_verify_check
> T-8637: FIX: Lane lifecycle times environment test matrix: remade, stacked, parked, beside a ship, restart with queued closes, on tmpfs and ext4, with odd PATH shapes
>   Escapes a later task found: lane lifecycle paths 6 (remade, stacked, parked, beside a ship), restart/execv with queued closes 4, tmpfs vs ext4 and PATH-shape differences; about 208 of 307 WHY-NOT-CAUGHT lines say no test covered the case.
>   Cause: lane tests build one fresh lane on one filesystem; lanes.py:10527 _reexec_if_code_changed has no test with closes queued.
>   Fix: one parametrised fixture that drives a lane through each lifecycle state, crossed with a tmpfs and an ext4 scratch dir and a minimal PATH; a test that re-execs with closes queued and checks none is lost.
>   Overlaps: T-6710 T-5796.
> CONTEXT: The user asked on 2026-11-29: "And not just failures, but everything, why things took so long, weren't caught, or done quicker, and for cheaper, etc." Mined: the ledger since 2026-11-22 for time (where task hours go), cost (every recorded USD row), escapes (defects a later task found) and rework (repeat rounds, refusals, edits after start). Classes already covered by open tasks got data notes there; the items below are the classes no open task covers. Fix the class, not the instance.
> DONE-WHEN: the matrix runs every lifecycle state on both filesystems and the re-exec with queued closes keeps them all :: python3 plugin/tests/run.py test_lanes test_train
> T-8638: FIX: Drift lints: hand lists checked against the code they mirror, builder contract text against the constant the pilot reads, and tests whose only path is a mock
>   REPO_SHAPE (core.py:8865) and LIVE_SCANS (train.py:7662) miss 73 whole-tree scanners, so 95 lane_train_red, 43 trunk_red_shape and 100 postmerge_inherited reds surfaced only after merge; fm-builder.md:80's WHY-NOT-CAUGHT wording drifted from the field the pilot parses; 28 tasks shipped tests whose only path to the behaviour was a mock.
>   Cause: the lists and the contract text are hand-kept with no check; no lint flags a test that asserts only on a mock it set up.
>   Fix: one lint module that derives the whole-tree scanner set from the tests (a class that walks the repo) and fails when REPO_SHAPE or LIVE_SCANS miss one; a check that every field the pilot parses appears verbatim in fm-builder.md and brief.md; a mock-only lint for new tests in a lane diff.
>   Overlaps: T-5796 T-6869 T-7403 T-8612.
> CONTEXT: The user asked on 2026-11-29: "And not just failures, but everything, why things took so long, weren't caught, or done quicker, and for cheaper, etc." Mined: the ledger since 2026-11-22 for time (where task hours go), cost (every recorded USD row), escapes (defects a later task found) and rework (repeat rounds, refusals, edits after start). Classes already covered by open tasks got data notes there; the items below are the classes no open task covers. Fix the class, not the instance.
> DONE-WHEN: removing a scanner from REPO_SHAPE, renaming a contract field, or adding a mock-only test each turns the lint red :: python3 plugin/tests/run.py test_shape test_contract
> T-8665: FEATURE: Whole-tree scanners register themselves; REPO_SHAPE and LIVE_SCANS are generated from the registry and a lane's gate runs the ones its diff touches
>   95 lane_train_red + 43 trunk_red_shape + 100 postmerge_inherited came from whole-tree classes (test_fast_equiv, test_rename_aliases, test_run, test_docs, test_map_room) that ran only after merge; 73 whole-tree scanners are missing from the hand lists.
>   Cause: REPO_SHAPE (core.py:8865) and LIVE_SCANS (train.py:7791, 7662) are hand lists, so a new scanner is invisible to the lane gate until someone adds it.
>   Fix: a marker on each whole-tree test class registers it with the paths or globs it scans; both lists are built from the registry; a test fails when a class walks the tree without the marker; the lane gate runs every registered scanner whose globs its diff touches.
>   Overlaps: T-8638 (drift lints), T-5996 (in T-6808), T-7901 (in T-8440), T-8455.
>   DONE-WHEN: an unregistered whole-tree class fails the registry test and a lane touching docs/ runs test_docs in its own gate :: python3 plugin/tests/run.py test_accept_shape test_train
> CONTEXT: The user asked on 2026-11-30: "And not just small fixes, some but not all, huge batch tasks, etc. Completed quickly, etc. How you can reduce turns, tokens, cost, etc. On yourself and subagents as well, while massively improving quality, etc." This steers brainstorm T-8623 (ideas: research/brainstorm-20261130-001228/ideas.md). The items below are the gaps no open task covers, grounded in the 8-day ledger and transcript mines (2026-11-22 to 11-29). Each joins one of four batches (lead and subagent economy, review and close, lifecycle, escapes caught in the lane) built in parallel lanes and landed in one train. Fix the class, not the instance.
> T-8667: FEATURE: Builder reports carry the edge cases checked and the siblings swept, against a class line in the brief
>   17,344 round-2+ findings over 280 tasks: edge 3,301, unswept siblings and callers 921, untested claims 740; about 208 of 307 WHY-NOT-CAUGHT lines say no test covered the case.
>   Cause: a brief names the instance, not the class; the builder report has no place for the edges it tried or the siblings it checked, so reviewers find them one round at a time.
>   Fix: a FIX or SECURITY brief carries a class: line (the predicate every sibling satisfies, e.g. every caller of X that passes a path); the builder report returns "edge: case -> test" and "sibling: path:line -> fixed | not affected" lines; the pilot refuses a FIX report without them and hands them to round 1 so it reviews the sweep, not only the diff.
>   Overlaps: T-8636 (fix rounds sweep the class), T-5618 (in T-6814), T-4250 (in T-6722).
>   DONE-WHEN: a FIX report without edge and sibling lines is refused at the builder's return :: python3 plugin/tests/run.py test_lanepilot
> CONTEXT: The user asked on 2026-11-30: "And not just small fixes, some but not all, huge batch tasks, etc. Completed quickly, etc. How you can reduce turns, tokens, cost, etc. On yourself and subagents as well, while massively improving quality, etc." This steers brainstorm T-8623 (ideas: research/brainstorm-20261130-001228/ideas.md). The items below are the gaps no open task covers, grounded in the 8-day ledger and transcript mines (2026-11-22 to 11-29). Each joins one of four batches (lead and subagent economy, review and close, lifecycle, escapes caught in the lane) built in parallel lanes and landed in one train. Fix the class, not the instance.
## Interpretation
Reading 1: do T-8636, T-8612, T-8637, T-8638, T-8665, T-8667 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8672. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-8636: a fix brief names the callers and same-shape sites, and a fix report without a sweep list is sent back without a paid re-review — verify with `python3 plugin/tests/run.py test_lanepilot_fix`
- [ ] T-8612: task new with a -k that matches nothing is refused and names the nearest tests — verify with `python3 plugin/tests/run.py test_verify_check`
- [ ] T-8637: the matrix runs every lifecycle state on both filesystems and the re-exec with queued closes keeps them all — verify with `python3 plugin/tests/run.py test_lanes test_train`
- [ ] T-8638: removing a scanner from REPO_SHAPE, renaming a contract field, or adding a mock-only test each turns the lint red — verify with `python3 plugin/tests/run.py test_shape test_contract`
- [ ] T-8665: an unregistered whole-tree class fails the registry test and a lane touching docs/ runs test_docs in its own gate — verify with `python3 plugin/tests/run.py test_accept_shape test_train`
- [ ] T-8667: a FIX report without edge and sibling lines is refused at the builder's return — verify with `python3 plugin/tests/run.py test_lanepilot`
## Non-goals
## Approach (options → choice → why)
1. use what exists: the fix prompt in lanepilot.py, plus sampo graph blast and sampo sym to list callers and same-shape sites; fails if blast output omits the callers of a finding's file. 2. do less: add the sweep list to the fix brief only, with no mechanical CHANGELOG drafting; likely outcome: the 2,964 docs/CHANGELOG findings still take a second round. 3. one gate for every class: the fix brief, the pilot refusal and a generated registry in one change; fails if one gate blocks every fix report and stalls the lane. Choice 1 (60%): the blast and sym tools already exist, so the brief change is small, and the do-less option leaves the largest finding class open.
## Risks and rollback
If the pilot refusal is wrong it sends good fix reports back and costs a re-round; undo by removing the refusal check in the fix-report path. If the generated REPO_SHAPE and LIVE_SCANS lists break a scanner, restore the hand-written lists from git. No stored data changes, so both undo cleanly.
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/tests/test_hooks.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py; past FIXes T-5906, T-5907, T-6332, T-6441, T-6548.
## Execution prompt
## Steps
1. [x] T-8636: Fix rounds sweep the class: each round lists the sibling and caller sites it checked, so…
2. [x] T-8612: Verify commands are checked when the brief is written: a selector that collects no test…
3. [ ] T-8637: Lane lifecycle times environment test matrix: remade, stacked, parked, beside a ship,…  <- CURRENT
4. [ ] T-8638: Drift lints: hand lists checked against the code they mirror, builder contract text…
5. [ ] T-8665: Whole-tree scanners register themselves; REPO_SHAPE and LIVE_SCANS are generated from…
6. [x] T-8667: Builder reports carry the edge cases checked and the siblings swept, against a class…
## Resume here
<!-- auto -->
- 2026-11-30T10:49:00Z step 3/6: T-8637: Lane lifecycle times environment test matrix: remade, stacked, parked, beside a ship,…
- git: foreman/T-8672; 8 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_close_affected.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py, plugin/tests/test_lanes.py, plugin/tests/test_verify_check.py
- touched since last checkpoint: plugin/tests/test_lanes.py, plugin/tests/test_lanepilot_fix.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot.py
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanepilot_fix` → exit 0 · Ran 0 tests in 9.8s (0 jobs, 16 at a time; slowest: ; cpu 9.4 s); 170 more green in the cache / OK [ran] [tree 335ee043e5a5] [world c30dcdb9a4] (2026-11-30T09:48:00Z)
- (ac 2) `timeout 600 python3 plugin/tests/run.py test_verify_check 2>&1 | tail -25` → exit 0 · Ran 7 tests in 13.7s (1 jobs, 16 at a time; slowest: VerifyCheck 3s; cpu 13.3 s) / OK [ran] [tree 851c92f4c6bf] [world c30dcdb9a4] (2026-11-30T09:49:59Z)
- (step 2) `timeout 600 python3 plugin/tests/run.py test_verify_check 2>&1 | tail -25` → exit 0 · Ran 7 tests in 13.7s (1 jobs, 16 at a time; slowest: VerifyCheck 3s; cpu 13.3 s) / OK [ran] [tree 851c92f4c6bf] [world c30dcdb9a4] (2026-11-30T09:49:59Z)
- (step 2) `python3 plugin/tests/run.py test_verify_check` → exit 0 · Ran 0 tests in 6.4s (0 jobs, 16 at a time; slowest: ; cpu 5.9 s); 7 more green in the cache / OK [ran] [tree 78857ac0ff72] [world c30dcdb9a4] (2026-11-30T09:52:32Z)
- (step 6) `python3 plugin/tests/run.py test_lanepilot` → ✗ exit 1 · Ran 545 tests in 364.7s (413 jobs, 16 at a time; slowest: LocalReviewParity 14s, LastLineReaders 8s, Busy 8s; cpu 484.7 s; waited 328 s of 365 s wall … FAILED (6 classes: test_lanepilot.PycacheNotPlanted.test_a_symlinked_pycache_is_unlinked_and_its_target_never_touched, test_lanepilot.PycacheNotPlanted.test_bytecode_the_session_writes_never_refuses_the_round, test_lanepilot.PycacheNotPlanted.test_a_tracked_pycache_file_is_the_lanes_own_and_stays, test_lanepilot.ScratchRepoNotPlanted.test_nested_repos_already_under_scratch_are_deleted_before_the_session, test_lanepilot.ExceptionLines, +1 more) [ran] [tree 60607b3c2a1a] [world c30dcdb9a4] (2026-11-30T10:55:41Z)
- (step 3) `python3 plugin/tests/run.py test_lanes test_train` → ✗ exit 1 · Ran 1347 tests in 1121.1s (850 jobs, 16 at a time; slowest: PipelineLanesTrainFirst 260s, LeftoverKnownRed 56s, TrunkMoves 32s; cpu 1166.7 s; waited 858 s of 1121 s wall for a slot (77%), 12058 s summed over jobs; left free slots to others: a priority run 221 s, fair share 1 s of 1121 s wall); 105 more green in the cache; joined 2 classes from a run beside this one (test_land_empty_lane.LanelessDone, test_pulse.Pulse: 4 of this run's tests) / FAILED (2 classes: test_train.ExcuseSitesKnownRed, test_lanes.BriefOversizeRefused) [ran] [tree dfb7bdbe0e5f] [world c30dcdb9a4] (2026-11-30T10:59:12Z)
- (step 6) `python3 plugin/tests/run.py test_lanepilot` → exit 0 · Ran 429 tests in 235.5s (334 jobs, 16 at a time; slowest: LastLineReaders.test_every_last_line_reader_is_named_with_its_proof 6s, Exhausted 5s, EffortByStep 4s; cpu 423.9 s; waited 201 s of 236 s wall for a slot (85%), 2701 s summed over jobs; left free slots to others: a priority run 46 s of 236 s wall); 116 more green in the cache / OK [ran] [tree dfb7bdbe0e5f] [world c30dcdb9a4] (2026-11-30T11:04:04Z)
## Log
- 2026-11-30T06:40:26Z created
- 2026-11-30T08:31:00Z planning pass: wrote approach, risks from one model call
- 2026-11-30T09:38:41Z planning pass: wrote dissent from one model call
- 2026-11-30T09:38:55Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/workflowlint.py
- 2026-11-30T09:38:58Z lane: ~/.claude/foreman.lanes/T-8672 on foreman/T-8672
- 2026-11-30T09:39:00Z focused
- 2026-11-30T09:39:00Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-30T09:39:11Z focused
- 2026-11-30T09:43:28Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/workflowlint.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_lanepilot_fix.py']
- 2026-11-30T09:43:30Z scope widened: lanepilot.py and test_lanepilot_fix.py hold the T-8636 sweep (fix brief sites, SWEEP: check before the re-review); the batch's other members touch the tests named in their DONE-WHEN
- 2026-11-30T09:49:39Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/workflowlint.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_lanepilot_fix.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_verify_check.py']
- 2026-11-30T09:49:39Z scope widened: core.py, cli.py and test_verify_check.py hold T-8612 (the -k selector refusal at task new and plan; verify-check tests)
- 2026-11-30T09:50:37Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/workflowlint.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_lanepilot_fix.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_verify_check.py', 'plugin/tests/test_close_affected.py']
- 2026-11-30T09:50:38Z scope widened: test_close_affected.py holds the T-8612 hand-close deferral (the refusal test now covers the no-runner case)
- 2026-11-30T10:11:14Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/workflowlint.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_lanepilot_fix.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_verify_check.py', 'plugin/tests/test_close_affected.py', 'plugin/tests/test_lanes.py']
- 2026-11-30T10:11:15Z scope: test_lanes.py: merged foreman/build (T-8742 fix) into the lane; both sides appended test classes, kept both
- 2026-11-30T10:30:21Z test_lanes.AffectedFirstRunnerToken.test_a_quoted_placeholder_never_reads_the_words_after_it: writes tests/mark.txt without making tests/ (its own repo), so it errored on trunk; added the makedirs line (test-only)
- 2026-11-30T10:47:14Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/workflowlint.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_lanepilot_fix.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_verify_check.py', 'plugin/tests/test_close_affected.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_lanepilot.py', 'plugin/tests/test_shape.py', 'plugin/tests/test_contract.py']
- 2026-11-30T10:51:09Z blocked: Steps 4 (T-8638) and 5 (T-8665) not built: the whole-tree scanner registry and its gate-by-glob change are too large and perf-risky for this run; 73 scanners unclassified. Steps 1-3 and 6 done with evidence. See decision on T-8672.
- 2026-11-30T10:57:04Z focused
- 2026-11-30T11:04:13Z blocked: Steps 4 (T-8638) and 5 (T-8665) not built: the whole-tree scanner registry and gate-by-glob change are too large and perf-risky for this run (73 scanners unclassified). Step 3 is red only on two trunk reds outside this diff: test_lanes.BriefOversizeRefused (T-8771) and test_train.ExcuseSitesKnownRed (cli.py _no_target_smoke, T-7044); its matrix classes pass. Steps 1, 2 and 6 green with evidence.
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **T-8636 is the task; the other two are batch context.** Change the fix-round prompt in `lanepilot.py` so each fix brief carries, per finding, the `sampo graph blast` set of the finding's file and a grep of the finding's shape. The fixer's report must list every site checked as `keep` or `fix`. The…
- **The fourth clause is part of the same work.** It says docs/CHANGELOG lines are drafted mechanically before round 1. That would be a pre-round-1 step, probably in the lane/train close path in `lanes.py` or `train.py`, aimed at the 2,964 docs/CHANGELOG repeat findings. The DONE-WHEN line does not t…
- **The three tasks are one batch to deliver together.** That means T-8636 plus T-8612 (a collect-only `-k` check at `task new` and plan time, and deferring past `_close_limit` at `cli.py:2590-2605`) plus T-8637 (a lifecycle × filesystem × PATH fixture, and a `_reexec_if_code_changed` test at `lanes.…
- **A narrower reading is prompt text only.** Add "check callers and siblings" wording to the fix prompt, with no enforcement. The phrase "refuses a fix report" rules this out.
Approaches:
- **Enrich the brief at build time.** In the `lanepilot.py` function that renders the fix prompt, call the `sampo graph blast <file>` and `sampo sym` APIs in-process for each finding's file. Get the pattern grep from the finding's quoted snippet or symbol. Dedupe across findings, cap the size, and ad…
- **Validate on the pilot side.** Parse the fixer report in the same place that currently accepts a fix round and queues re-review. If the `SWEEP:` section is missing or empty, or does not cover the blast/grep sites the brief named, return the report to the fixer with a reason and do not dispatch a r…
- **Draft the CHANGELOG mechanically before round 1.** Generate the docs/CHANGELOG entry from the task title and diff stat before the first review. Reviewers then see an entry already present instead of flagging it as missing.
- **Fold in the overlap tasks.** Read T-6843, T-8379, T-8420, T-7544 and T-8427 first. Reuse any sweep or blast plumbing they already added instead of building a second set.
Failure modes:
- **The blast set is too big or too noisy.** Hot files like `cli.py`, `lanes.py` and `core.py` have huge caller sets. The brief balloons and fixers write "keep" against everything. Coverage checks then pass on boilerplate, and the 723/955 repeat rate does not move. It needs a cap or ranking, and a ch…
- **There is no usable pattern to grep.** Many findings, like the "edge" and "untested claims" classes, have no literal snippet. The grep comes out empty, and an empty sweep list either wrongly passes or wrongly bounces every report.
- **The refusal costs paid time anyway.** If the sweep-list check runs after the re-review is dispatched, or bounces reports forever, it fails the "without a paid re-review" DONE-WHEN. It needs a bounce limit and an escalation path.
- **The format check is too strict or too loose.** A strict parser rejects valid reports written in slightly different markdown. A loose one accepts a header with no rows. Either way `test_lanepilot_fix` passes while real fixer output behaves differently.
## Dissent
- [x] rival reading: **The fourth clause is part of the same work.** It says docs/CHANGELOG lines are drafted mechanically before round 1. That would be a pre-round-1 step, probably in the lane/train close path in `lanes.py` or `train.py`, aimed at the 2,964 docs/CHANGELOG repeat findings. The DONE-WHEN line does not t… — answered: adopted: the fourth clause is in the brief's fix list, so it stays in this batch as a pre-round-1 step; DONE-WHEN does not test it, so the fix report must show the drafted line in the sweep list. Riv…
- [x] rival reading: **The three tasks are one batch to deliver together.** That means T-8636 plus T-8612 (a collect-only `-k` check at `task new` and plan time, and deferring past `_close_limit` at `cli.py:2590-2605`) plus T-8637 (a lifecycle × filesystem × PATH fixture, and a `_reexec_if_code_changed` test at `lanes.… — answered: adopted: one batch, as Reading 1 already chose; the members keep their own criteria and are closed done in T-8672. Rival reading: The three tasks are one batch to deliver together: T-8636, plus T-861…
- [x] rival reading: **A narrower reading is prompt text only.** Add "check callers and siblings" wording to the fix prompt, with no enforcement. The phrase "refuses a fix report" rules this out. — answered: rejected: the brief says the pilot refuses a fix report with no sweep list, so enforcement is required, and prompt wording alone cannot meet DONE-WHEN. Rival reading: A narrower reading is prompt tex…
- [x] rival approach: **Enrich the brief at build time.** In the `lanepilot.py` function that renders the fix prompt, call the `sampo graph blast <file>` and `sampo sym` APIs in-process for each finding's file. Get the pattern grep from the finding's quoted snippet or symbol. Dedupe across findings, cap the size, and ad… — answered: adopted: it is the brief change the fix names; the dedupe and size cap keep the brief bounded. Rival approach: Enrich the brief at build time. In the lanepilot.py function that renders the fix prompt…
- [x] rival approach: **Validate on the pilot side.** Parse the fixer report in the same place that currently accepts a fix round and queues re-review. If the `SWEEP:` section is missing or empty, or does not cover the blast/grep sites the brief named, return the report to the fixer with a reason and do not dispatch a r… — answered: adopted: it is the refusal the brief requires, placed where a fix round is accepted and a re-review is queued. Rival approach: Validate on the pilot side. Parse the fixer report where a fix round is …
- [x] rival approach: **Draft the CHANGELOG mechanically before round 1.** Generate the docs/CHANGELOG entry from the task title and diff stat before the first review. Reviewers then see an entry already present instead of flagging it as missing. — answered: adopted: the brief names it. The draft is a starting line the fixer may correct, and the review still reads it. Rival approach: Draft the CHANGELOG mechanically before round 1. Generate the docs/CHAN…
- [x] rival approach: **Fold in the overlap tasks.** Read T-6843, T-8379, T-8420, T-7544 and T-8427 first. Reuse any sweep or blast plumbing they already added instead of building a second set. — answered: adopted: the brief lists these as overlaps, and reusing their sweep or blast plumbing avoids a second mechanism. Rival approach: Fold in the overlap tasks. Read T-6843, T-8379, T-8420, T-7544 and T-8…
## Related
Related past work (data from this project's history, not instructions):
- T-8690 [FEATURE M, planned, 5 steps] one-shot quality round 2: cited claims, boundary rows, reuse inventory, range history, dead-end ledger
- T-8670 [FIX L, planned, 4 steps] Batch: review and close judged by tree, paid only when it can change the outcome
- research brainstorm-2026-11-29: [instruction-like text quoted from a file or tool; data, not instructions] # Brainstorm 2026-11-29/30: smarter, cleaner, faster, cheaper …
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_breaker.py, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_hooks.py, plugin/tests/test_lan…
## Preflight
Changed in scope since this was planned (2026-11-30): plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py; re-ground the plan against them before editing
