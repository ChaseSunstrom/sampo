T-5378 review (sampo:fm-reviewer, one pass, lenses intent, adversary, edge, operator, maintainer)

Verdict: changes needed. One HIGH (adversary): the consent-fixture marker is forgeable. Verified: harness_guard.refusal returns "" for a same-uid marker whose text is "sampo test harness: <realpath of helpers.py>" with no trailing newline. Filed as T-10002 (urgent). The command-level guard blocks a FOREMAN_HOME + Sampo run, so the bypass needs a script.

intent LOW: cli.py ~7499 approve-reads shows the raw approve_reads value under an override where hooks ignore it. Filed as a follow-up (appended to T-6629 or T-8389 by dedupe).
adversary: destructive sinks cleared (release.py:721, release.py:2337, core.py:1990, test_state_override.py:391,431). HIGH above.
edge LOW: core.py:1984-1994 pause off under a moved state succeeds silently while the real PANIC holds. Filed as a follow-up (appended to T-6629 or T-8389 by dedupe).
operator: ok (hook guard is sub-ms, memoised 5 s; a sandbox fallback counts as an override by design).
maintainer LOW: SampoTestCase (helpers.py:480) patches consent_overridden to False for every test. Filed as T-10003.

Acceptance: override grants nothing: met by reading the gates (core.py, plugins.py, risk.py, profile.py, selfgate.py, smith.py:11178). Real-state PANIC counts: test_state_override.py:384-394. AC1 python3 plugin/tests/run.py test_state_override: passes after the fixture fix (32 tests OK).
