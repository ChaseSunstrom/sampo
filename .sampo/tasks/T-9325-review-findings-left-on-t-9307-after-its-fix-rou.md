---
id: T-9325
type: FIX
tier: M
status: dropped
priority: normal
scope: [plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py]
depends_on: []
source: discovered
created: 2026-12-01T08:16:36Z
updated: 2026-12-03T17:39:43Z
asked: derived
deferred_from: T-9307
---
# Review findings left on T-9307 after its fix rounds
## Raw request
> The lane pilot accepted T-9307 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - intent: MEDIUM plugin/tests/test_hooks.py:2366 For the typed prompt 'write a skill for a ton of link errors' plus a pasted build log, typed_think is 'skill-writing' so pasted_takes is False, and hooks.py:3731 still appends the 'Broad request: sweep the whole space...' line beside 'Skill request', so
> - intent: LOW plugin/lib/sampo/hooks.py:3731 For a typed broad request with a pasted build log ('a ton of link errors, fix them'), the 'sweep the whole space before planning' guidance is now dropped entirely and only the Build request line remains, a behaviour change the user's report did not ask for.
> - intent: LOW CHANGELOG.md:13 The new entry calls the hint 'Session-start hint', but the change is in user_prompt_submit, which runs on every prompt, not at session start.
> - edge: MEDIUM plugin/lib/sampo/hooks.py:3731 For the prompt 'write a skill for a ton of link errors' plus a pasted build log, typed_think is 'skill-writing' so pasted_takes is False (line 3722), and is_broad() matches 'a ton of' (core.py:7027), so the sweep line 'Broad request: sweep the whole space.
> - edge: LOW plugin/lib/sampo/hooks.py:3731 For the typed prompt 'a ton of link errors, fix them' plus a pasted build log, pasted_takes is True so the whole 'Broad request: sweep the whole space before planning' instruction is dropped, not just its label, leaving only 'Build request' and losing the bul
> - maintainer: MEDIUM plugin/tests/test_hooks.py:2366 The fix-round test test_a_typed_skill_request_with_a_pasted_build_log_keeps_its_own_hint asserts NotIn 'Broad request', but the fix makes the sweep line at hooks.py:3731 fire for this prompt: 'write a skill for a ton of link errors' routes to skill-
> - operator: MEDIUM plugin/tests/test_hooks.py:2366 The test added by the fix round asserts no 'Broad request' for the prompt 'write a skill for a ton of link errors' plus a pasted build log, but the code still emits it: 'write a skill' routes typed_think to skill-writing (routing.json think_words), so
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
- 2026-12-01T08:16:36Z created
- 2026-12-03T17:39:43Z dropped: done on trunk: T-9307 fix gates the sweep line on the label (hooks.py:3763 _skill_once peek); test_a_typed_skill_request_with_a_pasted_build_log_keeps_its_own_hint and test_a_second_specific_broad_prompt_in_a_session_still_gets_the_broad_line pass; remaining label/budget nits are in T-9364
## Follow-ups captured
