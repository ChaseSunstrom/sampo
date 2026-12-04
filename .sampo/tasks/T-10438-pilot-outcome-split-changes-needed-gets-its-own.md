---
id: T-10438
type: CLEAN
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T16:57:32Z
updated: 2026-12-03T16:57:56Z
asked: derived
---
# Pilot outcome split: changes-needed gets its own 'changes' label and each pilot exception row carries a reason signature
## Raw request
> Pilot outcome split: changes-needed gets its own 'changes' label and each pilot exception row carries a reason signature
## Interpretation
Reading 1 (chosen): the pilot's done() records outcome 'changes' for runs that end asking the builder for changes (changes_asked marked, or waiting for the next commit), keeps 'exception' for faults, stalls and escalations, and adds a normalized reason signature to the exception row; consumers stay behaviour-identical on old and new rows. Reading 2 (ruled out): relabel every 'changes needed:' return including escalations, because escalations drive the exception retry count and nonzero exit and must keep counting as faults.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A pilot run that ends asking for changes records outcome 'changes', faults and stalls keep 'exception', each exception row has a signature, and lanes.py and serve.py consumers behave the same on old and new rows — verify with `python3 plugin/tests/run.py test_lanepilot -k PilotOutcomeSplit`
## Non-goals
## Approach (options → choice → why)
Option 1: change done() calls at the ask-for-changes returns to 'changes' and add a signature helper used by _record_outcome and the pilot_exception row; likely outcome: small diff, consumers already accept ('exception','changes') at lanes.py:1966. Option 2: use-what-exists: reuse the existing 'changes' label at the not-asked path and extend it; likely outcome: same as option 1 and the chosen route. Option 3: do-less: only add the signature, leave the label; fails if the 89 percent failure figure stays inflated, which is the point. Option 4: derive the split at read time from the reason text in the miner; fails if consumers keep testing the stored label and reason cut at 300 chars drops the clause. Choice 1 (80%): smallest change that makes the stored data true, with legacy rows still read through the old text test.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Red test class PilotOutcomeSplit in plugin/tests/test_lanepilot.py: changes-asked and waiting-for-next-commit end 'changes', a fault ends 'exception' with a signature, a legacy exception row with 'changes needed:' reason still reads the same in lanes.py and serve.py  <- CURRENT
2. [ ] lanepilot.py: done('changes', ...) for the ask-for-changes paths, keep escalations and faults 'exception'; add a normalized reason signature (digits, shas and paths stripped, short) to the pilot_exception row and pilot_reason meta; check the exception count and exit code do not change behaviour
3. [ ] lanes.py and serve.py consumers: accept both labels and both row shapes; run test_lanepilot, test_lanes and test_serve in full
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k PilotOutcomeSplit` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k PilotOutcomeSplit [ran] [world c30dcdb9a4] (2026-12-03T16:57:56Z)
## Log
- 2026-12-03T16:57:32Z created
## Follow-ups captured
