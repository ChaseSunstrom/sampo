---
id: T-5684
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/lanes.py]
depends_on: []
source: user
created: 2026-11-22T06:09:12Z
updated: 2026-11-22T11:59:20Z
builder_model: haiku
base: 91d6c91699e50cc4dc1a9b07e3f2feea4774b8a8
base_tree: 0ab6f6078ba0d104f4f3b22bacfc5291b4bbeabd
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-11-22T06:28:40Z
plan0_scope: [plugin/lib/sampo/lanes.py]
review_tree: 4473a039ebbc
builder_returned: 2026-11-22T06:59:27Z
reviewed_tip: e3aeff5add7cfdd2dbf409eb1c9e8c1f13f2a7fb
accepted_at: 1795330854.6
lane_stop: merged 2026-11-22T08:00:17Z
verified: strong
unproven: [perf-typed]
---
# Resume brief for recovered lanes: a recovered lane's brief carries what the last builder…
## Raw request
> PERFORMANCE: Resume brief for recovered lanes: a recovered lane's brief carries what the last builder did (commits, evidence, the refusal it stopped on) so the next builder skips re-reading; 39 of 100 builders were recoveries (~2 Mtok a day)
> CONTEXT: the user 2026-11-22: "automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "pedal to the metal". Mined from 331 subagent transcripts (2026-11-18 to 11-21) in ~/.cache/claude-ops/automation-builders.md; savings in Mtok a day of cache reads, ~170 a day in all.
## Interpretation
Reading 1: a recovered or resumed lane brief (resume() lanes.py:1497-1557 calls builder_brief with resume_branch and after, :3146) carries, in its Resume section (:3253-3258) and Why it came back section (:3259-3260), what the last builder did: the commits on its branch since where it left the base (log with a stat summary), the Steps ticked and the current one, the last evidence lines (Verification evidence, core.py:4688 Brief.evidence), and the refusal it stopped on; so the next builder skips re-reading. Reading 2: store a progress file at stop time. Ruled out: every fact is derivable at resume time from the branch, the task file and the ledger, and a stored copy goes stale. Gap to close: resume() resets the lane keys before the new brief (reset() at :1543-1553 removes lane_stop), so the stop mark and the last refusal (_last_refusal lanes.py:4594, recovery_after :4549) must be read before that reset, and the after text already carries the cause for recover() (:1384-1403) but not for a plain resume.
## Assumptions (confidence)
## Acceptance criteria
- [x] a resumed lane brief lists the commits on its branch since the base (with a stat summary), capped with the count left out — verify with `python3 plugin/tests/run.py test_lanes -k test_resume_brief_lists_what_the_last_builder_committed`
- [x] it shows the steps done and the current one and the last evidence lines recorded, so the next builder skips re-reading them — verify with `python3 plugin/tests/run.py test_lanes -k test_resume_brief_shows_steps_and_evidence`
- [x] it names the refusal or stop the last builder ended on, read before resume resets the lane (plain resume too, not only recover) — verify with `python3 plugin/tests/run.py test_lanes -k test_resume_brief_names_the_stop_and_the_refusal`
- [x] a first brief (no resume branch) is unchanged and the whole resume block stays under RESUME_MAX bytes — verify with `python3 plugin/tests/run.py test_lanes -k test_resume_state_is_bounded_and_a_first_brief_has_none`
## Non-goals
No new stored state or ledger event. No change to when a lane is recovered or how often (RECOVERIES_MAX). No change to the WIP commit or the branch merge rule text (T-5475). Not the contract copy (T-5595) or opening calls (T-5594).
## Approach (options → choice → why)
1) Git only: commits and diff stat in the Resume section. Fails if the next builder still re-reads the task file for which step it was on and what ran green, and what refusal stopped it (the 39 of 100 recoveries that read about 70 k chars before the first edit).
2) Use what exists: one helper resume_state(p, b, base, branch) that returns Resume lines from git log --stat on the merge-base of base and the branch (at most 12 commits, 20 files), b.steps() (done, current), the last 6 of b.evidence(), and the stop line captured in resume() before reset() (b.meta lane_stop plus _last_refusal); capped at RESUME_MAX 3000 bytes with c.fit and c.plain on every line, redacted by the brief own c.redact (:3312); called from the existing Resume block, nothing stored. Fails if the branch has hundreds of commits or huge stat lines (the caps cut and say how many were left out) or a log line carries a secret (redact covers the whole brief).
3) Do less: only name the cause in Why it came back for every resume, not just recover(). Cheap, but leaves the builder to reconstruct commits, steps and evidence itself: fails the aim.
Choice 2 (85%): all the data exists; this only gathers it into the brief, bounded.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, docs/map/files-lib-4.md; past FIXes T-3994, T-3995, T-5444, T-5471, T-5472.
## Execution prompt
## Steps
1. [x] Tests first (red) in plugin/tests/test_lanes.py class Lanes (:32) beside the resume tests (:1470-1520, helper stopped_builder :1092, which leaves wip.py in the lane): the four tests named in the criteria; the existing T-5475 tests (test_builder.py:62-76) must stay green
2. [x] lanes.py resume() (:1497-1557): before reset() (:1543) read stop = b.meta.get(lane_stop) and _last_refusal(p, b.id) and pass them to builder_brief through the after text (recover() already passes a cause in after, :1384-1403: keep that text and add the new lines under it, never twice)
3. [x] lanes.py: add RESUME_MAX = 3000 and resume_state(p, b, base, branch) near builder_brief (:3146): commits via _git log --stat --format from the common ancestor of base and the branch to the branch, steps from b.steps(), evidence from b.evidence()[-6:], each line c.plain and c.fit; builder_brief appends its lines to the Resume block (:3253-3258) only when resume_branch is set
4. [x] Run test_lanes -k resume, test_builder -k resume, test_lanes -k recover; then brief a recovered scratch lane and note the added bytes for NUMBERS
## Resume here
<!-- auto -->
- 2026-11-22T06:52:26Z step 4/4: Run test_lanes -k resume, test_builder -k resume, test_lanes -k recover; then brief a recovered scratch lane and note the added bytes for NUMBERS
- git: worktree-agent-ae09347362906b703; 1 uncommitted: plugin/tests/test_lanes.py
- touched since last checkpoint: .fm-scratch/round1.sh, plugin/tests/test_lanes.py
## Docs impact
none: only plugin/lib/sampo/lanes.py and plugin/tests/test_lanes.py changed; no docs/map, MASTER.md or hooks.json.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes -k test_resume_` → ✗ exit 1 · Ran 9 tests in 17.5s (9 jobs, 16 at a time; slowest: Lanes.test_resume_state_is_bounded_and_a_first_brief_has_none 1s, Lanes.test_resume_refuses_a_liv … test_resume_keeps_the_work_frees_the_folder_and_briefs_from_the_branch 1s; cpu 8.1 s; waited 8 s of 17 s wall for a slot (46%), 33 s summed over jobs) / FAILED (4 classes: test_lanes.Lanes.test_resume_brief_lists_what_the_last_builder_committed, test_lanes.Lanes.test_resume_brief_names_the_stop_and_the_refusal, test_lanes.Lanes.test_resume_brief_shows_steps_and_evidence, test_lanes.Lanes.test_resume_state_is_bounded_and_a_first_brief_has_none) [ran] [tree 21147eb9cfd2] [world c30dcdb9a4] (2026-11-22T06:32:12Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k test_resume_brief_names_the_stop_and_the_refusal` → exit 0 · Ran 1 tests in 5.4s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.4 s) / OK [ran] [tree 17f4176fa2d8] [world c30dcdb9a4] (2026-11-22T06:32:58Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k test_resume_` → ✗ exit 1 · Ran 9 tests in 21.9s (9 jobs, 16 at a time; slowest: Lanes.test_resume_state_is_bounded_and_a_first_brief_has_none 1s, Lanes.test_resume_refuses_a_live_builder_unless_forced_with_a_reason 1s, Lanes.test_resume_keeps_the_work_frees_the_folder_and_briefs_from_the_branch 1s; cpu 4.9 s; waited 19 s of 22 s wall for a slot (85%), 61 s summed over jobs) / FAILED (1 classes: test_lanes.Lanes.test_resume_brief_lists_what_the_last_builder_committed) [ran] [tree 17f4176fa2d8] [world c30dcdb9a4] (2026-11-22T06:33:25Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k test_resume_` → exit 0 · Ran 9 tests in 13.0s (9 jobs, 16 at a time; slowest: Lanes.test_resume_brief_lists_what_the_last_builder_committed 1s, Lanes.test_resume_state_is_bounded_and_a_first_brief_has_none 1s, Lanes.test_resume_keeps_the_work_frees_the_folder_and_briefs_from_the_branch 1s; cpu 4.9 s; waited 11 s of 13 s wall for a slot (84%), 54 s summed over jobs) / OK [ran] [tree 4473a039ebbc] [world c30dcdb9a4] (2026-11-22T06:34:53Z)
- (step 4) `bash .fm-scratch/step4.sh` → exit 0 · Ran 13 tests in 13.1s (2 jobs, 16 at a time; slowest: LaneRecovery 9s, Lanes 1s; cpu 5.1 s; waited 11 s of 13 s wall for a slot (85%), 12 s summed over jobs) / OK [ran] [tree 4473a039ebbc] [world c30dcdb9a4] (2026-11-22T06:36:42Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k test_resume_brief_lists_what_the_last_builder_committed` → exit 0 · Ran 1 tests in 11.1s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.3 s; waited 9 s of 11 s wall for a slot (82%), 9 s summed over jobs) / OK [ran] [tree 4473a039ebbc] [world c30dcdb9a4] (2026-11-22T06:38:07Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k test_resume_brief_shows_steps_and_evidence` → exit 0 · Ran 1 tests in 3.5s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.3 s) / OK [ran] [tree 4473a039ebbc] [world c30dcdb9a4] (2026-11-22T06:38:13Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k test_resume_brief_names_the_stop_and_the_refusal` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.3 s) / OK [ran] [tree 4473a039ebbc] [world c30dcdb9a4] (2026-11-22T06:38:16Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k test_resume_state_is_bounded_and_a_first_brief_has_none` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.5 s) / OK [ran] [tree 4473a039ebbc] [world c30dcdb9a4] (2026-11-22T06:38:20Z)
- (audit intent) `sampo:fm-reviewer ae3244430814984ab` → approve with nits, 3 findings [tree 4473a039ebbc] (2026-11-22T06:47:02Z)
- (audit adversary) `sampo:fm-reviewer ae3244430814984ab` → approve with nits, 3 findings [tree 4473a039ebbc] (2026-11-22T06:47:02Z)
- (audit edge) `sampo:fm-reviewer ae3244430814984ab` → approve with nits, 4 findings [tree 4473a039ebbc] (2026-11-22T06:47:02Z)
- (audit operator) `sampo:fm-reviewer ae3244430814984ab` → approve with nits, 3 findings [tree 4473a039ebbc] (2026-11-22T06:47:02Z)
- (audit maintainer) `sampo:fm-reviewer ae3244430814984ab` → approve with nits, 1 finding [tree 4473a039ebbc] (2026-11-22T06:47:02Z)
- (step 4) `bash .fm-scratch/round1.sh` → ✗ exit 1 · Ran 14 tests in 26.9s (14 jobs, 16 at a time; slowest: Lanes.test_resume_state_cuts_multibyte_text_at_a_whole_character 1s, Lanes.test_resume_state_is_bounded_and_a_first_brief_has_none 1s, Lanes.test_resume_keeps_the_work_frees_the_folder_and_briefs_from_the_branch 1s; cpu 7.2 s; waited 23 s of 27 s wall for a slot (87%), 146 s summed over jobs) / FAILED (3 classes: test_lanes.Lanes.test_resume_says_a_conflicted_stop_in_one_exact_sentence, test_lanes.Lanes.test_resume_says_a_guard_stop_in_one_exact_sentence, test_lanes.Lanes.test_resume_takes_a_postmerge_red_as_the_refusal_reason) [ran] [tree 8bf140f1b6a4] [world c30dcdb9a4] (2026-11-22T06:51:17Z)
- (step 4) `bash .fm-scratch/round1.sh` → ✗ exit 1 · Ran 14 tests in 33.4s (14 jobs, 16 at a time; slowest: Lanes.test_resume_brief_lists_what_the_last_builder_committed 2s, Lanes.test_resume_state_is_bounded_and_a_first_brief_has_none 1s, Lanes.test_resume_state_cuts_multibyte_text_at_a_whole_character 1s; cpu 7.2 s; waited 29 s of 33 s wall for a slot (87%), 120 s summed over jobs) / FAILED (1 classes: test_lanes.Lanes.test_resume_takes_a_postmerge_red_as_the_refusal_reason) [ran] [tree c7f0ee48da75] [world c30dcdb9a4] (2026-11-22T06:52:25Z)
- (step 4) `bash .fm-scratch/round1.sh` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: PostMergeVerify 0s; cpu 1.2 s) / OK [ran] [tree f0d7c7a2cec9] [world c30dcdb9a4] (2026-11-22T06:56:48Z)
- (step 4) `bash .fm-scratch/step4.sh` → exit 0 · Ran 13 tests in 11.5s (2 jobs, 16 at a time; slowest: LaneRecovery 10s, Lanes 1s; cpu 5.2 s) / OK [ran] [tree f0d7c7a2cec9] [world c30dcdb9a4] (2026-11-22T06:57:20Z)
- (step 4) `bash .fm-scratch/round1.sh` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: PostMergeVerify 0s; cpu 1.2 s) / OK [ran] [tree 0a95654dee7b] [world c30dcdb9a4] (2026-11-22T06:58:30Z)
- (step 4) `bash .fm-scratch/step4.sh` → exit 0 · Ran 13 tests in 9.7s (2 jobs, 16 at a time; slowest: LaneRecovery 8s, Lanes 1s; cpu 5.1 s) / OK [ran] [tree 0a95654dee7b] [world c30dcdb9a4] (2026-11-22T06:58:52Z)
- (audit intent) `re-read criteria against round-1 fix e3aeff5ad` → a recovered lane's brief carries the last builder's commits, evidence and the refusal it stopped on [tree 0a95654dee7b] (2026-11-22T07:00:53Z)
- (audit adversary) `checked the stale-reason finding` → postmerge_red named first only when stamped at or after the mark; else the ledger refusal [tree 0a95654dee7b] (2026-11-22T07:00:53Z)
- (audit edge) `walked cut and multibyte tests` → 24-commit cut keeps steps and evidence ahead of the stat; multibyte cut safe; redacted before fit [tree 0a95654dee7b] (2026-11-22T07:00:53Z)
- (audit operator) `read the resume sentence` → names git log base..branch and the exact refusal [tree 0a95654dee7b] (2026-11-22T07:00:53Z)
- (audit maintainer) `read _refusal_reason and stop_mark` → residuals: train.py:1728 bypasses stop_mark, recovery_after has no stamp check (follow-up) [tree 0a95654dee7b] (2026-11-22T07:00:54Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k test_resume_brief_lists_what_the_last_builder_committed` → exit 0 · Ran 1 tests in 1.1s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 0.9 s) / OK [ran] [tree 7b8934b01376] [world c30dcdb9a4] (2026-11-22T11:58:58Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k test_resume_brief_shows_steps_and_evidence` → exit 0 · Ran 1 tests in 1.0s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 0.8 s) / OK [ran] [tree 7b8934b01376] [world c30dcdb9a4] (2026-11-22T11:58:58Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k test_resume_brief_names_the_stop_and_the_refusal` → exit 0 · Ran 1 tests in 1.1s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 0.9 s) / OK [ran] [tree 7b8934b01376] [world c30dcdb9a4] (2026-11-22T11:58:58Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k test_resume_state_is_bounded_and_a_first_brief_has_none` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.1 s) / OK [ran] [tree 7b8934b01376] [world c30dcdb9a4] (2026-11-22T11:58:58Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e3aeff5ad)` → as recorded before the merge, after lane tip e3aeff5ad [tree 7b8934b01376] (2026-11-22T11:58:58Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e3aeff5ad)` → as recorded before the merge, after lane tip e3aeff5ad [tree 7b8934b01376] (2026-11-22T11:58:58Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e3aeff5ad)` → as recorded before the merge, after lane tip e3aeff5ad [tree 7b8934b01376] (2026-11-22T11:58:58Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e3aeff5ad)` → as recorded before the merge, after lane tip e3aeff5ad [tree 7b8934b01376] (2026-11-22T11:58:58Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e3aeff5ad)` → as recorded before the merge, after lane tip e3aeff5ad [tree 7b8934b01376] (2026-11-22T11:58:58Z)
## Log
- 2026-11-22T06:09:12Z created
- 2026-11-22T06:21:40Z set scope=['plugin/lib/sampo/lanes.py']
- 2026-11-22T06:21:45Z planned: it has criteria and steps
- 2026-11-22T06:21:52Z step 3 text: lanes.py: add RESUME_MAX = 3000 and resume_state(p, b, base, branch) near builder_brief (:3146): commits via c._git or _git log --stat --format on merge-base(base, branch)..branch, steps from b.steps(), evidence from b.evidence()[-6:], each line c.plain and c.fit; builder_brief appends its lines to the Resume block (:3253-3258) only when resume_branch is set → lanes.py: add RESUME_MAX = 3000 and resume_state(p, b, base, branch) near builder_brief (:3146): commits via _git log --stat --format from the common ancestor of base and the branch to the branch, steps from b.steps(), evidence from b.evidence()[-6:], each line c.plain and c.fit; builder_brief appends its lines to the Resume block (:3253-3258) only when resume_branch is set
- 2026-11-22T06:21:55Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5684.builder.md
- 2026-11-22T06:28:40Z focused
- 2026-11-22T06:28:40Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-11-22T06:42:30Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T08:00:17Z merged worktree-agent-ae09347362906b703 in merge train
- 2026-11-22T11:58:39Z scope: widened by the lane diff reviewed and merged at tip e3aeff5ad (land)
- 2026-11-22T11:59:02Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T11:59:12Z done
- 2026-11-22T11:59:12Z land: close commit pending
- 2026-11-22T11:59:19Z committed b2903fcda (1 file)
- 2026-11-22T11:59:19Z land: close committed
- 2026-11-22T11:59:20Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ae09347362906b703
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5685 [PERFORMANCE M, active, 4 steps] One short startup line for fm-* agents: the SessionStart and compaction context for…
- T-5686 [PERFORMANCE M, planned, 4 steps] Auto-evidence recognises more command shapes: a test command already run green at the…
- T-5682 [PERFORMANCE M, planned, 4 steps] Code-start card in the builder contract and brief: the brief carries the outline of each…
- decision 2026-11-01: [cites: user steer 2026-11-01: decision on the cold-read rule: keep it, make it reliable (Haiku first, Sonnet decides on FAIL; a FAIL quotes the lin…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, plugin/tests/test_lane_overlap.py, pl…
## Close fields
CHANGELOG: A resumed lane's brief now lists what its last builder committed, the steps done, the last evidence and why it stopped, so the next builder skips re-reading (T-5684).
TITLE: Resumed brief carries what the last builder did (T-5684)
LESSON: A resume brief states the branch's state, read now from git and the ledger, bounded and redacted, instead of asking the next builder to rediscover it.
NUMBERS: Resume block of a resumed brief: prose only → prose plus state capped at 3000 bytes (RESUME_MAX; test_resume_state_is_bounded holds a 14-commit, 6-evidence stress brief under it); first briefs unchanged, none added.
DOCS: none: only plugin/lib/sampo/lanes.py and plugin/tests/test_lanes.py changed; no docs/map, MASTER.md or hooks.json.
## Measurements
Resume block of a resumed brief: prose only → prose plus state capped at 3000 bytes (RESUME_MAX; test_resume_state_is_bounded holds a 14-commit, 6-evidence stress brief under it); first briefs unchanged, none added.
## Lessons
- A resume brief states the branch's state, read now from git and the ledger, bounded and redacted, instead of asking the next builder to rediscover it.
## Plan gaps
- failed first: step 1 Tests first (red) in plugin/tests/test_lanes.py class Lanes (:32) beside the resume tests (:1470-15…
- failed first: step 3 lanes.py: add RESUME_MAX = 3000 and resume_state(p, b, base, branch) near builder_brief (:3146): co…
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/lanes.py
- .fm-scratch/step4.sh
- .fm-scratch/round1.sh
