---
id: T-8528
type: FIX
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/userwords.py, plugin/tests/test_asked_first.py]
depends_on: []
source: discovered
created: 2026-11-30T02:44:44Z
updated: 2026-11-30T02:44:44Z
asked: derived
deferred_from: T-6685
---
# Review findings left on T-6685 after its fix rounds
## Raw request
> The lane pilot accepted T-6685 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - intent: MEDIUM plugin/lib/sampo/hooks.py:8527 A labelled bullet that asks the user a decision, with no word from the _ADDRESS list, is dropped as a gloss, so a reply ending '- **Tag**: cut a release?' is no longer flagged, though the old code flagged it on its trailing '?'.
> - intent: MEDIUM plugin/lib/sampo/hooks.py:8490 A gloss list item whose question contains 'or', 'we', 'i' or 'you' is still flagged, so a gloss the request says is not put to the user costs a turn.
> - intent: MEDIUM plugin/lib/sampo/hooks.py:8507 A plain question followed by a non-answer that shares one of its two stems is treated as answered and dropped, so a reply asking the user to decide on deleting code is no longer flagged.
> - intent: LOW CHANGELOG.md:13 The entry says the check ignores questions 'in headings the reply answers', but _unanswered (hooks.py:8515) exempts any question line answered on the next line, as test_hooks.py:9721 shows, so the note understates the change.
> - adversary: MEDIUM plugin/lib/sampo/hooks.py:8507 The T-3762 answer test treats any next line sharing one four-letter stem with a heading question as an answer, so a reply that defers the decision back to the user ('I'll leave the module for you to decide.') drops the ask and needs_user returns False
> - adversary: MEDIUM plugin/lib/sampo/hooks.py:8527 The gloss filter drops any bulleted 'Label: …' line with no address word, so a bulleted decision question with no address word ('- **Delete**: remove the old module?') is removed before the question check and the reply is not flagged; the earlier edge
> - adversary: LOW plugin/lib/sampo/hooks.py:8485 A closing question wrapped in double quotes is removed as a quoted span, so a reply whose last line is the question alone is not flagged.
> - edge: MEDIUM plugin/lib/sampo/hooks.py:8526 A reply whose closing question shares a line with an unpaired double quote (an inch mark or a stray quote) loses that question: _QUOTE_SPAN pairs the stray quote with the next one on the line, so the span swallows 'Should I ship it?', and needs_user return
> - edge: MEDIUM plugin/lib/sampo/hooks.py:8527 A labelled bullet that puts a yes/no decision to the user with no address word is dropped as a gloss, so the reply is no longer flagged. The earlier edge finding's example ('cut a release now?') is fixed only because 'now' is in _ADDRESS; the same class st
> - edge: LOW plugin/lib/sampo/hooks.py:8498 _terms uses an ASCII-only [a-z] pattern, so for a non-English question the answer check finds no terms and the answered heading is still flagged, which fails safe but leaves T-3762 unfixed outside English.
> - maintainer: MEDIUM plugin/lib/sampo/hooks.py:8485 The single-quote and curly-quote alternatives of _QUOTE_SPAN have no test, so deleting them or breaking the (?<!\w)/(?!\w) guard passes the suite: with them in place "The lens asks 'should I ship it?' and it passes. All green." returns False, and wit
> - maintainer: LOW plugin/tests/test_hooks.py:9712 test_a_question_quoting_the_user_is_not_an_ask passes on the pre-change code too (needs_user on that string is False with the old _ASK and old needs_user), so it does not pin the quoting behaviour the T-3762 request names.
> - maintainer: LOW plugin/tests/test_hooks.py:9696 The identical asks() helper is duplicated in AnswersOwnQuestion (9696-9698) and AsksUserGloss (9726-9728), so both copies must be kept in step.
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
- 2026-11-30T02:44:44Z created
## Follow-ups captured
