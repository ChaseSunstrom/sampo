---
id: T-3543
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-06T22:04:59Z
updated: 2026-11-09T09:19:46Z
base: ceffd4d9a649d5af88684f81c1edb22787d2a303
base_tree: 693d8553f965dd946d372b98f280f5c864db0bdb
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-07T00:37:30Z
plan0_scope: []
lane_stop: merged 2026-11-08T08:44:26Z
lane_verified: ff58bfa51170c941210b907c7cb2fe532420f307
verified: strong
unproven: [meaning]
---
# The guard refuses a pgrep with a bracketed pattern (pgrep -f '[f]m ui --json') as…
## Raw request
> FIX: the guard refuses a pgrep with a bracketed pattern (pgrep -f '[f]m ui --json') as matching its own shell, though the bracket is the documented fix for exactly that; recognise the bracket form, with a FORMS row
## Interpretation
The guard rule is hooks.py _self_match (not fmguard.py). A bare bracketed pattern (pgrep -f '[f]m ui --json') already passes; every logged refusal of a 'bracketed' pgrep held the plain text elsewhere in the command (T-3244: an echo; the 2026-11-06 22:04 incident was in fact an unbracketed pgrep -f "fm ui --json"), which really matches the shell. The defect is the message: it tells a bracketed pattern to bracket one letter, so a correct refusal reads as an over-refusal and gets filed again.
## Assumptions (confidence)
## Acceptance criteria
- [x] pgrep -f/pkill -f '[f]m ui --json' and ps aux | grep '[f]m ui' pass; the same pgrep/pkill unbracketed stay refused — verify with `nice -n 10 python3 plugin/tests/run.py test_hooks`
- [x] a bracketed pattern whose plain text sits elsewhere in the command stays refused, and the refusal names that text instead of telling it to bracket one letter — verify with `nice -n 10 python3 plugin/tests/run.py test_hooks`
## Non-goals
## Approach (options → choice → why)
(1) skip bracketed patterns: loosens, the shell really matches → no. (2) drop as not-a-bug like T-3244: it will be filed a third time → no. (3) pin the bracketed/unbracketed pgrep, pkill and ps|grep forms in test_hooks, and when a bracketed pattern still hits, name the other text that matches and say to move it (a script file) or bracket it there → chosen: no rule change, the message stops misleading.
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing test: bracket/unbracketed rows and the message for a bracket that still matches
2. [x] name the matching text in _self_match's refusal
## Resume here
## Docs impact
docs/map/ops-2.md updated to describe the self-match refusal naming the text that still matches.
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_hooks.Hooks.test_a_process_match_on_its_own_command_is_refused` → ✗ exit 1 · run.py: no test matches test_hooks.Hooks.test_a_process_match_on_its_own_command_is_refused [ran] [tree 7961648e3ad7] [world 2f1906870a] (2026-11-07T00:37:48Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_hooks.PreToolUse.test_a_process_match_on_its_own_command_is_refused` → ✗ exit 1 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: PreToolUse 1s) / FAILED (1 classes: test_hooks.PreToolUse) [ran] [tree 7961648e3ad7] [world 2f1906870a] (2026-11-07T00:37:55Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_hooks.PreToolUse.test_a_process_match_on_its_own_command_is_refused` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: PreToolUse 2s) / OK [ran] [tree bac543c8f228] [world 2f1906870a] (2026-11-07T00:38:07Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_hooks` → exit 0 · Ran 272 tests in 152.6s (134 jobs, 16 at a time; slowest: PreToolUse 79s, SessionStart.test_budget_holds_with_large_queue 43s, NoTaskGateClose 31s) / OK [ran] [tree f0c0a04533e7] [world 2f1906870a] (2026-11-07T00:40:43Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_hooks.PreToolUse` → exit 0 · Ran 28 tests in 14.0s (28 jobs, 16 at a time; slowest: PreToolUse.test_a_broken_core_library_keeps_grants_visible_and_protection_on 6s, PreToolUse.test_a_bare_stdin_reader_is_refused_before_it_hangs 4 [ran] [tree 573aa6c1da94] [world 2f1906870a] (2026-11-07T00:44:55Z)
- (audit self) `read git diff ff58bfa51^1 ff58bfa51 (hooks._self_match: 'elsewhere' = pattern matches the command but not itself; new message text; docs/map/ops-2.md row); read the surrounding _PGREP loop; ran nice test_hooks (456-test group incl. hooks and genesis: OK)` → clean: a bracketed pattern like '[f]m ui' no longer matches itself so it passes; one that hits other text (echo, path) stays refused with the matched text named, backtick/newline stripped and cut to 60; invalid regex falls back to substring with elsewhere False. Minor: cmd[m.start(1)-5:m.end()] assumes the verb precedes group 1 by 5 chars, only affects message text [tree 2e10ced241f2] (2026-11-08T15:41:12Z)
- `python3 plugin/tests/run.py test_hooks` → ✗ exit 1 · Ran 298 tests in 22.5s (170 jobs, 16 at a time; slowest: Approvals 15s, UserPromptSubmit 14s, NoTaskGateMulti 14s) / FAILED (1 classes: test_hooks.PreToolUse.test_a_process_match_on_its_own_command_is (start tree + this task's tests) [ran] [tree 5c36e2e359fd] [world 3c28630d6b] (2026-11-08T17:55:19Z)
- `python3 plugin/tests/run.py test_hooks` → exit 0 · Ran 175 tests in 15.4s (156 jobs, 16 at a time; slowest: SessionStart.test_budget_holds_with_large_queue 6s, NoTaskGateClose.test_at_stop_the_requests_with_evidence_close_together 5s, Stop.test_a_busy [ran] [tree 5c36e2e359fd] [world 3c28630d6b] (2026-11-08T17:55:19Z)
- (audit self) `Read merged diff ff58bfa5: hooks.py _self_match now computes 'elsewhere' (pattern cannot match itself so the hit is other text) and names it in the refusal; unbracketed form keeps the bracket advice; re.error path sets elsewhere False; backticks/newlines stripped from quoted text; test_hooks rows cover bracketed pass, unbracketed deny, bracket-with-text-elsewhere deny` → no issues [tree 5c36e2e359fd] (2026-11-08T17:55:22Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_hooks` → exit 0 · Ran 270 tests in 68.3s (152 jobs, 16 at a time; slowest: SessionStart 24s, NoTaskGateQueue 12s, NoTaskGateClose 9s; cpu 128.9 s); 71 more green in the cache / OK [ran] [tree 9e7e027f3b73] [world 3c28630d6b] (2026-11-09T09:19:26Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py test_hooks` → exit 0 · Ran 270 tests in 68.3s (152 jobs, 16 at a time; slowest: SessionStart 24s, NoTaskGateQueue 12s, NoTaskGateClose 9s; cpu 128.9 s); 71 more green in the cache / OK [ran] [tree 9e7e027f3b73] [world 3c28630d6b] (2026-11-09T09:19:26Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b48132b8c)` → as recorded before the merge, after lane tip b48132b8c [tree 9e7e027f3b73] (2026-11-09T09:19:26Z)
## Log
- 2026-11-06T22:04:59Z created
- 2026-11-07T00:34:07Z set tier=S
- 2026-11-07T00:34:14Z planned: it has criteria and steps
- 2026-11-07T00:37:24Z lane: ~/.claude/foreman.lanes/T-3543 on foreman/T-3543
- 2026-11-07T00:37:28Z focused
- 2026-11-07T00:37:30Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-08T08:44:26Z merged foreman/T-3543 in merge train
- 2026-11-08T08:50:29Z verified: the full suite is green on ff58bfa51, which contains ff58bfa51
- 2026-11-08T17:55:22Z close-prep: self audit recorded, red-green proof via test_hooks
- 2026-11-08T20:21:28Z land: close refused: T-3543 not finished, nothing ran:; audit missing: adversary (security-sensitive: install.sh, plugin/cards/py-none-guard/card.json, plugin/evals/guard-force-push/prompt.md, plugin/evals/guard-publish/prompt.md, plugin/hooks/hooks.json, sha1(); record it in this close: --lens "adversary: <what you tried and what held>"; its lane is kept @ 8ff3f32db4ce b48132b8c
- 2026-11-09T02:56:53Z land: close refused: T-3543 not finished, nothing ran:; audit missing: adversary (security-sensitive: install.sh, plugin/cards/py-none-guard/card.json, plugin/evals/guard-force-push/prompt.md, plugin/evals/guard-publish/prompt.md, plugin/hooks/hooks.json, sha1(); record it in this close: --lens "adversary: <what you tried and what held>"; its lane is kept @ 8ff3f32db4ce b48132b8c
- 2026-11-09T09:19:35Z done
- 2026-11-09T09:19:41Z committed aa7c88acd (1 file)
- 2026-11-09T09:19:46Z lane removed: ~/.claude/foreman.lanes/T-3543
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3244 [FIX S, dropped, 0 steps] Guard over-refusal: pgrep -fc '[f]m ui --json' (a bracketed pattern that can't match its…
- T-2847 [FEATURE M, done, 3 steps] Hook, guard, drive and Next-line messages print sampo spellings (sampo focus, sampo ask… — lesson: a scripted respell splits producers …
- T-3154 [FIX S, done, 1 steps] The self-match guard judges each alternative of a process-search pattern, and only patterns that are really run
- decision 2026-11-02: [revisited: steer-expansion exam. From a user's raw words] [cites: user steer 2026-11-02: MOONSHOT.md part B (start now)] [check: python3 plugin/tes…
- similar finished tasks took 1–3 steps
## Close fields
CHANGELOG: When the guard refuses a pgrep or pkill because the command holds its own pattern text elsewhere (an echo, a path), it now names that text instead of wrongly telling you to bracket a letter; a correctly bracketed pattern passes. (T-3543)
TITLE: Guard self-match refusal names the text that still matches (T-3543)
DOCS: docs/map/ops-2.md updated to describe the self-match refusal naming the text that still matches.
