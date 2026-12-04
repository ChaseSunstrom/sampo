---
id: T-9589
type: FIX
tier: M
status: active
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-12-01T16:48:57Z
updated: 2026-12-03T20:34:45Z
asked: derived
inferred_deps: [T-9009, T-9116, T-9140, T-9192]
inferred_why: T-9009: named in its request; T-9116: named in its request; T-9140: named in its request; T-9192: named in its request
builder_model: haiku
lane_branch: worktree-wf_9d2a4fda-4f5-103
base: edfdf46c8314fb0fd09d10b4fb57d0263822e213
base_tree: e7c9c1531afd618580bcf1a82cb45749b7ac1752
predict_minutes: 57
predict_attempts: 1
plan0_at: 2026-12-03T18:47:13Z
plan0_scope: []
builder: 2026-12-03T19:39:45Z
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_9d2a4fda-4f5-103
lane_started: 2026-12-03T19:40:16Z
reviewed_tip: cde238dbad48d0e5a7859e70307ff7ceca1d271a
ptier: normal
ptier_why: agent-driving prose: plugin/skills/intake/references/audit.md
accepted_tip: cde238dbad48d0e5a7859e70307ff7ceca1d271a
accepted_at: 1796330085.7
---
# A conflict-resolution task (Resolve merge conflict T-N) shares its host lane, and its…
## Raw request
> FIX: a conflict-resolution task (Resolve merge conflict T-N) shares its host lane, and its pilot reviews the whole host diff against the conflict task's intent and asks for changes as out of scope (T-9192, T-9009, T-9116, T-9140 blocked this way); review only the task's own merge commit, or hand the verdict to the host task
## Interpretation
Reading 1 (chosen): a conflict-resolution task (title 'Resolve merge conflict ...', its lane_branch is another task's foreman/T-M) borrows the host's lane, so `sampo audit prep` and the lane pilot diff the whole host branch (HEAD...tip, cli.py audit prep ~10553, lanepilot.lane_diff) against the conflict task's one-line intent, and the intent/adversary lenses ask for changes as 'out of scope' (T-9192, T-9009, T-9116, T-9140 blocked). Fix: for such a guest task the review diff is only its own resolution: the merge commit whose subject names its id, diffed against the automerge of its two parents (git merge-tree --write-tree). Reading 2 (ruled out): hand the verdict to the host task and skip reviewing the conflict task, because the resolution itself (a wrongly kept side) is the one thing worth a second read, and the host lane's pilot already reviews the host's own diff.
## Assumptions (confidence)
## Acceptance criteria
- [ ] audit prep of a conflict-resolution task on a host lane diffs only its resolution (the host's own commits and the trunk's merged-in files are out) — verify with `python3 plugin/tests/run.py test_audit_prep -k test_conflict_guest`
- [ ] the lane pilot picks lenses and review scope from the guest task's resolution diff, not the whole lane — verify with `python3 plugin/tests/run.py test_lanepilot -k test_conflict_guest`
- [ ] a task that owns its lane (branch foreman/<own id>), or a non-conflict title on a host lane, is diffed exactly as before — verify with `python3 plugin/tests/run.py test_audit_prep test_lanepilot`
## Non-goals
## Approach (options → choice → why)
Option 1: a guest detector in core (lane_branch is foreman/T-M with M != own id, title matches resolve ... merge conflict) plus a resolution range (the merge commit naming the id on the lane's first-parent line; from = merge-tree --write-tree of its parents, to = the commit), used by audit prep (pairs) and lanepilot (lane_diff for lenses_for and the review scopes); likely outcome: the reviewers read a few conflict hunks and judge them against the intent, no out-of-scope findings. Option 2: use-what-exists: reuse cli._lane_merge, which diffs a merged lane's merge against its first parent; likely outcome: wrong here, the first-parent diff of a catch-up merge is the whole trunk delta (hundreds of files), the same flood. Option 3: do-less: tell the reviewer prompt that a conflict task shares a lane and its diff holds the host's work; fails if the lens still reads the host diff and flags it, which is the current failure (T-9192 blocked after 2 fix rounds). Option 4: skip the pilot for conflict tasks and accept on the host's verdict; fails if a resolution that dropped a side lands unreviewed, a silent revert of the host's or trunk's work. Choice 1 (80%): it narrows the diff to exactly what the task did and keeps a real review of the resolution; falls back to today's behaviour when no merge commit naming the id is found (a non-merge resolution), so no case gets worse.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/core.py, plugin/lib/sampo/cli.py, plugin/tests/test_docs.py, CHANGELOG.md, plugin/lib/sampo/lanes.py.
## Execution prompt
## Steps
1. [x] Write the failing tests first in plugin/tests/test_audit_prep.py and test_lanepilot.py (names start test_conflict_guest): a temp repo with a host lane foreman/T-1, host commits, a merge of trunk with a conflicted file resolved in a commit 'Resolve merge conflicts with foreman/build (T-2)', and a brief T-2 titled 'Resolve merge conflict T-1 in f.py' with lane_branch foreman/T-1; assert the prep diff names only the resolved file's hunks, not the host's files or trunk's; plus the owner and non-conflict controls
2. [x] Add core.conflict_guest_range(root, b): None unless lane_branch is foreman/T-M with M != b.id and the title matches resolve .* merge conflict; else (automerge tree via git merge-tree --write-tree of the merge commit's parents, merge tree) for the newest merge commit on the branch whose subject names b.id, or None when none exists
3. [x] Use it in cli.py audit prep (the branch pair becomes the resolution pair, and upto says 'resolution of <commit>') and in lanepilot (lane_diff callers at the lenses_for call and scopes_for take the guest range for the task), keeping every other path unchanged
4. [x] Run test_audit_prep, test_lanepilot, test_lanepilot_fix and the affected gate (sampo check --affected); document the rule in one line in the audit reference (plugin/skills/intake/references/audit.md) and the changelog
## Resume here
<!-- auto -->
- 2026-12-03T19:03:03Z step 4/4: Run test_audit_prep, test_lanepilot, test_lanepilot_fix and the affected gate (sampo check --affected); document the rule in one line in the audit reference (plugin/skills/intake/references/audit.md) and the changelog
- git: worktree-wf_9d2a4fda-4f5-83; 6 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanepilot.py, plugin/skills/intake/references/audit.md, plugin/tests/test_audit_prep.py, plugin/tests/test_lanepilot.py
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_audit_prep -k test_conflict_guest` → ✗ exit 1 · run.py: no test matches test_audit_prep with -k test_conflict_guest [ran] [world c30dcdb9a4] (2026-12-03T18:34:15Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k test_conflict_guest` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k test_conflict_guest [ran] [world c30dcdb9a4] (2026-12-03T18:34:15Z)
- (ac 3) `python3 plugin/tests/run.py test_audit_prep test_lanepilot` → ✗ exit 124 · not run class: test_lanepilot.FlushBusyLedger / run.py: stopped at its deadline [ran] [world c30dcdb9a4] (2026-12-03T18:34:15Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_audit_prep -k test_conflict_guest 2>&1 | tail -40` → ✗ exit 1 · Ran 7 tests in 17.3s (1 jobs, 16 at a time; slowest: ConflictGuest 5s; cpu 9.3 s) / FAILED (1 classes: test_audit_prep.ConflictGuest) [ran] [tree 41376888c418] [world c30dcdb9a4] (2026-12-03T18:49:18Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_audit_prep -k test_conflict_guest 2>&1 | tail -30` → ✗ exit 1 · Ran 7 tests in 16.3s (1 jobs, 16 at a time; slowest: ConflictGuest 5s; cpu 5.1 s) / FAILED (1 classes: test_audit_prep.ConflictGuest) [ran] [tree 965491b129e0] [world c30dcdb9a4] (2026-12-03T18:50:07Z)
- (ac 2) `nice -n 15 python3 plugin/tests/run.py test_lanepilot -k test_conflict_guest 2>&1 | tail -40` → ✗ exit 1 · Ran 6 tests in 4.2s (1 jobs, 16 at a time; slowest: ConflictGuest 3s; cpu 3.0 s) / FAILED (1 classes: test_lanepilot.ConflictGuest) [ran] [tree 6ac21cd28842] [world c30dcdb9a4] (2026-12-03T18:52:25Z)
- (ac 2) `nice -n 15 python3 plugin/tests/run.py test_lanepilot -k test_conflict_guest 2>&1 | tail -40` → exit 0 · Ran 6 tests in 5.4s (1 jobs, 16 at a time; slowest: ConflictGuest 4s; cpu 4.1 s) / OK [ran] [tree 3c1815d28603] [world c30dcdb9a4] (2026-12-03T18:52:38Z)
- (step 3) `nice -n 15 python3 plugin/tests/run.py test_lanepilot -k test_conflict_guest 2>&1 | tail -40` → exit 0 · Ran 6 tests in 5.4s (1 jobs, 16 at a time; slowest: ConflictGuest 4s; cpu 4.1 s) / OK [ran] [tree 3c1815d28603] [world c30dcdb9a4] (2026-12-03T18:52:38Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_9d2a4fda-4f5-83 && nice -n 15 python3 plugin/tests/run.py test_audit_prep -k test_conflict_guest 2>&1 | tail -30` → exit 0 · Ran 7 tests in 6.4s (7 jobs, 16 at a time; slowest: ConflictGuest.test_conflict_guest_no_merge_naming_the_task_falls_back_to_the_lane 1s, ConflictGuest.test_conflict_guest_prep_says_which_commit_it_read 1s, ConflictGuest.test_conflict_guest_a_non_conflict_title_on_a_host_lane_is_diffed_as_before 1s; cpu 5.6 s) / OK [ran] [tree 27359f189f6b] [world c30dcdb9a4] (2026-12-03T19:25:43Z)
- (step 4) `cd ~/.claude/foreman/.claude/worktrees/wf_9d2a4fda-4f5-83 && nice -n 15 python3 plugin/tests/run.py test_audit_prep -k test_conflict_guest 2>&1 | tail -30` → exit 0 · Ran 7 tests in 6.4s (7 jobs, 16 at a time; slowest: ConflictGuest.test_conflict_guest_no_merge_naming_the_task_falls_back_to_the_lane 1s, ConflictGuest.test_conflict_guest_prep_says_which_commit_it_read 1s, ConflictGuest.test_conflict_guest_a_non_conflict_title_on_a_host_lane_is_diffed_as_before 1s; cpu 5.6 s) / OK [ran] [tree 27359f189f6b] [world c30dcdb9a4] (2026-12-03T19:25:43Z)
- (ac 2) `cd ~/.claude/foreman/.claude/worktrees/wf_9d2a4fda-4f5-83 && nice -n 15 python3 plugin/tests/run.py test_lanepilot -k test_conflict_guest 2>&1 | tail -30` → exit 0 · Ran 6 tests in 7.2s (6 jobs, 16 at a time; slowest: ConflictGuest.test_conflict_guest_the_run_reads_its_lens_and_scopes_from_the_resolution 2s, ConflictGuest.test_conflict_guest_the_dry_plan_picks_lenses_from_the_resolution 1s, ConflictGuest.test_conflict_guest_the_lens_diff_is_only_the_resolution 1s; cpu 5.5 s) / OK [ran] [tree 27359f189f6b] [world c30dcdb9a4] (2026-12-03T19:25:53Z)
- (step 1) `cd ~/.claude/foreman/.claude/worktrees/wf_9d2a4fda-4f5-83 && nice -n 15 python3 plugin/tests/run.py test_lanepilot -k test_conflict_guest 2>&1 | tail -30` → exit 0 · Ran 6 tests in 7.2s (6 jobs, 16 at a time; slowest: ConflictGuest.test_conflict_guest_the_run_reads_its_lens_and_scopes_from_the_resolution 2s, ConflictGuest.test_conflict_guest_the_dry_plan_picks_lenses_from_the_resolution 1s, ConflictGuest.test_conflict_guest_the_lens_diff_is_only_the_resolution 1s; cpu 5.5 s) / OK [ran] [tree 27359f189f6b] [world c30dcdb9a4] (2026-12-03T19:25:53Z)
- (ac 1) `python3 plugin/tests/run.py test_audit_prep -k test_conflict_guest` → ✗ exit 1 · run.py: no test matches test_audit_prep with -k test_conflict_guest [ran] [world c30dcdb9a4] (2026-12-03T19:39:35Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k test_conflict_guest` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k test_conflict_guest [ran] [world c30dcdb9a4] (2026-12-03T19:39:35Z)
- (ac 3) `python3 plugin/tests/run.py test_audit_prep test_lanepilot` → ✗ exit 124 · not run class: test_lanepilot_trigger.RemovalCopies / run.py: stopped at its deadline [ran] [world c30dcdb9a4] (2026-12-03T19:39:35Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_audit_prep test_lanepilot -k test_conflict_guest 2>&1 | tail -30` → exit 0 · Ran 19 tests in 5.3s (19 jobs, 16 at a time; slowest: ConflictGuest.test_conflict_guest_the_run_reads_its_lens_and_scopes_from_the_resolution 2s, ConflictGuest.test_conflict_guest_a_commit_after_the_resolution_is_in_the_diff 1s, ConflictGuest.test_conflict_guest_prep_diffs_only_its_resolution 1s; cpu 13.5 s) / OK [ran] [tree e77a0152a4f8] [world c30dcdb9a4] (2026-12-03T19:42:19Z)
- (ac 2) `nice -n 15 python3 plugin/tests/run.py test_audit_prep test_lanepilot -k test_conflict_guest 2>&1 | tail -30` → exit 0 · Ran 19 tests in 5.3s (19 jobs, 16 at a time; slowest: ConflictGuest.test_conflict_guest_the_run_reads_its_lens_and_scopes_from_the_resolution 2s, ConflictGuest.test_conflict_guest_a_commit_after_the_resolution_is_in_the_diff 1s, ConflictGuest.test_conflict_guest_prep_diffs_only_its_resolution 1s; cpu 13.5 s) / OK [ran] [tree e77a0152a4f8] [world c30dcdb9a4] (2026-12-03T19:42:19Z)
- (step 2) `nice -n 15 python3 plugin/tests/run.py test_audit_prep test_lanepilot -k test_conflict_guest 2>&1 | tail -30` → exit 0 · Ran 19 tests in 5.3s (19 jobs, 16 at a time; slowest: ConflictGuest.test_conflict_guest_the_run_reads_its_lens_and_scopes_from_the_resolution 2s, ConflictGuest.test_conflict_guest_a_commit_after_the_resolution_is_in_the_diff 1s, ConflictGuest.test_conflict_guest_prep_diffs_only_its_resolution 1s; cpu 13.5 s) / OK [ran] [tree e77a0152a4f8] [world c30dcdb9a4] (2026-12-03T19:42:19Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_9d2a4fda-4f5-103 && nice -n 15 python3 plugin/tests/run.py test_audit_prep -k test_conflict_guest 2>&1 | tail -15` → exit 0 · Ran 10 tests in 18.9s (10 jobs, 16 at a time; slowest: ConflictGuest.test_conflict_guest_a_commit_after_the_resolution_is_in_the_diff 5s, ConflictGuest.test_conflict_guest_prep_diffs_only_its_resolution 5s, ConflictGuest.test_conflict_guest_a_task_that_owns_its_lane_is_diffed_as_before 4s; cpu 9.0 s; waited 10 s of 19 s wall for a slot (53%), 46 s summed over jobs; left free slots to others: a priority run 3 s of 19 s wall) / OK [ran] [tree eef50ea757ab] [world c30dcdb9a4] (2026-12-03T19:47:30Z)
- (ac 2) `cd ~/.claude/foreman/.claude/worktrees/wf_9d2a4fda-4f5-103 && nice -n 15 python3 plugin/tests/run.py test_lanepilot -k test_conflict_guest 2>&1 | tail -15` → exit 0 · Ran 10 tests in 13.1s (10 jobs, 16 at a time; slowest: ConflictGuest.test_conflict_guest_the_run_reads_its_lens_and_scopes_from_the_resolution 6s, ConflictGuest.test_conflict_guest_the_dry_plan_picks_lenses_from_the_resolution 4s, ConflictGuest.test_conflict_guest_a_fix_rounds_delta_is_not_widened_to_the_resolution 2s; cpu 8.4 s; waited 8 s of 13 s wall for a slot (59%), 46 s summed over jobs) / OK [ran] [tree eef50ea757ab] [world c30dcdb9a4] (2026-12-03T19:47:44Z)
- (audit intent) `builder self-review at tip cde238dbad; lead check: trunk merged (already up to date), criteria and repo-shape re-run in the lane` → ConflictGuest in test_audit_prep 10 OK, in test_lanepilot 10 OK; test_audit_prep test_lanepilot together OK; the diff narrows only a lane_branch foreman/T-M conflict task, others unchanged [tree eef50ea757ab] (2026-12-03T20:34:36Z)
- (audit adversary) `builder self-review at tip cde238dbad; lead check: trunk merged, criteria re-run in the lane` → read core.conflict_guest_range and lanepilot.guest_diff against the T-9589 secfindings: later commits kept in the diff, second parent must be a trunk ancestor, a later merge fails closed to the whole lane; no guard/hook code touched; git reads use fixed argv, ids regex-checked [tree eef50ea757ab] (2026-12-03T20:34:37Z)
- (audit edge) `builder self-review at tip cde238dbad; lead check: criteria re-run in the lane` → later commit after the resolution in the diff, foreign merge, later merge, own-lane task, non-conflict title all covered by ConflictGuest tests (OK) [tree eef50ea757ab] (2026-12-03T20:34:37Z)
## Log
- 2026-12-01T16:48:57Z created
- 2026-12-03T18:34:26Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9589.builder.md
- 2026-12-03T18:47:13Z focused
- 2026-12-03T18:47:13Z predicted from its closes: 57 min, 1 attempt(s)
- 2026-12-03T18:47:27Z focused
- 2026-12-03T19:36:26Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_9d2a4fda-4f5-83 (branch worktree-wf_9d2a4fda-4f5-83 kept: not merged)
- 2026-12-03T19:39:45Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9589.builder.md
- 2026-12-03T19:40:01Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_9d2a4fda-4f5-103: its start point is now this checkout's (was edfdf46c8); work done in the other is not in this diff
- 2026-12-03T19:40:01Z focused
- 2026-12-03T19:40:11Z focused
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4349 [FEATURE M, active, 4 steps] FEATURE: sampo lane sync ID [--onto BRANCH]: a finished lane that conflicts with main…
- T-8299 [PERFORMANCE M, done, 7 steps] Batch: PERF: a lane's audits are voided by a m…; Hidden automations: every chore Sampo d…; A task closed inside its lan… — lesson: …
- T-10361 [FEATURE M, planned, 3 steps] Lane pilot reviews files this lane never changed: the 13:16-13:19 verdicts at tip…
- decision 2026-11-30: T-8364: a merge of trunk over a reviewed parent carries the parent's review only when the merge tip itself has no review of its own, and only when e…
- the similar finished task took 7 steps
