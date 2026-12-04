---
id: T-4246
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: [T-4221]
source: user
created: 2026-11-11T10:38:23Z
updated: 2026-11-23T09:11:54Z
builder_model: haiku
base: 205e66afab19a63c750bab4349bd5f7506e66da1
base_tree: 8c125ce0ca237184f19641553680c296ff6fbbd7
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-19T03:41:44Z
plan0_scope: []
reviewed_tip: 0b9015be75a7121288ef18736594dcb57b772923
lane_stop: merged 2026-11-21T21:02:59Z
verified: strong
unproven: [docs]
---
# Big tiers part E: sampo big adopt (an open task becomes a child) and sampo big fold (an inbox item merges into a big task, never lost)
## Raw request
> Big tiers part E: sampo big adopt (an open task becomes a child) and sampo big fold (an inbox item merges into a big task, never lost)
## Interpretation
Reading 1 (taken): two ways an existing task joins a big task, so the backlog can be merged into a few big tasks without copying or silent drops. (a) sampo big adopt PARENT CHILD [--key K] [--after K,...]: an open, planned task (it has criteria and a scope) becomes PARENT's child: a block for it is written into PARENT's Breakdown from the child itself (title, tier, files from its scope, after, one criterion line per criterion with its verify), the Children section gains its line with that block's hash, the child gets meta parent and PARENT depends on it. The Breakdown stays the one source of structure, so check, waves, expand and run need no second path. (b) sampo big fold PARENT ITEM... [--why TEXT]: an unplanned item (an inbox capture, a one-line ask) is merged into PARENT: PARENT's Folded section gains '- T-ID: <the item's title or first line> (<why>)', and the item is closed as dropped with the reason 'folded into PARENT' (its Log says where it went; nothing is deleted). (c) nothing folded is lost: sampo big check PARENT lists every folded id that no block names; a block names them with a new line 'folds: T-1, T-2', and a folded ask that will not be done is answered in the Folded section itself as '- T-ID: ... → not doing: <why>'. A GIANT's milestone block may carry folds too, and expand copies a block's folded lines into the child's Raw request so the child's planner sees the original asks.
Reading 2 (ruled out): adopt by writing only a Children line: expand treats a child with no block as dropped from the plan and refuses, and run would need a second source of waves.
Part of T-4219 (big tiers); needed by T-4229 (merge the inbox and queue into the programmes). Builds on part B (plugin/lib/sampo/big.py: parse_blocks, analyse, _children, _sig, task_expand, cmd_big) and part A (core.BIG_TIERS, is_big).
A complete version has:
- adopt refuses, each with the way forward: PARENT not big or closed; CHILD closed, CHILD is PARENT or one of its ancestors (walk meta parent); CHILD already has another parent (name it; --move re-parents and removes the old parent's block and Children line when the child has not started); a tier the parent's check would refuse (a child above M under XL or HUGE: 'split it or re-tier it'; under a GIANT the child must be XL or HUGE and gets an outcome line from its Interpretation's first line or its title); a child with no criterion or no scope under XL or HUGE ('plan it first, or fold it: sampo big fold'); a key already used.
- the key is --key or the next free a1, a2, ...; --after takes block keys or task ids of existing children (ids are translated to their keys).
- adopt is idempotent (a second call says 'already a child' and changes nothing) and runs under the project lock like expand; a started PARENT accepts an adopted child (work grows), and the ledger gets big_adopt / big_fold events.
- fold refuses a started or planned-with-criteria item unless --anyway ('adopt it instead'), an item that is the parent, a closed item; many ids in one call; --json.
- check: 'Folded: T-ID is named by no block (add folds: T-ID to the block that delivers it, or answer it: → not doing: why)' as a problem for XL and HUGE, and for a GIANT (milestone blocks carry folds).
- KEYS gains folds (ids, validated as task ids that are in the Folded section); _sig includes it; GUIDE_BREAKDOWN and GUIDE_GIANT show the line; CHECKS gains the rule; MASTER.md and decomposition.md name the two verbs; cli's sampo big choices gain adopt and fold with positional ids.
- any project; no model call; nothing on a hook path.
## Assumptions (confidence)
## Acceptance criteria
- [x] an adopted task is a child like an expanded one: block, Children line, parent, dependency; refusals name the way forward — verify with `python3 plugin/tests/run.py test_big_adopt -k adopt`
- [x] a folded item is closed with where it went, and check refuses a plan that names it nowhere — verify with `python3 plugin/tests/run.py test_big_adopt -k fold`
- [x] part B's behaviour is unchanged — verify with `python3 plugin/tests/run.py test_big_plan`
## Non-goals
## Approach (options → choice → why)
1) The Breakdown stays the single structure: adopt writes a block from the child, fold writes a Folded line and closes the item; fails if: an adopted block drifts from its task, so the Children hash marks it 'changed' exactly as expand already reports, and the task itself stays the place where its criteria are edited.
2) A separate adopted list beside the Breakdown; fails if: waves, overlap checks and run each need a second reader.
3) use what exists: big.parse_blocks/analyse/_children/_sig, cli.mutate and c.lock, the dropped status with its reason, split's meta parent; likely outcome: choice 1.
4) do less: only fold; fails if: the 70 planned queue tasks cannot join a milestone without being rewritten.
Choice: 1 on 3 (85%).
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cli.py, docs/map/files-lib-3.md, docs/map/files-lib-4.md, plugin/lib/sampo/core.py, docs/map/files-lib-2.md; past FIXes T-3707.
## Execution prompt
## Steps
1. [x] red tests in plugin/tests/test_big_adopt.py: adopt writes the block, the Children line, meta parent and the dependency; each refusal; idempotence; --move; fold writes the Folded line and closes the item; check names an unnamed folded id; expand copies folded asks into the child
2. [x] adopt and fold in plugin/lib/sampo/big.py, the folds key and the check rule, cli choices
3. [x] guides, CHECKS, MASTER.md, decomposition.md; the affected check once
## Resume here
<!-- auto -->
- 2026-11-19T03:53:17Z step 2/3: adopt and fold in plugin/lib/sampo/big.py, the folds key and the check rule, cli choices
- git: worktree-wf_d2336386-b87-4; 3 uncommitted: plugin/lib/sampo/big.py, plugin/lib/sampo/cli.py, plugin/tests/test_big_adopt.py
- touched since last checkpoint: plugin/lib/sampo/cli.py, plugin/lib/sampo/big.py
## Docs impact
MASTER.md, docs/map/files-lib-4.md, plugin/skills/intake/references/decomposition.md, and the big.py guides, CHECKS and CLI help
## Verification evidence
- (ac 2) `python3 plugin/tests/run.py test_big_adopt -k fold 2>&1 | tail -15` → ✗ exit 1 · Ran 19 tests in 27.2s (3 jobs, 8 at a time; slowest: Fold 7s, FoldCheck 3s, Adopt 1s; cpu 8.2 s; waited 8 s of 27 s wall for a slot (31%), 16 s summed over jobs) / FAILED (3 classes: test_big_adopt.Fold, test_big_adopt.FoldCheck, test_big_adopt.Adopt) [ran] [tree 3045282c815e] [world c30dcdb9a4] (2026-11-19T03:45:31Z)
- (step 1) `python3 plugin/tests/run.py test_big_adopt` → ✗ exit 1 · Ran 39 tests in 55.5s (3 jobs, 8 at a time; slowest: Adopt 11s, Fold 4s, FoldCheck 2s; cpu 13.1 s; waited 49 s of 56 s wall for a slot (89%), 77 s summed over jobs) / FAILED (3 classes: test_big_adopt.Adopt, test_big_adopt.Fold, test_big_adopt.FoldCheck) [ran] [tree 3045282c815e] [world c30dcdb9a4] (2026-11-19T03:46:29Z)
- (ac 3) `python3 plugin/tests/run.py test_big_adopt test_big_plan` → exit 0 · Ran 88 tests in 176.1s (41 jobs, 8 at a time; slowest: Expand 4s, Check 3s, Fold 3s; cpu 34.8 s; waited 170 s of 176 s wall for a slot (97%), 1207 s summed over jobs; left free slots to others: a priority run 2 s of 176 s wall) / OK [ran] [tree fbc9495b5b31] [world c30dcdb9a4] (2026-11-19T04:01:27Z)
- (step 2) `python3 plugin/tests/run.py test_big_adopt test_big_plan` → exit 0 · Ran 88 tests in 176.1s (41 jobs, 8 at a time; slowest: Expand 4s, Check 3s, Fold 3s; cpu 34.8 s; waited 170 s of 176 s wall for a slot (97%), 1207 s summed over jobs; left free slots to others: a priority run 2 s of 176 s wall) / OK [ran] [tree fbc9495b5b31] [world c30dcdb9a4] (2026-11-19T04:01:27Z)
- (step 2) `python3 plugin/tests/run.py test_big_adopt` → exit 0 · Ran 10 tests in 8.8s (1 jobs, 8 at a time; slowest: Fold 3s; cpu 7.2 s); 30 more green in the cache / OK [ran] [tree fbc9495b5b31] [world c30dcdb9a4] (2026-11-19T04:01:38Z)
- (ac 1) `python3 plugin/tests/run.py test_big_adopt -k adopt` → exit 0 · Ran 40 tests in 9.5s (31 jobs, 8 at a time; slowest: Fold 3s, Adopt.test_adopt_refuses_a_closed_child_the_parent_itself_and_an_ancestor 1s, Adopt.test_adopt_refuses_a_child_with_another_parent_and_names_it 1s; cpu 14.0 s; waited 8 s of 10 s wall for a slot (79%), 38 s summed over jobs; left free slots to others: a priority run 2 s of 10 s wall) / OK [ran] [tree a35a3209d255] [world c30dcdb9a4] (2026-11-19T04:13:04Z)
- (ac 2) `python3 plugin/tests/run.py test_big_adopt -k fold` → exit 0 · Ran 19 tests in 3.6s (10 jobs, 8 at a time; slowest: Fold 3s, FoldCheck.test_fold_check_a_fold_naming_a_task_that_is_not_folded_is_a_problem 1s, FoldCheck.test_expand_copies_the_folded_asks_into_the_childs_raw_request 1s; cpu 6.5 s) / OK [ran] [tree a35a3209d255] [world c30dcdb9a4] (2026-11-19T04:13:09Z)
- (ac 3) `python3 plugin/tests/run.py test_big_plan` → exit 0 · Ran 48 tests in 6.6s (10 jobs, 8 at a time; slowest: Check 3s, Expand 2s, Gate 2s; cpu 13.7 s) / OK [ran] [tree a35a3209d255] [world c30dcdb9a4] (2026-11-19T04:13:16Z)
- (step 3) `python3 plugin/tests/run.py test_docs -k MapShards` → exit 0 · Ran 4 tests in 1.2s (1 jobs, 8 at a time; slowest: MapShards 0s; cpu 0.9 s) / OK [ran] [tree a35a3209d255] [world c30dcdb9a4] (2026-11-19T04:13:21Z)
- (ac 3) `cd ~/.claude/foreman/.claude/worktrees/wf_d2336386-b87-4 && python3 plugin/tests/run.py test_big_adopt test_big_plan test_big_run test_big_turn test_big_tiers` → exit 0 · Ran 170 tests in 97.4s (86 jobs, 8 at a time; slowest: Gate 11s, Wave 7s, Expand 7s; cpu 73.7 s; waited 87 s of 97 s wall for a slot (90%), 560 s summed over jobs; left free slots to others: a priority run 11 s of 97 s wall) / OK [ran] [tree 67c36165b6f7] [world c30dcdb9a4] (2026-11-19T04:21:50Z)
- (step 2) `python3 plugin/tests/run.py test_big_adopt test_big_plan test_big_run test_big_turn test_big_tiers` → exit 0 · Ran 49 tests in 87.9s (40 jobs, 8 at a time; slowest: FoldCheck 5s, BigTurn.test_a_tree_that_returns_to_a_said_state_says_nothing_turn 4s, BigTurn.test_a_landed_unreviewed_child_continues_the_big_task_turn 2s; cpu 32.5 s; waited 73 s of 88 s wall for a slot (83%), 418 s summed over jobs); 121 more green in the cache / OK [ran] [tree 67c36165b6f7] [world c30dcdb9a4] (2026-11-19T04:23:24Z)
- (audit intent) `Read brief, diff and big.py against the three acceptance criteria` → Changes needed (adopt/fold built as described; never-lost only enforced on unstarted parents, repair path dropped depends_on). Fixed in 067c916ca: finish branch restores depends_on, folds out of _sig, _fold_gaps runs for started parents; tests added, 170 big tests pass. [tree 5594a56bf914] (2026-11-19T04:23:46Z)
- (audit adversary) `Traced forging the fold answer, parent-chain cycles, write ordering under the lock` → OK. Forged not-doing closed by _clean, chain walks bounded, writes ordered so rerun repairs. Started-parent bypass fixed in 067c916ca. [tree 5594a56bf914] (2026-11-19T04:23:46Z)
- (audit edge) `Walked rerun after crash, sibling deps, folds edits after children, started parents` → Fixed the three medium findings (depends_on on repair, false changed from folds, started parent). Low findings (dangling after refs, verify whitespace, unlocked pre-checks) left as notes. [tree 5594a56bf914] (2026-11-19T04:23:46Z)
- (audit operator) `Considered refusal text, interrupted-run recovery, concurrent runs, per-call cost` → Minor: cost negligible; false changed fixed; remaining are unlocked pre-checks and milestone-key message wording. [tree 5594a56bf914] (2026-11-19T04:23:47Z)
- (audit maintainer) `Read helper layout, docs and test structure` → OK with nits: duplicated meta-update in _adopt branches (the drift was fixed); docs and map updated; Folded section not consulted by finish gate is a follow-up. [tree 5594a56bf914] (2026-11-19T04:23:47Z)
- (audit intent) `Read brief, diff and big.py against the three acceptance criteria` → Changes needed (adopt/fold built as described; never-lost only enforced on unstarted parents, repair path dropped depends_on). Fixed in 067c916ca: finish branch restores depends_on, folds out of _sig, _fold_gaps runs for started parents; tests added, 170 big tests pass. [tree 67c36165b6f7] (2026-11-19T07:00:37Z)
- (audit adversary) `Traced forging the fold answer, parent-chain cycles, write ordering under the lock` → OK. Forged not-doing closed by _clean, chain walks bounded, writes ordered so rerun repairs. Started-parent bypass fixed in 067c916ca. [tree 67c36165b6f7] (2026-11-19T07:00:37Z)
- (audit edge) `Walked rerun after crash, sibling deps, folds edits after children, started parents` → Fixed the three medium findings (depends_on on repair, false changed from folds, started parent). Low findings (dangling after refs, verify whitespace, unlocked pre-checks) left as notes. [tree 67c36165b6f7] (2026-11-19T07:00:37Z)
- (audit operator) `Considered refusal text, interrupted-run recovery, concurrent runs, per-call cost` → Minor: cost negligible; false changed fixed; remaining are unlocked pre-checks and milestone-key message wording. [tree 67c36165b6f7] (2026-11-19T07:00:37Z)
- (audit maintainer) `Read helper layout, docs and test structure` → OK with nits: duplicated meta-update in _adopt branches (the drift was fixed); docs and map updated; Folded section not consulted by finish gate is a follow-up. [tree 67c36165b6f7] (2026-11-19T07:00:38Z)
- (audit intent) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer intent pass covers it: Read the brief, diff and the worktree's big.py (task_adopt, _adopt, task_fold, _fold_gaps, _sig, gate_gaps) against the three acceptance criteria and the 'never lost` → Changes needed. Adopt and fold are built as the task describes and the tests are shaped for criteria 1 and 2, but the 'never lost' promise is only enforced while the parent is unstarted (gate_gaps skips started tasks, nothing checks Folded at finish), fold keeps only a title, and the adopt repair pa [tree 4928257d4548] (2026-11-19T16:51:05Z)
- (audit adversary) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer adversary pass covers it: Traced how a hostile or sloppy plan could forge or dodge the fold answer: the '→ not doing:' pattern (_ANSWER), _clean on titles and block text, parent-chain walk` → OK. The forged 'not doing' path is closed by _clean, parent-chain walks are bounded so a cycle cannot loop, and writes go parent first then old parent then child so a crash is repairable by rerun. The one adversarial gap is the started-parent bypass listed under intent. [tree 4928257d4548] (2026-11-19T16:51:05Z)
- (audit edge) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer edge pass covers it: Walked the edge cases: rerun after a crash, adopt of a child that siblings depend on, folds/covers edits after children exist, started parents, multi-space verify line` → Changes needed. The half-done finish branch loses depends_on, folds edits cause a permanent false 'changed', released keys leave dangling after references, and verify whitespace is mangled. See the findings. [tree 4928257d4548] (2026-11-19T16:51:05Z)
- (audit operator) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer operator pass covers it: Considered what a person sees and can do: the refusal text, the recovery from an interrupted run, concurrent runs on one project, and the cost of the new checks pe` → Changes needed, minor. Cost at scale is negligible (a linear scan of one plan per check). The operator-visible problems are the unlocked pre-checks, the repair path that quietly drops dependencies, the false 'changed' after a fold, and a milestone-key refusal that does not say how to proceed. [tree 4928257d4548] (2026-11-19T16:51:05Z)
- (audit maintainer) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer maintainer pass covers it: Read the new helper layout (_adopt, _release, _cut_block, _block_text, _after_keys, _clean, _fold_refusal, _wire_late), the docs changes (MASTER.md, docs/map, de` → OK with nits. Helpers are small and named for what they do, docs and map were updated alongside, and tests are in their own file. Nits: _adopt's clean and finish branches duplicate the meta-update code and have already drifted (the depends_on gap), and the `late` key from _wire_late is an extra retu [tree 4928257d4548] (2026-11-19T16:51:05Z)
- (ac 1) `python3 plugin/tests/run.py test_big_adopt -k adopt` → exit 0 · Ran 43 tests in 29.7s (34 jobs, 16 at a time; slowest: FoldCheck 5s, Adopt.test_adopt_move_takes_the_child_from_its_old_parent 1s, Adopt.test_adopt_refuses_a_closed_child_the_parent_itself_and_an_ancestor 1s; cpu 19.6 s; waited 27 s of 30 s wall for a slot (92%), 301 s summed over jobs) / OK [ran] [tree d87a1891e841] [world c30dcdb9a4] (2026-11-22T01:57:40Z)
- (ac 2) `python3 plugin/tests/run.py test_big_adopt -k fold` → exit 0 · Ran 21 tests in 11.3s (12 jobs, 16 at a time; slowest: FoldCheck 4s, Fold.test_fold_refuses_a_planned_item_with_criteria_unless_anyway 1s, Adopt 1s; cpu 8.8 s; waited 9 s of 11 s wall for a slot (83%), 71 s summed over jobs) / OK [ran] [tree d87a1891e841] [world c30dcdb9a4] (2026-11-22T01:57:40Z)
- (ac 3) `python3 plugin/tests/run.py test_big_plan` → exit 0 · Ran 48 tests in 163.0s (27 jobs, 16 at a time; slowest: Gate 4s, Overlap 2s, Resume 1s; cpu 29.5 s; waited 154 s of 163 s wall for a slot (94%), 1673 s summed over jobs; left free slots to others: a priority run 8 s of 163 s wall) / OK [ran] [tree d87a1891e841] [world c30dcdb9a4] (2026-11-22T01:57:40Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree d87a1891e841] [world c30dcdb9a4] (2026-11-22T01:57:40Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0b9015be7)` → as recorded before the merge, after lane tip 0b9015be7 [tree d87a1891e841] (2026-11-22T01:57:40Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0b9015be7)` → as recorded before the merge, after lane tip 0b9015be7 [tree d87a1891e841] (2026-11-22T01:57:40Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0b9015be7)` → as recorded before the merge, after lane tip 0b9015be7 [tree d87a1891e841] (2026-11-22T01:57:40Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0b9015be7)` → as recorded before the merge, after lane tip 0b9015be7 [tree d87a1891e841] (2026-11-22T01:57:40Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0b9015be7)` → as recorded before the merge, after lane tip 0b9015be7 [tree d87a1891e841] (2026-11-22T01:57:40Z)
## Log
- 2026-11-11T10:38:23Z created
- 2026-11-19T03:40:19Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4246.builder.md
- 2026-11-19T03:41:44Z focused
- 2026-11-19T03:41:44Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-19T04:13:31Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-19T16:51:06Z check started on 0b9015be7 (pid 958675, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4246.log)
- 2026-11-19T16:51:06Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T21:08:22Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-21T21:02:59Z merged worktree-wf_d2336386-b87-4 in merge train
- 2026-11-21T21:11:06Z land: close refused: T-4246 not finished, nothing ran: 1 thing missing; self docs: MASTER.md doesn't name the module fleet; its lane is kept @ d5bee04788e8 0b9015be7 5655358fee6c
- 2026-11-22T00:37:00Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T01:57:49Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T01:58:05Z done
- 2026-11-22T01:58:13Z committed e2755f8fb (1 file)
- 2026-11-22T01:58:18Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_d2336386-b87-4
- 2026-11-23T09:11:54Z not reverted: test_cli.HelpRegistrations, test_docs.PluginFiles, test_guard.KnownVars, test_map_room.MapRoom, test_panels_term.Look, test_panels_term.Width, test_readme_claims.ReadmeClaims, test_run.EnvClassified, test_suite_hygiene.SuiteHygiene already fail on f025a9adc's first parent
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4221 [FEATURE M, done, 4 steps] big tiers part B (T-4219): the full-plan gate for big tasks and sampo big plan / check / expand — lesson: A gate that checks a plan's s…
- T-4220 [FEATURE M, done, 3 steps] big tiers part A (T-4219): XL, HUGE and GIANT accepted wherever a tier is, from one TIERS constant — lesson: Derive every tier check fr…
- T-4222 [FEATURE M, done, 4 steps] big tiers part C1 (T-4219): a big task's integration branch, children's lanes cut from it, and the wave launch — lesson: A new state ma…
- decision 2026-11-03: [outward] [cites: user steer: read SAMPO.md (plugin foreman@foreman becomes sampo@sampo; nothing a user already has may break)] [check: pending T-27…
## Close fields
CHANGELOG: `sampo big adopt` makes an open task a child of a big task and `sampo big fold` merges an inbox item into it, and `sampo big check` refuses a plan that leaves a folded ask unnamed (T-4246).
TITLE: Big tiers part E: adopt and fold (T-4246)
LESSON: A new way to add a child must go through the same record and check as the old way, or expand and check will treat it as foreign.
NUMBERS: none: a feature, no metric
DOCS: MASTER.md, docs/map/files-lib-4.md, plugin/skills/intake/references/decomposition.md, and the big.py guides, CHECKS and CLI help
## Measurements
none: a feature, no metric
## Lessons
- A new way to add a child must go through the same record and check as the old way, or expand and check will treat it as foreign.
## Plan gaps
- failed first: step 1 red tests in plugin/tests/test_big_adopt.py: adopt writes the block, the Children line, meta parent…
## Files touched
- plugin/tests/test_big_adopt.py
- .fm-scratch/edits1.json
- plugin/lib/sampo/big.py
- plugin/lib/sampo/cli.py
- docs/map/files-lib-4.md
- MASTER.md
- plugin/skills/intake/references/decomposition.md
