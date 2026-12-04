---
id: T-7553
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-28T02:23:50Z
updated: 2026-11-29T23:26:15Z
asked: derived
deferred_from: T-6312
inferred_deps: [T-6312]
inferred_why: T-6312: named in its request
batched_in: T-8338
---
# Review findings left on T-6312 after its fix rounds
## Raw request
> The lane pilot accepted T-6312 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - edge: MEDIUM plugin/lib/sampo/selfcheck.py:504 The workaround_script count and FIX key are per (verb, gap), but a scratch Write's gap is its file basename (hooks.py:7349) and an inline script's gap is its first line, so three scratch scripts s1.py, s2.py, s3.py that each call `sampo cost` count 1 ap
> - edge: LOW plugin/lib/sampo/cost.py:2185 _token_count catches TypeError and ValueError but not OverflowError, so a transcript usage value of Infinity (accepted by Python's json) or 1e400 makes int(inf) raise and aborts `sampo cost --turns`, against the docstring's promise that a bad usage value never
> - edge: LOW plugin/lib/sampo/cli.py:1056 The set --log guard tests truthiness, so `sampo task set T-1 --log ""` returns 0 and writes no log line with no message, unlike `task log`, which takes the same text.
> - intent: MEDIUM plugin/lib/sampo/cli.py:1077 The request names three folds (new+plan+focus+brief, set+log, evidence+finish), but the diff adds only `task new --brief` and `task set --log`; no evidence+finish fold exists in the source or the diff, so that named fold is missing.
> - intent: MEDIUM plugin/tests/test_cost.py:2103 AC2 asks that the top three sequences on foreman's own ledger each run as one verb, but the test_cli LeadSequences tests only check that three hand-picked flags work; the ranking test (test_cost, test_lead_sequences_the_top_three_of_the_ranking_are_the_t
> - intent: MEDIUM plugin/lib/sampo/hooks.py:7281 The diff rewrites the PreToolUse watchdog from threading.Timer to a raw _thread sleeper (_watch_hook, _fire_watch, _unwatch_hook), which is unrelated to bookkeeping, changes hook threading and exit behaviour, and was not requested.
> - intent: LOW plugin/lib/sampo/cli.py:11042 The `--brief` help text says 'with --focus', but the code prints the brief whether or not --focus is given, so a user reading --help is surprised by the default.
> - intent: LOW plugin/lib/sampo/selfcheck.py:508 A recurring script shape is filed as a missing verb under a title that omits the shape, so two shapes of one verb file two FIX tasks with identical titles, and the lead cannot tell which script each one is about.
> - intent: LOW plugin/lib/sampo/cost.py:2180 The request says to rank the sequences 'from the turn-waste ledger', but lead_sequences reads the transcripts and the code comment says the ledger holds no call sequences; this deviation from the request is not surfaced to the user.
> - maintainer: MEDIUM plugin/lib/sampo/cost.py:2121 The lead's median turn is now computed twice: `_lead_turn_tokens` (2121-2127) still sums `int(u.get(k) or 0)` and crashes on a non-numeric usage value, while the new `lead_sequences` uses `_token_count` (2182-2190) specifically so one bad value does n
> - maintainer: LOW plugin/lib/sampo/cli.py:5191 `task_new` imports contextlib again inside the `--brief` block although cli.py imports it at module top (line 8) and the `--focus` block in the same function already has a local `import contextlib` at line 5185.
> - maintainer: LOW plugin/lib/sampo/cli.py:11042 The `--brief` help says "with --focus: print the brief after it", but the code at cli.py:5190 prints the brief with or without --focus, and the test test_cli.py LeadSequences `brief_without_focus` pins that, so the help text is wrong for `sampo task new 
> - maintainer: LOW plugin/tests/test_cli.py:2410 test_lead_sequences_finish_with_run_is_one_call_that_records_the_evidence ends with a real close run under check=False and asserts nothing about the recorded evidence, so the test passes even when the close does not record the run it is named for.
> - maintainer: LOW plugin/lib/sampo/hooks.py:7356 `_inline_script_waste` repeats the python3/heredoc/-c predicate that core.script_shape (core.py, the `if not re.search(r"\bpython3?\b"...)` guard) already applies, and calls strip_comments on script_text although turn_waste_verb strips comments itself; 
> - maintainer: LOW plugin/lib/sampo/cost.py:2233 `_turns` does `r.update(seq)`, which adds a `turn_tokens` key next to `median_turn_tokens` in the same `--json` output, so one value appears under two names.
> - maintainer: LOW plugin/tests/test_cost.py:1859 test_turn_waste_watch_answered_before_its_deadline_never_fires sleeps 0.4 s against a 0.2 s deadline, and its assertions (no marker, no row) also hold for the old Timer.cancel design, so it does not fail without the Timer-to-_thread change it is meant t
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
- 2026-11-28T02:23:50Z created
- 2026-11-29T23:26:15Z batched into T-8338
## Follow-ups captured
