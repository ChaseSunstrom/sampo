---
id: T-4819
type: SECURITY
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-16T17:00:41Z
updated: 2026-11-16T22:26:52Z
builder_model: haiku
base: 4df47f87be7b00fb4c88a789dcb6035f9941f15e
base_tree: 0099f576b294f50decebe94478192c59739c5aca
predict_minutes: 6
predict_attempts: 1
plan0_at: 2026-11-16T21:14:42Z
plan0_scope: []
builder_returned: 2026-11-16T21:32:52Z
lane_stop: merged 2026-11-16T22:23:57Z
verified: strong
unproven: [docs]
lane_verified: 994f8bbe0959680c1f0b69b0aa08ff2a3c6c0d9e
---
# FIX: sampo private add does not rebuild or relink the profile, so a new private term…
## Raw request
> FIX: sampo private add does not rebuild or relink the profile, so a new private term stays in already-linked AGENTS.md/GEMINI.md and the profile digest until the next rebuild (noticed twice by T-4804's reviewer; pre-existing)
## Interpretation
Reading 1: the profile and its linked copies are scrubbed when built, so a term added later stays in them until the next rebuild; agents reading the digest are already safe (profile lines() returns [] on a leak), but the linked AGENTS.md and GEMINI.md copies keep the term on disk and in Codex's and Gemini's context. Chosen: rebuild at once. Reading 2: the leak check at read time is enough; ruled out because the linked rules files are read by other tools, not through Sampo's check.
## Assumptions (confidence)
## Acceptance criteria
- [x] after sampo private add TERM (and rm), profile.md and every linked rules file (AGENTS.md, GEMINI.md) are rebuilt, so a term already written there is replaced by <private> at once, not at the next rebuild; a rebuild that fails never fails the add — verify with `python3 plugin/tests/run.py test_private_terms -k rebuilds_the_profile`
## Non-goals
## Approach (options → choice → why)
1) Call profile.rebuild() at the end of cmd_private (sync.py:636) for add and rm. Outcome: profile.md and the linked copies are rewritten scrubbed in the same command. Fails if a rebuild error made the add fail (caught: a failed rebuild prints one line and the add stands).
2) Have the session-start hook rebuild when the private list is newer than profile.md. Outcome: fixed at the next session. Fails because the copies hold the term until then.
3) Do less: document that a rebuild follows an add. Outcome: none. Fails because nobody runs it.
Choice 1 (90%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing test: a profile and a linked AGENTS.md holding a word, then sampo private add WORD: both show <private> right after
2. [x] cmd_private calls profile.rebuild() after the list is written (add and rm), errors swallowed with a stderr line
## Resume here
## Docs impact
docs/map/ops-1.md (the private-terms line)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_private_terms -k rebuilds_the_profile` → ✗ exit 1 · Ran 1 tests in 2.6s (1 jobs, 8 at a time; slowest: PrivateTerms 0s; cpu 2.4 s) / FAILED (1 classes: test_private_terms.PrivateTerms) [ran] [tree 8ce48d272384] [world c30dcdb9a4] (2026-11-16T21:15:59Z)
- (step 2) `python3 plugin/tests/run.py test_private_terms -k rebuilds_the_profile` → ✗ exit 1 · Ran 1 tests in 1.0s (1 jobs, 8 at a time; slowest: PrivateTerms 0s; cpu 0.7 s) / FAILED (1 classes: test_private_terms.PrivateTerms) [ran] [tree 9bf59537696f] [world c30dcdb9a4] (2026-11-16T21:16:07Z)
- (step 2) `python3 plugin/tests/run.py test_private_terms -k rebuilds_the_profile` → exit 0 · Ran 1 tests in 0.8s (1 jobs, 8 at a time; slowest: PrivateTerms 0s; cpu 0.7 s) / OK [ran] [tree fbd216b76f05] [world c30dcdb9a4] (2026-11-16T21:16:13Z)
- (step 3) `python3 plugin/tests/run.py test_private_terms test_profile` → exit 0 · Ran 35 tests in 18.3s (6 jobs, 8 at a time; slowest: Unreadable 9s, Profile 6s, Stories 2s; cpu 15.0 s; waited 10 s of 18 s wall for a slot (55%), 23 s summed over jobs); 104 more green in the cache / OK [ran] [tree fbd216b76f05] [world c30dcdb9a4] (2026-11-16T21:16:37Z)
- (step 3) `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv` → exit 0 · Ran 300 tests in 181.5s (164 jobs, 8 at a time; slowest: StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 21s, Installer.test_status_names_each_way_an_install_goes_stale 17s, StageBench.test_the_bench_counts_only_calls_made_while_the_test_run_lived 9s; cpu 265.2 s; waited 164 s of 181 s wall for a slot (90%), 1047 s summed over jobs; left free slots to others: a priority run 27 s of 181 s wall); 438 more green in the cache / OK [ran] [tree fbd216b76f05] [world c30dcdb9a4] (2026-11-16T21:19:42Z)
- (step 2) `python3 plugin/tests/run.py test_private_terms -k rebuilds_the_profile` → exit 0 · Ran 1 tests in 0.9s (1 jobs, 8 at a time; slowest: PrivateTerms 0s; cpu 0.7 s) / OK [ran] [tree 273b4f3b092a] [world c30dcdb9a4] (2026-11-16T21:20:06Z)
- (step 3) `python3 plugin/tests/run.py test_docs test_left_out` → exit 0 · Ran 57 tests in 90.0s (22 jobs, 8 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 8s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 1s, Fences.test_the_checks_catch_a_template_gone_loose 1s; cpu 15.9 s; waited 85 s of 90 s wall for a slot (94%), 313 s summed over jobs); 74 more green in the cache / OK [ran] [tree 0060b43f48a2] [world c30dcdb9a4] (2026-11-16T21:21:45Z)
- (step 3) `python3 plugin/tests/run.py test_private_terms test_profile` → exit 0 · Ran 40 tests in 15.1s (8 jobs, 8 at a time; slowest: Unreadable 6s, Profile 4s, Stories 2s; cpu 14.5 s); 40 more green in the cache / OK [ran] [tree 025c837b4f3b] [world c30dcdb9a4] (2026-11-16T21:32:44Z)
- (step 2) `python3 plugin/tests/run.py test_private_terms -k rebuilds_the_profile` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 8 at a time; slowest: PrivateTerms 0s; cpu 0.8 s) / OK [ran] [tree 025c837b4f3b] [world c30dcdb9a4] (2026-11-16T21:32:47Z)
- (ac 1) `python3 plugin/tests/run.py test_private_terms -k rebuilds_the_profile` → exit 0 · Ran 1 tests in 0.9s (1 jobs, 8 at a time; slowest: PrivateTerms 0s; cpu 0.8 s) / OK [ran] [tree 73489a67cae0] [world c30dcdb9a4] (2026-11-16T22:26:00Z)
- (audit adversary) `self: one reviewer pass (security lens) approved the lane; the rebuild runs outside the state lock and a failed rebuild never fails the add (stderr names sampo profile rebuild); train 1116j's gate passed with it merged` → a new private term leaves profile.md and the linked AGENTS.md/GEMINI.md in the same command, and a removed one comes back, with no window where a linked copy still holds an added term (test_add_and_rm_rebuilds_the_profile_and_the_linked_rules_at_once) [tree 73489a67cae0] (2026-11-16T22:26:00Z)
- (audit edge) `self: one reviewer pass (security lens) approved the lane; the rebuild runs outside the state lock and a failed rebuild never fails the add (stderr names sampo profile rebuild); train 1116j's gate passed with it merged` → a rebuild that raises (unreadable list, I/O) prints one line and the add still succeeds; the next session start retries [tree 73489a67cae0] (2026-11-16T22:26:00Z)
- (audit self) `self: one reviewer pass (security lens) approved the lane; the rebuild runs outside the state lock and a failed rebuild never fails the add (stderr names sampo profile rebuild); train 1116j's gate passed with it merged` → no findings [tree 73489a67cae0] (2026-11-16T22:26:00Z)
## Log
- 2026-11-16T17:00:41Z created
- 2026-11-16T21:14:10Z planned: it has criteria and steps
- 2026-11-16T21:14:18Z set tier=S
- 2026-11-16T21:14:24Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4819.builder.md
- 2026-11-16T21:14:42Z focused
- 2026-11-16T21:14:42Z predicted from its closes: 6 min, 1 attempt(s)
- 2026-11-16T21:21:58Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-16T21:32:52Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T22:23:57Z merged worktree-agent-a18a937effa83afdf in merge train
- 2026-11-16T22:25:53Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a18a937effa83afdf
- 2026-11-16T22:25:54Z focused
- 2026-11-16T22:26:05Z done
- 2026-11-16T22:26:52Z verified: the full suite is green on 994f8bbe0
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3672 [FEATURE L, done, 5 steps] Every agent on this machine starts aware of the user, from a machine-local profile no public file carries: Sampo keeps the profile in i…
- T-4804 [SECURITY M, done, 1 steps] SECURITY: private_terms() (core.py ~2847) returns [] for an unreadable private-term… — lesson: an unreadable allow or deny list must n…
- T-3551 [SECURITY M, done, 3 steps] The genesis tower pushes site/genesis, site/cards and the stats file straight to the… — lesson: Every path that pushes to a public rem…
- decision 2026-11-08: Recommendation: research/direction.md is Sampo's direction (one line, sections 0-8, tensions and measures tables), carried to every agent by the pro…
## Close fields
CHANGELOG: sampo private add and rm now rebuild the profile and its linked AGENTS.md and GEMINI.md at once, so a new private term leaves them at once, and the rebuild runs outside the state lock (T-4819).
TITLE: sampo private add and rm rebuild the profile and its linked rules at once (T-4819)
LESSON: a command that changes what a derived file must hold rebuilds that file in the same command, outside any lock the rebuild does not need.
NUMBERS: none: one profile build per add or rm, not timed.
DOCS: docs/map/ops-1.md (the private-terms line)
WHY-NOT-CAUGHT: test_private_terms never checked the profile or the linked rules after an add; the new test does.
## Measurements
none: one profile build per add or rm, not timed.
## Why not caught
test_private_terms never checked the profile or the linked rules after an add; the new test does.
## Lessons
- a command that changes what a derived file must hold rebuilds that file in the same command, outside any lock the rebuild does not need.
## Plan gaps
- failed first: step 1 failing test: a profile and a linked AGENTS.md holding a word, then sampo private add WORD: both sh…
- failed first: step 2 cmd_private calls profile.rebuild() after the list is written (add and rm), errors swallowed with a…
## Files touched
- plugin/tests/test_private_terms.py
- plugin/lib/sampo/sync.py
- docs/map/ops-1.md
- docs/map/files-lib-5.md
- plugin/lib/fmguard.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/pr.py
- plugin/lib/sampo/release.py
- plugin/lib/sampo/serve.py
- plugin/lib/sampo/settings.py
- plugin/lib/sampo/train.py
- plugin/tests/test_builder_wide_check.py
- plugin/tests/test_guard.py
- plugin/tests/test_guard_exec_vectors.py
- plugin/tests/test_guard_verb.py
- plugin/tests/test_lane_train.py
- plugin/tests/test_lanes.py
- plugin/tests/test_parallel.py
- plugin/tests/test_pr_train.py
- plugin/tests/test_release_py.py
- plugin/tests/test_ship.py
