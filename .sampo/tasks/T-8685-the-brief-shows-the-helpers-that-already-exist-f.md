---
id: T-8685
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T06:54:56Z
updated: 2026-11-30T06:55:06Z
asked: verbatim
batched_in: T-8690
---
# The brief shows the helpers that already exist for what the task builds, and a new…
## Raw request
> FEATURE: The brief shows the helpers that already exist for what the task builds, and a new helper needs a reason
>   443 round-2+ findings were re-implemented helpers.
>   Cause: the builder sees the files it edits, not the repo's existing helpers, so it writes a second one.
>   Fix: the brief searches the symbol index for functions whose name or signature matches the task's verbs and nouns, and lists the top matches with path:line and first doc line; a builder diff that adds a def whose name or body closely matches an existing one must carry "new helper: why" in its report, else the pilot refuses it.
>   Overlaps: T-6159 (callers in the brief).
>   DONE-WHEN: a brief for a task about parsing durations lists the fixture's parse_duration, and a diff adding a near-copy without a reason is refused :: python3 plugin/tests/run.py test_lanes test_lanepilot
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
- 2026-11-30T06:55:06Z batched into T-8690
## Follow-ups captured
