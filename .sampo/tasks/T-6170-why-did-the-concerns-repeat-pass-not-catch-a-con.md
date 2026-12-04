---
id: T-6170
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: steer-recur
created: 2026-11-23T04:28:42Z
updated: 2026-12-02T18:12:00Z
asked: derived
trigger: steer-recur
trigger_key: e6892856806d7189
inferred_deps: [T-5107, T-6141, T-6142, T-6143]
inferred_why: T-5107: named in its request; T-6141: named in its request; T-6142: named in its request; T-6143: named in its request
done_in: T-6833
---
# Why did the concerns repeat pass not catch a concern said again and again? (3 steers in…
## Raw request
> Why did the concerns repeat pass not catch a concern said again and again? (3 steers in 7 days)
> CONTEXT: steer-recur K-2F92E8 2026-W48: 3 avoidable steers of the concern K-2F92E8 between 2026-11-22T06:24:52Z and 2026-11-23T04:19:38Z; the mechanism that should have caught it is the concerns repeat pass (sampo concerns act, run by sampo steers --tick), which files or reopens a task when a concern is said again.
> CONTEXT: its last 3 firings in the ledger (kinds capture): 2026-11-23T03:33:58Z capture T-6141 {"from": "T-5107", "source": "discovered", "type": "FEATURE"}; 2026-11-23T03:33:58Z capture T-6142 {"from": "T-5107", "source": "discovered", "type": "FEATURE"}; 2026-11-23T03:33:58Z capture T-6143 {"from": "T-5107", "source": "discovered", "type": "FEATURE"}
> CONTEXT: the thoughts the agent skipped, as the meter read them: the standing instruction for 'complete, ambitious' work and the user's repeated 'quick and cheap' demand implied balancing optimization wit… | The performance and cost issues were already highlighted in earlier messages, so the assistant should have prioritized fixing the underlyin… | balance the new cost priorities against the user's standing instruction for high performance and speed.
> CONTEXT: the fix is to that mechanism (why it did not act, or acted on the wrong thing), never a new one beside it.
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
- 2026-11-23T04:28:42Z created
- 2026-11-26T01:51:43Z batched into T-6833
- 2026-12-02T18:12:00Z done in T-6833 (batch)
## Follow-ups captured
