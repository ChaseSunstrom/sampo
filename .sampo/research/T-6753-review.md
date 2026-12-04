Review pass 1 (sampo:fm-reviewer, pre-fix diff) for T-6753. Verdict: changes needed.

adversary MEDIUM: plugin/lib/sampo/hooks.py:203. A malformed PostToolUse skipped _typed_done, though its scan works on
truncated text. A truncated payload that still has "tool_use_id" leaves the typing stamp running, so typed_refuse refuses
/fm-risk and /fm-trust until a valid Stop/SessionEnd, a reboot, or the 7-day TYPED_KEEP. Fix: run the scan on bad input
too; skip the .noid json.loads when bad. No test covers it. -> FIXED: _typed_done(raw, event, bad) scans bad input
(_SID regex, raw text for the background-id search); _run_body calls it for every Post event. Test
test_a_truncated_post_still_ends_its_call.

edge LOW: plugin/lib/sampo/hooks.py _pre_tool_use json.loads(raw) with no raw.strip() guard (empty stdin). -> PRE-EXISTING
(identical on base commit HEAD); not changed here.

maintainer LOW: plugin/tests/test_breaker.py sitecustomize matches the internal name '_unreadable' via sys._getframe(1); a
rename silently breaks the test. -> ACCEPTED, disclosed; the helper's docstring says why.

operator LOW: each hook call adds one json.loads (PostToolUse parses about three times). -> MEASURED: NUMBERS line recorded;
one extra parse of the input is about 1.3 us for a typical payload and 135 us for a 150 KB one.

intent LOW: the spar replay is not an acceptance criterion; tests use one synthetic payload. -> spar --seed 1862863035
--replay 15 reports recurs false (run this session); the spar crash class is a separate discovered FIX (captured).
