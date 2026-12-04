---
id: T-5021
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: [T-5011]
source: user
created: 2026-11-18T20:59:47Z
updated: 2026-11-26T01:51:09Z
builder: 2026-11-19T03:40:03Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|14205|23607949
inferred_veto: [T-4324]
batched_in: T-6771
---
# Capture shows where it was placed and joins a small ask onto its task as a step (slice of T-4324)
## Raw request
> Capture shows where it was placed and joins a small ask onto its task as a step (slice of T-4324)
## Interpretation
Reading 1 (chosen): cmd_capture calls place.place_capture for user captures, prints a Placed line with the reason, and for a join adds a step on the target with a log on both briefs. Reading 2 (ruled out): merging open tasks or retiering, because that is T-4106 beyond this milestone.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a capture prints its placement line with the reason, and a join verdict adds a step on the target with a log line on both briefs — verify with `python3 plugin/tests/run.py test_capture_place`
## Non-goals
## Approach (options → choice → why)
1) use what exists: place.place_capture from T-5011 and c.mutate/append_log patterns used by the wake path in cmd_capture, likely outcome: a few lines in cmd_capture plus a helper. 2) do less: print the verdict only, fails if a join must land as a step. 3) auto-file joins as children via big adopt, fails if no adopt exists in big.py. Choice 1 (85%): smallest change that shows the reason and joins.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] wire place.place_capture into cli.cmd_capture for user captures, test in plugin/tests/test_capture_place.py  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-18T20:59:47Z created
- 2026-11-18T21:00:09Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_capture_place`
- 2026-11-18T21:00:12Z set depends_on=['T-5011']
- 2026-11-19T03:40:03Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5021.builder.md
- 2026-11-26T01:51:09Z batched into T-6771
## Follow-ups captured
