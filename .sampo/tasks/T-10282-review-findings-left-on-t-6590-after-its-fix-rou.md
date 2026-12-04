---
id: T-10282
type: FIX
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/steer.py, plugin/lib/sampo/steerrecur.py, plugin/lib/sampo/steermeter.py, plugin/lib/sampo/userwords.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cli.py, plugin/tests/test_core.py, plugin/tests/test_todo.py]
depends_on: []
source: discovered
created: 2026-12-03T01:51:15Z
updated: 2026-12-03T01:51:15Z
asked: derived
deferred_from: T-6590
---
# Review findings left on T-6590 after its fix rounds
## Raw request
> The lane pilot accepted T-6590 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - intent: MEDIUM plugin/lib/sampo/core.py:9818 A user prompt 'Grant: push main. Only after I approve each push.' is split by _clauses into the sentences 'grant: push main' and 'only after i approve each push', so a steer citing 'Grant: push main' passes quote_prompt, and push_granted (core.py:10556) r
> - intent: LOW plugin/lib/sampo/core.py:9725 The T-4917 criterion says a counted steer's quoted words should name or contradict the rule it retires, but _settled only settles when the quote contains the rule's revisit words (multi-word), so a genuine contradiction that does not repeat those words ('the
> - intent: LOW plugin/lib/sampo/core.py:9996 steer_stamp and verified_steers now refuse a steer whose quoted prompt was said on a different day than the row, and one prompt backs one row; neither was asked for, and a steer the user gave yesterday and recorded today is now refused with no mention in the
> - intent: LOW plugin/lib/sampo/core.py:10535 Any existing standing grant the user recorded in prose ('push to main is fine') stops granting as soon as this lands, with no re-record prompt beyond the CHANGELOG line, so ship_waiting silently reports granted False.
> - adversary: MEDIUM plugin/lib/sampo/core.py:9722 A counted steer settles a rule when its genuine quote shares any two-word phrase with the rule's agent-written decision text, so the user's unrelated prompt 'Coverage cells are a separate call, not mine.' cited as 'user steer: coverage cells are a sepa
> - adversary: LOW plugin/lib/sampo/core.py:10112 _counted_rows drops every row whose (date, decision) key matches a refused row, so an agent appending an unverified copy of a counted sunset or revisit row with the same date and decision text hides the user's trigger from fired_decisions and expired_dec
> - edge: MEDIUM plugin/lib/sampo/core.py:9961 One prompt that quotes two steers (e.g. 'Never ship on a Friday afternoon. Push to main is forbidden without asking first.') counts only its first row: steer_stamp (core.py:9859) stamps the second row against the same prompt digest, then verified_steers ref
> - edge: LOW plugin/lib/sampo/core.py:9772 _clauses splits only at sentence punctuation or blank lines, so a grant typed on its own line after other text ('Ship the batch' newline 'Grant: push main') is not a whole clause and the quote is refused; the push stays held (fail-safe), but the user's bare fi
> - edge: LOW plugin/lib/sampo/cli.py:7192 The row date is the real UTC day from time.gmtime (ignoring FOREMAN_NOW), while the prompt's day comes from clock(), which honours FOREMAN_NOW. A steer said just before UTC midnight and recorded just after it, or any steer recorded while FOREMAN_NOW pins a diff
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
- 2026-12-03T01:51:15Z created
## Follow-ups captured
