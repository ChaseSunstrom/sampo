---
id: T-5920
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: steer-recur
created: 2026-11-22T18:10:17Z
updated: 2026-11-26T01:51:27Z
asked: derived
trigger: steer-recur
trigger_key: 1f7e7ba8deb6f035
inferred_deps: [T-4429]
inferred_why: T-4429: named in its request
batched_in: T-6805
---
# Why did the correction hook not catch the 'ignored a redirect' root? (3 steers in 7 days)
## Raw request
> Why did the correction hook not catch the 'ignored a redirect' root? (3 steers in 7 days)
> CONTEXT: steer-recur R5 2026-W47: 3 avoidable steers of the 'ignored a redirect' root between 2026-11-22T00:35:33Z and 2026-11-22T16:55:26Z; the mechanism that should have caught it is the correction hook that records a rejected approach and shows it again.
> CONTEXT: its last 3 firings in the ledger (kinds correction): 2026-11-12T02:39:56Z correction T-4429 {"text": "stop everything"}; 2026-11-12T04:16:03Z correction {"text": "stop testing fable, there's no need for it"}; 2026-11-22T06:01:48Z correction {"text": "Dont run the benchmarks with Claude models until we get sampo to a genuinely insane state. And we want sampo to not just match the cost of plain Claude code …
> CONTEXT: the thoughts the agent skipped, as the meter read them: the earlier complaint about 100% CPU and slow tests was the active work item to be fixed, not just context for the current test run | the standing instruction for 'complete, ambitious' work and the user's repeated 'quick and cheap' demand implied balancing optimization wit… | Execute the previously given instruction to run the recursive brainstorm immediately without waiting for a restart confirmation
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
- 2026-11-22T18:10:17Z created
- 2026-11-26T01:51:27Z batched into T-6805
## Follow-ups captured
