---
id: T-5249
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/tests/test_capture_classified.py]
depends_on: [T-5245, T-5011, T-5021, T-5238]
source: user
created: 2026-11-19T06:13:02Z
updated: 2026-11-26T01:51:18Z
parent: T-4324
big_key: wire-type
big_sig: c2ada1f1
harness_plan: big
batched_in: T-6789
---
# Capture and intake take type and tier from the classifier; a typed type or tier stands
## Raw request
> Child wire-type of T-4324 (Placed at capture): Capture and intake take type and tier from the classifier; a typed type or tier stands
## Interpretation
T-4324's Design, the interfaces this child touches:
- none names its files: read T-4324's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] an untagged capture with a stub live backend takes its type and tier from capclass and the reply shows the backend and probability; a tagged one keeps its tag and a passed tier stands; the near-duplicate check reads the classified type; sampo intake tiers each item the same way; the intake-type and intake-tier shadow rows keep the rule answer as path — verify with `python3 plugin/tests/run.py test_capture_classified`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] plugin/lib/sampo/cli.py: cmd_capture calls capclass.classify right after the tag is read and before _near and _create; cmd_intake calls it per item for the tier; _shadow_intake writes the rule answer the classifier kept  <- CURRENT
2. [ ] plugin/tests/test_capture_classified.py: untagged, tagged, passed tier, live stub, near check on the classified type, intake items, shadow path is the rule
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:02Z created
- 2026-11-19T06:19:40Z set depends_on=['T-5245', 'T-5011', 'T-5021', 'T-5238']
- 2026-11-26T01:51:18Z batched into T-6789
## Follow-ups captured
