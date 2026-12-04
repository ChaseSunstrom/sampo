---
id: T-9028
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/contract.py, plugin/agents/fm-builder.md, plugin/tests/test_hooks.py, plugin/tests/test_contract.py, plugin/tests/test_builder.py]
depends_on: []
source: user
created: 2026-11-30T19:36:55Z
updated: 2026-11-30T19:37:23Z
asked: derived
base_note: Calibration: this plan states Choice 60% where FIX M closes (452) held on the first finish 92% of the time: 32 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_hooks, python3 plugin/tests/run.py test_contract, python3 -m unittest plugin.tests.test_builder]
inferred_deps: [T-8374]
inferred_why: T-8374: named in its request
---
# FIX: review round 2 for T-8374: close-writer git hardening, SubagentStop wiring, fence-tolerant parse, builder LESSON contract, tests
## Raw request
> FIX: review round 2 for T-8374: close-writer git hardening, SubagentStop wiring, fence-tolerant parse, builder LESSON contract, tests
## Interpretation
Reading 1: fix each of the nine cited findings at its root (git hardening in closewriter, tip-less refusal fallback, SubagentStop sync/timeout, fence-tolerant _parse, stale comment, _drafts loop, fm-builder LESSON contract, and a wiring test). Reading 2 (ruled out): only patch the one line per finding, which leaves siblings broken and the SubagentStop wiring untested.
## Assumptions (confidence)
## Acceptance criteria
- [ ] review findings on 4e7b8e2dd8 fixed in the worktree — verify with `.venv/bin/python -m pytest plugin/tests/test_close_field_writer.py plugin/tests/test_hooks.py -q`
## Non-goals
## Approach (options → choice → why)
1) use what exists: reuse core.HARDEN_GIT for the closewriter git call; fails if the lane config still runs a driver. 2) do less: patch only the cited lines; fails if siblings (tip-less refusal, _drafts) stay broken. 3) fix roots: harden the shared git path, make the refusal fall back to the open lane task, keep SubagentStop sync with a timeout for builders only, make _parse strip one fence, fix the contract text, and test the hook's wiring; likely outcome: the shared git path and the wiring test cover the findings, but a missed sibling would leave the test suite red. Choice 3 (60%): it touches several files but each change is the root of a finding.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] fix each cited finding and its siblings; add a test that fails without the SubagentStop wiring  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-30T19:36:55Z created
- 2026-11-30T19:37:15Z planning pass: wrote approach from one model call
- 2026-11-30T19:37:23Z planning pass: scope plugin/lib/sampo/contract.py, plugin/agents/fm-builder.md, plugin/tests/test_hooks.py, plugin/tests/test_contract.py, plugin/tests/test_builder.py
## Follow-ups captured
