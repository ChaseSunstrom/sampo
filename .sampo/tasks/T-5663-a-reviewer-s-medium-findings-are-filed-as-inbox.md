---
id: T-5663
type: FEATURE
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py]
depends_on: []
source: user
created: 2026-11-22T06:08:45Z
updated: 2026-12-03T03:17:08Z
batched_in: T-6819
---
# A reviewer's MEDIUM findings are filed as inbox tasks when its report returns, so the…
## Raw request
> FEATURE: A reviewer's MEDIUM findings are filed as inbox tasks when its report returns, so the lead does not read and hand-capture them @plugin/lib/sampo/hooks.py @plugin/lib/sampo/lanes.py
> CONTEXT: (C52, saving 3) the SubagentStop hook parses fm-reviewer findings and logs each as a finding event (hooks.py:7641-7645, lanes.py:2239) but only HIGH and CRITICAL act (lanes.py:2262 _BLOCKING); a MEDIUM stays an event, and T-5535 captured unsettled follow-ups, not review MEDIUMs; defect_classes (lanes.py:2483) already groups confirmed findings by class. Tier hint: S.
> DONE-WHEN: an approve report with two MEDIUM lines creates two inbox captures naming lens, file and task, and a second hook run adds none :: python3 plugin/tests/run.py test_hooks_subagent -k medium_filed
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
- 2026-11-22T06:08:45Z created
- 2026-11-26T01:51:35Z batched into T-6819
## Follow-ups captured
- [ ] FEATURE: the return scans (test_docs, test_left_out, test_run.EnvClassified, plus RenameAliases for a new lib or hook module) also run on a Claude builder's return: hooks.py SubagentStop stamp (T-5996, T-5943), not only the headless local_run path … (f-4893a435 discovered) — whole text: audits/T-5663.finding-4893a435.md
