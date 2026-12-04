---
id: T-9969
type: FEATURE
tier: L
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-02T08:37:30Z
updated: 2026-12-02T08:37:30Z
asked: derived
inferred_deps: [T-5378]
inferred_why: T-5378: named in its request
---
# SECURITY follow-up of T-5378 (after it lands): route the remaining raw meta reads that…
## Raw request
> SECURITY follow-up of T-5378 (after it lands): route the remaining raw meta reads that may gate a grant through the consent readers (consent_meta/consent_allow/consent_standing): cli.py standing_ship (~10240), core.py b.meta.get('approved') (~9047), serve.py meta.get('allow') (~542); open each, decide gate vs display, fix the gating ones test-first. From the T-5378 adversary review, finding 4 (unverified).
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
- 2026-12-02T08:37:30Z created
## Follow-ups captured
