---
id: T-5024
type: FEATURE
tier: S
status: planned
priority: normal
scope: []
depends_on: [T-5023]
source: user
created: 2026-11-18T20:59:54Z
updated: 2026-11-26T01:50:52Z
inferred_veto: [T-4310]
builder: 2026-11-22T08:32:52Z
builder_model: sonnet
builder_proc: archbox-hardened|pid:[4026531836]|5376|721280
batched_in: T-6738
---
# Express lane: perf and safety lanes are briefed past the unmerged cap, by rule (slice of T-4310)
## Raw request
> Express lane: perf and safety lanes are briefed past the unmerged cap, by rule (slice of T-4310)
## Interpretation
Reading 1 (chosen): the cap exemption at lanes.py:2757 checks b.priority == urgent only; a performance or security fix should get it by rule. Reading 2 (ruled out): lifting the builders-working cap too, because that guards CPU.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a PERFORMANCE or SECURITY lane is briefed past the unmerged-lane cap like an urgent one, with the same stderr note — verify with `python3 plugin/tests/run.py test_express_brief`
## Non-goals
## Approach (options → choice → why)
1) use what exists: extend the urgent test at lanes.py:2757 with the type check shared as train.is_express or a local helper; likely outcome: 3-line change. 2) do less: leave urgent only; fails if: a perf fix waits behind a pile of unmerged lanes. 3) raise UNMERGED_MAX; fails if: it loosens the cap for ordinary work. Choice 1 (90%): minimal.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] in lanes.py brief, treat PERFORMANCE/SECURITY like urgent at the UNMERGED_MAX check  <- CURRENT
2. [ ] tests in plugin/tests/test_express_brief.py
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-18T20:59:54Z created
- 2026-11-18T21:00:16Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_express_brief`
- 2026-11-19T07:03:58Z set depends_on=['T-5023']
- 2026-11-19T07:03:58Z waits on T-5023 (same code in train.py): T-5023's lane is accepted; it lands after T-5344 lets workflow-built lanes count as finished
- 2026-11-22T08:32:52Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5024.builder.md
- 2026-11-26T01:50:52Z batched into T-6738
## Follow-ups captured
