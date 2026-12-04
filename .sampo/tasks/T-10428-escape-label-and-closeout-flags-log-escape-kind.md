---
id: T-10428
type: FIX
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T15:38:43Z
updated: 2026-12-03T15:38:46Z
asked: derived
---
# Escape label and closeout flags: log escape kind with a file-overlap check, fire criteria_edited only after evidence, always log a close score with the friction count
## Raw request
> Escape label and closeout flags: log escape kind with a file-overlap check, fire criteria_edited only after evidence, always log a close score with the friction count
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] An escape row carries a kind (real, noise) set by a file-overlap check between the fix and the finished task; criteria_edited fires only when the edited criterion had a recorded run before the edit; a close with 4 or more friction signals asks for a second lens — verify with `python3 plugin/tests/run.py test_pass4 -k EscapeKindOverlap`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write failing tests (class EscapeKindOverlap in plugin/tests/test_pass4.py): an escape row has a kind, a named id with no shared file is noise, criteria_edited needs a prior run on the same criterion, 4 or more friction signals ask for a second lens  <- CURRENT
2. [ ] Add the escape kind and file-overlap check in _note_escapes (plugin/lib/sampo/cli.py); gate criteria_edited on evidence before the edit in the closeout flags
3. [ ] In plugin/lib/sampo/verifier.py always log a score event carrying the friction count (guard_block 3+, gate_refused 2+, pilot changes, blocked-then-done) and ask a fresh lens at 4 or more; run the EscapeKindOverlap tests and the friction tests green
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T15:38:43Z created
## Follow-ups captured
