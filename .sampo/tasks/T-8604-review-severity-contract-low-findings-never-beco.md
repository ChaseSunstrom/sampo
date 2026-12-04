---
id: T-8604
type: FIX
tier: L
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T05:46:34Z
updated: 2026-11-30T06:40:23Z
asked: verbatim
batched_in: T-8670
---
# Review severity contract: LOW findings never become tasks, the verdict follows blocking…
## Raw request
> FIX: Review severity contract: LOW findings never become tasks, the verdict follows blocking findings only, and deferred MEDIUMs fold into one follow-up per file
>   320 "Review findings left on T-N" briefs since 2026-11-22 (282 captured, 36 planned); LOW is 65% of 23,386 findings (maintainer/LOW 4,340, intent/LOW 3,409, edge/LOW 3,209); about 17% of LOW is noise.
>   Cause: auditrun.py:250 sets "changes needed" from the header, while lanepilot.blocking() (lanepilot.py:859) keeps only MEDIUM+; a LOW-only lens goes _defer_rest (lanepilot.py:2251) to _file_deferred (lanepilot.py:2273).
>   Fix: LOW never files a task; the verdict is derived from blocking findings only; deferred MEDIUMs are deduped, skeptic-checked and folded into one follow-up per file; triage the 320 existing briefs (drop LOW-only ones, merge the rest per file).
>   Overlaps: T-6576 T-6191 T-6843 T-6353 T-8325 T-6764 T-6868 T-6885 T-7138 T-7740.
> CONTEXT: The user asked on 2026-11-29: "Can all coand failures, agent failures, review failures, be entirely mined in detail and have batch task fixes so stuff like them stops happening, but not 1-1, just genuinely all issues." Mined: the ledger since 2026-11-22 (23,386 lens findings, 4,713 tripwire flags, every command, agent and review failure event), grouped by root cause. Each item below is one class: fix the class, not the instance, and fold the overlapping tasks it names into it.
> DONE-WHEN: a LOW-only lens files no task and asks for no changes, and the 320 briefs are triaged :: python3 plugin/tests/run.py test_lanepilot test_audit_run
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
- 2026-11-30T05:46:40Z set tier=L
- 2026-11-30T06:40:23Z batched into T-8670
## Follow-ups captured
