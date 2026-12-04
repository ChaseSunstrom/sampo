---
id: T-6115
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T03:08:45Z
updated: 2026-12-02T23:02:01Z
asked: derived
done_in: T-6653
---
# Sampo lane brief prints a launch line for a task that sampo lane start then refuses…
## Raw request
> FIX: sampo lane brief prints a launch line for a task that sampo lane start then refuses ('missing a cold rival read'), so a builder is spent on a refusal (T-6112's Haiku builder, 13 s, 16k tokens): brief runs the same planning gate as lane start, and runs the missing rival read itself (local model first, Haiku) instead of refusing later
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
- 2026-11-23T03:08:45Z created
- 2026-11-23T03:09:34Z also: a builder that stops with no edits loses its worktree (the harness removes an unchanged one), so resuming it by message fails; relaunch fresh after a start refusal
- 2026-11-26T01:50:07Z batched into T-6653
- 2026-12-02T23:02:01Z done in T-6653 (batch)
## Follow-ups captured
