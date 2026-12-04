---
id: T-6126
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-23T03:32:06Z
updated: 2026-11-23T03:39:59Z
asked: verbatim
batched_in: T-6149
---
# Delta outputs. When the same Bash command runs again in one session (tests, git status,…
## Raw request
> FEATURE: Delta outputs. When the same Bash command runs again in one session (tests, git status, builds), the compact hook shows only what changed against its previous output: the lines added and removed, the changed failure lines and counts. It prints "same as the previous run" for identical output, keeps the full text saved as now, and passes an output it cannot diff (binary, over the size cap) untouched. It starts in shadow mode, recording the characters it would save per command class.
> CONTEXT: the user (2026-11-22): "I don't want to just integrate headroom, but remake its features in sampo if it would actually be useful… that's what I mean when I say decrease cost and token spend… genuinely groundbreaking ideas". Measured over 48 h of this project's transcripts by scratchpad tokmeasure.py. Cost is in input-token equivalents: cache read 0.1, cache write 1.25 (5 m) or 2 (1 h), output 5.
> DONE-WHEN: a rerun of a stub test command whose second output differs in 2 of 300 lines reaches the model as the 2-line delta plus a header; an identical rerun is one line; shadow mode records the savings :: python3 plugin/tests/run.py test_compact -k DeltaOutput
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
- 2026-11-23T03:32:06Z created
- 2026-11-23T03:39:59Z batched into T-6149
## Follow-ups captured
