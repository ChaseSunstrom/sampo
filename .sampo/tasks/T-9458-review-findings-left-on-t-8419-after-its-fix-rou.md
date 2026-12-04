---
id: T-9458
type: FIX
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/serve.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/tests/test_recovery_ladder.py, plugin/tests/test_verify_command.py, plugin/tests/test_train.py, plugin/tests/test_serve.py]
depends_on: []
source: discovered
created: 2026-12-01T15:14:19Z
updated: 2026-12-01T15:14:19Z
asked: derived
deferred_from: T-8419
---
# Review findings left on T-8419 after its fix rounds
## Raw request
> The lane pilot accepted T-8419 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - intent: MEDIUM plugin/lib/sampo/hooks.py:10550 The SubagentStop path (_mark_builder) still reads git on every builder return: tips.update calls slanes.return_tip, which runs _git (lanes.py:2141), although the request says that hook path reads no git and runs no subprocess, and this diff edits that s
> - intent: MEDIUM plugin/lib/sampo/serve.py:1852 A blocked lane with work goes straight to _ladder and files its FIX task with no stronger-model retry, although the request asks for 'retry on a stronger model once, then file' for lanes that are past the cap or blocked; only the capped branch (serve.py:
> - intent: MEDIUM plugin/lib/sampo/core.py:12392 T-7425 checks only python -m unittest runs (_UT_RUN requires '-m unittest'), so a verify command that matches no test under another runner passes with no gap, while the request asks for any repo and language.
> - intent: MEDIUM plugin/lib/sampo/serve.py:2850 The builder is told about its verify gaps only when a new run's prompt is built; a builder that returns with a gapped verify and is not resumed is never told, although the request says 'the builder is told'.
> - intent: LOW plugin/tests/test_recovery_ladder.py The acceptance commands check unittest's OK line, not the visible outcome (a FIX task in the inbox, a lane parked on its tip); on Python 3.11 and earlier a -k that matches nothing prints OK, so the criterion would pass with no test run, the same failu
> - intent: LOW plugin/lib/sampo/eco.py:66 The new lookahead on the key match changes dedupe for every keyed capture in the codebase, not only the new ones, which the request did not ask for: a brief for key 'repeat: T-7420' no longer dedupes a capture with key 'repeat: T-742'.
> - edge: MEDIUM plugin/lib/sampo/lanepilot.py:2151 When the third exception at a tip arrives while another session holds the project lock for more than about 60 s, `_busy(_dead_end, ...)` raises LockTimeout after the try count was already written at line 2146; `_sweep` swallows that with `contextlib.su
> - edge: MEDIUM plugin/lib/sampo/core.py:12420 A legitimate verify that changes directory or sets PYTHONPATH first, such as `cd plugin && python3 -m unittest tests.test_alpha -k one`, is resolved only under the lane root, so unittest_misses reports 'tests.test_alpha names no test file'; verify_gaps the
> - edge: LOW plugin/lib/sampo/core.py:12416 A path-spelled module such as `plugin/tests/test_alpha.py` is split on '.', so the file is found with rest='py' and the test filter then matches nothing, giving a false 'holds no test under py' although unittest accepts .py paths.
> - adversary: MEDIUM plugin/lib/sampo/core.py:5981 add_evidence marks a step inconclusive only when the recorded command equals a gap string after whitespace normalisation, so a builder who runs the same gapped verify with any suffix (for example 2>&1) gets a green step, because the step-green rule at 
> - adversary: MEDIUM plugin/lib/sampo/serve.py:2733 Only the SubagentStop path sets verify_gaps (hooks.py:10533), so a lane returned through fm run's _via_pilot, a local builder's return (lanes.py:8471) or pilotsig's headless resolve (pilotsig.py:1166) never gets gaps, and its -k zzz verify stays green
> - adversary: MEDIUM plugin/lib/sampo/core.py:12392 _UT_RUN's group stops at ; & | < > even inside quotes, so for the command python3 -m unittest plugin.tests.test_alpha -k 'one|two' the captured text is ' plugin.tests.test_alpha -k 'one', shlex raises ValueError, and unittest_misses returns [] althoug
> - adversary: LOW plugin/lib/sampo/core.py:12392 The interpreter alternation accepts only python[0-9.]* and $...PYTHON..., so pypy3, py and $PY are not seen as unittest runs and their -k misses go unreported.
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
- 2026-12-01T15:14:19Z created
## Follow-ups captured
