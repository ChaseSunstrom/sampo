---
id: T-9130
type: FIX
tier: S
status: active
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T23:44:42Z
updated: 2026-12-01T02:19:16Z
asked: derived
lane: ~/.claude/foreman.lanes/T-8773
lane_branch: foreman/T-8773
base: 69f6243d4edb2abb78c7c89095d9d44c4468ade8
base_tree: d816532e6aa6f57e71e98841d8040689f039779f
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-30T23:44:51Z
plan0_scope: []
lane_started: 2026-11-30T23:45:06Z
pilot_for: tip:b169730f2d60a1d8bd51504f0d244db9749be01d
review_tree: e22710b17020
deferred_to: T-9166
deferred_tree: e22710b17020
reviewed_tip: ec2c8395815f8eb4b203d3f3e1f82d0042d91a57
ptier: small
ptier_why: claimed S
accepted_tip: ec2c8395815f8eb4b203d3f3e1f82d0042d91a57
accepted_at: 1796085066.5
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: tip:b169730f2d60a1d8bd51504f0d244db9749be01d
pilot_done_tip: b169730f2d60a1d8bd51504f0d244db9749be01d
pilot_done_at: 2026-12-01T00:31:07Z
lane_stop: merged 2026-12-01T02:19:16Z
---
# Review fixes for T-8773: drained-check hold, pace wording, contract and which-memo reverts, CHANGELOG
## Raw request
> Review fixes for T-8773: drained-check hold, pace wording, contract and which-memo reverts, CHANGELOG
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] drive wait and drain tests pass — verify with `python3 -m unittest discover -s plugin/tests -t plugin/tests -p test_drive_wait.py`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] apply the reviewer fixes in the worktree and re-run the tests  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 13b511434736] (2026-12-01T00:22:01Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 13b511434736] (2026-12-01T00:22:01Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 13b511434736] (2026-12-01T00:22:02Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree e22710b17020] (2026-12-01T00:31:02Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e22710b17020] (2026-12-01T00:31:03Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree e22710b17020] (2026-12-01T00:31:03Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree e22710b17020] (2026-12-01T00:31:03Z)
- (audit intent) `fm audit run (findings deferred to T-9166)` → ok [tree e22710b17020] (2026-12-01T00:31:03Z)
## Log
- 2026-11-30T23:44:42Z created
- 2026-11-30T23:44:51Z focused
- 2026-11-30T23:44:51Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-30T23:45:01Z focused
- 2026-12-01T02:19:16Z merged foreman/T-8773 in merge train
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6846 [FIX M, blocked, 2 steps] Batch: The pilot's 'tip moved during review' e…; The lane pilot reports 'tip moved X->X'… — lesson: none: the lane's branch carries merg…
- T-7479 [FIX M, blocked, 1 steps] FIX: host-kill guard review round (T-6925 follow-up): POSIX classes, unknown pids, link and copy names, socket placeholders, hints, docs
- decision 2026-11-30: [check: python3 plugin/tests/run.py test_drive_wait_requeue.EndToEndPush] EndToEndPush control follows T-6311: the push is held at the wait, the dra…
- T-6799 [FIX M, blocked, 8 steps] Batch: The user's rule no longer holds: Genesi…; The user's rule no longer holds: Genesi…; The user's rule no longer ho…
