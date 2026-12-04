---
id: T-5964
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: []
depends_on: [T-5947]
source: discovered
created: 2026-11-22T19:58:08Z
updated: 2026-11-22T20:19:35Z
asked: derived
builder_model: haiku
base: e93ef8e3ecec508ff339c88364e7c8eede0adf21
base_tree: 588705f86700a95e4a2326db607b8b80befc3284
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-22T19:58:47Z
plan0_scope: []
builder_returned: 2026-11-22T20:07:25Z
pilot_for: 2026-11-22T20:07:25Z
review_tree: c699ea213356
reviewed_tip: 1745752125ae3791b2da54b43a1fd71e4eafb5cb
ptier: small
ptier_why: claimed S
accepted_at: 1795378180.5
lane_stop: merged 2026-11-22T20:18:04Z
verified: strong
unproven: [perf-typed]
---
# Review briefs by reference: under 8k chars, the diff and tests read on demand
## Raw request
> Review briefs by reference: under 8k chars, the diff and tests read on demand
## Interpretation
Part of the context task. sampo audit prep writes review briefs of 20-22k chars (T-5951 22,231, T-5706 20,248) that inline diffs and checklists; a reviewer re-reads the whole brief on each of its 20-30 turns. Reading 1 (chosen): the brief names the diff, tests and checklist files with their sizes and inlines only the lens instructions and the stat, under 8k chars. Reading 2: drop the checklists; ruled out, they carry the lessons.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo audit prep's review brief for a fixture lane is under 8,000 chars, names the diff, tests and checklists paths, and still carries every lens's instructions — verify with `python3 plugin/tests/run.py test_audit -k BriefSize`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first with a fixture lane, then trim the brief writer
## Resume here
<!-- auto -->
- 2026-11-22T20:06:42Z steps 1/1 done
- git: worktree-agent-a8cae71b216cbc317; 0 uncommitted
- touched since last checkpoint: plugin/lib/sampo/cli.py, plugin/tests/test_edit_cards.py, plugin/tests/test_audit.py
## Docs impact
none: the change is in the audit brief's output and its tests; no docs describe the brief's inline sections.
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_audit -k BriefSize` → exit 0 · Ran 1 tests in 4.1s (1 jobs, 16 at a time; slowest: BriefSize 1s; cpu 3.8 s) / OK [ran] [tree 7c8c4e1c40ac] [world c30dcdb9a4] (2026-11-22T19:59:51Z)
- (step 1) `python3 plugin/tests/run.py test_audit -k BriefSize` → exit 0 · Ran 1 tests in 4.1s (1 jobs, 16 at a time; slowest: BriefSize 1s; cpu 3.8 s) / OK [ran] [tree 7c8c4e1c40ac] [world c30dcdb9a4] (2026-11-22T19:59:51Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k BriefSize` → ✗ exit 1 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: BriefSize 1s; cpu 1.1 s) / FAILED (1 classes: test_audit.BriefSize) [ran] [tree 46253ce0755f] [world c30dcdb9a4] (2026-11-22T19:59:59Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k BriefSize` → ✗ exit 1 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: BriefSize 1s; cpu 1.1 s) / FAILED (1 classes: test_audit.BriefSize) [ran] [tree e23051303925] [world c30dcdb9a4] (2026-11-22T20:00:06Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k BriefSize` → exit 0 · Ran 1 tests in 3.2s (1 jobs, 16 at a time; slowest: BriefSize 1s; cpu 1.9 s) / OK [ran] [tree 679f796ac298] [world c30dcdb9a4] (2026-11-22T20:01:08Z)
- (step 1) `python3 plugin/tests/run.py test_audit -k BriefSize` → exit 0 · Ran 1 tests in 5.1s (1 jobs, 16 at a time; slowest: BriefSize 2s; cpu 1.8 s) / OK [ran] [tree 679f796ac298] [world c30dcdb9a4] (2026-11-22T20:01:25Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k BriefSize` → exit 0 · Ran 1 tests in 1.2s (1 jobs, 16 at a time; slowest: BriefSize 1s; cpu 1.1 s) / OK [ran] [tree 7a572206aecf] [world c30dcdb9a4] (2026-11-22T20:06:24Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k BriefSize` → exit 0 · Ran 1 tests in 1.2s (1 jobs, 16 at a time; slowest: BriefSize 1s; cpu 1.1 s) / OK [ran] [tree c699ea213356] [world c30dcdb9a4] (2026-11-22T20:06:34Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k BriefSize` → exit 0 · Ran 1 tests in 1.2s (1 jobs, 16 at a time; slowest: BriefSize 1s; cpu 1.0 s) / OK [ran] [tree c699ea213356] [world c30dcdb9a4] (2026-11-22T20:07:06Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k BriefSize` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: BriefSize 1s; cpu 1.1 s) / OK [ran] [tree c699ea213356] [world c30dcdb9a4] (2026-11-22T20:07:11Z)
- (audit self) `fm-reviewer (haiku) review of 174575212` → approve with nits; 4 LOWs captured [tree c699ea213356] (2026-11-22T20:09:34Z)
- (audit intent) `fm-reviewer intent` → clean for the fixture (10,250 → 6,244 chars); long-history lists still inline, captured [tree c699ea213356] (2026-11-22T20:09:35Z)
- (audit adversary) `fm-reviewer adversary: unlink path, failed write` → held: a failed write raises before the brief names the file; id-shape check and unlink try captured [tree c699ea213356] (2026-11-22T20:09:35Z)
- (ac 1) `python3 plugin/tests/run.py test_audit -k BriefSize` → exit 0 · Ran 1 tests in 1.2s (1 jobs, 16 at a time; slowest: BriefSize 1s; cpu 1.1 s) / OK [ran] [tree f27d1ee244ae] [world c30dcdb9a4] (2026-11-22T20:19:22Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 174575212)` → as recorded before the merge, after lane tip 174575212 [tree f27d1ee244ae] (2026-11-22T20:19:22Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 174575212)` → as recorded before the merge, after lane tip 174575212 [tree f27d1ee244ae] (2026-11-22T20:19:22Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 174575212)` → as recorded before the merge, after lane tip 174575212 [tree f27d1ee244ae] (2026-11-22T20:19:22Z)
## Log
- 2026-11-22T19:58:08Z created
- 2026-11-22T19:58:19Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5964.builder.md
- 2026-11-22T19:58:47Z focused
- 2026-11-22T19:58:47Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-22T20:07:26Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-22T20:18:04Z merged worktree-agent-a8cae71b216cbc317 in merge train
- 2026-11-22T20:19:25Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T20:19:28Z done
- 2026-11-22T20:19:28Z land: close commit pending
- 2026-11-22T20:19:34Z committed 551262134 (1 file)
- 2026-11-22T20:19:35Z land: close committed
- 2026-11-22T20:19:35Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a8cae71b216cbc317
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5683 [PERFORMANCE M, done, 4 steps] Per-lens reviewer pack: sampo audit prep gives each review lens only the non-test diff… — lesson: a reviewer's pack should carry th…
- T-5841 [FEATURE M, active, 3 steps] Review depth map: lenses and model from the process tier, protected-path floor, derived floor and SAMPO_REVIEW_DEPTH=full, printed by…
- T-5715 [PERFORMANCE M, active, 3 steps] Close and accept audits read the process tier
- decision 2026-11-03: [outward] [revisited: Kirjokansi fused with Ilmarinen's forge] [cites: user steer 2026-11-03: I kind of just like number 1, but way better, more ani…
- similar past tasks were M: consider --tier M
- the similar finished task took 4 steps
## Close fields
CHANGELOG: Review briefs now name the touched-function bodies and stack-card checklists by file path instead of inlining them, so a fixture lane's brief drops from 10,250 to 6,244 characters (T-5964).
TITLE: Review briefs by reference (T-5964)
LESSON: Large review payloads belong in named files the brief points at; the brief keeps only the instructions a reviewer must not miss.
NUMBERS: fixture review brief: 10,250 → 6,244 characters (BriefSize fixture, six functions, SAMPO_REVIEW_DEPTH=full)
DOCS: none: the change is in the audit brief's output and its tests; no docs describe the brief's inline sections.
LENSES: cost: ~6 KB less per review brief per lens-run; error: a failed write leaves no touched or checklist file and the brief still names the path, so the reviewer sees a missing file, fails closed; races: both files are written before the brief and read by the reviewer after, no late capture; test: BriefSize fails at 10,250 characters without the change; input: touched bodies are repo text and go to a file as data, names come from the task id.
## Measurements
fixture review brief: 10,250 → 6,244 characters (BriefSize fixture, six functions, SAMPO_REVIEW_DEPTH=full)
## Lessons
- Large review payloads belong in named files the brief points at; the brief keeps only the instructions a reviewer must not miss.
## Files touched
- plugin/tests/test_audit.py
- plugin/lib/sampo/cli.py
- plugin/tests/test_edit_cards.py
