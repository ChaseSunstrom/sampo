---
id: T-8611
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
# Closes stop failing on paperwork: audits judged by tree, close fields and the CHANGELOG…
## Raw request
> FIX: Closes stop failing on paperwork: audits judged by tree, close fields and the CHANGELOG line drafted by the pilot, self-docs scoped to the task
>   "audits predate the lane tip" 876 events; "no close fields" land retries 586 (T-6966 87, T-6705 87, T-6716 87); missing at finish: changelog 216, lesson 189, why_not_caught 186, red_green 138, MASTER.md skill line 36.
>   Cause: train.py:6482-6500 compares audit times with the last commit, so a trunk merge voids the audits; hooks._close_fields (hooks.py:10535) silently drops input without a (T-NNNN); train.py:6043 _DRAFTABLE omits CHANGELOG; doctor.py:2114 check_self_docs is trunk-wide.
>   Fix: audit freshness by tree diff, ignoring trunk-merge commits; the pilot drafts the close fields and the CHANGELOG line at accept; _close_fields says what it dropped; self-docs checks only the task's own diff.
>   Overlaps: T-6743 T-6187 T-6722 T-7908 T-7334.
> CONTEXT: The user asked on 2026-11-29: "Can all coand failures, agent failures, review failures, be entirely mined in detail and have batch task fixes so stuff like them stops happening, but not 1-1, just genuinely all issues." Mined: the ledger since 2026-11-22 (23,386 lens findings, 4,713 tripwire flags, every command, agent and review failure event), grouped by root cause. Each item below is one class: fix the class, not the instance, and fold the overlapping tasks it names into it.
> DONE-WHEN: a lane whose only new commit is a trunk merge keeps its audits, and a land closes it with drafted fields :: python3 plugin/tests/run.py test_train test_close_gates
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
- 2026-11-30T05:46:41Z set tier=L
- 2026-11-30T06:05:19Z data: 'audits predate the lane tip' 876 refusals, 896 h (freshness by commit time, train.py:6480); close-field gates 409 h; close:audit 1,582, close:fields 586 (mine 2026-11-30)
- 2026-11-30T06:40:23Z batched into T-8670
## Follow-ups captured
