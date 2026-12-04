---
id: T-8612
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T05:46:34Z
updated: 2026-11-30T06:40:26Z
asked: verbatim
batched_in: T-8672
---
# Verify commands are checked when the brief is written: a selector that collects no test…
## Raw request
> FIX: Verify commands are checked when the brief is written: a selector that collects no test is refused then, not at close
>   "-k" matching no test about 175+ events (train.py:7691, core.py:3376); "nothing to check yet" 243 (fixed by T-6023, T-7910, T-7044 and T-8380; stale briefs T-3105 and T-3739 remain); "linked tests too many" 99 (cli.py:2682, _close_limit cli.py:2590-2605 refuses a hand close instead of deferring it).
>   Fix: a collect-only run at task new and plan time; rewrite the stale briefs; past the link limit a hand close defers to the train instead of refusing.
>   Overlaps: T-7425 T-8419 T-3645 T-8440.
> CONTEXT: The user asked on 2026-11-29: "Can all coand failures, agent failures, review failures, be entirely mined in detail and have batch task fixes so stuff like them stops happening, but not 1-1, just genuinely all issues." Mined: the ledger since 2026-11-22 (23,386 lens findings, 4,713 tripwire flags, every command, agent and review failure event), grouped by root cause. Each item below is one class: fix the class, not the instance, and fold the overlapping tasks it names into it.
> DONE-WHEN: task new with a -k that matches nothing is refused and names the nearest tests :: python3 plugin/tests/run.py test_verify_check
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
- 2026-11-30T05:46:34Z created
- 2026-11-30T05:46:42Z set tier=M
- 2026-11-30T06:40:26Z batched into T-8672
## Follow-ups captured
