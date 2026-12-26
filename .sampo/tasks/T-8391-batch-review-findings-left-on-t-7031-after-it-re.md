---
id: T-8391
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/auditrun.py, plugin/lib/sampo/shape.py, plugin/tests/test_accept_shape.py, plugin/tests/test_audit_run.py, plugin/tests/test_close_fields_trailer.py, plugin/tests/test_recover.py, plugin/tests/test_shape.py, plugin/lib/sampo/setup.py, plugin/lib/sampo/serve.py, plugin/tests/test_uninstall_run_units.py, plugin/tests/test_serve.py]
depends_on: []
source: discovered
created: 2026-11-29T23:27:20Z
updated: 2026-12-01T03:37:15Z
asked: derived
batch: [T-7150, T-7525, T-7559, T-7647, T-7977, T-8013, T-8034]
inferred_deps: [T-7031]
inferred_why: T-7031: named in its request
---
# Batch: Review findings left on T-7031 after it…; Review findings left on T-7418 after it…; Review findings left on T-70…
## Raw request
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-7525: a prose reply that says a Read was refused, with a dot in it, is read as refused — verify with `python3 plugin/tests/run.py test_audit_run -k ProseRefusalCrossesDot`
- [ ] T-7977 and T-8013: sampo uninstall stops a run unit whose file was deleted by hand while systemd still runs it, and fm run --service on refuses a second run — verify with `python3 plugin/tests/run.py test_uninstall_run_units -k DeletedUnitStillStopped`
- [ ] T-8034: the close-field test uses the shared git_env helper and states the bare gap form it asserts — verify with `python3 plugin/tests/run.py test_close_fields_trailer -k DraftedCloseLinesBareGap`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
Blast radius: auditrun.refused() decides whether an audit reviewer's refusal counts as a pass for every audit; a looser regex passes real refusals. setup.py uninstall and serve.py run-unit checks run on every uninstall and every fm run start; a wrong unit lookup leaves a queue runner alive after uninstall. Rollback: revert the batch merge commit; no state migration.
## Execution prompt
## Steps
1. [ ] For each planned member, read the cited code and say live or stale in the brief; write each failing test first in its module (plugin/tests/test_audit_run.py, plugin/tests/test_uninstall_run_units.py, plugin/tests/test_close_fields_trailer.py) and run its -k command; each must fail for the stated reason.  <- CURRENT
2. [ ] Fix REFUSED and refused() (plugin/lib/sampo/auditrun.py:390, 500), the run-unit lookup and uninstall (plugin/lib/sampo/setup.py:472-482), the serve checks (plugin/lib/sampo/serve.py:382, 436), and the test cleanup in test_close_fields_trailer.py (lines 55, 349); run each -k command.
3. [ ] Full gates and one review run once at close, not per step.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:27:20Z created
- 2026-12-01T03:37:15Z set scope=['plugin/lib/sampo/auditrun.py', 'plugin/lib/sampo/shape.py', 'plugin/tests/test_accept_shape.py', 'plugin/tests/test_audit_run.py', 'plugin/tests/test_close_fields_trailer.py', 'plugin/tests/test_recover.py', 'plugin/tests/test_shape.py', 'plugin/lib/sampo/setup.py', 'plugin/lib/sampo/serve.py', 'plugin/tests/test_uninstall_run_units.py', 'plugin/tests/test_serve.py']
## Follow-ups captured
