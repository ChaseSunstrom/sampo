---
id: T-8605
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T05:46:34Z
updated: 2026-11-30T05:47:04Z
asked: verbatim
batched_in: T-8619
---
# Finding parser keeps whole findings: no bare-number bodies, no fragments, no prose read…
## Raw request
> FIX: Finding parser keeps whole findings: no bare-number bodies, no fragments, no prose read as a severity, no task-less findings
>   922 findings with a bare "N" body; 28 of 360 sampled MEDIUM+ findings are fragments; 8 task-less [None] findings; prose such as "No finding here is HIGH" reads as a HIGH finding.
>   Cause: the lazy split in lanes.py:4078 _FINDING on "file:219-236 — text"; auditrun.py:241 falls back to finding_severity_anywhere on prose; auditrun keeps at[:200] and rest[:300], cutting mid-sentence.
>   Fix: one shared finding grammar (file:line[-line] — text), severity read only at the line start, no mid-sentence cut; a fixture corpus of the real broken shapes from the ledger.
>   Member: T-8517.
> CONTEXT: The user asked on 2026-11-29: "Can all coand failures, agent failures, review failures, be entirely mined in detail and have batch task fixes so stuff like them stops happening, but not 1-1, just genuinely all issues." Mined: the ledger since 2026-11-22 (23,386 lens findings, 4,713 tripwire flags, every command, agent and review failure event), grouped by root cause. Each item below is one class: fix the class, not the instance, and fold the overlapping tasks it names into it.
> DONE-WHEN: the corpus of real finding lines parses to whole bodies with the right severity :: python3 plugin/tests/run.py test_audit_run test_lanes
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
- 2026-11-30T05:47:04Z batched into T-8619
## Follow-ups captured
