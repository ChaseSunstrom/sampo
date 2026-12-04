---
id: T-6555
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-25T23:52:06Z
updated: 2026-12-02T02:52:56Z
asked: derived
inferred_deps: [T-5287, T-5746, T-5827]
inferred_why: T-5287: named in its request; T-5746: named in its request; T-5827: named in its request
group: lane close with uncommitted work
done_in: T-6620
---
# A lane task closed done with its work uncommitted counts as a met dependency: T-5285…
## Raw request
> FIX: a lane task closed done with its work uncommitted counts as a met dependency: T-5285 (done 2026-11-25 18:00Z) still has 3 uncommitted files in its lane, none of it on foreman/build, yet T-5287 (depends_on T-5285) was focused at 23:49Z on a base without that code and had to block.
> CONTEXT: 17:57Z finish was refused close:commit (credential-looking line, test_false_refusals.py:90, since marked pragma: allow); task_done followed at 17:59Z with no commit; run_session ended 18:02Z. Related, not the same: T-5746, T-5827 (relaunch of uncommitted builder lanes), T-6105.
> CONTEXT: first recover T-5285 from the main checkout (sampo lane recover T-5285; refused from inside a lane), then unblock T-5287.
> DONE-WHEN: a lane task is not closed done (or not counted as a met dependency) while its work is uncommitted :: a new test in plugin/tests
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
- 2026-11-25T23:52:06Z created
- 2026-11-25T23:52:19Z correction: git status in the T-5285 lane shows 4 uncommitted files, not 3: README.md too (risk.py, test_risk_collisions.py, untracked test_false_refusals.py)
- 2026-11-26T01:49:41Z batched into T-6620
- 2026-12-02T02:52:56Z done in T-6620 (batch)
## Follow-ups captured
