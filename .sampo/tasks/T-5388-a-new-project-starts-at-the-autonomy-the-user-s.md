---
id: T-5388
type: FIX
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-19T22:10:44Z
updated: 2026-11-19T22:11:02Z
dropped_as: mistake
---
# A new project starts at the autonomy the user's machine profile holds, not at standard
## Raw request
> A new project starts at the autonomy the user's machine profile holds, not at standard
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a project made on a machine whose profile holds a standing autonomy of full reads as full (and drive on) from its first turn, and one with no such setting reads as standard as before — verify with `python3 plugin/tests/run.py test_profile_autonomy`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests in plugin/tests/test_profile_autonomy.py: profile with autonomy full -> a fresh project's autonomy is full; no setting -> standard; a project's own explicit setting wins over the profile  <- CURRENT
2. [ ] the profile gets a structured autonomy value (sampo autonomy full --standing writes it; sampo profile show prints it); core's autonomy read falls back to it when the project's meta has none; docs map line
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T22:10:44Z created
- 2026-11-19T22:11:02Z dropped: made by mistake: I ran an old task-creation script (kith_tasks.sh) thinking it listed kith's queue; T-4519 already did this
## Follow-ups captured
