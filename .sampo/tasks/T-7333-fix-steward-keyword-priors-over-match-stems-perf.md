---
id: T-7333
type: FIX
tier: S
status: blocked
priority: normal
scope: [plugin/lib/sampo/steward_dup.py, plugin/tests/test_steward_dup.py]
depends_on: []
source: discovered
created: 2026-11-27T12:31:43Z
updated: 2026-11-27T13:58:06Z
plan_verify: [python3 -m pytest plugin/tests/test_steward_dup.py -q, python3 -m pytest plugin/tests/test_lane_overlap.py -q]
base: cb54c0e0bd8508918519b9388b1a9596cf20c01e
base_tree: ebb5aed323d99269cf2de3b5812a45ce004d2e65
predict_minutes: 10
predict_attempts: 1
plan0_at: 2026-11-27T13:55:59Z
plan0_scope: [plugin/lib/sampo/steward_dup.py, plugin/tests/test_steward_dup.py]
builder_model: haiku
paused_tree: ebb5aed323d99269cf2de3b5812a45ce004d2e65
inferred_deps: [T-5012]
inferred_why: T-5012: named in its request
---
# FIX: steward keyword priors over-match: stems perf*, token*, fast*, break*, lag* hit perfect, tokenizer, fastapi, breakfast, lagoon (T-5012 review)
## Raw request
> FIX: steward keyword priors over-match: stems perf*, token*, fast*, break*, lag* hit perfect, tokenizer, fastapi, breakfast, lagoon (T-5012 review)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] the stem words are explicit where a stem over-matches — verify with `python3 plugin/tests/run.py test_steward test_big_tiers`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] replace over-matching stems with explicit words; add one test per example  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-27T12:31:43Z created
- 2026-11-27T12:34:05Z planning pass: scope plugin/lib/sampo/steward_dup.py, plugin/tests/test_steward_dup.py
- 2026-11-27T13:55:57Z lane: ~/.claude/foreman.lanes/T-7333 on foreman/T-7333
- 2026-11-27T13:55:59Z focused
- 2026-11-27T13:55:59Z predicted from its closes: 10 min, 1 attempt(s)
- 2026-11-27T13:56:08Z focused
- 2026-11-27T13:57:30Z blocked: Target code is not on this base: plugin/lib/sampo/steward.py (the keyword priors, T-5012) exists only on the unmerged branch worktree-wf_74025eec-7af-10 (b962fff2e); T-5012's close dd3f2fc1f is not on main. Its priors still hold the over-matching stems (break* perf* token* fast* lag*); the brief's scope (steward_dup.py) has no keyword priors. Fix belongs after steward.py lands. Captured as a follow-up.
- 2026-11-27T13:58:06Z lane removed: ~/.claude/foreman.lanes/T-7333
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5012 [FEATURE M, done, 2 steps] Steward core: a tiny CPU classifier for task type and tier that works on a new project at once (slice of T-4315) — lesson: a new module…
- T-5121 [FEATURE M, blocked, 2 steps] Steward labels: training rows for every decision from what actually happened
- T-6641 [FIX M, planned, 4 steps] Batch: Breakage ahead: 531974b changed plugin/…; Breakage ahead: be77832 changed plugin/…; Breakage ahead: ecc2312 chan…
- decision 2026-11-27: T-5012: no type hints on steward's new functions
- similar past tasks were M: consider --tier M
- the similar finished task took 2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_steward_dup.py
