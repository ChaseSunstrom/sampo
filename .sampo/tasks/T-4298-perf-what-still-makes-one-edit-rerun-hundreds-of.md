---
id: T-4298
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T15:39:56Z
updated: 2026-11-26T01:50:53Z
batched_in: T-6740
---
# PERF: what still makes one edit rerun hundreds of test classes after T-4288, read from…
## Raw request
> PERF: what still makes one edit rerun hundreds of test classes after T-4288, read from sampo check --affected --why and the run cache: cli.py's _build_parser is reached by 555 of 1671 recorded classes, so any new flag reruns them all (a parser built per verb, or its flags recorded as data the classes that parse them depend on); run.py's shared() counts every .py beside it, bench scripts too, as a dependency of every class; every focus reads all library cards and stats 131 playbook files; plugin/bin/fm is held by 1095 classes and plugin/templates/brief.md by 661; helpers' fm(..., timeout=30) can turn a loaded machine into a false red. Measure each with the --why broad list before and after; the goal is that an edit to one verb selects that verb's tests.
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-11T15:39:56Z created
- 2026-11-26T01:50:53Z batched into T-6740
## Follow-ups captured
