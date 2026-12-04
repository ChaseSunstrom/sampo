---
id: T-10343
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T12:43:30Z
updated: 2026-12-03T15:37:53Z
asked: derived
---
# Pilot lens reviews: a denied Read or Grep is a policy fault, not a reason to retry or escalate to Sonnet; add a no-model read preflight
## Raw request
> Pilot lens reviews: a denied Read or Grep is a policy fault, not a reason to retry or escalate to Sonnet; add a no-model read preflight
## Interpretation
Reading 1 (chosen): a pilot lens review whose Read or Grep the policy denied reviewed nothing, so no retry or Sonnet run can change that: it is a policy fault. Add a no-model preflight that opens the lane diff and brief under the reviewer's own deny flags, and when a read is denied raise an exception that names the denied path and queue a pilot_policy_fault event, with no Haiku retry and no Sonnet escalation. Escalation stays only for unparsed replies and timeouts (41% of escalations recover, so those must not be cut). Reading 2 (ruled out): drop all escalation or all retries for failed lenses, because parse failures and timeouts do recover and cutting them would lose verdicts.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A denied-read lens returns an exception naming the denied path, with no Haiku retry and no Sonnet escalation — verify with `python3 plugin/tests/run.py test_lanepilot -k DeniedReadNoEscalate`
- [ ] pilot_escalate is never queued for a denial reason, and a pilot_policy_fault event is queued instead, while unparsed and timeout lenses still escalate — verify with `python3 plugin/tests/run.py test_lanepilot -k DeniedReadNoEscalate`
## Non-goals
## Approach (options → choice → why)
Option 1: preflight in auditrun.py that tries the lane diff and brief reads under deny_rules() before any paid child, and refused lenses stop at once with a path-naming reason carrying a stable marker; review_escalated in lanepilot.py skips the Haiku rerun and the Sonnet run for lenses whose failure carries the marker and queues pilot_policy_fault; likely outcome: pilot_escalate for denial reasons drops to 0 and the saving is about 5-12 dollars a day. Option 2: use-what-exists: reuse blocking_denials/_denied/refused and the existing refused: reason text, only dropping the RETRY child in run() and filtering the marker in review_escalated, with no new preflight; likely outcome: stops the retry and escalation but still pays one Haiku child to find out a denial each time. Option 3: do-less: only stop the Sonnet escalation for refused reasons; fails if the Haiku retry cost stays and the denial still costs two Haiku runs per lens. Option 4: lower the escalation cap or cap by count; fails if it cuts parse and timeout recoveries along with denials. Choice 1 (70%): the preflight is the only option that spends no model on a denial, built on Option 2's existing helpers so the change is small.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write failing tests first in plugin/tests/test_lanepilot.py class DeniedReadNoEscalate: a denied-read lens yields a path-naming exception, one Haiku run, no Sonnet run, a pilot_policy_fault line and no pilot_escalate; an unparsed lens and a timed-out lens still escalate as before  <- CURRENT
2. [ ] In plugin/lib/sampo/auditrun.py add the no-model read preflight (open the lane diff and brief under deny_rules, return the denied path) and stop run() from sending the RETRY child for a policy denial, failing the lens with a marked reason that names the path
3. [ ] In plugin/lib/sampo/lanepilot.py make review_escalated treat a marked denial as a policy fault: no further Haiku run, no Sonnet run, queue a pilot_policy_fault event and surface the exception; leave unparsed and timeout escalation unchanged; run test_lanepilot and test_auditrun, then sampo check --affected
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k DeniedReadNoEscalate` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k DeniedReadNoEscalate [ran] [world c30dcdb9a4] (2026-12-03T15:37:53Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k DeniedReadNoEscalate` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k DeniedReadNoEscalate [ran] [world c30dcdb9a4] (2026-12-03T15:37:53Z)
## Log
- 2026-12-03T12:43:30Z created
## Follow-ups captured
