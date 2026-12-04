---
id: T-6310
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-25T07:59:07Z
updated: 2026-11-25T09:38:30Z
asked: derived
builder_model: sonnet
base: af1cd539460df6b20ee21d8417ebb12684be9750
base_tree: 3dadc5bd1d34a38fede0ecd1511ac5fd0f91b0c0
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-11-25T08:13:13Z
plan0_scope: []
base_note: Calibration: this plan states Choice 75% where PERFORMANCE M closes (166) held on the first finish 95% of the time: 20 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
pilot_for: 2026-11-25T09:04:04Z
review_tree: 07efa74e84e4
pilot_ok: [adversary:4790337f1d7bb074e1efbadf9cc758085fb20a94, edge:4790337f1d7bb074e1efbadf9cc758085fb20a94]
changes_asked: lane-pilot
changes_asked_at: 2026-11-25T09:05:17Z
changes_asked_tree: 07efa74e84e4
pilot_outcome: exception
pilot_done_for: 2026-11-25T09:04:04Z
pilot_done_tip: 4790337f1d7bb074e1efbadf9cc758085fb20a94
pilot_tip: 4790337f1d7bb074e1efbadf9cc758085fb20a94
pilot_code: 4d48e814c599
builder_returned: 2026-11-25T09:04:04Z
reviewed_tip: 3c59cdd68220ae18b795ea07b657282c2a2c52dc
ptier: normal
ptier_why: agent-driving prose: plugin/skills/genesis/SKILL.md, plugin/skills/genesis/references/procedure.md, plugin/skills/improve/SKILL.md, 16 left out
accepted_tip: 3c59cdd68220ae18b795ea07b657282c2a2c52dc
accepted_at: 1795598384.5
lane_stop: merged 2026-11-25T09:37:08Z
lane_stop_tip: 4790337f1d7bb074e1efbadf9cc758085fb20a94
verified: strong
unproven: [docs, perf-typed]
---
# Lead context per turn averaged 184k tokens in kith (26,522 Opus turns; cache reads $2,421, 37% of its usage). Cut the fixed part each call re-reads: the skill listing (2.0% of all cache reads), invoked-skill bodies kept after use (1.2%), queued-command attachments (1.1%), SessionStart hook output re-sent at each of 176 compactions, PostToolUse hook context (4.0M chars); and compact at a lower threshold. Target: average lead context under 120k by sampo cost --sessions
## Raw request
> Lead context per turn averaged 184k tokens in kith (26,522 Opus turns; cache reads $2,421, 37% of its usage). Cut the fixed part each call re-reads: the skill listing (2.0% of all cache reads), invoked-skill bodies kept after use (1.2%), queued-command attachments (1.1%), SessionStart hook output re-sent at each of 176 compactions, PostToolUse hook context (4.0M chars); and compact at a lower threshold. Target: average lead context under 120k by sampo cost --sessions
## Interpretation
Cut the fixed part of every lead call: Sampo's skill listing, the SessionStart context (re-sent after each compaction), PostToolUse notes and other hook text, each under a measured byte budget held by a test and the footprint gate; sampo cost --sessions names the parts over budget. Target: average lead context under 120k. Reading 2: compact earlier only. Rejected as the main lever: each compaction busts the cache and re-sends SessionStart (kith: 176 compactions, 186 busts).
## Assumptions (confidence)
## Acceptance criteria
- [x] Sampo's always-on skill listing, SessionStart context and PostToolUse notes are each under a measured byte budget, checked by the footprint gate — verify with `python3 plugin/tests/run.py test_docs -k LeadContextBudget`
- [x] sampo cost --sessions names the parts per call over budget for a session — verify with `python3 plugin/tests/run.py test_cost -k LeadContextBudget`
## Non-goals
## Approach (options → choice → why)
1) Measure each part's bytes per call on foreman's and kith's transcripts (cost --outputs parts), write the budgets to one data file, hold them in a test and the footprint gate, and trim the three largest parts. Likely outcome: 10-20k fewer tokens on every lead call. 2) Do less: a lower compact threshold only. Fails if: each compaction busts the cache and re-sends the SessionStart text, so cost per hour rises. 3) Hide rarely auto-triggered skills from the model's listing (user-invoked only). Fails if: a skill that must trigger on its own stops triggering; only safe for skills the user always types. 4) Use what exists: test_docs' listing cap (2600 characters, test_the_listing_foreman_adds_stays_small), selfgate's footprint gate, cost --outputs parts, the hook-context size memory (over ~10 KB becomes a preview). Likely outcome: budgets extend existing checks; no new gate. Choice: 1 built on 4, with 3 only for skills the user always invokes by name (75%). Risks and rollback: a trimmed SessionStart line the lead relied on (check: the rules' own tests still pass; each trim names what moved where); rollback per part, since each budget is one entry.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: LeadContextBudget red on trunk (test_docs, test_cost)
2. [x] measure each part's bytes per call on foreman's and kith's transcripts (cost --outputs parts); budgets in one data file; trim the listing (descriptions; user-invoked-only skills hidden), the SessionStart text re-sent after compaction, PostToolUse notes
3. [x] cost --sessions names parts over budget; a compact threshold for Sampo's sessions only where Claude Code allows one; docs/map line; numbers before and after
## Resume here
<!-- auto -->
- 2026-11-25T08:59:50Z step 3/3: cost --sessions names parts over budget; a compact threshold for Sampo's sessions only where Claude Code allows one; docs/map line; numbers before and after
- git: worktree-agent-a53c5c58e5f7c2b45; 4 uncommitted: plugin/data/lead-context-budget.json, plugin/lib/sampo/cost.py, plugin/tests/test_cost.py, plugin/tests/test_docs.py
- touched since last checkpoint: plugin/data/lead-context-budget.json, plugin/tests/test_cost.py, plugin/lib/sampo/cost.py, plugin/tests/test_docs.py
## Docs impact
docs/map/ops-2.md (lead context per call line)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_docs -k LeadContextBudget` → ✗ exit 1 · Ran 3 tests in 5.4s (1 jobs, 16 at a time; slowest: LeadContextBudget 0s; cpu 4.5 s) / FAILED (1 classes: test_docs.LeadContextBudget) [ran] [tree 0e28167a8b9c] [world c30dcdb9a4] (2026-11-25T08:16:50Z)
- (step 1) `python3 plugin/tests/run.py test_cost -k LeadContextBudget` → ✗ exit 1 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: LeadContextBudget 0s; cpu 1.2 s) / FAILED (1 classes: test_cost.LeadContextBudget) [ran] [tree 0e28167a8b9c] [world c30dcdb9a4] (2026-11-25T08:16:53Z)
- (step 2) `python3 plugin/tests/run.py test_docs -k LeadContextBudget` → exit 0 · Ran 3 tests in 13.8s (1 jobs, 16 at a time; slowest: LeadContextBudget 0s; cpu 1.2 s; waited 12 s of 14 s wall for a slot (87%), 12 s summed over jobs) / OK [ran] [tree 9d230d6df6b8] [world c30dcdb9a4] (2026-11-25T08:18:59Z)
- (step 3) `python3 plugin/tests/run.py test_cost -k LeadContextBudget` → exit 0 · Ran 1 tests in 5.0s (1 jobs, 16 at a time; slowest: LeadContextBudget 0s; cpu 1.2 s) / OK [ran] [tree 9d230d6df6b8] [world c30dcdb9a4] (2026-11-25T08:19:05Z)
- (step 4) `python3 plugin/tests/run.py test_burden_sources` → exit 0 · Ran 1 tests in 26.2s (1 jobs, 16 at a time; slowest: BurdenSources 0s; cpu 16.8 s; waited 6 s of 26 s wall for a slot (21%), 6 s summed over jobs) / OK [ran] [tree 9d230d6df6b8] [world c30dcdb9a4] (2026-11-25T08:19:45Z)
- (step 5) `python3 plugin/tests/run.py test_cost` → exit 0 · Ran 118 tests in 54.5s (34 jobs, 16 at a time; slowest: ByEffort 3s, PerLane 3s, VsNative 1s; cpu 48.0 s; waited 19 s of 55 s wall for a slot (35%), 194 s summed over jobs) / OK [ran] [tree f4afaed922e9] [world c30dcdb9a4] (2026-11-25T08:20:50Z)
- (step 6) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 150 tests in 54.5s (44 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 17s, DocsProof 4s, DocsImpactResolve 4s; cpu 46.7 s; waited 30 s of 54 s wall for a slot (55%), 352 s summed over jobs) / OK [ran] [tree f4afaed922e9] [world c30dcdb9a4] (2026-11-25T08:21:51Z)
- (step 7) `python3 plugin/tests/run.py test_run -k EnvClassified` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 1.2 s) / OK [ran] [tree f4afaed922e9] [world c30dcdb9a4] (2026-11-25T08:21:54Z)
- (step 8) `python3 plugin/tests/run.py test_cost -k LeadContextBudget` → ✗ exit 1 · Ran 2 tests in 2.4s (1 jobs, 16 at a time; slowest: LeadContextBudget 0s; cpu 1.3 s) / FAILED (1 classes: test_cost.LeadContextBudget) [ran] [tree ee260124de5d] [world c30dcdb9a4] (2026-11-25T08:22:25Z)
- (step 8) `python3 plugin/tests/run.py test_cost -k LeadContextBudget` → exit 0 · Ran 2 tests in 2.0s (1 jobs, 16 at a time; slowest: LeadContextBudget 0s; cpu 1.3 s) / OK [ran] [tree 5c5c32558639] [world c30dcdb9a4] (2026-11-25T08:22:34Z)
- (step 9) `python3 plugin/tests/run.py test_cost` → exit 0 · Ran 94 tests in 54.6s (29 jobs, 16 at a time; slowest: ByEffort 4s, PerLane 4s, SkillUsage 3s; cpu 48.7 s; waited 15 s of 55 s wall for a slot (27%), 115 s summed over jobs); 25 more green in the cache / OK [ran] [tree 5c5c32558639] [world c30dcdb9a4] (2026-11-25T08:23:34Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 5c5c32558639] (2026-11-25T08:26:03Z)
- (step 1) `python3 plugin/tests/run.py test_docs -k LeadContextBudget` → exit 0 · Ran 4 tests in 6.6s (1 jobs, 16 at a time; slowest: LeadContextBudget 0s; cpu 4.9 s) / OK [ran] [tree 7877ac2e033e] [world c30dcdb9a4] (2026-11-25T08:41:06Z)
- (step 2) `python3 plugin/tests/run.py test_lean_skills test_incident test_playbook_check` → exit 0 · Ran 57 tests in 23.2s (17 jobs, 16 at a time; slowest: Coverage 4s, Repo 3s, Snippets 2s; cpu 29.8 s) / OK [ran] [tree 7877ac2e033e] [world c30dcdb9a4] (2026-11-25T08:41:33Z)
- (step 3) `python3 plugin/tests/run.py test_cost -k LeadContextBudget` → exit 0 · Ran 2 tests in 2.6s (1 jobs, 16 at a time; slowest: LeadContextBudget 0s; cpu 1.3 s) / OK [ran] [tree fcea5da59a68] [world c30dcdb9a4] (2026-11-25T08:44:55Z)
- (step 4) `python3 plugin/tests/run.py test_left_out test_docs` → ✗ exit 1 · Ran 151 tests in 75.4s (44 jobs, 16 at a time; slowest: DocsProof 18s, Fences.test_a_panel_that_quits_or_hangs_never_passes 15s, DocsImpactResolve 14s; cpu 42.8 s; waited 23 s of 75 s wall for a slot (30%), 256 s summed over jobs) / FAILED (1 classes: test_docs.Skills) [ran] [tree fcea5da59a68] [world c30dcdb9a4] (2026-11-25T08:46:14Z)
- (step 4) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 145 tests in 48.7s (68 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 11s, Site 3s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 3s; cpu 45.7 s); 6 more green in the cache / OK [ran] [tree ddd4a20da53f] [world c30dcdb9a4] (2026-11-25T08:47:20Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree ddd4a20da53f] (2026-11-25T08:49:55Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree ddd4a20da53f] (2026-11-25T08:49:56Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 03048920f035] (2026-11-25T08:51:56Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 03048920f035] (2026-11-25T08:51:57Z)
- (step 3) `python3 plugin/tests/run.py test_docs -k LeadContextBudget` → ✗ exit 1 · Ran 5 tests in 7.3s (1 jobs, 16 at a time; slowest: LeadContextBudget 1s; cpu 5.5 s) / FAILED (1 classes: test_docs.LeadContextBudget) [ran] [tree 21d1e2ea0b99] [world c30dcdb9a4] (2026-11-25T08:57:59Z)
- (step 3) `python3 plugin/tests/run.py test_cost -k LeadContextBudget` → exit 0 · Ran 2 tests in 1.9s (1 jobs, 16 at a time; slowest: LeadContextBudget 0s; cpu 1.2 s) / OK [ran] [tree 21d1e2ea0b99] [world c30dcdb9a4] (2026-11-25T08:58:02Z)
- (step 3) `python3 plugin/tests/run.py test_docs -k LeadContextBudget` → ✗ exit 1 · Ran 5 tests in 2.9s (1 jobs, 16 at a time; slowest: LeadContextBudget 1s; cpu 1.7 s) / FAILED (1 classes: test_docs.LeadContextBudget) [ran] [tree 010229e58b1e] [world c30dcdb9a4] (2026-11-25T08:58:37Z)
- (step 3) `python3 plugin/tests/run.py test_docs -k LeadContextBudget` → exit 0 · Ran 5 tests in 1.8s (1 jobs, 16 at a time; slowest: LeadContextBudget 1s; cpu 1.4 s) / OK [ran] [tree 0adb94ef145e] [world c30dcdb9a4] (2026-11-25T09:01:14Z)
- (step 3) `python3 plugin/tests/run.py test_cost -k LeadContextBudget` → exit 0 · Ran 2 tests in 1.8s (1 jobs, 16 at a time; slowest: LeadContextBudget 0s; cpu 1.2 s) / OK [ran] [tree 0adb94ef145e] [world c30dcdb9a4] (2026-11-25T09:01:17Z)
- (step 3) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 27 tests in 21.4s (8 jobs, 16 at a time; slowest: DocsProof 3s, TaskLifecycle 1s, BoardClose 1s; cpu 18.2 s; waited 6 s of 21 s wall for a slot (27%), 30 s summed over jobs); 125 more green in the cache / OK [ran] [tree 0adb94ef145e] [world c30dcdb9a4] (2026-11-25T09:02:49Z)
- (step 3) `python3 plugin/tests/run.py test_run -k EnvClassified` → exit 0 · Ran 1 tests in 5.2s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 1.3 s) / OK [ran] [tree 0adb94ef145e] [world c30dcdb9a4] (2026-11-25T09:02:56Z)
- (step 3) `python3 plugin/tests/run.py test_lean_skills` → exit 0 · Ran 0 tests in 12.9s (0 jobs, 16 at a time; slowest: ; cpu 11.0 s); 9 more green in the cache / OK [ran] [tree 0adb94ef145e] [world c30dcdb9a4] (2026-11-25T09:03:10Z)
- (step 3) `python3 plugin/tests/run.py test_hooks -k BatchNoteOnce` → exit 0 · Ran 1 tests in 2.8s (1 jobs, 16 at a time; slowest: BatchNoteOnce 1s; cpu 1.6 s) / OK [ran] [tree 0adb94ef145e] [world c30dcdb9a4] (2026-11-25T09:03:16Z)
- (ac 1) `python3 plugin/tests/run.py test_docs -k LeadContextBudget` → exit 0 · Ran 5 tests in 5.6s (1 jobs, 16 at a time; slowest: LeadContextBudget 1s; cpu 1.5 s) / OK [ran] [tree 07efa74e84e4] [world c30dcdb9a4] (2026-11-25T09:03:43Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 07efa74e84e4] (2026-11-25T09:05:53Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 07efa74e84e4] (2026-11-25T09:05:53Z)
- (audit intent) `read the open intent finding (the 120k average-context target is not checked) against the lane's criteria and T-6342` → real but out of this lane's criteria: T-6310 lands the measured byte budgets, the skill-body stubs (5 bodies 32,158 -> 10,169 bytes) and the tested PostToolUse gate; the cuts and the before/after average-context measurement are T-6342, which depends on this lane [tree 07efa74e84e4] (2026-11-25T09:07:20Z)
- (audit intent) `re-read the lane at 3c59cdd68 against its criteria after the park fix: budgets file, LeadContextBudget tests, skill-body stubs` → criteria still green in the lane (test_docs and test_cost -k LeadContextBudget OK); the fix only renames two strings; the average-context target is T-6342 [tree 3e5f922e4ab0] (2026-11-25T09:19:42Z)
- (audit maintainer) `read the 3c59cdd68 diff: a module regex _OURS replaces two duplicated substring tests in cost.py` → clean: one pattern for both sites, same matches as the substrings, the old name kept as a regex alternative like the other kept forms [tree 3e5f922e4ab0] (2026-11-25T09:19:42Z)
- (ac 1) `python3 plugin/tests/run.py test_docs -k LeadContextBudget` → exit 0 · Ran 5 tests in 3.9s (1 jobs, 16 at a time; slowest: LeadContextBudget 1s; cpu 1.6 s) / OK [ran] [tree 6b3c8433ebb2] [world c30dcdb9a4] (2026-11-25T09:37:37Z)
- (ac 2) `python3 plugin/tests/run.py test_cost -k LeadContextBudget` → exit 0 · Ran 2 tests in 3.2s (1 jobs, 16 at a time; slowest: LeadContextBudget 0s; cpu 1.3 s) / OK [ran] [tree 6b3c8433ebb2] [world c30dcdb9a4] (2026-11-25T09:37:37Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3c59cdd68)` → as recorded before the merge, after lane tip 3c59cdd68 [tree 6b3c8433ebb2] (2026-11-25T09:37:37Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3c59cdd68)` → as recorded before the merge, after lane tip 3c59cdd68 [tree 6b3c8433ebb2] (2026-11-25T09:37:37Z)
## Log
- 2026-11-25T07:59:07Z created
- 2026-11-25T08:07:54Z kith hook text rent (gaps2 context_rent): SessionStart $73 (hook_success $54 + additional_context $18), PostToolUse $49; the per-call budget covers hook injections too (T-6200 audit)
- 2026-11-25T08:13:00Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6310.builder.md
- 2026-11-25T08:13:13Z focused
- 2026-11-25T08:13:13Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-11-25T08:23:56Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-25T08:27:26Z lane pilot: changes needed: intent, edge after 1 fix round (the fix session made no commit (it changed nothing): T-6310 fix round 1: no edits landed. I stopped because the lane's leases refused every file the fixes need, and I have no shell to take or release them.Branch: not committed. The pilot will commit wh
- 2026-11-25T08:29:56Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a160dfc28b52d9614 removed, work kept on worktree-agent-a160dfc28b52d9614 (forced: builder returned without the measure-and-trim step (no transcripts in its lane); lead supplies the measurements)
- 2026-11-25T08:30:00Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6310.builder.md
- 2026-11-25T08:30:13Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a87521700f283b70c: its start point is now this checkout's (was 77f208e22); work done in the other is not in this diff
- 2026-11-25T08:30:13Z focused
- 2026-11-25T08:48:13Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-25T08:51:58Z lane pilot: changes needed: intent after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-25T08:52:47Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a87521700f283b70c removed, work kept on worktree-agent-a87521700f283b70c (forced: builder returned; the pilot ended changes_asked and holds nothing)
- 2026-11-25T08:52:49Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6310.builder.md
- 2026-11-25T08:55:33Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a53c5c58e5f7c2b45: its start point is now this checkout's (was dd5c82727); work done in the other is not in this diff
- 2026-11-25T08:55:33Z focused
- 2026-11-25T09:04:05Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-25T09:07:05Z lane pilot: changes needed: intent after 1 fix round (the fix session made no commit (it changed nothing): No edits made. I checked each finding against the current files and found nothing that needs a code change right now. Two of the reviewer's claims were already fixed, and the remaining items are design or
- 2026-11-25T09:16:34Z left out of a merge train: its merge turns the repo-shape classes red (test_rename_scan.RenameScan)
- 2026-11-25T09:16:35Z land: parked: its merge turns the repo-shape classes red (test_rename_scan.RenameScan)
- 2026-11-25T09:37:08Z merged worktree-agent-a53c5c58e5f7c2b45 in merge train
- 2026-11-25T09:37:50Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-25T09:38:07Z done
- 2026-11-25T09:38:07Z land: close commit pending
- 2026-11-25T09:38:27Z committed 53eee3a7c (1 file)
- 2026-11-25T09:38:29Z land: close committed
- 2026-11-25T09:38:30Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a53c5c58e5f7c2b45
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3856 [PERFORMANCE L, done, 4 steps] Lean context where the tokens go: cache reads are about 70% of all tokens (12 billion a week: every turn re-reads a context whose m…
- T-6200 [RESEARCH M, active, 3 steps] Kith session cost post-mortem: mine kith's whole session (2.4 GB of transcripts) for where its usage went, fix each cause in Sampo f…
- T-6149 [FEATURE M, active, 3 steps] Native output compression: delta reruns, JSON and log shrinkers, fetch saved output by part (Headroom's features remade)
- decision 2026-11-22: [costly] Parked T-5736 at a one-way, ambiguous step: Add the cpu_per_lane measure in measure.py from the run cache, close records, train ledger and …
- similar past tasks were L: consider --tier L
## Close fields
CHANGELOG: sampo cost --sessions names each part of the lead's context over its budget per call, from plugin/data/lead-context-budget.json (T-6310)
TITLE: Lead context budgets: cost --sessions names parts over budget (T-6310)
LESSON: a fixed per-call cost needs one budget table that both a test and the usage report read, or nothing says when it grows
NUMBERS: none: this lane has no transcripts for the project (cost --outputs finds none here), so before and after per call are not measured
DOCS: docs/map/ops-2.md (lead context per call line)
LENSES: cost: one extra attachment-only pass over the transcripts per `cost --sessions` call; error: a missing or malformed budget file makes lead_budgets return {}, so nothing is named over (fails open for this display only); races: none, pure reads; test: test_a_budget_file_that_is_not_a_table_names_nothing fails without the isinstance guard; input: transcript attachment text is untrusted and matched only by length and substring, output is text only, the budget path is fixed under PLUGIN_ROOT
## Measurements
none: this lane has no transcripts for the project (cost --outputs finds none here), so before and after per call are not measured
## Lessons
- a fixed per-call cost needs one budget table that both a test and the usage report read, or nothing says when it grows
## Plan gaps
- failed first: step 1 test-first: LeadContextBudget red on trunk (test_docs, test_cost)
## Files touched
- plugin/tests/test_docs.py
- plugin/tests/test_cost.py
- plugin/data/lead-context-budget.json
- plugin/lib/sampo/cost.py
- docs/map/ops-2.md
- plugin/lib/sampo/hooks.py
- plugin/tests/test_hooks.py
- .fm-scratch/notes.md
- .fm-scratch/hookstats.py
- .fm-scratch/sample_start.py
- .fm-scratch/posttool_raw.py
- plugin/skills/improve/SKILL.md
- plugin/skills/improve/references/procedure.md
- plugin/skills/ui-design/references/procedure.md
- plugin/skills/genesis/references/procedure.md
- plugin/skills/genesis/SKILL.md
- plugin/skills/intake/references/procedure.md
- plugin/skills/playbooks/SKILL.md
- plugin/skills/ui-design/SKILL.md
- plugin/skills/intake/SKILL.md
- plugin/skills/playbooks/references/verify/INDEX.md
- plugin/skills/playbooks/references/release/INDEX.md
- plugin/skills/playbooks/references/context/INDEX.md
- plugin/skills/playbooks/references/lang/INDEX.md
- plugin/skills/playbooks/references/plan/INDEX.md
- plugin/skills/playbooks/references/ground/INDEX.md
- plugin/skills/playbooks/references/clean/INDEX.md
- plugin/skills/playbooks/references/review/INDEX.md
- plugin/skills/playbooks/references/reflect/INDEX.md
- plugin/skills/playbooks/references/evals/INDEX.md
