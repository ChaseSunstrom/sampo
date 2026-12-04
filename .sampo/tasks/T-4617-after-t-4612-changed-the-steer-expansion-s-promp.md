---
id: T-4617
type: RESEARCH
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-14T07:42:13Z
updated: 2026-11-14T11:05:18Z
---
# After T-4612 changed the steer expansion's prompt (KIND: urge): re-measure the steer…
## Raw request
> After T-4612 changed the steer expansion's prompt (KIND: urge): re-measure the steer exam's held-out rate, measure the real local model on urge sentences vs mixed urge-plus-request, and give the steer meter (T-4181) an urge class so an urge is not counted as a missed thought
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
- 2026-11-14T07:42:13Z created
- 2026-11-14T11:02:07Z measured 2026-11-14 (urge_measure.py, the hook's reader, sonnet, 18 sentences, one run each): 15 of 18. urge 6/8 (the 2 misses read as steer: both carry a standing-behaviour clause, 'no need to check in', 'don't sit waiting'; cost is a steer note, no junk task), urge+request 4/4 kept as request (no work lost to the urge class), plain request 1/2 ('go on with the rest, and rename the config file … everywhere' read as steer: the one harmful miss, a request that would not be captured), steer 3/3, question 1/1. No urge was read as a request and no request as an urge. Open: the request-read-as-steer case (n=1; repeat it 5 times and with 5 like it), the steer exam's held-out rate, the meter's urge class.
- 2026-11-14T11:05:18Z repeat 2026-11-14 (urge_measure.py sonnet everywhere; 6 one-off requests worded with every/all/everywhere, 3 runs each): 13 of 18 read as request, 5 as steer ('make every date in the reports use the ISO format' 3 of 3, 'change the default port … in all the configs' 1 of 3, 'drop Python 3.8 from every workflow file' 1 of 3). So a one-off change with a universal scope word is read as a standing rule about 28% of the time and unstable between runs: the reader has one KIND slot for two independent questions (is work asked for now; is a standing rule stated).
## Follow-ups captured
