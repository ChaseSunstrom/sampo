---
id: T-7564
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-28T03:14:56Z
updated: 2026-12-01T04:13:35Z
asked: derived
inferred_deps: [T-6678]
inferred_why: T-6678: named in its request
done_in: T-8305
---
# Sampo capture --new still folds: the lane-fold refusal says '--new files a task…
## Raw request
> FIX: sampo capture --new still folds: the lane-fold refusal says '--new files a task instead', but a --new capture then goes through triggers.fold and is appended to another open task's follow-ups because it names a file in that task's scope (cli.py ~455; seen 2026-11-27: a --new capture landed on T-6678, a CI-red task). --new must skip both folds, or the message must name --anyway. DONE-WHEN: a --new discovered capture naming a file in an open task's scope files a task :: python3 plugin/tests/run.py test_capture -k NewSkipsFold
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
- 2026-11-28T03:14:56Z created
- 2026-11-29T23:25:37Z batched into T-8305
- 2026-12-01T04:13:35Z done in T-8305 (batch)
## Follow-ups captured
