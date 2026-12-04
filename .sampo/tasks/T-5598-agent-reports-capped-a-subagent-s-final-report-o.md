---
id: T-5598
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:15Z
updated: 2026-11-22T09:08:33Z
builder_model: haiku
base: 91d6c91699e50cc4dc1a9b07e3f2feea4774b8a8
base_tree: 0ab6f6078ba0d104f4f3b22bacfc5291b4bbeabd
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-11-22T06:24:24Z
plan0_scope: []
review_tree: 6340010ef5b0
builder_returned: 2026-11-22T06:36:55Z
reviewed_tip: 7d0c98a121ca405c3084d35af9cebf066a701717
accepted_at: 1795329560.7
lane_stop: merged 2026-11-22T08:00:15Z
verified: strong
unproven: [docs, meaning, perf-typed]
---
# Agent reports capped: a subagent's final report over ~1.5 KB is cut to 1.5 KB plus a…
## Raw request
> PERFORMANCE: Agent reports capped: a subagent's final report over ~1.5 KB is cut to 1.5 KB plus a pointer to the full text in a file (SubagentStop hook or the agent files' report contract). 365 reports average 3.8k chars (~0.9M a day)
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
## Interpretation
Reading 1 (chosen): the agent files' report contract. Every fm-* agent file's report line (plugin/agents/fm-builder.md:91, fm-reviewer.md:26, fm-recon.md:23, fm-debugger.md:30, fm-reproducer.md:28, fm-scout.md:16: all '400 words' today, about 2.4 KB) becomes a cap of 1500 characters before the builder's CHANGELOG/TITLE/LESSON/NUMBERS/DOCS lines, with the rest written to a file the report names where the agent can write (builder and reproducer: .fm-scratch/report.md). A SubagentStop hook cannot cut the text the parent sees. Reading 2: a SubagentStop hook that cuts the report at 1.5 KB and points to a file: ruled out, SubagentStop is async and can't change the result (plugin/hooks/hooks.json:234-247, plugin/lib/sampo/hooks.py:7611 says so for T-0963); a sync entry that blocks once costs the subagent a turn at ~50k context.
## Assumptions (confidence)
## Acceptance criteria
- [x] each fm-* agent file's report line caps the report at 1500 characters, and the builder and reproducer files name .fm-scratch/report.md for the rest — verify with `python3 plugin/tests/run.py test_agent_report_cap -k test_every_agent_caps_its_report`
- [x] the builder's close-field lines and the contract split still work with the new line — verify with `python3 plugin/tests/run.py test_lanes -k test_every_contract_rule_is_in_the_builder_agent`
- [x] the contract copy in a builder brief carries the new cap — verify with `python3 plugin/tests/run.py test_builder -k test_the_builder_contract_carries_the_passing_shapes`
## Non-goals
No hook that cuts or blocks a report. The 365 reports averaging 3.8k chars (~0.9M a day) are the motive and the figure to re-measure from summary_chars after a day, not a number a test asserts. No change to the close-field parsing.
## Approach (options → choice → why)
1) use what exists: tighten the six report lines in plugin/agents/*.md; keep the text 'Report in' at the start of the builder's report paragraph so lanes.py:991 and test_lanes.py:1721 / test_builder.py:671 still split the contract there; change test_docs.py:484 ('400 words' in every agent body) to the new phrase; the existing subagent event already records summary_chars (hooks.py:7631) to re-measure the average. fails if: the models keep ignoring the cap as they ignore 400 words (365 reports average 3.8k chars against a 2.4k limit), so the saving is a fraction of the claimed ~0.9M a day. 2) a sync SubagentStop hook that blocks an over-long report once (stop_hook_active) and asks for 1500 characters. fails if: the extra subagent turn at ~50k cached context costs more than the ~2.5k tokens a shorter report saves the parent (0.9M a day over 365 reports), and the entry adds a hook run to every subagent stop. 3) do less: tighten only fm-builder.md and fm-reviewer.md, the two readers of 132 of the 196 Mtok a day. fails if: general-purpose, recon and scout reports (31 Mtok a day of re-reads) stay long. Choice 1 (80%): zero runtime cost and the only mechanism that works with an async SubagentStop; its measure is the summary_chars average after a day.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_hooks.py, plugin/lib/sampo/core.py, plugin/lib/fmguard.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py; past FIXes T-3707, T-3996, T-4021, T-4544, T-4826.
## Execution prompt
## Steps
1. [x] failing test first in a new plugin/tests/test_agent_report_cap.py: every plugin/agents/fm-*.md report line says 1500 characters; fm-builder.md and fm-reproducer.md name .fm-scratch/report.md
2. [x] plugin/agents/fm-builder.md:91, fm-reviewer.md:26, fm-recon.md:23, fm-debugger.md:30, fm-reproducer.md:28, fm-scout.md:16: the new cap line (builder: the CHANGELOG/TITLE/LESSON/NUMBERS/DOCS lines stay on top of it, they are parsed from the tail by _close_fields at hooks.py:7451)
3. [x] plugin/tests/test_docs.py:484: assert the new phrase instead of '400 words' (a repo-shape module: leave its run to sampo lane accept)
4. [x] run test_agent_report_cap, test_lanes -k test_every_contract_rule_is_in_the_builder_agent and test_builder -k test_the_builder_contract_carries_the_passing_shapes
## Resume here
## Docs impact
none: the agent files' report contracts are the docs, updated in the same commit.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_agent_report_cap` → ✗ exit 1 · Ran 3 tests in 6.9s (1 jobs, 16 at a time; slowest: ReportCap 0s; cpu 5.5 s) / FAILED (1 classes: test_agent_report_cap.ReportCap) [ran] [tree f25487327058] [world c30dcdb9a4] (2026-11-22T06:25:39Z)
- (step 2) `python3 plugin/tests/run.py test_agent_report_cap` → exit 0 · Ran 3 tests in 7.3s (1 jobs, 16 at a time; slowest: ReportCap 0s; cpu 6.2 s) / OK [ran] [tree 6340010ef5b0] [world c30dcdb9a4] (2026-11-22T06:26:16Z)
- (ac 1) `python3 plugin/tests/run.py test_agent_report_cap -k test_every_agent_caps_its_report` → exit 0 · Ran 1 tests in 19.1s (1 jobs, 16 at a time; slowest: ReportCap 0s; cpu 1.0 s; waited 18 s of 19 s wall for a slot (93%), 18 s summed over jobs) / OK [ran] [tree 6340010ef5b0] [world c30dcdb9a4] (2026-11-22T06:26:38Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k test_every_contract_rule_is_in_the_builder_agent` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: BuilderContractOneSource 0s; cpu 1.1 s) / OK [ran] [tree 6340010ef5b0] [world c30dcdb9a4] (2026-11-22T06:26:44Z)
- (ac 3) `python3 plugin/tests/run.py test_builder -k test_the_builder_contract_carries_the_passing_shapes` → exit 0 · Ran 1 tests in 14.8s (1 jobs, 16 at a time; slowest: PassingShapes 0s; cpu 1.1 s; waited 13 s of 15 s wall for a slot (87%), 13 s summed over jobs) / OK [ran] [tree 6340010ef5b0] [world c30dcdb9a4] (2026-11-22T06:27:01Z)
- (step 4) `python3 plugin/tests/run.py test_agent_report_cap -k test_every_agent_caps_its_report` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: ReportCap 0s; cpu 1.0 s) / OK [ran] [tree 6340010ef5b0] [world c30dcdb9a4] (2026-11-22T06:27:10Z)
- (step 4) `python3 plugin/tests/run.py test_lanes -k test_every_contract_rule_is_in_the_builder_agent` → exit 0 · Ran 1 tests in 14.5s (1 jobs, 16 at a time; slowest: BuilderContractOneSource 0s; cpu 1.1 s; waited 13 s of 15 s wall for a slot (91%), 13 s summed over jobs) / OK [ran] [tree 6340010ef5b0] [world c30dcdb9a4] (2026-11-22T06:27:26Z)
- (step 4) `python3 plugin/tests/run.py test_builder -k test_the_builder_contract_carries_the_passing_shapes` → exit 0 · Ran 1 tests in 10.6s (1 jobs, 16 at a time; slowest: PassingShapes 0s; cpu 1.1 s; waited 9 s of 11 s wall for a slot (87%), 9 s summed over jobs) / OK [ran] [tree 6340010ef5b0] [world c30dcdb9a4] (2026-11-22T06:27:38Z)
- (step 2) `python3 plugin/tests/run.py test_agent_report_cap -k ReviewerOmitted` → ✗ exit 1 · Ran 3 tests in 2.6s (1 jobs, 16 at a time; slowest: ReviewerOmitted 0s; cpu 1.1 s) / FAILED (1 classes: test_agent_report_cap.ReviewerOmitted) [ran] [tree dc89455e6784] [world c30dcdb9a4] (2026-11-22T06:33:25Z)
- (step 2) `python3 plugin/tests/run.py test_agent_report_cap` → exit 0 · Ran 7 tests in 29.0s (2 jobs, 16 at a time; slowest: ReviewerOmitted 0s, ReportCap 0s; cpu 7.0 s; waited 20 s of 29 s wall for a slot (69%), 39 s summed over jobs) / OK [ran] [tree f36d9a814025] [world c30dcdb9a4] (2026-11-22T06:34:14Z)
- (audit intent) `fm-reviewer Sonnet on the lane, fix rounds after` → approve: 1500-char report cap in agent files [tree f36d9a814025] (2026-11-22T06:39:19Z)
- (audit adversary) `fm-reviewer Sonnet on the lane, fix rounds after` → approve after fix 7d0c98a12: finding lines never capped; +N more omitted marks a lens unclean [tree f36d9a814025] (2026-11-22T06:39:19Z)
- (audit edge) `fm-reviewer Sonnet on the lane, fix rounds after` → approve: test feeds a capped report with an omitted HIGH [tree f36d9a814025] (2026-11-22T06:39:19Z)
- (audit operator) `fm-reviewer Sonnet on the lane, fix rounds after` → approve: no hook cost; contract text only [tree f36d9a814025] (2026-11-22T06:39:19Z)
- (audit maintainer) `fm-reviewer Sonnet on the lane, fix rounds after` → approve: stale 400-words tests updated [tree f36d9a814025] (2026-11-22T06:39:20Z)
- (ac 1) `python3 plugin/tests/run.py test_agent_report_cap -k test_every_agent_caps_its_report` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: ReportCap 0s; cpu 1.1 s) / OK [ran] [tree 1de3fa781d93] [world c30dcdb9a4] (2026-11-22T08:17:11Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k test_every_contract_rule_is_in_the_builder_agent` → exit 0 · Ran 1 tests in 2.9s (1 jobs, 16 at a time; slowest: BuilderContractOneSource 0s; cpu 1.2 s) / OK [ran] [tree 1de3fa781d93] [world c30dcdb9a4] (2026-11-22T08:17:11Z)
- (ac 3) `python3 plugin/tests/run.py test_builder -k test_the_builder_contract_carries_the_passing_shapes` → exit 0 · Ran 1 tests in 3.7s (1 jobs, 16 at a time; slowest: PassingShapes 0s; cpu 1.3 s) / OK [ran] [tree 1de3fa781d93] [world c30dcdb9a4] (2026-11-22T08:17:11Z)
- (step 3) `python3 plugin/tests/run.py test_agent_report_cap -k test_every_agent_caps_its_report` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: ReportCap 0s; cpu 1.1 s) / OK [ran] [tree 1de3fa781d93] [world c30dcdb9a4] (2026-11-22T08:17:11Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7d0c98a12)` → as recorded before the merge, after lane tip 7d0c98a12 [tree 1de3fa781d93] (2026-11-22T08:17:11Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7d0c98a12)` → as recorded before the merge, after lane tip 7d0c98a12 [tree 1de3fa781d93] (2026-11-22T08:17:11Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7d0c98a12)` → as recorded before the merge, after lane tip 7d0c98a12 [tree 1de3fa781d93] (2026-11-22T08:17:11Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7d0c98a12)` → as recorded before the merge, after lane tip 7d0c98a12 [tree 1de3fa781d93] (2026-11-22T08:17:11Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 7d0c98a12)` → as recorded before the merge, after lane tip 7d0c98a12 [tree 1de3fa781d93] (2026-11-22T08:17:11Z)
## Log
- 2026-11-22T06:07:15Z created
- 2026-11-22T06:23:47Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5598.builder.md
- 2026-11-22T06:24:24Z focused
- 2026-11-22T06:24:24Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-11-22T06:30:12Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T06:36:56Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T08:00:15Z merged worktree-agent-a96060d96276bac17 in merge train
- 2026-11-22T08:16:38Z steps settled (land): step 3 took criterion 1's run (python3 plugin/tests/run.py test_agent_report_cap -k test_e…)
- 2026-11-22T08:17:27Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T08:17:38Z done
- 2026-11-22T08:17:38Z land: close commit pending
- 2026-11-22T09:08:33Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a96060d96276bac17
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5594 [PERFORMANCE M, planned, 5 steps] SubagentStart package for builders: the hook inlines the brief and base-check result,…
- T-5597 [PERFORMANCE M, planned, 4 steps] Big-Read auto-limit: a refused whole-file Read over the size cap is rewritten through…
- T-5592 [PERFORMANCE M, active, 4 steps] Nav-batching nudge: a PostToolUse counter notes after 3 back-to-back single-read turns…
- decision 2026-11-22: T-5565: every grounded brainstorm idea is built, with no checklist page; the slate is ordered by how much each cuts the lead's own tokens and contex…
## Close fields
CHANGELOG: Subagent reports are capped at 1500 characters, and a builder or reproducer writes the rest of its report to .fm-scratch/report.md, not into the parent's context (T-5598).
TITLE: Agent reports capped at 1500 characters (T-5598)
LESSON: A cap on what a subagent returns belongs in its agent file's report contract, since an async SubagentStop hook can't change the text the parent sees.
NUMBERS: none: the reports averaged 3.8k characters before the cap (365 a day); the after figure is the `summary_chars` average over a day, re-measured, not a test (non-goal).
DOCS: none: the agent files' report contracts are the docs, updated in the same commit.
## Measurements
none: the reports averaged 3.8k characters before the cap (365 a day); the after figure is the `summary_chars` average over a day, re-measured, not a test (non-goal).
## Lessons
- A cap on what a subagent returns belongs in its agent file's report contract, since an async SubagentStop hook can't change the text the parent sees.
## Plan gaps
- failed first: step 1 failing test first in a new plugin/tests/test_agent_report_cap.py: every plugin/agents/fm-*.md repo…
## Files touched
- plugin/tests/test_agent_report_cap.py
- plugin/agents/fm-builder.md
- plugin/agents/fm-reproducer.md
- plugin/agents/fm-reviewer.md
- plugin/agents/fm-recon.md
- plugin/agents/fm-debugger.md
- plugin/agents/fm-scout.md
- plugin/tests/test_docs.py
- plugin/tests/test_builder.py
- plugin/lib/sampo/lanes.py
- plugin/tests/test_doctor.py
