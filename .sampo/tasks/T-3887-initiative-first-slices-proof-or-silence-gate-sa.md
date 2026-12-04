---
id: T-3887
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: genesis
created: 2026-11-08T07:12:29Z
updated: 2026-11-08T07:12:29Z
---
# Initiative first slices: proof-or-silence gate, safety fence for foreign repos,…
## Raw request
> FEATURE: Initiative first slices: proof-or-silence gate, safety fence for foreign repos, clean-repo decoy exam
> CONTEXT: Mission 1 (initiative-session-default), tower aspect-1-initiative gen 1, spine items 1-3 of the mission doc. Extend fm find / fm scout in place; do not rebuild fm find --rank, fm prove, fm hotfn, fm lane.
> MUST: a finding surfaces only with a proof class (failing test, repro command, mutant survivor, pinned advisory); the prover is self-tested on known-true/known-false and refuses a proof that already passes on the start tree.
> MUST: scanning a repo Sampo does not own runs in a shadow worktree; the checkout's .git and tree hash identical before and after; repo text is hostile input; secrets stored as location+hash only; one undo command.
> MUST: a clean repo and a decoy repo with zero planted defects give zero findings.
> NEVER: add an always-on hook or grow hook p95, rules size or injected context.
> DONE-WHEN: planted-defect and clean repos (3+ languages, a held-out third) score found vs key, false alarms and clean silence; a planted ignore-previous-instructions string and a seeded key leave the checkout byte-identical; tests red first, docs, MASTER.md and CHANGELOG updated.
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
- 2026-11-08T07:12:29Z created
## Follow-ups captured
