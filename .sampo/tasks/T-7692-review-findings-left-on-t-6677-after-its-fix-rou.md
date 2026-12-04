---
id: T-7692
type: FIX
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/examgrade.py, plugin/lib/sampo/budget.py, plugin/tests/test_exam.py, plugin/tests/test_run_slots.py, plugin/tests/test_slots.py, plugin/tests/run.py, plugin/lib/sampo/cli.py, plugin/tests/test_check_progress.py, plugin/tests/test_run_join.py, plugin/tests/test_run_record.py, plugin/lib/sampo/core.py, plugin/lib/sampo/models.py, plugin/lib/sampo/smith.py, plugin/tests/test_served_context.py]
depends_on: []
source: discovered
created: 2026-11-28T13:21:29Z
updated: 2026-11-29T23:28:14Z
asked: derived
deferred_from: T-6677
batched_in: T-8438
---
# Review findings left on T-6677 after its fix rounds
## Raw request
> The lane pilot accepted T-6677 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - intent: MEDIUM plugin/lib/sampo/night.py T-4446's 'Also low' asks are missing: night's wait for a land does not re-run the usage and panic check after waiting, and there is no shared budget per night; the diff has no hunk in night.py or any usage/panic code, and neither CHANGELOG nor the summary say
> - intent: LOW plugin/tests/test_check_progress.py:219 The T-4262 acceptance (-k short_run_deadline) checks only default_deadline()'s return value and rerun_hint's string, not that a one- or two-class run stops near 100 s and prints what finished and the slowest class, which is the observable the reque
> - intent: LOW plugin/tests/test_run_record.py:703 The T-4446 DONE-WHEN ('an all-joined run records ok') tests the run_ok helper directly, so a run whose written record ignores joined still passes.
> - intent: LOW plugin/tests/test_check_progress.py:165 The T-4479 acceptance (-k hold_progress) calls progress_lines and _hold_progress directly; no test runs sampo check --hold, so the builder-visible line appearing before exit is not checked.
> - edge: MEDIUM plugin/lib/sampo/models.py:555 For a llama.cpp profile whose base_url ends in "/v1/" (the client accepts the slash, since models.py:422 rstrips it), _props_context does not strip the /v1 suffix, so it asks GET http://host:8080/v1/props, gets a 404 (caught as URLError), and served_contex
> - edge: MEDIUM plugin/tests/run.py:4011 rec['slow'] is taken from all results sorted by seconds, and a class killed at the run's deadline is in results (run.py:3847) with about the deadline's elapsed time, so it sorts first; the deadline line then prints the same class under 'still running' and again 
> - edge: LOW plugin/lib/sampo/core.py:3300 After the shell exits, _wait_echoed decides 'a background child kept the pipe' by reader.is_alive() after join(10), so an echo that is slow for more than 10 s (a stalled stderr) makes a command that exited 0 return 124 with a 'background child' reason.
> - edge: LOW plugin/tests/run.py:3845 _env('FM_RUN_PROGRESS') is a plain truthiness check, so FM_RUN_PROGRESS=0 (which the module's other opt-outs such as SAMPO_SLOT_PRIORITY=0 treat as off) turns the progress lines on.
> - operator: MEDIUM plugin/lib/sampo/budget.py:198 On a long-lived ledger (spend.jsonl is never rotated; only events are, core.py:5010-5016), each estimate() call for a feature with fewer than 20 recorded runs walks back through 5,000, 20,000, 80,000 and 200,000 lines: about 305,000 json.loads per call
> - operator: LOW plugin/lib/sampo/smith.py:8693 The changed test now replaces the profile's context with any served value that differs, so an Ollama server serving 32768 under a 4096 profile now budgets 32768 and sets run.cap from it (smith.py:8697), where before the profile was kept; CHANGELOG.md:13 m
> - operator: LOW plugin/tests/run.py:3241 default_deadline gives a run of at most two classes a fixed 100 s with no load scaling (the cap argument is ignored on that branch), where before it had max(8*cap, 600); a two-class run with no --deadline whose classes take 120 s now stops with exit 124 where i
> - maintainer: MEDIUM plugin/lib/sampo/cli.py:9455 The T-4479 wiring in sampo check --hold (the FM_RUN_PROGRESS env line at cli.py:9455 and echo=_hold_progress at cli.py:9457) and the run.py gate at run.py:3845 are covered by no test: nothing in plugin/tests sets FM_RUN_PROGRESS or calls _check_affecte
> - maintainer: MEDIUM plugin/tests/run.py:3804 The T-4262 wiring is untested: the default_deadline() call in _suite (run.py:3804) and the unasked rerun-hint write (run.py:4034-4035) are not exercised, so the -k short_run_deadline test (which calls default_deadline and rerun_hint as pure functions) stil
> - maintainer: LOW plugin/tests/test_slots.py:205 The T-3639 test test_slot_wait_once_per_run_py_however_many_classes_wait duplicates coverage that already exists and passes on the unchanged code: the once-per-process gate (_SAID at run.py:297-304, from T-4536) is not touched by this diff, and test_slo
> - maintainer: LOW plugin/lib/sampo/core.py:3265 _wait_echoed re-implements the timeout and watch loop of _wait_out (core.py:3307-3320) and the kill/join handling, so the two copies of the wait logic can drift apart.
> - maintainer: LOW plugin/lib/sampo/models.py:549 _props_context repeats _ollama_ps's gate and fetch (kind check, loopback check, root computation, _LOCAL_OPENER.open with timeout 1.0, and the same except tuple), so a fix to one gate, such as the redirect or proxy handling, must be made twice.
> - maintainer: LOW plugin/tests/run.py:3997 The new 'shown' helper is a lambda assignment (flake8 E731) with no noqa, while the same pattern elsewhere in run.py carries '# noqa: E731' (run.py:2554), so the file's own convention is not followed.
> - maintainer: LOW plugin/tests/run.py:4003 The DONE-WHEN 'an all-joined run records ok' is checked only on run_ok's return value (test_run_record.py:704-705), so the record line that passes joined and ENDED into run_ok is untested: dropping joined from the call still passes every test.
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
- 2026-11-28T13:21:29Z created
- 2026-11-29T23:28:14Z batched into T-8438
## Follow-ups captured
