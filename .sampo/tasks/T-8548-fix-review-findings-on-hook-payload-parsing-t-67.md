---
id: T-8548
type: FIX
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T03:35:51Z
updated: 2026-12-03T15:03:49Z
asked: derived
lane_branch: foreman/T-6727
base: 2e96b2c34147be17c8369f6934e188ab1c97efd2
base_tree: d89607a4e6c26c8302b9793206049a25eac641ed
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-30T03:35:58Z
plan0_scope: []
---
# FIX: review findings on hook payload parsing (T-6727 round 2)
## Raw request
> FIX: review findings on hook payload parsing (T-6727 round 2)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] hook payload tests pass and fail on base — verify with `python3 plugin/tests/test_spar.py HookPayloadExtraData`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] fix the review findings in hooks.py and the tests  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/test_spar.py HookPayloadExtraData` → ✗ exit 1 · Ran 1 test in 0.000s / FAILED (errors=1) [ran] [world c30dcdb9a4] (2026-12-03T15:03:49Z)
## Log
- 2026-11-30T03:35:51Z created
- 2026-11-30T03:35:58Z focused
- 2026-11-30T03:35:58Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-30T03:36:14Z focused
- 2026-12-03T15:03:44Z lane removed: ~/.claude/foreman.lanes/T-6727 (branch foreman/T-6727 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6727 [FIX M, done, 8 steps] Batch: Spar:19bf4ed090d6 SessionStart: json.de…; Spar:003117c7148e UserPromptSubmit: jso…; Spar:ad77739de7f7 PostToolUs… — lesson: A parse-…
- research T-6753-review: Review pass 1 (sampo:fm-reviewer, pre-fix diff) for T-6753. Verdict: changes needed.
- T-5723 [FIX M, done, 3 steps] The builder brief's "Defects this project keeps shipping" section (lanes.py ~3297) is… — lesson: a substring filter needs the same junk flo…
- decision 2026-11-25: [revisit: after 2026-11-27] Lanes past 3 review rounds whose open findings are MEDIUM edge cases (no HIGH, no security hole) are accepted and their …
- similar past tasks were M: consider --tier M
- similar finished tasks took 3–8 steps
