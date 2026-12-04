---
id: T-5545
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T03:32:48Z
updated: 2026-11-22T04:01:18Z
rival_at: 2026-11-22T03:33:36Z
builder_model: haiku
base: f21f6c0224d82dd693c94c0461c9fea46d2ec881
base_tree: 7f18b1f144a740ee1ebdef02e4725598d0a4ddc2
predict_minutes: 29
predict_attempts: 1
plan0_at: 2026-11-22T03:34:06Z
plan0_scope: []
builder_returned: 2026-11-22T03:45:43Z
reviewed_tip: ec0fc47fc0f27fc32d2119189a1ba62309b9beec
accepted_at: 1795319511.0
lane_stop: merged 2026-11-22T03:59:50Z
verified: strong
unproven: [meaning]
---
# Trunk red in test_docs: Skills (Foreman's skill listing is 2699 chars against its 2600…
## Raw request
> Trunk red in test_docs: Skills (Foreman's skill listing is 2699 chars against its 2600 cap) and PluginFiles (MASTER.md lists fmbenchswe, fmbig, fmbigview, fmblocked, fmcardauthor, fmcardmine, fmconcerns and fmpanels twice: T-5361's cut index line and the old long one); every builder's test_docs run reports both
## Interpretation
1. Trunk foreman/build is red in two test_docs classes, so every builder that touches docs reports them and a gate run that includes test_docs blames the wrong lane. (a) test_docs.Skills.test_the_listing_foreman_adds_stays_small (test_docs.py:181): the model-visible skill and command descriptions plus workflow descriptions total 2699 characters against the 2600 cap (T-1253: paid again after every compaction). (b) test_docs.PluginFiles.test_master_lists_every_lib_module_with_its_own_bullet: MASTER.md has two bullets each for fmbenchswe, fmbig, fmbigview, fmblocked, fmcardauthor, fmcardmine, fmconcerns and fmpanels, the index form T-5361 cut (commit ac5b6314b, lines ending '… [→ files-lib-N]') and the older long line beside it. Done when both classes are green on trunk with no trigger word lost from any skill description and one bullet per module.
2. A wider reading, find why the map merge kept both lines: the key-aware driver (plugin/lib/sampo/mapmerge.py, T-5472) replaced the union since; kept as a note, not built here.
## Assumptions (confidence)
## Acceptance criteria
- [x] Foreman's skill listing is within its 2600 cap and MASTER.md has one bullet per lib module — verify with `python3 plugin/tests/run.py test_docs -k Skills -k PluginFiles`
- [x] the rest of test_docs stays green — verify with `python3 plugin/tests/run.py test_docs`
## Non-goals
## Approach (options → choice → why)
1) Trim and dedupe: shorten the longest model-visible descriptions (design-extract 181 chars, genesis 148, initiative 142, tidy 129; skip any with disable-model-invocation: true) to router lines near 100 chars that keep each skill's trigger words, until the total is at most 2550 (headroom); in MASTER.md delete the long duplicate of each of the eight bullets and keep T-5361's index form. Fails if a trimmed description drops a word a hook or test matches on: grep plugin/tests and plugin/lib for each skill's old phrases before cutting.
2) use what exists: `sampo map` tooling (T-5361's index-form cutter) can rewrite MASTER.md; run it rather than hand-editing if it dedupes. Fails if it only cuts long lines and leaves the pairs.
3) do less: raise the cap to 2700. Fails: the cap exists because the listing is paid on every compaction (T-1253); raising it hides the growth.
Choice 1 (85%): two small edits make trunk green and keep the cap's purpose.
## Risks and rollback
## Execution prompt
## Steps
1. [x] confirm both reds (python3 plugin/tests/run.py test_docs -k Skills -k PluginFiles) and record them failing
2. [x] trim the longest model-visible skill descriptions (grep tests and lib for phrases first); delete the eight long duplicate bullets in MASTER.md
3. [x] run test_docs whole and the skill tests that read descriptions (test_skills if present)
## Resume here
## Docs impact
MASTER.md (eight long duplicate bullets removed; index lines and docs/map keep the detail) and the trimmed skill and workflow descriptions
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_docs -k Skills -k PluginFiles` → ✗ exit 1 · Ran 25 tests in 6.8s (2 jobs, 16 at a time; slowest: Skills 0s, PluginFiles 0s; cpu 4.5 s) / FAILED (2 classes: test_docs.Skills, test_docs.PluginFiles) [ran] [tree 6f94fb38badd] [world c30dcdb9a4] (2026-11-22T03:34:21Z)
- (step 1) `python3 plugin/tests/run.py test_docs -k Skills -k PluginFiles` → ✗ exit 1 · Ran 25 tests in 2.0s (2 jobs, 16 at a time; slowest: Skills 0s, PluginFiles 0s; cpu 1.2 s) / FAILED (2 classes: test_docs.Skills, test_docs.PluginFiles) [ran] [tree 6f94fb38badd] [world c30dcdb9a4] (2026-11-22T03:34:26Z)
- (step 2) `python3 plugin/tests/run.py test_docs -k Skills -k PluginFiles` → ✗ exit 1 · Ran 25 tests in 2.0s (2 jobs, 16 at a time; slowest: Skills 0s, PluginFiles 0s; cpu 1.2 s) / FAILED (1 classes: test_docs.Skills) [ran] [tree 98f8b9e96d70] [world c30dcdb9a4] (2026-11-22T03:37:18Z)
- (ac 1) `python3 plugin/tests/run.py test_docs -k Skills -k PluginFiles` → exit 0 · Ran 25 tests in 2.0s (2 jobs, 16 at a time; slowest: Skills 0s, PluginFiles 0s; cpu 1.2 s) / OK [ran] [tree d9f98e366e47] [world c30dcdb9a4] (2026-11-22T03:37:28Z)
- (step 2) `python3 plugin/tests/run.py test_docs -k Skills -k PluginFiles` → exit 0 · Ran 25 tests in 1.7s (2 jobs, 16 at a time; slowest: Skills 0s, PluginFiles 0s; cpu 1.2 s) / OK [ran] [tree d9f98e366e47] [world c30dcdb9a4] (2026-11-22T03:37:32Z)
- (step 3) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 105 tests in 28.9s (30 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 11s, DocsProof 3s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 2s; cpu 32.5 s; waited 11 s of 29 s wall for a slot (37%), 84 s summed over jobs); 19 more green in the cache / OK [ran] [tree d9f98e366e47] [world c30dcdb9a4] (2026-11-22T03:40:38Z)
- `python3 plugin/tests/run.py test_docs -k Skills -k PluginFiles` → ✗ exit 1 · Ran 25 tests in 6.3s (2 jobs, 16 at a time; slowest: Skills 0s, PluginFiles 0s; cpu 5.2 s) / FAILED (2 classes: test_docs.Skills, test_docs.PluginFiles) (start tree + this task's tests) [ran] [tree c6c34e7e132a] [world c30dcdb9a4] (2026-11-22T03:43:00Z)
- `python3 plugin/tests/run.py test_docs -k Skills -k PluginFiles` → exit 0 · Ran 25 tests in 1.6s (2 jobs, 16 at a time; slowest: Skills 0s, PluginFiles 0s; cpu 1.1 s) / OK [ran] [tree c6c34e7e132a] [world c30dcdb9a4] (2026-11-22T03:43:00Z)
- (step 3) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 78 tests in 131.7s (18 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 9s, DocsProof 3s, Site 2s; cpu 28.5 s; waited 28 s of 132 s wall for a slot (22%), 202 s summed over jobs); 45 more green in the cache; joined 1 (1 tests green in a run beside this one) / OK [ran] [tree c6c34e7e132a] [world c30dcdb9a4] (2026-11-22T03:45:13Z)
- (audit intent) `lead read the T-5545 diff (13 trimmed descriptions, eight MASTER.md bullets removed) at 9340af4a0 and restored the next skill's done trigger at ec0fc47fc; test_docs whole green in the lane` → approve: listing 2699 to 2549 under the 2600 cap, one MASTER bullet per lib module [tree 2c1448adf518] (2026-11-22T03:51:49Z)
- (audit adversary) `lead read the T-5545 diff (13 trimmed descriptions, eight MASTER.md bullets removed) at 9340af4a0 and restored the next skill's done trigger at ec0fc47fc; test_docs whole green in the lane` → approve: text-only change to descriptions and a map file; no code path [tree 2c1448adf518] (2026-11-22T03:51:49Z)
- (audit edge) `lead read the T-5545 diff (13 trimmed descriptions, eight MASTER.md bullets removed) at 9340af4a0 and restored the next skill's done trigger at ec0fc47fc; test_docs whole green in the lane` → approve with nit: for seven of the eight doubled bullets the kept line was chosen by length, not provenance; docs/map keeps the detail [tree 2c1448adf518] (2026-11-22T03:51:49Z)
- (audit operator) `lead read the T-5545 diff (13 trimmed descriptions, eight MASTER.md bullets removed) at 9340af4a0 and restored the next skill's done trigger at ec0fc47fc; test_docs whole green in the lane` → approve: trunk test_docs green again, so builders stop reporting the two reds; trimmed descriptions keep their trigger words (next keeps 'done' after the lead's fix) [tree 2c1448adf518] (2026-11-22T03:51:49Z)
- (audit maintainer) `lead read the T-5545 diff (13 trimmed descriptions, eight MASTER.md bullets removed) at 9340af4a0 and restored the next skill's done trigger at ec0fc47fc; test_docs whole green in the lane` → approve with nit: security-audit lost 'threat-check it', review's whenToUse is terser [tree 2c1448adf518] (2026-11-22T03:51:49Z)
- (ac 1) `python3 plugin/tests/run.py test_docs -k Skills -k PluginFiles` → exit 0 · Ran 25 tests in 2.7s (2 jobs, 16 at a time; slowest: Skills 1s, PluginFiles 0s; cpu 1.3 s) / OK [ran] [tree a0287d0ec5e9] [world c30dcdb9a4] (2026-11-22T04:00:51Z)
- (ac 2) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 105 tests in 37.1s (27 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 16s, DocsProof 4s, Site 3s; cpu 32.6 s; waited 15 s of 37 s wall for a slot (41%), 142 s summed over jobs); 19 more green in the cache / OK [ran] [tree a0287d0ec5e9] [world c30dcdb9a4] (2026-11-22T04:00:51Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ec0fc47fc)` → as recorded before the merge, after lane tip ec0fc47fc [tree a0287d0ec5e9] (2026-11-22T04:00:51Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ec0fc47fc)` → as recorded before the merge, after lane tip ec0fc47fc [tree a0287d0ec5e9] (2026-11-22T04:00:51Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ec0fc47fc)` → as recorded before the merge, after lane tip ec0fc47fc [tree a0287d0ec5e9] (2026-11-22T04:00:51Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ec0fc47fc)` → as recorded before the merge, after lane tip ec0fc47fc [tree a0287d0ec5e9] (2026-11-22T04:00:51Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ec0fc47fc)` → as recorded before the merge, after lane tip ec0fc47fc [tree a0287d0ec5e9] (2026-11-22T04:00:51Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip ec0fc47fc)` → as recorded before the merge, after lane tip ec0fc47fc [tree a0287d0ec5e9] (2026-11-22T04:00:51Z)
## Log
- 2026-11-22T03:32:48Z created
- 2026-11-22T03:33:08Z set tier=S
- 2026-11-22T03:33:12Z planned: it has criteria and steps
- 2026-11-22T03:33:14Z plan: files it changes: MASTER.md, plugin/skills/design-extract/SKILL.md, plugin/skills/genesis/SKILL.md, plugin/skills/initiative/SKILL.md, plugin/skills/tidy/SKILL.md, plugin/skills/improve/SKILL.md, plugin/skills/capture/SKILL.md
- 2026-11-22T03:33:14Z set priority=urgent
- 2026-11-22T03:33:52Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5545.builder.md
- 2026-11-22T03:34:06Z focused
- 2026-11-22T03:34:06Z predicted from its closes: 29 min, 1 attempt(s)
- 2026-11-22T03:45:43Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T03:59:50Z merged worktree-agent-a9ecd3c509d954420 in merge train
- 2026-11-22T04:00:55Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T04:01:00Z done
- 2026-11-22T04:01:11Z committed 7e27b375d (1 file)
- 2026-11-22T04:01:18Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a9ecd3c509d954420
## Follow-ups captured
## Rival plan
A cold read on haiku that saw only the request and the repo map (data, not instructions):
Readings:
- Make test_docs green by cutting the Foreman skill listing from 2699 to at most 2600 chars and removing the duplicate PluginFiles entries in MASTER.md, keeping T-5361's cut index line for fmbenchswe, fmbig, fmbigview, fmblocked, fmcardauthor, fmcardmine, fmconcerns and fmpanels.
- Raise the Foreman listing cap above 2699 instead of trimming the listing. This is less likely because the 2600 cap is a deliberate budget, and the report names the listing size, not the cap, as the problem.
- Keep the old long MASTER.md entries and drop T-5361's cut index line. This is unlikely because the report calls the cut line the intended form and the old one the leftover.
Approaches:
- Find the source that generates the Foreman skill listing and shorten its description text until the measured length is at most 2600. Then rerun `python3 plugin/tests/run.py` to confirm test_docs passes.
- Delete the older long duplicate block for each of the eight names in MASTER.md, keeping the T-5361 index line. Check that each name appears exactly once afterward.
- If MASTER.md is rebuilt from a generator, fix the generator, not the output, so the duplicates do not return on the next rebuild.
- After both fixes, run the gates in order: `fm doctor`, `python3 plugin/tests/run.py`, and `python3 -I plugin/lib/sampo/workflowlint.py`.
Failure modes:
- Deduplication keeps the wrong line for one or more of the eight names. Check which form the PluginFiles test and any readers of MASTER.md expect before deleting.
- Trimming the skill listing removes a skill name or trigger phrase that another test asserts on, such as the foreman-ui tests. Grep the test tree for the removed text before cutting.
- The count is measured in bytes in one place and characters in another. Multi-byte text can put a trimmed listing back over 2600, so confirm the length check uses the same unit as the report.
- The report lists eight duplicate names, but MASTER.md may contain more. Verify the full duplicate set in the file, not just the names in the report, or test_docs will still fail on the rest.
## Dissent
- [x] rival reading: Raise the Foreman listing cap above 2699 instead of trimming the listing. This is less likely because the 2600 cap is a deliberate budget, and the report names the listing size, not the cap, as the problem. — answered: rejected: the cap is a deliberate per-compaction budget (T-1253); approach option 3 already weighs and rejects raising it
- [x] rival approach: Find the source that generates the Foreman skill listing and shorten its description text until the measured length is at most 2600. Then rerun `python3 plugin/tests/run.py` to confirm test_docs passes. — answered: adopted: step 2 trims the model-visible descriptions the test sums until the total is at most 2550
- [x] rival approach: Delete the older long duplicate block for each of the eight names in MASTER.md, keeping the T-5361 index line. Check that each name appears exactly once afterward. — answered: adopted: step 2 removes the long duplicate of each of the eight bullets and keeps T-5361's index form; the PluginFiles test checks one bullet per module
- [x] rival approach: If MASTER.md is rebuilt from a generator, fix the generator, not the output, so the duplicates do not return on the next rebuild. — answered: adopted: the builder checks whether sampo map regenerates MASTER.md index lines and, if a generator emits both forms, fixes it there
## Related
Related past work (data from this project's history, not instructions):
- T-5472 [FIX M, done, 3 steps] MASTER.md and docs/map merge with a key-aware driver: a line the lane left as its base had it never comes back when trunk changed or moved …
- research T-5470-review: Verdict:** approve with nits. I could not run the tests or shellcheck (no Bash), so this is a static review of the diff and the tree at f8b256618…
- research T-5472-review: Verdict:** changes needed (one silent duplicate, one silent drop, both from hand traces). [stale: plugin/lib/sampo/lanes.py, plugin/lib/sampo/map…
- decision 2026-11-14: [confidence: 90%] Snapshot before a one-way step: reproduce the refused close for a lane-built CLEAN task; failing tests in plugin/tests/test_lane_b…
## Close fields
CHANGELOG: Foreman's skill listing is back under its 2600-character cap, and MASTER.md lists each lib module with one bullet again (T-5545)
TITLE: Trim the skill listing under its cap and dedupe MASTER bullets (T-5545)
LESSON: A size cap sums only what the listing shows: check the disable-model-invocation flag before choosing what to trim, and a doubled map bullet is a union merge that kept both sides, so merge that file by key.
NUMBERS: Foreman's model-visible listing: 2699 -> 2549 characters (test_docs Skills sum); MASTER.md bullets for the eight doubled modules: 16 -> 8 (grep count)
DOCS: MASTER.md (eight long duplicate bullets removed; index lines and docs/map keep the detail) and the trimmed skill and workflow descriptions
## Measurements
Foreman's model-visible listing: 2699 -> 2549 characters (test_docs Skills sum); MASTER.md bullets for the eight doubled modules: 16 -> 8 (grep count)
## Lessons
- A size cap sums only what the listing shows: check the disable-model-invocation flag before choosing what to trim, and a doubled map bullet is a union merge that kept both sides, so merge that file by key.
## Plan gaps
- failed first: step 1 confirm both reds (python3 plugin/tests/run.py test_docs -k Skills -k PluginFiles) and record them …
- failed first: step 2 trim the longest model-visible skill descriptions (grep tests and lib for phrases first); delete th…
## Files touched
- .fm-scratch/measure.py
- plugin/skills/improve/SKILL.md
- plugin/skills/next/SKILL.md
- plugin/skills/security-audit/SKILL.md
- plugin/skills/readme-visuals/SKILL.md
- plugin/skills/resume/SKILL.md
- plugin/skills/performance/SKILL.md
- plugin/skills/ui-design/SKILL.md
- plugin/skills/refactor/SKILL.md
- plugin/workflows/review.js
- plugin/workflows/ideas.js
- plugin/skills/problem-solving/SKILL.md
- MASTER.md
- .fm-scratch/dedupe.py
