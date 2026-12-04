---
id: T-3767
type: FIX
tier: L
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T23:28:12Z
updated: 2026-11-29T17:39:33Z
done_in: T-6676
---
# A lane's own checks never run the e2e gates, so a lane breaking one is found only by the…
## Raw request
> FIX: a lane's own checks never run the e2e gates, so a lane breaking one is found only by the train's bisection (T-3704, 2026-11-07: roundtrip.py's 'deny rules >= 20' check broke when the rm rules went; the builder's affected tests passed, the train spent 3 whole-gate probes blaming it). Affected selection should map e2e scripts (plugin/tests/e2e/*.py) to the files they exercise (install.sh, setup, the deny list), from their recorded reads like the unit tests', so a lane touching those runs the e2e gate before it reports done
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
- 2026-11-07T23:28:12Z created
- 2026-11-08T02:04:52Z another case 2026-11-08: T-3757's criterion 3 named 'run.py test_forkcli', a module that doesn't exist ('run.py: no test matches test_forkcli', exit 1), and criterion 4's 'test_train' matched only test_pr_train by substring; written by me, red only at the train after ~65 min. A criterion's run.py names should be resolved when the criterion is written (task new --ac, ac add/edit): no match refuses, a name that matches only by substring says which modules it runs
- 2026-11-08T02:44:45Z another 2026-11-08: T-3746's builder added plugin/lib/sampo/bench_swe.py and a MASTER.md bullet naming only the shim fmbenchswe; fm doctor's self-docs check (a project gate, not a test) went red only in the train. A lane's own check run (sampo check --affected) should include the cheap non-test gates (fm doctor's self-docs) when its diff adds a module or a verb
- 2026-11-08T03:20:52Z another 2026-11-08: T-3746's builder wrote its fm*.py shims with a hand-made docstring; test_rename_aliases (exact shim text) went red only in the train. A new sampo module's shim could be generated (sampo new-module NAME, or the shim written by the same helper the rename used) instead of hand-written
- 2026-11-26T01:50:20Z batched into T-6676
- 2026-11-29T17:39:33Z done in T-6676 (batch)
## Follow-ups captured
