---
id: T-3891
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: genesis
created: 2026-11-08T07:22:15Z
updated: 2026-11-26T01:50:29Z
batched_in: T-6694
---
# Genesis exam core: an obligation ledger plus sealed held-out grading, so fm genesis…
## Raw request
> FEATURE: Genesis exam core: an obligation ledger plus sealed held-out grading, so fm genesis writes its own gen-0 for any project and grades itself leak-proof, with proven/unproven labels
> CONTEXT: Mission 1 (genesis-exam) of aspect-13 gen 1; capabilities #13 Genesis as a feature and #6 Verifying anything. Read research/genesis/gen-0.md (never edit) and the tower's spec.md first; spec.md has no exam kind for #13 yet.
> MUST: atomise gen-0 into obligation IDs (each MUST/NEVER a typed predicate); a self-written gen-0 is diffed per ID against the frozen ledger by behaviour, not heading, stated coverage kept apart from enforced coverage.
> MUST: seal the held-out third (hash root, answer keys outside any mission-visible history or retrieval index, canary strings scanned across missions, Seeds and memory); any canary hit fails the generation.
> MUST: every exam verdict carries proven or unproven with its reason and a review date; a known-bad gen-0 and a negative control must fail.
> NEVER: grade with a grader nobody mutation-tested; never let a Mission or Seed read held-out answers; no outside repos; no self-granting, core changes only as a worktree candidate plus fm ask ID core.
> DONE-WHEN: kill tests pass (mutate a MUST to a no-op and the checker fails; plant a canary and the scan fails the run; empty dir plus "make this great" yields a gen-0 covering every obligation); exam.jsonl holds at least 6 languages with at least 9 scenarios per kind; tests, MASTER.md, CHANGELOG, site page and status surface done.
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
- 2026-11-08T07:22:15Z created
- 2026-11-26T01:50:29Z batched into T-6694
## Follow-ups captured
