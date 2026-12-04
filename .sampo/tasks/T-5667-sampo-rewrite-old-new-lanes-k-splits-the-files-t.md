---
id: T-5667
type: FEATURE
tier: L
status: captured
priority: normal
scope: [plugin/lib/sampo/change.py]
depends_on: []
source: user
created: 2026-11-22T06:08:45Z
updated: 2026-11-30T06:55:25Z
batched_in: T-6818
---
# `sampo rewrite OLD NEW --lanes K` splits the files to change into K disjoint groups and…
## Raw request
> FEATURE: `sampo rewrite OLD NEW --lanes K` splits the files to change into K disjoint groups and opens one task and lane per group @plugin/lib/sampo/change.py
> CONTEXT: (C47, saving 3) footprint scheduling is built from diffs and task scope (lane_overlap.py:1-25, lanes.py:831 and :2933, kickoff.py:180-260) but a mechanical change is one tree-wide edit (change.py:202 cmd_rewrite, sub, codemod), no lane code reads a card's files or creates (callcards.py:550), and calls.jsonl keeps no inputs (callcards.py:1211). Tier hint: M.
> DONE-WHEN: with --lanes 3 on a rename across nine files, three tasks are created whose scopes do not overlap and together cover every file :: python3 plugin/tests/run.py test_rewrite_lanes -k disjoint_cover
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
- 2026-11-22T06:08:45Z created
- 2026-11-26T01:51:35Z batched into T-6818
- 2026-11-30T06:55:25Z overlap: T-8680 (in T-8689) builds a batch's footprint-disjoint members in parallel lanes, one union review, one train (brainstorm T-8623)
## Follow-ups captured
