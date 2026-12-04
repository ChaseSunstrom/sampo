---
id: T-6219
type: RESEARCH
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T06:06:21Z
updated: 2026-11-28T00:06:04Z
asked: derived
done_in: T-6770
---
# Calling cards are barely used: state/callcards/calls.jsonl holds 18 calls in all…
## Raw request
> Calling cards are barely used: state/callcards/calls.jsonl holds 18 calls in all (py-outline, py-callers, pick/locate-function), the last at 06:51Z, while builder briefs name fitting cards (T-5605) and hundreds of builder runs did the same reads by hand. Read 5 builder transcripts whose brief named a card, find why none called it (unseen line, cost of the call, wrong card, no CLI on PATH in the worktree), fix the cause, then measure calls per builder run before/after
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
- 2026-11-23T06:06:21Z created
- 2026-11-26T01:51:08Z batched into T-6770
- 2026-11-28T00:05:33Z cause (T-6770, 4 named-card builder runs, 0 calls): the ranker matches generic words (3 of 4 named cards off-task; py-unused-imports wins on 'module'); the builder did read the brief, so an unseen line is ruled out; a CLI was present, so 'no CLI' is ruled out; the good fit (failing-frame for T-5762) still went uncalled, so habit beats hint. fix: T-7518. measure: calls per builder run with a named card, before and after T-7518 (43 calls in calls.jsonl to date; 0 in 2026-11-22 19:58Z to 2026-11-23 00:33Z).
- 2026-11-28T00:06:04Z done in T-6770 (batch)
## Follow-ups captured
