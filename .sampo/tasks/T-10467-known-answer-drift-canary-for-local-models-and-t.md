---
id: T-10467
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T16:59:17Z
updated: 2026-12-03T16:59:19Z
asked: derived
---
# Known-answer drift canary for local models and the judge panel
## Raw request
> Known-answer drift canary for local models and the judge panel
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] eco.judge_canary(judge, fixtures, max_flip) fails a judge that flips a known planted-bug or clean verdict and passes a stable one — verify with `python3 plugin/tests/run.py test_ecosystem -k JudgeCanary`
- [ ] eco.canary runs the judge check (and pauses the affected lens, filing one FIX) when the lens prompt version, model identity or endpoint changes, and not otherwise — verify with `python3 plugin/tests/run.py test_ecosystem -k JudgeCanaryTrigger`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Red first: JudgeCanary and JudgeCanaryTrigger tests in plugin/tests/test_ecosystem.py with stub judges (stable, flipping), each failing on trunk now  <- CURRENT
2. [ ] eco.py: sealed rotating fixture set of planted-bug and clean diffs with known verdicts, judge_canary(judge, fixtures, max_flip), flip-rate threshold
3. [ ] eco.py: add the check to CANARY_CHECKS, keyed on lens prompt version (lanepilot._prompt_version), model and endpoint; pause the affected lens on a breach; one FIX per failure set
4. [ ] Run test_ecosystem, sampo check --affected, docs line in MASTER.md
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T16:59:17Z created
## Follow-ups captured
