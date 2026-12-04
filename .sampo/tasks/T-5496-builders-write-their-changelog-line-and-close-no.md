---
id: T-5496
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T01:04:55Z
updated: 2026-12-01T17:04:14Z
base_note: Calibration: this plan states Choice 65% where PERFORMANCE M closes (107) held on the first finish 95% of the time: 30 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
rival_at: 2026-11-22T02:17:19Z
rival_split: true
builder_model: haiku
base: 5057c6f1fca73eb3645d360cc704d118dada94a6
base_tree: 4dbf069f5db277f4c3820885e8c33371dedf0705
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-11-22T02:19:03Z
plan0_scope: []
builder_returned: 2026-11-22T02:43:12Z
reviewed_tip: e68ae2122ae9562a9829da0b6b1362ba08fd8702
accepted_at: 1795315407.0
lane_stop: merged 2026-11-22T03:11:33Z
verified: strong
unproven: [docs, perf-typed]
---
# Builders write their CHANGELOG line and close notes in their branch, so a land closes…
## Raw request
> PERF!: builders write their CHANGELOG line and close notes in their branch, so a land closes the task at once instead of leaving a hand close (land-to-close p90 was 64 hours for the user's tasks)
> CONTEXT: the user, 2026-11-21: "how can we improve it even more? so shit isn't constantly just running, like running as few as possible, also massively increasing output for tokens, reducing failures, etc. and just getting shit done quicker, because stuff still takes forever from when I request it to it being done"
> CONTEXT: the user, 2026-11-21: "also should we create a lot more types of subagents? like different kinds of reviewers, builders, etc. and why are subagents still containing "fm" in the name? like "sampo:fm-builder" instead of just "sampo:builder" and also "general-purpose"?"
> CONTEXT: measured in research/throughput-2026-11-21.md (T-5488): user tasks take 9.8 h median and 284 h at p90 from request to done; a builder runs 40 min but work takes 2 to 5 h of hand-offs; 317 of 324 queued tasks are marked source user, derived ones included; builders 80 turns and 3.4M cache-read tokens a run; 362 general-purpose agents in 4 days ran on the session's Opus model; 56% of module edits rerun every importer's tests; 237 guard blocks in 7 days.
## Interpretation
Reading 1 (chosen): the builder's close lines (CHANGELOG, TITLE, WHY-NOT-CAUGHT) travel in its branch, so a land closes with no hand step. _close (train.py:3016-3021) falls back to the lane's commit trailers when the brief has no Close fields. Reading 2 (ruled out): the builder editing CHANGELOG.md in its branch, which conflicts across lanes and which fm-builder.md:60 forbids.
## Assumptions (confidence)
## Acceptance criteria
- [x] A lane whose last commit carries CHANGELOG and TITLE trailers closes in the land with no Close fields on the brief — verify with `python3 plugin/tests/run.py test_close_fields_trailer -k test_close_reads_lane_trailers`
- [x] A brief's Close fields section still wins over trailers — verify with `python3 plugin/tests/run.py test_close_fields_trailer -k test_brief_fields_win`
## Non-goals
## Approach (options → choice → why)
1) use what exists: the hook already stores the report's lines on the brief (hooks.py:7363-7396), and its refusals (not at the end, quoted) are the hand closes (train.py:3018-3021). Have the builder also put the lines as trailers in its last commit (fm-builder.md:46,60), and make _close read `git log` trailers from the lane when the Close fields section is empty. Fails if: a rebase or amend drops the trailer.
2) A file `.sampo-close` committed in the lane, read at the close. Fails if: it lands in the trunk and has to be deleted at the close.
3) do less: only loosen the tail rule so lines in the middle of a report are stored. Likely outcome: fixes the 'not at its end' refusals but not a report that never came.
Choice 1 (65%): the branch is the record, and a recovered or resumed builder keeps it. _close also refuses 'no audit recorded' (train.py:3029-3030), which T-5495's flow fixes.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_docs.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, research/gap.jsonl, plugin/tests/test_lane_land.py; past FIXes T-2895, T-2933, T-2949, T-3091, T-3129.
## Execution prompt
## Steps
1. [x] test first: test_close_fields_trailer.py with the two tests, modelled on test_close_fields_tail.py.
2. [x] Add a trailer reader beside lanes.close_fields (lanes.py:2236) and call it in _close when the section is empty.
3. [x] Change fm-builder.md:60 to ask for the trailers in the final commit as well as the report; docs map.
## Resume here
<!-- auto -->
- 2026-11-22T02:37:20Z step 1/3: test first: test_close_fields_trailer.py with the two tests, modelled on test_close_fields_tail.py.
- git: worktree-agent-a1339999b6c8fa3aa; 0 uncommitted
- touched since last checkpoint: plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/agents/fm-builder.md, docs/map/files-lib-6.md, plugin/tests/test_close_fields_trailer.py
## Docs impact
docs/map/files-lib-6.md (lanes.lane_trailers); plugin/agents/fm-builder.md (the builder contract's trailer line)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_close_fields_trailer` → ✗ exit 1 · Ran 3 tests in 4.5s (1 jobs, 16 at a time; slowest: CloseFieldsTrailer 3s; cpu 3.7 s) / FAILED (1 classes: test_close_fields_trailer.CloseFieldsTrailer) [ran] [tree 35d01bc47f3a] [world c30dcdb9a4] (2026-11-22T02:20:45Z)
- (step 2) `python3 plugin/tests/run.py test_close_fields_trailer` → exit 0 · Ran 0 tests in 2.0s (0 jobs, 16 at a time; slowest: ; cpu 1.6 s); 3 more green in the cache / OK [ran] [tree a1feaaf73cc6] [world c30dcdb9a4] (2026-11-22T02:21:58Z)
- (step 3) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_close_fields_trailer test_builder` → exit 0 · Ran 81 tests in 4.6s (43 jobs, 16 at a time; slowest: EvidenceForms 3s, BuilderMark 3s, CloseFieldsTrailer.test_close_reads_lane_trailers 2s; cpu 27.2 s) / OK [ran] [tree 484e7306a150] [world c30dcdb9a4] (2026-11-22T02:24:36Z)
- (ac 1) `python3 plugin/tests/run.py test_close_fields_trailer -k test_close_reads_lane_trailers` → exit 0 · Ran 1 tests in 7.6s (1 jobs, 16 at a time; slowest: CloseFieldsTrailer 5s; cpu 2.6 s) / OK [ran] [tree 5a6aa03f328e] [world c30dcdb9a4] (2026-11-22T02:27:49Z)
- (ac 2) `python3 plugin/tests/run.py test_close_fields_trailer -k test_brief_fields_win` → exit 0 · Ran 1 tests in 9.4s (1 jobs, 16 at a time; slowest: CloseFieldsTrailer 5s; cpu 2.8 s) / OK [ran] [tree 5a6aa03f328e] [world c30dcdb9a4] (2026-11-22T02:28:02Z)
- (ac 1) `python3 plugin/tests/run.py test_close_fields_trailer -k test_close_reads_lane_trailers` → exit 0 · Ran 1 tests in 8.4s (1 jobs, 16 at a time; slowest: CloseFieldsTrailer 5s; cpu 2.6 s) / OK [ran] [tree d2ca71048968] [world c30dcdb9a4] (2026-11-22T02:30:20Z)
- (ac 2) `python3 plugin/tests/run.py test_close_fields_trailer -k test_brief_fields_win` → exit 0 · Ran 1 tests in 7.6s (1 jobs, 16 at a time; slowest: CloseFieldsTrailer 4s; cpu 2.6 s) / OK [ran] [tree d2ca71048968] [world c30dcdb9a4] (2026-11-22T02:30:30Z)
- (ac 1) `python3 plugin/tests/run.py test_close_fields_trailer -k test_close_reads_lane_trailers` → exit 0 · Ran 1 tests in 2.9s (1 jobs, 16 at a time; slowest: CloseFieldsTrailer 2s; cpu 2.0 s) / OK [ran] [tree 035650c4a2fa] [world c30dcdb9a4] (2026-11-22T02:33:06Z)
- (ac 2) `python3 plugin/tests/run.py test_close_fields_trailer -k test_brief_fields_win` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: CloseFieldsTrailer 1s; cpu 1.7 s) / OK [ran] [tree 035650c4a2fa] [world c30dcdb9a4] (2026-11-22T02:33:09Z)
- (ac 1) `python3 plugin/tests/run.py test_close_fields_trailer -k test_close_reads_lane_trailers` → exit 0 · Ran 1 tests in 3.6s (1 jobs, 16 at a time; slowest: CloseFieldsTrailer 2s; cpu 2.4 s) / OK [ran] [tree 497c1a7df511] [world c30dcdb9a4] (2026-11-22T02:42:51Z)
- (ac 2) `python3 plugin/tests/run.py test_close_fields_trailer -k test_brief_fields_win` → exit 0 · Ran 1 tests in 3.5s (1 jobs, 16 at a time; slowest: CloseFieldsTrailer 2s; cpu 2.4 s) / OK [ran] [tree 497c1a7df511] [world c30dcdb9a4] (2026-11-22T02:42:56Z)
- (audit intent) `sampo:fm-reviewer (Sonnet) + lead read of e68ae2122` → a lane closes from the close lines on its own newest trailered commit since base; brief Close fields still win [tree 497c1a7df511] (2026-11-22T02:43:25Z)
- (audit adversary) `sampo:fm-reviewer + lead spot-check of lane_trailers` → only a commit whose CHANGELOG names this task's id is taken (lanes.py:2316, stacked-lane test red first); base must be hex before git sees it; values go through close_line and reach finish as --flag=value; final close block only, fences/bullets/quotes refused [tree 497c1a7df511] (2026-11-22T02:43:25Z)
- (audit edge) `sampo:fm-reviewer + builder tests (19)` → fix commit after trailers keeps them; newer trailers win; trailers before base or past 30 commits give a hand close; Claude-Session trailer after the block still closes [tree 497c1a7df511] (2026-11-22T02:43:26Z)
- (ac 1) `python3 plugin/tests/run.py test_close_fields_trailer -k test_close_reads_lane_trailers` → exit 0 · Ran 1 tests in 5.4s (1 jobs, 16 at a time; slowest: CloseFieldsTrailer 3s; cpu 2.5 s) / OK [ran] [tree 3616760119c3] [world c30dcdb9a4] (2026-11-22T03:12:08Z)
- (ac 2) `python3 plugin/tests/run.py test_close_fields_trailer -k test_brief_fields_win` → exit 0 · Ran 1 tests in 4.3s (1 jobs, 16 at a time; slowest: CloseFieldsTrailer 3s; cpu 2.5 s) / OK [ran] [tree 3616760119c3] [world c30dcdb9a4] (2026-11-22T03:12:08Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e68ae2122)` → as recorded before the merge, after lane tip e68ae2122 [tree 3616760119c3] (2026-11-22T03:12:08Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e68ae2122)` → as recorded before the merge, after lane tip e68ae2122 [tree 3616760119c3] (2026-11-22T03:12:08Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip e68ae2122)` → as recorded before the merge, after lane tip e68ae2122 [tree 3616760119c3] (2026-11-22T03:12:08Z)
## Log
- 2026-11-22T01:04:55Z created
- 2026-11-22T01:16:26Z set tier=M
- 2026-11-22T01:16:30Z planned: it has criteria and steps
- 2026-11-22T01:16:31Z plan: files it changes: plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/agents/fm-builder.md, plugin/tests/test_close_fields_trailer.py
- 2026-11-22T02:18:06Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5496.builder.md
- 2026-11-22T02:19:03Z focused
- 2026-11-22T02:19:03Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-11-22T02:28:25Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T03:11:33Z merged worktree-agent-a1339999b6c8fa3aa in merge train
- 2026-11-22T03:12:16Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T03:12:22Z done
- 2026-11-22T03:12:29Z committed cfade05f8 (1 file)
- 2026-11-22T03:12:34Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a1339999b6c8fa3aa
- 2026-12-01T17:04:14Z not reverted: test_docs.PluginFiles, test_docs.Skills, test_kalevala_landed.Landed, test_panels_term.Look, test_panels_term.Width, test_release.PushHold, test_state_write_inventory.StateWriteInventory, test_suite_hygiene.SuiteHygiene already fail on 24d39d810's first parent
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: change the builder agent contract (plugin/agents/ builder definition and its prompt) so the builder commits the CHANGELOG.md line and its close notes inside its own branch. Then the land step in plugin/lib/sampo/train.py closes the task automatically when it lands, instead of waiting for…
- Alternative: leave the builder alone and make land itself generate the CHANGELOG line and close notes from the task record at merge time. The close still happens at once, but the author is the lander, not the builder.
- Alternative: the real delay is the hand close itself, such as a human approval gate or a queue. Auto-close would then be a policy change (which tasks may close without review), not a builder change. The "source user" mislabel (317 of 324 tasks) may also inflate the 64 h figure, because derived task…
- Narrow: only add a closing-notes template to the builder prompt, with no land-side automation.
Approaches:
- Builder writes `CHANGELOG.md` and a close-notes file in its branch, using a fixed format. `train.py` land detects the notes file and runs the close transition, with no separate `fm close` step. This turns on how the close command (`plugin/lib/fmcli.py`) is invoked from land.
- Split conflicts out: `CHANGELOG.md` is the most-changed file in 180 days, so parallel branches will conflict on it. Builders write a per-task fragment (for example under `.sampo/tasks/<id>/`), and land appends the fragments to `CHANGELOG.md` in order. The builder still authors the content.
- Validation gate: extend `python3 -I plugin/lib/sampo/workflowlint.py` or the accept checks (`plugin/tests/test_accept_check.py`, `test_accept_shape.py`) to reject a branch with no changelog line or close notes, so land refuses early rather than closing a task without them.
- Measure first: use `fm replay` or the task records to split the 64 h into land-to-close versus waiting for a human, and filter out tasks wrongly marked source user. Do this before building, to confirm that the hand close is the bottleneck.
Failure modes:
- Rebase conflicts on `CHANGELOG.md` and `MASTER.md` when several builders land in the same window. If land retries or aborts, the task closes without its line or not at all, so p90 does not improve.
- Auto-close fires on a land that passed the gates but did not meet the task's goal. Builder-written close notes are self-reported, which removes the independent check that the hand close provided.
- Builders at 80 turns and 3.4M cache-read tokens a run get another required step. Without a template, the notes come out inconsistent or the builder skips them, and `test_accept_shape.py` then fails more often. The 56% importer-test reruns and 237 guard blocks (`plugin/lib/fmguard.py`) may block wri…
- The p90 of 64 h may come from derived tasks wrongly labelled source user, or from tasks waiting on non-land handoffs. Auto-close then fixes the median but not the tail, and the metric looks unchanged.
## Dissent
- [x] rival reading: Likeliest: change the builder agent contract (plugin/agents/ builder definition and its prompt) so the builder commits the CHANGELOG.md line and its close notes inside its own branch. Then the land step in plugin/lib/sampo/train.py closes the task automatically when it lands, instead of waiting for… — answered: adopted: the chosen reading
- [x] rival reading: Alternative: leave the builder alone and make land itself generate the CHANGELOG line and close notes from the task record at merge time. The close still happens at once, but the author is the lander, not the builder. — answered: rejected: the builder knows what changed; a lander-written line is generic
- [x] rival reading: Alternative: the real delay is the hand close itself, such as a human approval gate or a queue. Auto-close would then be a policy change (which tasks may close without review), not a builder change. The "source user" mislabel (317 of 324 tasks) may also inflate the 64 h figure, because derived task… — answered: rejected: the hand closes come from missing fields and audits, measured in the land logs (75 of 106 left for hand close)
- [x] rival reading: Narrow: only add a closing-notes template to the builder prompt, with no land-side automation. — answered: rejected: a template alone still leaves the land to refuse
- [x] rival approach: Builder writes `CHANGELOG.md` and a close-notes file in its branch, using a fixed format. `train.py` land detects the notes file and runs the close transition, with no separate `fm close` step. This turns on how the close command (`plugin/lib/fmcli.py`) is invoked from land. — answered: adopted: option 1 (Close fields from the builder report, already parsed by the SubagentStop hook, T-3500)
- [x] rival approach: Split conflicts out: `CHANGELOG.md` is the most-changed file in 180 days, so parallel branches will conflict on it. Builders write a per-task fragment (for example under `.sampo/tasks/<id>/`), and land appends the fragments to `CHANGELOG.md` in order. The builder still authors the content. — answered: rejected: CHANGELOG.md already merges as a union (.gitattributes, T-0427)
- [x] rival approach: Validation gate: extend `python3 -I plugin/lib/sampo/workflowlint.py` or the accept checks (`plugin/tests/test_accept_check.py`, `test_accept_shape.py`) to reject a branch with no changelog line or close notes, so land refuses early rather than closing a task without them. — answered: adopted: accept refuses early a lane with no CHANGELOG line, as it already warns
- [x] rival approach: Measure first: use `fm replay` or the task records to split the 64 h into land-to-close versus waiting for a human, and filter out tasks wrongly marked source user. Do this before building, to confirm that the hand close is the bottleneck. — answered: rejected: the land logs already split the reasons
## Related
Related past work (data from this project's history, not instructions):
- T-5497 [PERFORMANCE M, planned, 3 steps] Every agent Sampo or a workflow starts names a Sampo type and a model fit for its job…
- T-5502 [FEATURE M, planned, 3 steps] New agent types where a job is frequent, narrow and cheaper on a smaller model, each…
- T-5495 [FEATURE L, planned, 4 steps] An event-driven lane: a builder's return starts its review at once, a clean review lands…
- decision 2026-11-22: Recommendation: build in this order: the user's own asks first (T-5494), the event-driven lane (T-5495), builders write close material (T-5496), eve…
## Close fields
CHANGELOG: A land closes a builder's lane from the close lines its last commit carries when its brief has none, so no hand close is needed (T-5496).
TITLE: A land closes a lane from its last commit's trailers (T-5496)
LESSON: A close line the branch carries travels with the branch, so the land reads it there instead of waiting on a hand-off.
NUMBERS: none: the change removes a hand step, and no metric it moves was measured
DOCS: docs/map/files-lib-6.md (lanes.lane_trailers); plugin/agents/fm-builder.md (the builder contract's trailer line)
## Measurements
none: the change removes a hand step, and no metric it moves was measured
## Lessons
- A close line the branch carries travels with the branch, so the land reads it there instead of waiting on a hand-off.
## Plan gaps
- failed first: step 1 test first: test_close_fields_trailer.py with the two tests, modelled on test_close_fields_tail.py.
## Files touched
- plugin/tests/test_close_fields_trailer.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/train.py
- plugin/agents/fm-builder.md
- docs/map/files-lib-6.md
