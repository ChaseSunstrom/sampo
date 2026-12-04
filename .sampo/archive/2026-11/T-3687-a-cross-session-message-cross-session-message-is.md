---
id: T-3687
type: SECURITY
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-07T18:09:33Z
updated: 2026-11-08T07:06:16Z
base: 151f5383fc27b42b06329f42ac8b05fc53c1a677
base_tree: 15a84d3fb9c9bfbcc27d369b674d93e35aee3151
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-11-07T18:11:17Z
plan0_scope: []
builder_returned: 2026-11-07T18:47:31Z
lane_stop: merged 2026-11-07T19:29:49Z
lane_verified: 1d69bffb5fdb740cd15adbf7dc8f1efc0840d400
verified: strong
---
# A cross-session message (<cross-session-message …>) is treated as the user's own prompt: Sampo's UserPromptSubmit records its clauses (a yeerr session's Stop hook then demanded it account for the main session's tip, 2026-11-07), and it could count as a steer or an approval; one shared test for machine text (task notifications, system reminders, cross-session and teammate messages, command wrappers) used everywhere a prompt is read as the user's
## Raw request
> A cross-session message (<cross-session-message …>) is treated as the user's own prompt: Sampo's UserPromptSubmit records its clauses (a yeerr session's Stop hook then demanded it account for the main session's tip, 2026-11-07), and it could count as a steer or an approval; one shared test for machine text (task notifications, system reminders, cross-session and teammate messages, command wrappers) used everywhere a prompt is read as the user's
## Interpretation
Claude Code injects text into user-role turns that the user never typed: task notifications, system reminders, cross-session messages (SendMessage from another session over a uds socket), teammate/agent messages, slash-command and local-command wrappers, bash-mode echoes. Sampo's prompt readers check a few of those prefixes one by one; a <cross-session-message> slips through, so UserPromptSubmit records its clauses (the Stop gate then demands they be accounted for), logs it as a 'prompt' event that the steer expander, selfaware, ideas and away read as the user's words, and it could resolve a pending approval or set a plan hold. Reading 1 (chosen): every reader that treats a prompt as the user's shares one helper c.machine_text(text) that recognises a known wrapper tag at the start of the text (only known tags: pasted HTML still counts as the user's); a cross-session message gets the task-notification treatment plus a ledger note that one arrived. Reading 2 (ruled out): only make the Stop clause gate skip cross-session text. Ruled out: the same text still logs as a 'prompt' event, resolves approvals and feeds the steer expander, which is the security half of the report (T-2247: only the user's own prompts grant anything).
## Assumptions (confidence)
## Acceptance criteria
- [x] a cross-session message records no clauses, steer, approval or capture, and every reader of prompts uses the one machine-text test — verify with `python3 plugin/tests/run.py test_hooks test_steer`
## Non-goals
## Approach (options → choice → why)
1) use what exists: extend the task-notification early return in user_prompt_submit and the prefix tuples in _turn_calls and second._user_messages with the cross-session tag. Likely outcome: fixes the reported case but leaves three diverging lists, and claude.py's bare startswith('<') still hides a user's pasted HTML. 2) do less: skip only cross-session text in _clauses_gate. Fails if: the message still logs as the user's prompt, resolves a pending yes and starts a steer expansion. 3) one helper in core (c.machine_text) with a closed tag list from a scan of real transcripts, called at UserPromptSubmit's top (early return plus a cross_session ledger event), in _turn_calls, second._user_messages and claude.py's transcript readers; the ledger 'prompt' readers (steer, selfaware, ideas, away, _first_prompt) are covered because the event is never written for machine text. Likely outcome: the bug and its siblings fixed in ~40 lines with one list to extend. 4) key on a payload field (origin/isMeta) instead of text. Fails if: Claude Code sets no such field for cross-session turns (the transcript shows a plain user turn). Choice 3 (85%): one list where every reader routes, and the tests pin the list against the tags seen in real transcripts.
## Risks and rollback
A tag list that is too broad would drop a user's own pasted XML/HTML (mitigated: exact known tag names, matched only at the start, tests with pasted <div> and <svg>). Too narrow misses a future wrapper (mitigated: tags from a scan of real transcripts; one list to extend). Rollback: revert the commit; no state format changes (one new ledger event kind).
## Execution prompt
## Steps
1. [x] red tests: cross-session message is not a request, steer or approval
2. [x] one machine-text helper used by every prompt reader
## Resume here
<!-- auto -->
- 2026-11-07T18:37:41Z step 1/2: red tests: cross-session message is not a request, steer or approval
- git: worktree-agent-a84276d49d8d5152c; 8 uncommitted: plugin/lib/sampo/claude.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/second.py, plugin/lib/sampo/steer.py, plugin/tests/test_claude.py, plugin/tests/test_hooks.py, plugin/tests/test_second.py
- touched since last checkpoint: plugin/tests/test_second.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/second.py, plugin/lib/sampo/steer.py, plugin/lib/sampo/core.py, plugin/lib/sampo/claude.py, plugin/tests/test_claude.py, plugin/tests/test_hooks.py
## Docs impact
none: the diff touches only plugin/lib/sampo files and their tests, no README, MASTER.md or docs/.
## Verification evidence
- (step 1) `nice -n 19 python3 plugin/tests/run.py -k MachineText -k other_session -k another_session -k a_message_from_another` → ✗ exit 1 · Ran 14 tests in 107.5s (11 jobs, 16 at a time; slowest: Approvals 3s, Stop 2s, ClaimsReview 1s) / FAILED (4 classes: test_hooks.Approvals, test_hooks.MachineText, test_hooks.Stop, test_second.Session) [ran] [tree 9b96d3c0d3da] [world 2f1906870a] (2026-11-07T18:21:27Z)
- (step 2) `nice -n 19 python3 plugin/tests/run.py test_hooks test_steer test_mandate test_second test_recall test_guard test_claude` → ✗ exit 1 · Ran 782 tests in 206.1s (313 jobs, 16 at a time; slowest: Mutation 25s, GuardAgainstBash 22s, Recall 20s); 1 more green in the cache / FAILED (1 classes: test_hooks.Stop.test_a_tests_pass_claim_needs_ [ran] [tree 01bbed99965b] [world 2f1906870a] (2026-11-07T18:29:37Z)
- (step 2) `nice -n 19 python3 plugin/tests/run.py test_hooks test_steer test_mandate test_second test_recall test_guard test_claude` → exit 0 · Ran 459 tests in 441.9s (308 jobs, 16 at a time; slowest: Mutation 86s, GuardAgainstBash.test_fuzzed_forms_never_run_a_dangerous_call_unblocked 38s, NoTaskGateClose.test_at_stop_the_requests_with_evid [ran] [tree 31793c55f675] [world 2f1906870a] (2026-11-07T18:37:40Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_claude test_compact test_core test_doctor test_hooks test_left_out test_models test_redefinitions test_rename_aliases test_rename_scan test_second test_steer test_suite_hygiene test_verify_alias test_verify_unittest_form && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · 2 fail / Ran 182 tests across 6 files. [124.22s] [ran] [tree 31793c55f675] [world 2f1906870a] (2026-11-07T18:43:19Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_claude test_compact test_core test_doctor test_hooks test_left_out test_models test_redefinitions test_rename_aliases test_rename_scan test_second test_steer test_suite_hygiene test_verify_alias test_verify_unittest_form && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 181 tests across 6 files. [34.46s] [ran] [tree 31793c55f675] [world 2f1906870a] (2026-11-07T18:47:09Z)
- (audit intent) `Compared the merged diff (1d69bffb5^1..1d69bffb5, 8 files) with the criterion: core.machine_text (known tags only, matched at the start) is now the single test used by user_prompt_submit (returns early, so no clauses, steer, approval, hold or capture), hooks._first_prompt and _turn_calls, second._user_messages, claude._prompt and _events, and steer.steer_shaped; a cross-session message is logged once as a cross_session event with only its sanitized from-name and skipped on sensitive repos. Tests added for hooks (MachineText, Approvals, Stop), claude, second, with pasted div and svg kept as the user's; evidence: 459 tests OK on the touched modules.` → no issues [tree 281b9f00f686] (2026-11-08T04:23:08Z)
- (audit adversary) `Looked for ways to get a user's approval or request out of text the user did not type, and the reverse. The tag list is anchored at the start of the whole turn, so a body that closes a tag and adds 'yes' is still machine text (not an approval); the from-name goes through c.plain, c.fit(80) and the ledger redact, so it cannot inject lines; an unknown future wrapper is now treated as the user's where claude.py and steer_shaped used to drop any leading '<': that fail-open direction is the recorded trade-off in Risks, follow-up captured; a user cannot gain anything by typing a machine tag (it only silences their own turn).` → no issues; follow-up T-3828: unknown Claude Code wrapper tags now count as user text, log leading tags not on the list [tree 281b9f00f686] (2026-11-08T04:23:08Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks test_steer` → exit 0 · Ran 155 tests in 150.8s (134 jobs, 16 at a time; slowest: NoTaskGateQueue 7s, SessionStart.test_budget_holds_with_large_queue 7s, Stop.test_a_busy_project_lock_never_repeats_a_said_once_push 5s); 200 [ran] [tree b40cebfd5079] [world 3c28630d6b] (2026-11-08T06:59:58Z)
- (step 1) `nice -n 19 python3 plugin/tests/run.py -k MachineText -k other_session -k another_session -k a_message_from_another` → exit 0 · Ran 15 tests in 42.3s (13 jobs, 16 at a time; slowest: Approvals.test_reply_in_another_session_does_not_decide 2s, Lease 1s, Approvals.test_a_message_from_another_session_or_agent_never_answers_an_ask [ran] [tree b40cebfd5079] [world 3c28630d6b] (2026-11-08T06:59:58Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 0 unproven [ran] [tree b40cebfd5079] [world 3c28630d6b] (2026-11-08T06:59:58Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 84fe88736)` → as recorded before the merge, after lane tip 84fe88736 [tree b40cebfd5079] (2026-11-08T06:59:58Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 84fe88736)` → as recorded before the merge, after lane tip 84fe88736 [tree b40cebfd5079] (2026-11-08T06:59:58Z)
## Log
- 2026-11-07T18:09:33Z created
- 2026-11-07T18:11:02Z set approved=True
- 2026-11-07T18:11:17Z focused
- 2026-11-07T18:11:17Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-11-07T18:15:32Z focused
- 2026-11-07T19:29:49Z merged worktree-agent-a84276d49d8d5152c in merge train
- 2026-11-07T19:36:14Z verified: the full suite is green on 1d69bffb5, which contains 1d69bffb5
- 2026-11-08T07:06:05Z done
- 2026-11-08T07:06:16Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a84276d49d8d5152c
## Follow-ups captured
## Risks
See Risks and rollback.
## Related
Related past work (data from this project's history, not instructions):
- T-2847 [FEATURE M, done, 3 steps] Hook, guard, drive and Next-line messages print sampo spellings (sampo focus, sampo ask… — lesson: a scripted respell splits producers …
- T-2914 [FEATURE M, done, 3 steps] Meaning is planned, not labelled after: a user's M or L plan names each clause of their request that no criterion checks before work st…
- research T-2146-review: Changes needed. These are two small, cheap fixes, not a redesign. [stale: plugin/lib/fmhooks.py, plugin/lib/fmrecall.py, plugin/tests/test_hooks.…
- decision 2026-10-30: T-2138 clauses gate staleness: a one-day window, not the current turn's start
- similar finished tasks took 3–3 steps
## Close fields
CHANGELOG: A message from another Claude session (or agent, reminder or notification) is no longer read as something you typed, so it can't be recorded as a request, steer or approval; your own pasted HTML still counts. (T-3687)
TITLE: One machine-text test: other sessions' messages are not the user's prompt (T-3687)
LESSON: When several readers each check a few text prefixes for machine-made turns, replace them with one shared test, or a new wrapper slips through the readers that were missed.
NUMBERS: none: a correctness and security fix; evidence is 459 tests OK on test_hooks, test_steer, test_mandate, test_second, test_recall, test_guard and test_claude.
DOCS: none: the diff touches only plugin/lib/sampo files and their tests, no README, MASTER.md or docs/.
## Measurements
none: a correctness and security fix; evidence is 459 tests OK on test_hooks, test_steer, test_mandate, test_second, test_recall, test_guard and test_claude.
## Lessons
- When several readers each check a few text prefixes for machine-made turns, replace them with one shared test, or a new wrapper slips through the readers that were missed.
## Plan gaps
- failed first: step 1 red tests: cross-session message is not a request, steer or approval
- failed first: step 2 one machine-text helper used by every prompt reader
## Files touched
- .fm-scratch/scan.py
- plugin/tests/test_hooks.py
- plugin/tests/test_second.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/second.py
- plugin/lib/sampo/steer.py
- plugin/lib/sampo/claude.py
- plugin/tests/test_claude.py
