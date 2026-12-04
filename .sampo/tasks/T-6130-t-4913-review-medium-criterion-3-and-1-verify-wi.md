---
id: T-6130
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-23T03:33:57Z
updated: 2026-11-23T03:33:58Z
asked: derived
batched_in: T-6136
---
# T-4913 review (MEDIUM): Criterion 3 and 1 verify with `test_show_it test_docs`, but the…
## Raw request
> T-4913 review (MEDIUM): Criterion 3 and 1 verify with `test_show_it test_docs`, but the last green run that included test_docs was at tree f19ddbaa84ba; the final tree is 817ca1b50ca5 and only test_show_it was re-run on it. The skill and tests changed after (evidence line, extra tests; the listing note says +97 while the description is 96 chars). The listing total sits 8 chars under the new 2400 cap and the skill body is 56 of 60 allowed lines, so a late edit could break test_docs. Fix: Re-run `python3 plugin/tests/run.py test_show_it test_docs` on the final tree and record it as evidence before the close. (~/.claude/foreman/state/projects/foreman-4a056f/tasks/T-4913-feature-a-show-it-skill-from-the-user-s-2026-11.md:69)
> (a follow-up captured on T-5093)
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
- 2026-11-23T03:33:57Z created
- 2026-11-23T03:33:58Z batched into T-6136
## Follow-ups captured
