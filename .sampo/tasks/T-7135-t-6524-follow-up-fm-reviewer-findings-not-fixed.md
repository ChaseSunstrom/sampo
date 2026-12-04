---
id: T-7135
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-27T04:38:37Z
updated: 2026-11-27T04:38:37Z
asked: derived
---
# T-6524 follow-up (fm-reviewer findings, not fixed in its lane): (1) lane_trailers…
## Raw request
> T-6524 follow-up (fm-reviewer findings, not fixed in its lane): (1) lane_trailers returns early when walked commits carry close lines but no CHANGELOG (LESSON only), and train._close/_close_gaps short-circuit on 'brief_fields or trailers' when a brief has Close fields but no CHANGELOG: fill a missing changelog from the derived subject; refusal text ~train.py:5682 still says trailers only. (2) no base: derive nothing from subjects. (3) skip an empty subject after stripping (T-ID); add Revert to _SUBJECT_SKIP. (4) close_line refuses an HTML tag in a changelog. (5) pin from_subject=False on the write-back callers. Also: sampo lane recover/resume refuse a lane whose pilot fix round committed after the builder returned ('no stop cause'), so a steer can't reach a builder.
> (a follow-up captured on T-6524)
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
- 2026-11-27T04:38:37Z created
## Follow-ups captured
