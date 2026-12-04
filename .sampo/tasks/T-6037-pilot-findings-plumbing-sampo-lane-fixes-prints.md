---
id: T-6037
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T00:25:38Z
updated: 2026-11-28T02:43:39Z
asked: derived
done_in: T-6836
---
# Pilot findings plumbing: sampo lane fixes prints '- ? ? (lens)' prefixes and empty '(?)'…
## Raw request
> Pilot findings plumbing: sampo lane fixes prints '- ? ? (lens)' prefixes and empty '(?)' rows for reported events without severity/file; the adversary reviewer reports 'could not read the context file (the Read tool was denied)' so it never sees the destructive-sinks list or past findings; a line 'No finding here is HIGH' is parsed as a HIGH finding (seen on T-6032 00:23)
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
- 2026-11-23T00:25:38Z created
- 2026-11-23T00:33:05Z also: sampo lane fixes is refused inside a lane (T-6031/T-6032 builders), so a fix round can't read its own findings and the lead must paste them
- 2026-11-23T00:52:51Z steer: also seen 2026-11-23: builders cannot read the lead's scratchpad (lane contract T-3114), so findings must arrive inline or in-lane; lane fixes renders most entries '? ?' with file:line cut (parse loss, see T-6043). Fix: lane fixes runs in a lane for its own task, and pilot_changes messages carry the findings text
- 2026-11-26T01:51:44Z batched into T-6836
- 2026-11-28T02:43:39Z done in T-6836 (batch)
## Follow-ups captured
