---
id: T-7487
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-27T21:32:55Z
updated: 2026-11-30T19:50:33Z
asked: derived
inferred_deps: [T-6524]
inferred_why: T-6524: named in its request
done_in: T-8416
---
# Trunk red in test_lanes.DerivedChangelog since T-6524 merged: its review-fix commits…
## Raw request
> FIX: trunk red in test_lanes.DerivedChangelog since T-6524 merged: its review-fix commits b4a2c4a73 and a23c9c60d added two tests with no code (test_derived_changelog_refuses_a_subject_that_starts_with_none: lane_trailers derives 'None of the callers change' as a CHANGELOG line; test_a_refused_builder_report_gives_no_subject_line: train._close_record derives a subject line though the Log says the builder's close lines were refused). Fix _subject_changelog to refuse a line starting with none (as _changelog_line reads none: <why>) and _close_record to skip derivation when the Log holds the refused-close-lines note. Done when: run.py test_lanes -k DerivedChangelog passes on trunk.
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
- 2026-11-27T21:32:55Z created
- 2026-11-29T23:27:50Z batched into T-8416
- 2026-11-30T19:50:33Z done in T-8416 (batch)
## Follow-ups captured
