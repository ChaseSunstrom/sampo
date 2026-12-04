---
id: T-6091
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-23T02:22:07Z
updated: 2026-11-29T11:27:08Z
asked: verbatim
inferred_deps: [T-5907, T-5949, T-5965]
inferred_why: T-5907: named in its request; T-5949: named in its request; T-5965: named in its request
done_in: T-7026
---
# Local-vs-Claude builder parity record: every lane built by the local model, and every…
## Raw request
> FEATURE: Local-vs-Claude builder parity record: every lane built by the local model, and every lane escalated from it, records first-pass verify, review rounds, train result and post-land follow-ups next to the Claude-built lanes of the same class, and sampo cost shows the two rates side by side with the share of lanes built locally
> CONTEXT: the user (2026-11-22 20:2x): "can you try to use local models and JARVIS as much as possible? one, because usage is running low, and also, we want to make sure they match the same quality as you, etc."
> CONTEXT: measured today: 3 local (--model local) builder runs: 1 returned a commit (T-5949), 2 stopped at the 1800 s deadline (T-5965 with 0 fix rounds after a verify that matched no test; T-5907 before step 1 was done)
> DONE-WHEN: sampo cost --local-parity shows per lane class the local and Claude first-pass rates, review rounds and the local share, from real lane records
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
- 2026-11-23T02:22:07Z created
- 2026-11-26T01:49:33Z batched into T-6610
- 2026-11-27T00:06:16Z unbatched: T-6610 was dropped
- 2026-11-27T00:06:17Z batched into T-7026
- 2026-11-29T11:27:08Z done in T-7026 (batch)
## Follow-ups captured
