---
id: T-8681
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T06:54:56Z
updated: 2026-11-30T06:55:04Z
asked: verbatim
batched_in: T-8689
---
# Sweep briefs: the lead lists every site once into a manifest, sites are clustered by…
## Raw request
> FEATURE: Sweep briefs: the lead lists every site once into a manifest, sites are clustered by shape, and a solved edit is replayed onto its siblings before any model turn
>   Subagents re-read with grep (106.7M tokens) and sed (106.0M) inside each lane, and a class fix today is one lane that rediscovers every site itself; fm codemod already applies a rename or a regex across tracked files, but nothing connects it to lanes.
>   Cause: a brief names the class in prose, so every builder enumerates the sites again and solves each one as new, even when most share one shape.
>   Fix: sampo batch --sweep RULE writes a manifest (path:line, the enclosing symbol and a normalised shape hash: identifiers and literals masked); sites are grouped by shape; one builder per shape cluster gets only its rows and never greps; once a cluster's first site is solved and green, its hunk is replayed onto same-shape siblings with git apply -3 and each sibling's own tests run, so only failed hunks reach a model; at land the rule is run again on the landed tree and must yield zero edits, else the sweep stops before the train.
>   Overlaps: T-5633, T-6814 (class lines in FIX briefs; related only).
>   DONE-WHEN: a fixture sweep of 6 sites in 2 shapes opens 2 builder briefs whose manifests list all 6 sites, 4 siblings apply without a model turn, and a non-idempotent rule fails the sweep :: python3 plugin/tests/run.py test_batch test_batch_edit
> CONTEXT: The user asked on 2026-11-30: "And not just small fixes, some but not all, huge batch tasks, etc. Completed quickly, etc. How you can reduce turns, tokens, cost, etc. On yourself and subagents as well, while massively improving quality, etc." This is round 2 of brainstorm T-8623 (ideas: research/brainstorm-20261130-004221/ideas.md and research/brainstorm-20261130-004456, the huge-batch lens). Round 1 is filed as T-8661..T-8669 in hosts T-8670..T-8673. The items below are the round-2 gaps no open task covers, grounded in the 8-day ledger and transcript mines (2026-11-22 to 11-29): builder done to on trunk median 42.6 h, p90 179 h; one-shot 34.6% (234 of 676 lane tasks); 17,344 round-2+ findings; subagents 44,395 calls at 55k each (2,437.7M tokens). They join two batches, huge batch throughput (the first three) and one-shot quality round 2 (the rest), each built in parallel lanes and landed in one train. Fix the class, not the instance.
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
- 2026-11-30T06:54:56Z created
- 2026-11-30T06:55:04Z batched into T-8689
## Follow-ups captured
