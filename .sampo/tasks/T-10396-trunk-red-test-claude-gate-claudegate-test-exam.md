---
id: T-10396
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/tests/test_claude_gate.py, plugin/tests/test_exam.py, plugin/lib/fmexam.py]
depends_on: []
source: trunk-red
created: 2026-12-03T14:21:39Z
updated: 2026-12-04T00:48:55Z
asked: derived
trigger: trunk-red
trigger_key: 9c3381bd9a818f5f
trunk_red_classes: [test_claude_gate.ClaudeGate, test_exam.LanesKind]
harness_plan: trunk-red
done_in: T-10587
---
# Trunk red: test_claude_gate.ClaudeGate, test_exam.LanesKind
## Raw request
> Trunk red: test_claude_gate.ClaudeGate, test_exam.LanesKind
> 
> The repo-shape classes fail on trunk at edfdf46c8; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
> (Filed at low priority: trigger trunk-red has precision 0.10 over its last 20 closed captures; fm triggers shows the record.)
## Interpretation
Trunk red: test_claude_gate.ClaudeGate, test_exam.LanesKind  The repo-shape classes fail on trunk at edfdf46c8; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
## Assumptions (confidence)
## Acceptance criteria
- [ ] test_claude_gate.ClaudeGate passes — verify with `python3 plugin/tests/run.py test_claude_gate -k test_claude_gate.ClaudeGate`
- [ ] test_exam.LanesKind passes — verify with `python3 plugin/tests/run.py test_exam -k test_exam.LanesKind`
## Non-goals
## Approach (options → choice → why)
Run each criterion's verify alone and fix what it names, test first. The class is red on trunk, so no merge is reverted for it.
## Risks and rollback
A fix that only silences the test is refused at review: the class must pass on its code.
## Execution prompt
## Steps
1. [ ] Run each criterion's verify on trunk and fix the red class  <- CURRENT
2. [ ] Run the full suite on trunk once every class passes
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T14:21:39Z created
- 2026-12-04T00:48:55Z done in T-10587: test_claude_gate ClaudeGate and test_exam LanesKind both green on trunk 52d370569b (LanesKind fixed by T-10587, ClaudeGate by T-10301 in the same train)
## Follow-ups captured
