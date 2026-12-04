---
id: T-8562
type: FIX
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/spar.py, plugin/tests/test_spar.py]
depends_on: []
source: discovered
created: 2026-11-30T03:56:41Z
updated: 2026-11-30T03:56:41Z
asked: derived
deferred_from: T-6727
---
# Review findings left on T-6727 after its fix rounds
## Raw request
> The lane pilot accepted T-6727 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - edge: MEDIUM plugin/lib/sampo/hooks.py:3184 A PostToolUse whose payload carries a valid top-level tool_use_id followed by trailing data (the 'Extra data' input this change targets) now clears nothing, because _payload_or_none returns None and _typed_done returns here, while the base regex read the i
> - edge: LOW plugin/lib/sampo/hooks.py:2593 _tools_ran parses each events.jsonl line and calls e.get without a dict check, and its try (2580-2586) covers only the read, so a valid-JSON non-object line such as 5 or [] makes it raise AttributeError; the Stop caller at 8682-8684 catches that, logs a trace
> - edge: LOW CHANGELOG.md:13 The entry says a PreToolUse call with malformed input 'used to be allowed with a traceback logged', but the base _pre_tool_use put json.loads inside the try whose except at hooks.py:5366-5372 already returned 2 (fail-closed), so only the message and the traceback changed, n
> - intent: MEDIUM plugin/tests/test_spar.py:253 The eight acceptance tests (T4212 through T4971) call check(), which sends a 100000-deep nested body, not the trailing-data ('Extra data') input the user's replay reports, so AC1 to AC8 never exercise the reported crash. On this tree, trailing data on Ses
> - intent: LOW plugin/lib/sampo/hooks.py:5194 PreToolUse now returns exit 2 (deny) for any payload that is trailing-data, cut, empty, or not a JSON object, where the changelog says it was previously allowed with a traceback logged. The user asked only to stop the traceback, so this flips a guard verdic
> - intent: LOW plugin/lib/sampo/hooks.py:3173 The diff bundles several changes beyond the crash fix: _typed_done now keys on the top-level tool_use_id only (a nested one that the old regex matched is ignored), _TOOL_USE_ID is removed, and isinstance guards are added to _last_stop, _repeat_streak, _retr
> - intent: LOW CHANGELOG.md:13 The entry says malformed hook input is 'refused without a traceback on every event', but only the gate events (UNBREAKABLE) return 2; the others log 'ignored' and return 0 (hooks.py:216-221).
> - maintainer: MEDIUM CHANGELOG.md:13 The entry says a PreToolUse call with malformed input 'used to be allowed with a traceback logged', but the base _pre_tool_use parsed inside its try, and that try's except at plugin/lib/sampo/hooks.py:5366-5372 already printed 'tool call was blocked (fail-closed)' 
> - maintainer: LOW plugin/lib/sampo/hooks.py:7707 The isinstance guards added in _last_stop (hooks.py:3046) and _retry_waste (hooks.py:7707) fix a crash on events.jsonl lines that are valid JSON but not objects, but only _repeat_streak has a test (test_spar.py:328), so reverting these two guards leaves
> - maintainer: LOW plugin/tests/test_spar.py:278 The nine test_hook_payload_extra_data_T* methods all run check(), which sends a nested-array body rather than the trailing-data ('Extra data') input the reports name, and the docstring at lines 247-250 says trailing data cannot tell the fix from the base
> - maintainer: LOW plugin/lib/sampo/hooks.py:3162 _payload_or_none's docstring says _run refuses the same input as malformed, but _run_body still parses with its own 'json.loads(raw) if raw.strip() else {}' at hooks.py:213 (and line 92), so there are two parse conventions and empty input differs; the i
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
- 2026-11-30T03:56:41Z created
## Follow-ups captured
