---
id: T-5673
type: FEATURE
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/callcards.py]
depends_on: []
source: user
created: 2026-11-22T06:08:46Z
updated: 2026-11-26T01:51:35Z
batched_in: T-6819
---
# `sampo card undo` restores the files of the last applied card call from bytes saved at…
## Raw request
> FEATURE: `sampo card undo` restores the files of the last applied card call from bytes saved at apply, and refuses when a file changed since @plugin/lib/sampo/callcards.py
> CONTEXT: (C56, saving 2) _apply (callcards.py:810) is all-or-nothing with a content precondition and the result carries the unified diff (:800, DIFF_CAP 8 KB), but nothing keeps the before-bytes after the call, so a bad apply is repaired by hand; the post-apply auto-revert that exists is the lanes' post-merge verify (T-3454), not for card calls. Tier hint: S.
> DONE-WHEN: after a call applies, `sampo card undo` puts every changed file back byte-identical and removes created ones :: python3 plugin/tests/run.py test_callcards -k undo_restores
> DONE-WHEN: undo refuses, naming the file, when a file differs from what the call wrote :: python3 plugin/tests/run.py test_callcards -k undo_refuses_changed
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
- 2026-11-22T06:08:46Z created
- 2026-11-26T01:51:35Z batched into T-6819
## Follow-ups captured
