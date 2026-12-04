---
id: T-9310
type: SECURITY
tier: S
status: done
priority: urgent
scope: [plugin/lib/sampo/sentinel.py, plugin/tests/test_sentinel.py]
depends_on: []
source: discovered
created: 2026-12-01T07:49:50Z
updated: 2026-12-01T09:28:14Z
asked: derived
base: cbad674f9c80f5855a6723ab7736711bdeb1067f
base_tree: db5697bffbcfae138ece3fd9c9874d585b48ec80
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-12-01T08:18:29Z
plan0_scope: [plugin/lib/sampo/sentinel.py, plugin/tests/test_sentinel.py]
builder_model: haiku
review_tree: acc60237a4b2
changes_asked: acee7fbce75fc3fbb
changes_asked_at: 2026-12-01T08:24:29Z
changes_asked_tree: a393535516c3
ptier: risky
ptier_why: SECURITY
verified: strong
unproven: [meaning]
builder_returned: 2026-12-01T08:28:18Z
returned_tip: ffc735848e824df9baaaa309de544f5019a5ce30
deferred_to: T-9347
deferred_tree: acc60237a4b2
reviewed_tip: d48bf021074e3a1641958be8f6085e8839b9c620
accepted_tip: d48bf021074e3a1641958be8f6085e8839b9c620
accepted_at: 1796114576.2
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-12-01T09:28:09Z
---
# sentinel._clean (plugin/lib/sampo/sentinel.py:59, _SECRET) does not redact JSON-quoted…
## Raw request
> sentinel._clean (plugin/lib/sampo/sentinel.py:59, _SECRET) does not redact JSON-quoted credentials: {"token": "[REDACTED]"} passes through unchanged; found by T-7060's adversary audit
## Interpretation
Reading 1 (chosen): sentinel._clean (plugin/lib/sampo/sentinel.py:85-87) redacts through the _SECRET regex (line 59), which needs = or : right after the key name, so a JSON key with a closing quote ("token": "[REDACTED]") passes through unchanged. The fix makes the redaction cover quoted keys. Reading 2 (ruled out): the leak is in the mail or state writer, not in _clean. Ruled out: _clean is the one place this module redacts, and the bare form token: [REDACTED] is redacted there, so only the quoted form is missing.
## Assumptions (confidence)
## Acceptance criteria
- [x] sentinel redacts JSON-quoted, single-quoted and key=value credentials, and keeps a non-secret token count — verify with `python3 plugin/tests/run.py test_sentinel -k PassTwo`
## Non-goals
## Approach (options → choice → why)
Option 1: use what exists: have _clean call core.redact (plugin/lib/sampo/core.py:4522), whose quoted-key rule (_value_rule, T-1733) covers the JSON form, imported lazily the way sentinel imports serve; likely outcome: the JSON, single-quoted and key=value forms are redacted and the existing fixtures keep their output; fails if: core.redact's other patterns change a routine log line. Option 2: change the regex: let the _SECRET key take an optional closing quote and a quoted value, so "token": "[REDACTED]" and 'token': '[REDACTED]' both match; likely outcome: both quoted forms redact; fails if: a value holding a space inside its quotes is cut at the space. Option 3: do less: add one literal alternative for the double-quoted JSON form only; likely outcome: the JSON case passes; fails if: the single-quoted form stays unredacted. Choice 1 (75%): one shared redaction is the safer path, and its cost is one lazy import on the log path.
## Risks and rollback
A non-secret that shares a word with a credential key (tokens_used, max_tokens: 4) must stay as it is; the test pins it. Only plugin/lib/sampo/sentinel.py and plugin/tests/test_sentinel.py change.
## Execution prompt
## Steps
1. [x] Red first: add the fixtures in step 2, then run test_sentinel -k PassTwo alone on the start tree (the JSON form is printed unredacted); sampo task prove
2. [x] In plugin/tests/test_sentinel.py, beside test_a_secret_written_as_key_value_is_redacted_from_the_mail_and_state (~589), add three checks through the mail text: {"token": "[REDACTED]"} redacted, 'token': '[REDACTED]' redacted, and {"tokens_used": 1200} unchanged
3. [x] In plugin/lib/sampo/sentinel.py _clean (line 85): route the line through the quoted-key rule of core.redact after the URL step, keeping the control-character step first
4. [x] Run the class; it passes and the other PassTwo tests still pass
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_sentinel -k PassTwo 2>&1 | tail -30` → ✗ exit 1 · Ran 8 tests in 6.2s (1 jobs, 14 at a time; slowest: PassTwo 0s; cpu 5.4 s) / FAILED (1 classes: test_sentinel.PassTwo) [ran] [tree 9f0eff852c23] [world c30dcdb9a4] (2026-12-01T08:19:15Z)
- (step 1) `python3 plugin/tests/run.py test_sentinel -k PassTwo` → ✗ exit 1 · Ran 8 tests in 1.6s (1 jobs, 14 at a time; slowest: PassTwo 0s; cpu 1.2 s) / FAILED (1 classes: test_sentinel.PassTwo) [ran] [tree a0dc6e4724b5] [world c30dcdb9a4] (2026-12-01T08:19:25Z)
- (step 4) `python3 plugin/tests/run.py test_sentinel -k PassTwo` → exit 0 · Ran 8 tests in 1.7s (1 jobs, 14 at a time; slowest: PassTwo 0s; cpu 1.3 s) / OK [ran] [tree a393535516c3] [world c30dcdb9a4] (2026-12-01T08:20:37Z)
- (step 2) `python3 plugin/tests/run.py test_sentinel -k PassTwo` → exit 0 · Ran 8 tests in 1.8s (1 jobs, 14 at a time; slowest: PassTwo 0s; cpu 1.3 s) / OK [ran] [tree a393535516c3] [world c30dcdb9a4] (2026-12-01T08:20:49Z)
- (step 3) `python3 plugin/tests/run.py test_sentinel -k PassTwo` → exit 0 · Ran 8 tests in 1.8s (1 jobs, 14 at a time; slowest: PassTwo 0s; cpu 1.3 s) / OK [ran] [tree a393535516c3] [world c30dcdb9a4] (2026-12-01T08:20:52Z)
- (step 1) `python3 plugin/tests/run.py test_sentinel -k PassTwo` → exit 0 · Ran 8 tests in 1.6s (1 jobs, 14 at a time; slowest: PassTwo 0s; cpu 1.2 s) / OK [ran] [tree 5bc06ecfac5c] [world c30dcdb9a4] (2026-12-01T08:26:18Z)
- (step 2) `python3 plugin/tests/run.py test_sentinel -k PassTwo` → exit 0 · Ran 8 tests in 1.5s (1 jobs, 14 at a time; slowest: PassTwo 0s; cpu 1.2 s) / OK [ran] [tree 5bc06ecfac5c] [world c30dcdb9a4] (2026-12-01T08:26:20Z)
- (step 3) `python3 plugin/tests/run.py test_sentinel -k PassTwo` → exit 0 · Ran 8 tests in 1.5s (1 jobs, 14 at a time; slowest: PassTwo 0s; cpu 1.2 s) / OK [ran] [tree 5bc06ecfac5c] [world c30dcdb9a4] (2026-12-01T08:26:23Z)
- (step 4) `python3 plugin/tests/run.py test_sentinel -k PassTwo` → exit 0 · Ran 8 tests in 1.7s (1 jobs, 14 at a time; slowest: PassTwo 0s; cpu 1.2 s) / OK [ran] [tree 5bc06ecfac5c] [world c30dcdb9a4] (2026-12-01T08:26:25Z)
- (step 4) `python3 plugin/tests/run.py test_sentinel` → exit 0 · Ran 1 tests in 16.3s (1 jobs, 14 at a time; slowest: VerifyStrength 1s; cpu 13.7 s); 82 more green in the cache / OK [ran] [tree 5bc06ecfac5c] [world c30dcdb9a4] (2026-12-01T08:26:43Z)
- (audit self) `manual re-read` → one regex; control-char step first; URL step unchanged; PassTwo pins JSON, single-quoted, escaped, spaced and unclosed values and tokens_used [tree 5bc06ecfac5c] (2026-12-01T08:27:04Z)
- (audit adversary) `fm-reviewer pass` → escaped-JSON leak (MEDIUM) and unclosed-quote leak (LOW) found and fixed test-first; sinks checked, none new [tree 5bc06ecfac5c] (2026-12-01T08:27:04Z)
- (audit intent) `manual read` → credentials in all three forms redacted; tokens_used and 1200 kept; input_token now redacted like its unquoted form [tree 5bc06ecfac5c] (2026-12-01T08:27:05Z)
- (audit edge) `manual read` → escaped and unclosed quotes run to the line end: over-redacts, never leaks; bare values unchanged [tree 5bc06ecfac5c] (2026-12-01T08:27:06Z)
- (audit operator) `manual read` → _clean runs per line; one alternation added, no subprocess or scan [tree 5bc06ecfac5c] (2026-12-01T08:27:06Z)
- (audit maintainer) `manual read` → duplicates core's rule on purpose (decision recorded); the copy is documented in its comment [tree 5bc06ecfac5c] (2026-12-01T08:27:07Z)
- (ac 1) `python3 plugin/tests/run.py test_sentinel -k PassTwo` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T08:26:25Z [ran] [tree 5bc06ecfac5c] [world c30dcdb9a4] (2026-12-01T08:27:25Z)
- (audit adversary) `fm-reviewer adversary pass + self, intent, edge, operator, maintainer lenses` → escaped-JSON and unclosed-quote leaks found, fixed test-first [tree 5bc06ecfac5c] (2026-12-01T08:27:25Z)
- (audit maintainer) `fm-reviewer adversary pass + self, intent, edge, operator, maintainer lenses` → core's quoted-key rule duplicated on purpose (decision recorded) [tree 5bc06ecfac5c] (2026-12-01T08:27:25Z)
- (audit self) `fm-reviewer adversary pass + self, intent, edge, operator, maintainer lenses` → no findings [tree 5bc06ecfac5c] (2026-12-01T08:27:25Z)
- (ac 1) `python3 plugin/tests/run.py test_sentinel -k PassTwo` → exit 0 · Ran 8 tests in 1.9s (1 jobs, 14 at a time; slowest: PassTwo 0s; cpu 1.2 s) / OK [ran] [tree 2aeb3cee0fccb2b26e0aa107fed7a6c273147039] [world c30dcdb9a4] (2026-12-01T08:28:22Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 2aeb3cee0fcc] (2026-12-01T08:36:57Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 2aeb3cee0fcc] (2026-12-01T08:36:58Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 2aeb3cee0fcc] (2026-12-01T08:36:58Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree acc60237a4b2] (2026-12-01T08:42:48Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree acc60237a4b2] (2026-12-01T08:42:49Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree acc60237a4b2] (2026-12-01T08:42:49Z)
- (audit adversary) `fm audit run (findings deferred to T-9347)` → ok [tree acc60237a4b2] (2026-12-01T08:42:50Z)
- (audit maintainer) `fm audit run (findings deferred to T-9347)` → ok [tree acc60237a4b2] (2026-12-01T08:42:51Z)
## Log
- 2026-12-01T07:49:50Z created
- 2026-12-01T07:55:32Z set scope=['plugin/lib/sampo/sentinel.py', 'plugin/tests/test_sentinel.py']
- 2026-12-01T08:18:27Z lane: ~/.claude/foreman.lanes/T-9310 on foreman/T-9310
- 2026-12-01T08:18:29Z focused
- 2026-12-01T08:18:29Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-12-01T08:18:48Z focused
- 2026-12-01T08:27:44Z done
- 2026-12-01T08:27:55Z committed 8b43b0f108 (3 files)
- 2026-12-01T08:28:18Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T09:28:09Z merged foreman/T-9310 in merge train
- 2026-12-01T09:28:14Z lane removed: ~/.claude/foreman.lanes/T-9310
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6841 [SECURITY M, done, 2 steps] Batch: core._git returns an empty string on fa…; sensitive() string stripping (core.py _… — lesson: A string-literal scanner needs a t…
- T-6626 [FIX M, blocked, 8 steps] Batch: Guard over-refusal: a fed python heredo…; The edit guard reads a comparison insid…; FIX: the guard calls a read-… — lesson: a pro…
- T-8359 [SECURITY M, active, 2 steps] Batch: A command name split across a substitut…; The state-env ask (T-5379) misses indir… — lesson: A literal echo or printf in a co…
- decision 2026-11-27: Sentinel: a breakage's log text is quoted in the mail, labelled as data, cut to 300 bytes, control bytes and credentials stripped
- similar past tasks were M: consider --tier M
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_sentinel.py
## Plan gaps
- failed first: step 1 Red first: add the fixtures in step 2, then run test_sentinel -k PassTwo alone on the start tree (t…
## Files touched
- plugin/tests/test_sentinel.py
- plugin/lib/sampo/sentinel.py
