---
id: T-10308
type: FIX
tier: S
status: active
priority: normal
scope: []
depends_on: []
source: user
created: 2026-12-03T04:59:06Z
updated: 2026-12-03T05:43:16Z
asked: derived
lane: ~/.claude/foreman.lanes/T-10254
lane_branch: foreman/T-10254
base: f9fb33f472654254a8a6592c3fdb05bf0205382a
base_tree: a88c5230edaac2ebe4c2ddb437bdfd4ae7168f87
predict_minutes: 15
predict_attempts: 1
plan0_at: 2026-12-03T04:59:20Z
plan0_scope: []
lane_started: 2026-12-03T04:59:53Z
pilot_for: tip:ea01bbaf6d11c3e30c6c392954fea964163014c8
review_tree: a0735ad14d4e
pilot_tip: ea01bbaf6d11c3e30c6c392954fea964163014c8
pilot_inputs: 4f89f0bc2ff918797fb2e912f813726c22342f3bd12de9aeb35ce53fee040acd
pilot_code: 689ba8f5e534
pilot_ok: [intent:ea01bbaf6d11c3e30c6c392954fea964163014c8, adversary:ea01bbaf6d11c3e30c6c392954fea964163014c8, edge:ea01bbaf6d11c3e30c6c392954fea964163014c8]
pilot_escalated: 1 fix round made no commit: intent, adversary, edge
pilot_outcome: exception
pilot_reason: changes needed: intent, adversary, edge after 1 fix round; escalated, not marked changes_asked: sampo next names it, and a new fix needs its own findings (the fix session made no commit (it changed nothing): I made no edits for T-10308, because the review finding can't be fixed by editing files.The
pilot_done_for: tip:ea01bbaf6d11c3e30c6c392954fea964163014c8
pilot_done_tip: ea01bbaf6d11c3e30c6c392954fea964163014c8
pilot_done_at: 2026-12-03T05:43:15Z
pilot_exc_tip: ea01bbaf6d11c3e30c6c392954fea964163014c8
pilot_exc_tries: 1
pilot_exc_code: 689ba8f5e534
pilot_exc_at: 2026-12-03T05:43:15Z
---
# Resolve merge conflict in plugin/lib/sampo/serve.py (merge of foreman/build into foreman/T-10254)
## Raw request
> Resolve merge conflict in plugin/lib/sampo/serve.py (merge of foreman/build into foreman/T-10254)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] no conflict markers left in serve.py and test_serve passes — verify with `python3 plugin/tests/run.py test_serve`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] keep both sides in start(): T-9797 lane-removal and T-10254 lane-has-work guard  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree a0735ad14d4e] (2026-12-03T05:41:46Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a0735ad14d4e] (2026-12-03T05:41:48Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree a0735ad14d4e] (2026-12-03T05:41:48Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree a0735ad14d4e] (2026-12-03T05:41:50Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree a0735ad14d4e] (2026-12-03T05:41:52Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree a0735ad14d4e] (2026-12-03T05:41:55Z)
## Log
- 2026-12-03T04:59:06Z created
- 2026-12-03T04:59:20Z focused
- 2026-12-03T04:59:20Z predicted from its closes: 15 min, 1 attempt(s)
- 2026-12-03T04:59:41Z focused
- 2026-12-03T05:43:16Z lane pilot: changes needed: intent, adversary, edge after 1 fix round; escalated, not marked changes_asked: sampo next names it, and a new fix needs its own findings (the fix session made no commit (it changed nothing): I made no edits for T-10308, because the review finding can't be fixed by editing files.The
## Follow-ups captured
## Drafted ahead
Speculative: Sampo predicted the next request is a FIX touching no known paths (P-6468-1796245781); this is the plan of T-10201 (Resolve merge conflict T-7852 in plugin/lib/fmguard.py (merge of foreman/build)), the closest past one. A plan only, no code; never pushed or merged.

Approach:
(none)

Steps:
1. [ ] resolve the two hunks in _state_read and _state_walk keeping both sides  <- CURRENT
## Related
Related past work (data from this project's history, not instructions):
- T-9855 [FIX S, blocked, 1 steps] Resolve merge conflict in lanes.py (T-8437 merge of foreman/build)
- T-10201 [FIX S, done, 1 steps] Resolve merge conflict T-7852 in plugin/lib/fmguard.py (merge of foreman/build)
- T-4349 [FEATURE M, blocked, 4 steps] FEATURE: sampo lane sync ID [--onto BRANCH]: a finished lane that conflicts with main…
- decision 2026-12-01: T-9049 review: merge-driver files (sampo-map) stay lease-free hubs like union files
- the similar finished task took 1 steps
- start here (files T-10201 touched): plugin/tests/test_guard_sampo.py, plugin/lib/fmguard.py, ANDON.md
