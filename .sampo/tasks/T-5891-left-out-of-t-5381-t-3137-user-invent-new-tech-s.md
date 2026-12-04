---
id: T-5891
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-22T16:35:07Z
updated: 2026-12-03T17:57:08Z
asked: derived
carried_from: T-5381
carried_line: t-3137 (user): invent new tech so merges happen very quickly, still making sure everything works — this slice covers only the map cap's leave-outs; the rest stays in t-3137 and its other slices (t-5380, t-5365, t-5083, t-5368). each lane alone is under the cap; only the combination is over — nothing changes for a lane that fits.
inferred_deps: [T-5083]
inferred_why: T-5083: named in its request
---
# Left out of T-5381: T-3137 (user): invent new tech so merges happen very quickly, still…
## Raw request
> Left out of T-5381 (PERF: a train merge that takes a docs/map shard or MASTER.md over its cap moves the lane's new map entries to a shard with room instead of leaving the lane out (slice of T-3137)): T-3137 (user): invent new tech so merges happen very quickly, still making sure everything works — this slice covers only the map cap's leave-outs; the rest stays in T-3137 and its other slices (T-5380, T-5365, T-5083, T-5368). Each lane alone is under the cap; only the combination is over — nothing changes for a lane that fits.
> 
> The request asked for this: "T-3137 (user): invent new tech so merges happen very quickly, still making sure everything works."
> The plan put it under Non-goals, so T-5381 closed without it. Build it, or drop it on purpose.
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
- 2026-11-22T16:35:07Z created
- 2026-12-03T17:57:08Z dropped: duplicate of T-3137: the capture itself says the rest of the merge-speed work stays in T-3137; its slice T-5381 is done
## Follow-ups captured
