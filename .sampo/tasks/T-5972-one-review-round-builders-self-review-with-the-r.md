---
id: T-5972
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T20:24:02Z
updated: 2026-11-22T21:11:16Z
asked: derived
builder_model: sonnet
base: 83bd4c986900e2aed24ded599b8a6837064a2200
base_tree: a25281a829c61740c4a85bac8e10f32308d2c1de
predict_minutes: 56
predict_attempts: 1
plan0_at: 2026-11-22T20:24:38Z
plan0_scope: []
pilot_for: 2026-11-22T20:51:49Z
review_tree: 378c3a334a4e
changes_asked: a71ee49cbc8c432de
changes_asked_at: 2026-11-22T20:41:19Z
changes_asked_tree: 378c3a334a4e
builder_returned: 2026-11-22T20:51:49Z
reviewed_tip: d47951ee58822de01d0d98ab0f6a07ad1b5606a8
ptier: normal
ptier_why: agent-driving prose: plugin/agents/fm-builder.md, plugin/agents/fm-reviewer.md, plugin/skills/intake/references/audit.md
accepted_at: 1795380717.8
lane_stop: merged 2026-11-22T21:01:52Z
verified: strong
unproven: [docs]
---
# One review round: builders self-review with the reviewer's lenses, reviewers sweep each finding's whole class, the security lens is in round 1, and rounds are counted truthfully
## Raw request
> One review round: builders self-review with the reviewer's lenses, reviewers sweep each finding's whole class, the security lens is in round 1, and rounds are counted truthfully
## Interpretation
user 2026-11-22: 'why are there so many review rounds? why can't everything be found immediately and fixed? instead of having to do a bunch of back and forth?' Measured today: T-5706 took 6 rounds, T-5963 2, T-5969 2, and T-5970 drew 2 automated security findings after its review. Causes: (a) each round fixed the instance and not the class (reviewer cwd → lane settings → parent CLAUDE.md → /tmp fallback → ancestors → add-dir skills); (b) the lead's own fix spec brought in a HIGH; (c) the post-commit security-guidance review runs after each commit, so its findings arrive one round late; (d) builders return without running the lenses the reviewer will use; (e) the rework_rounds target reads changes_asked ledger events, which a SendMessage round never writes, so it shows 0.07 rounds per lane, 'ok', and nothing flagged this. Reading 1 (chosen): move finding to round 1 (builder self-review, a reviewer class sweep, the security lens in the first review for diffs on security surfaces) and count rounds from what happens. Reading 2: cap rounds at 2; ruled out, a cap ships unfixed findings.
## Assumptions (confidence)
## Acceptance criteria
- [x] rework_rounds counts each audit prep at a new lane tip as a round (a fixture with three preps at three tips reads 3, not 0); a brief for a diff touching subprocess names the threat-model section and the lens checklist path; fm-builder.md and fm-reviewer.md carry the self-review and class-sweep rules, pinned by a test — verify with `python3 plugin/tests/run.py test_outcomes test_lanes test_audit -k Rounds -k SelfReview -k ClassSweep`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: sampo lane brief carries the lens checklist the review will use (from audit prep's lens text, by reference) plus a threat-model section for diffs touching subprocess, env, paths, hooks or auth; fm-builder.md requires a self-review against it before returning; fm-reviewer.md requires each finding to list every sibling instance (grep the pattern repo-wide); audit prep adds the security lens to round 1 on those surfaces; rework_rounds counts audit preps at distinct lane tips per landed task. fails if: the checklist bloats briefs (kept by reference, T-5964). 2) A second reviewer in parallel in round 1. fails if: same blind spot at double cost. 3) Do less: only fix the metric. fails if: still 6 rounds, just visible. Choice 1 (80%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: rounds reader over a fixture ledger, then the brief and agent-rule changes
## Resume here
<!-- auto -->
- 2026-11-22T20:48:10Z steps 1/1 done
- git: worktree-agent-ae304d1796fb2b28b; 9 uncommitted: plugin/data/targets.json, plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/outcomes.py, plugin/lib/sampo/targets.py, plugin/tests/test_audit.py, plugin/tests/test_hooks.py, plugin/tests/test_outcomes.py
- touched since last checkpoint: plugin/tests/test_outcomes.py, plugin/lib/sampo/targets.py, plugin/data/targets.json, plugin/lib/sampo/outcomes.py, plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py, plugin/lib/sampo/lanes.py, plugin/tests/test_audit.py, plugin/lib/sampo/cli.py
## Docs impact
plugin/skills/intake/references/audit.md (threat-model section), plugin/agents/fm-builder.md, plugin/agents/fm-reviewer.md
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_outcomes test_lanes test_audit -k Rounds -k SelfReview -k ClassSweep` → ✗ exit 1 · run.py: no test matches test_lanes with -k Rounds -k SelfReview -k ClassSweep; did you mean -k test_delta_with_no_earlier_round_starts_at_the_task_base? [ran] [tree caeaf37cc22a] [world c30dcdb9a4] (2026-11-22T20:30:44Z)
- (ac 1) `python3 plugin/tests/run.py test_outcomes test_lanes test_audit -k Rounds -k SelfReview -k ClassSweep` → ✗ exit 1 · Ran 16 tests in 3.1s (5 jobs, 16 at a time; slowest: ReviewRoundsBrief 2s, ReviewRounds 0s, SelfReviewRules 0s; cpu 3.2 s) / FAILED (1 classes: test_audit.ReviewRoundsBrief) [ran] [tree 799f284da903] [world c30dcdb9a4] (2026-11-22T20:31:01Z)
- (step 1) `python3 plugin/tests/run.py test_outcomes test_lanes test_audit -k Rounds -k SelfReview -k ClassSweep` → exit 0 · Ran 16 tests in 3.0s (5 jobs, 16 at a time; slowest: ReviewRoundsBrief 2s, ReviewRounds 0s, SelfReviewRules 0s; cpu 3.0 s) / OK [ran] [tree 83106556a5c5] [world c30dcdb9a4] (2026-11-22T20:34:38Z)
- `python3 plugin/tests/run.py test_outcomes test_lanes test_audit -k Rounds -k SelfReview -k ClassSweep` → ✗ exit 1 · Ran 16 tests in 5.3s (5 jobs, 16 at a time; slowest: ReviewRoundsBrief 2s, ReviewRounds 0s, SelfReviewContract 0s; cpu 5.4 s) / FAILED (5 classes: test_audit.ReviewRoundsBrief, test_lanes.SelfReviewContract, test_outcomes.ReviewRounds, test_audit.SelfReviewRules, test_audit.ClassSweepRules) (start tree + this task's tests) [ran] [tree 83106556a5c5] [world c30dcdb9a4] (2026-11-22T20:34:48Z)
- `python3 plugin/tests/run.py test_outcomes test_lanes test_audit -k Rounds -k SelfReview -k ClassSweep` → exit 0 · Ran 16 tests in 2.9s (5 jobs, 16 at a time; slowest: ReviewRoundsBrief 2s, ReviewRounds 0s, SelfReviewContract 0s; cpu 3.0 s) / OK [ran] [tree 83106556a5c5] [world c30dcdb9a4] (2026-11-22T20:34:48Z)
- (ac 1) `python3 plugin/tests/run.py test_outcomes test_lanes test_audit -k Rounds -k SelfReview -k ClassSweep` → exit 0 · Ran 20 tests in 3.1s (5 jobs, 16 at a time; slowest: ReviewRoundsBrief 2s, ReviewRounds 0s, SelfReviewContract 0s; cpu 3.3 s) / OK [ran] [tree f34a66149a80] [world c30dcdb9a4] (2026-11-22T20:49:59Z)
- (ac 1) `python3 plugin/tests/run.py test_outcomes test_lanes test_audit -k Rounds -k SelfReview -k ClassSweep` → exit 0 · Ran 20 tests in 3.2s (5 jobs, 16 at a time; slowest: ReviewRoundsBrief 2s, ReviewRounds 0s, SelfReviewContract 0s; cpu 3.3 s) / OK [ran] [tree f34a66149a80] [world c30dcdb9a4] (2026-11-22T20:51:34Z)
- (audit intent) `fm-reviewer round 1 (sonnet) + builder fix round d47951ee5` → fixed: one shared round-count helper in outcomes.py used by hooks._reviewer_return and targets (distinct prep trees plus asks with no new tree); criterion 20 tests green [tree f34a66149a80] (2026-11-22T20:51:56Z)
- (audit adversary) `fm-reviewer: SECURITY_SURFACES over/under-firing` → fixed: call sites matched after stripping comments and strings; pathlib writes, open w/a, chmod, c._git/_sampo added; words in comments no longer fire. Residual: the stripping is a line heuristic [tree f34a66149a80] (2026-11-22T20:51:56Z)
- (audit edge) `fm-reviewer: --rehearse in a worktree, rehearse overwriting live artifacts, exists-then-unlink race, tree id length` → fixed: active_brief_fast(p, p.lane) includes uncommitted files (test added), rehearsal writes .rehearse files, FileNotFoundError tolerated, ids stored at one length [tree f34a66149a80] (2026-11-22T20:51:56Z)
- (audit operator) `fm-reviewer: rework_rounds target 1.0 strict vs a clean lane at 1.0` → fixed: target 1.5, lanes with no prep left out of the divisor, why recorded [tree f34a66149a80] (2026-11-22T20:51:56Z)
- (audit maintainer) `fm-reviewer: docs map and targets test` → fixed: fm-builder.md and targets.json why updated, targets change tested [tree f34a66149a80] (2026-11-22T20:51:57Z)
- (ac 1) `python3 plugin/tests/run.py test_outcomes test_lanes test_audit -k Rounds -k SelfReview -k ClassSweep` → exit 0 · Ran 20 tests in 3.3s (5 jobs, 16 at a time; slowest: ReviewRoundsBrief 3s, ReviewRounds 0s, SelfReviewContract 0s; cpu 3.5 s) / OK [ran] [tree cd25e43483b8] [world c30dcdb9a4] (2026-11-22T21:05:08Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d47951ee5)` → as recorded before the merge, after lane tip d47951ee5 [tree cd25e43483b8] (2026-11-22T21:05:08Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d47951ee5)` → as recorded before the merge, after lane tip d47951ee5 [tree cd25e43483b8] (2026-11-22T21:05:08Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d47951ee5)` → as recorded before the merge, after lane tip d47951ee5 [tree cd25e43483b8] (2026-11-22T21:05:08Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d47951ee5)` → as recorded before the merge, after lane tip d47951ee5 [tree cd25e43483b8] (2026-11-22T21:05:08Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip d47951ee5)` → as recorded before the merge, after lane tip d47951ee5 [tree cd25e43483b8] (2026-11-22T21:05:08Z)
## Log
- 2026-11-22T20:24:02Z created
- 2026-11-22T20:24:28Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5972.builder.md
- 2026-11-22T20:24:38Z focused
- 2026-11-22T20:24:38Z predicted from its closes: 56 min, 1 attempt(s)
- 2026-11-22T20:27:10Z evidence: T-5909 (d21998f14) passed review and landed with a HIGH that the post-commit security review found (Landlock ref grant derived from worker-writable HEAD) -> T-5974; the security lens must run in round 1 on confinement diffs
- 2026-11-22T20:38:28Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-22T20:51:49Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-22T21:01:52Z merged worktree-agent-ae304d1796fb2b28b in merge train
- 2026-11-22T21:05:16Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T21:05:21Z done
- 2026-11-22T21:05:21Z land: close commit pending
- 2026-11-22T21:11:14Z committed 917411304 (1 file)
- 2026-11-22T21:11:15Z land: close committed
- 2026-11-22T21:11:16Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ae304d1796fb2b28b
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5513 [FEATURE M, planned, 4 steps] FEATURE: prevent merge conflicts instead of resolving them: (1) measure which files…
- T-5716 [PERFORMANCE M, planned, 3 steps] Gate ledger: each gate's cost and catches by process tier
- T-5731 [FEATURE M, planned, 3 steps] Turn-cost ledger: count each refused Sampo command, guard refusal, hook timeout and…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
## Close fields
CHANGELOG: A builder now reviews its own diff with the intent, edge and adversary lenses (sampo audit prep --rehearse) and fixes each finding's siblings, reviewers list every sibling instance, a diff touching subprocess, env, paths, hooks or auth gets a threat-model file in round 1, and rework_rounds counts each audit prep at a new lane tip (T-5972).
TITLE: Review in one round: self-review, class sweep, threat model, true round count (T-5972)
LESSON: A review that finds one instance per round is a builder that never looked for the class: move the finding into round 1 and count rounds from what happened, not from one event kind.
NUMBERS: none: the round count is a new reading; no before/after run yet
DOCS: plugin/skills/intake/references/audit.md (threat-model section), plugin/agents/fm-builder.md, plugin/agents/fm-reviewer.md
WHY-NOT-CAUGHT: rework_rounds read only changes_asked, which a round sent by message never writes, so six rounds on T-5706 read as none; the new ReviewRounds test counts preps per tip.
LENSES: cost: one ledger event per prep, one small file per security diff, about 100 agents x 1 rehearsal; error: a surface-pattern miss only drops the threat-model line, an unlink of a missing file is tolerated, a prep with no tree counts no round; races: concurrent preps both unlink safely, review_tree stamping is unchanged; test: test_outcomes.ReviewRounds (three preps at three tips read 3); input: the threat file name comes from the brief id, never from user text.
## Measurements
none: the round count is a new reading; no before/after run yet
## Why not caught
rework_rounds read only changes_asked, which a round sent by message never writes, so six rounds on T-5706 read as none; the new ReviewRounds test counts preps per tip.
## Lessons
- A review that finds one instance per round is a builder that never looked for the class: move the finding into round 1 and count rounds from what happened, not from one event kind.
## Files touched
- plugin/tests/test_audit.py
- plugin/tests/test_outcomes.py
- plugin/lib/sampo/lanes.py
- plugin/skills/intake/references/audit.md
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/targets.py
- plugin/data/targets.json
- plugin/agents/fm-builder.md
- plugin/agents/fm-reviewer.md
- plugin/tests/test_lanes.py
- .fm-scratch/report-5972.txt
- plugin/lib/sampo/outcomes.py
- plugin/lib/sampo/hooks.py
- plugin/tests/test_hooks.py
