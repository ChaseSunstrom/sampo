---
id: T-4879
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/train.py]
depends_on: []
source: discovered
created: 2026-11-17T06:56:36Z
updated: 2026-12-02T06:08:21Z
inferred_deps: [T-2981]
inferred_why: T-2981: named in its request
done_in: T-6764
---
# Lane checks end 'cut off twice' under sustained load and then need a hand run: on…
## Raw request
> Lane checks end 'cut off twice' under sustained load and then need a hand run: on 2026-11-17, 8 of 15 lanes (T-2981, T-4147, T-4735, T-4841, T-4844, T-4851, T-4853, T-4665) sat held until I ran sampo check --affected --timeout 4000 --hold by hand, which went green. The automatic check's deadline should count only time holding slots and size from the classes' recorded seconds, and a second cut-off should retry once the load drops instead of holding forever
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
- 2026-11-17T06:56:36Z created
- 2026-11-17T07:31:57Z T-4404 (accepted, landing) covers the accept side: accept restarts a cut-off check as try 1, capped at 2 per tip, not while other checks are queued. What stays here: the check deadline counting only slot time and sizing from recorded seconds, and a held lane retrying by itself when the queue empties, without an accept
- 2026-11-26T01:51:05Z batched into T-6764
- 2026-12-02T06:08:21Z done in T-6764 (batch)
## Follow-ups captured
