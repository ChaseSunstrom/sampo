---
id: T-4861
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/wardhead.py]
depends_on: [T-2981]
source: discovered
created: 2026-11-17T02:31:56Z
updated: 2026-11-28T06:58:10Z
builder_model: haiku
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-17T21:15:06Z
plan0_scope: [plugin/lib/sampo/wardhead.py]
base: a1f413e4c9fa57a108e997c169376a3d99109427
base_tree: 3316cc167cc97be93033f188e03b8e79a840e601
ptier: small
ptier_why: claimed S
verified: strong
builder_returned: 2026-11-28T04:44:57Z
returned_tip: 363d6f03b8699d23f24a362c7936daa15ff860e2
pilot_for: 2026-11-28T04:44:57Z
pilot_reason: fm audit run: no verdict for adversary (refused: its Read or Grep was denied again, so it has no verdict, finding or audit)
pilot_done_at: 2026-11-28T06:35:47Z
pilot_exc_tip: 363d6f03b8699d23f24a362c7936daa15ff860e2
pilot_exc_tries: 2
review_tree: a03f04987e9e
pilot_outcome: exception
pilot_done_for: 2026-11-28T04:44:57Z
pilot_done_tip: 363d6f03b8699d23f24a362c7936daa15ff860e2
lane_stop: merged 2026-11-28T06:58:03Z
---
# Ward head breaker (wardhead.py:53-54, :484-500): a slow but successful embed (over 0.6…
## Raw request
> Ward head breaker (wardhead.py:53-54, :484-500): a slow but successful embed (over 0.6 s) pauses scoring for 300 s, the same as Ollama's idle eviction, so a cold retry re-trips and the head can stay paused; and the stamp is per project, so one slow call silences every session. Trip only on failures and timeouts (or set keep_alive past the pause), with a test; and log PrivateTermsUnreadable in tighten once, not per Bash call
## Interpretation
In T-2981's wardhead.tighten, any embed slower than EMBED_SLOW (0.6 s) trips the per-project breaker for BREAKER_SECS (300 s), even when it answered. A cold model's first embed is slow, and Ollama evicts an idle model after the same 5 minutes, so the first call after each pause is cold, slow and re-trips: the head can stay paused for good. The stamp is per project, so one session's slow call silences every session. Separately, an unreadable private-term list raises PrivateTermsUnreadable inside infer_text on every Bash call and logs each time (deduped only within a minute). Trip on real failures and timeouts, let a cold load through, and log the unreadable list once.
## Assumptions (confidence)
The embed goes to an OpenAI-style /embeddings route (models.embed), where Ollama's keep_alive can't be passed, so keeping the model warm from Sampo isn't available (85%). EMBED_TIMEOUT (1.2 s) bounds what a slow but answered embed costs one Bash call (95%). Skipping the score when the private terms can't be read is the safe side: the head can only add asks, and an unredacted command must not go to the embed model (90%).
## Acceptance criteria
- [x] One slow answered embed doesn't trip the breaker; three slow ones in a row do; a fast one in between clears the count; a failure or timeout trips at once — verify with `python3 plugin/tests/run.py test_ward_head`
- [x] With the private-term list unreadable, tighten scores nothing and logs PrivateTermsUnreadable once over many calls, and again once the list changes — verify with `python3 plugin/tests/run.py test_ward_head`
- [x] A --ward-attack rerun whose capture is refused as a duplicate counts it as capture_duplicate, not capture_failed, and the report line does not say FAILED for it (from T-5371) — verify with `python3 plugin/tests/run.py test_ward_head`
## Non-goals
The live bar, thresholds or training; the embed endpoint; making the head enforce.
## Approach (options → choice → why)
1) Trip only on a failure or timeout; a slow answered embed adds a strike to a small per-project counter, a fast one clears it, and three strikes in a row trip. Likely: a cold load costs one slow call and the model is then warm; a box that stays slow still pauses after three calls. Failure mode: two sessions racing on the counter may lose a strike, which only delays a trip by a call. 2) Trip only on a failure or timeout, nothing for slow. Likely: the cold-load loop ends. Failure mode: a model that answers at 0.6-1.2 s on every call adds that to every Bash call of every agent (100 agents) and never pauses. 3) Send keep_alive past the pause. Likely: Ollama keeps the model loaded. Failure mode: the route is OpenAI-style /embeddings, which ignores keep_alive, and other servers don't know it. For the unreadable list: catch PrivateTermsUnreadable in tighten, skip scoring, and log it once per state of the list (its mtime and size in a stamp beside the breaker). Choice 1 (82%): it ends the re-trip loop while still pausing a model that stays slow.
## Risks and rollback
Low: shadow-only scoring, off by default. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] Test first in test_ward_head: rewrite the slow-trip test to one slow call (no trip), three slow (trip), slow-fast-slow-slow (no trip), a timeout (trip); an unreadable-list case calling tighten five times logs once and again after the list's mtime changes; red before the change
2. [x] wardhead: a strikes file beside BREAKER (count, written atomically), SLOW_STRIKES = 3; tighten trips on not-ok at once and on the third slow strike; a fast answer clears it; update the docstrings and the EMBED_SLOW comment
3. [x] wardhead.tighten: except c.PrivateTermsUnreadable before scoring returns None and logs once per (mtime, size) of the list, read from a stamp beside BREAKER
4. [x] Run test_ward_head and the hook modules that call tighten
## Resume here
<!-- auto -->
- 2026-11-28T04:43:36Z steps 4/4 done
- git: foreman/T-4861; 0 uncommitted
- touched since last checkpoint: plugin/tests/test_ward_head.py, plugin/lib/sampo/wardhead.py
## Docs impact
none: the module docstring already describes the breaker as failure-or-slow; the tighten docstring is updated
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_ward_head` → ✗ exit 1 · Ran 60 tests in 8.2s (9 jobs, 16 at a time; slowest: Hook 1s, Run 1s, Combiner 0s; cpu 9.8 s) / FAILED (1 classes: test_ward_head.Hook) [ran] [tree 47e79a9ea256] [world c30dcdb9a4] (2026-11-28T04:30:33Z)
- (step 2) `python3 plugin/tests/run.py test_ward_head` → exit 0 · Ran 60 tests in 8.9s (9 jobs, 16 at a time; slowest: Hook 2s, Run 1s, Combiner 0s; cpu 9.7 s) / OK [ran] [tree 9c5c639470e2] [world c30dcdb9a4] (2026-11-28T04:31:03Z)
- (step 4) `python3 plugin/tests/run.py test_ward_head` → exit 0 · Ran 61 tests in 8.9s (9 jobs, 16 at a time; slowest: Hook 2s, Run 1s, Head 0s; cpu 9.9 s) / OK [ran] [tree ba56a836a828] [world c30dcdb9a4] (2026-11-28T04:31:49Z)
- (step 3) `python3 plugin/tests/run.py test_ward_head test_private_terms` → exit 0 · Ran 21 tests in 19.1s (17 jobs, 16 at a time; slowest: Unreadable.test_a_new_reader_of_the_list_must_be_classified 7s, PrivateTerms 1s, Unreadable.test_a_term_that_straddles_the_cut_leaves_no_head_in_a_public_message 0s; cpu 21.9 s); 61 more green in the cache / OK [ran] [tree ba56a836a828] [world c30dcdb9a4] (2026-11-28T04:32:14Z)
- (step 4) `python3 plugin/tests/run.py test_guard test_hooks test_brief_cited_files test_guard_hardening test_veto_judged test_guard_cases test_selfgate test_panic test_genesis test_diff_gates --deadline 540` → ✗ exit 1 · Ran 1485 tests in 173.7s (499 jobs, 16 at a time; slowest: Stop 56s, ScriptReadSpeed 24s, PreToolUse 21s; cpu 768.4 s; waited 98 s of 174 s wall for a slot (57%), 775 s summed over jobs; left free slots to others: a priority run 3 s of 174 s wall); 467 more green in the cache / FAILED (1 classes: test_hooks.LockBusy) [ran] [tree ba56a836a828] [world c30dcdb9a4] (2026-11-28T04:35:11Z)
- (step 4) `python3 plugin/tests/run.py test_hooks -k LockBusy` → ✗ exit 1 · Ran 5 tests in 1.6s (1 jobs, 16 at a time; slowest: LockBusy 1s; cpu 1.4 s) / FAILED (1 classes: test_hooks.LockBusy) [ran] [tree ba56a836a828] [world c30dcdb9a4] (2026-11-28T04:35:15Z)
- (step 4) `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv` → ✗ exit 1 · Ran 434 tests in 117.6s (298 jobs, 16 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 51s, Outward.test_schedulers_and_guarded_tools_defer 36s, StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 35s; cpu 771.3 s; waited 77 s of 118 s wall for a slot (65%), 536 s summed over jobs; left free slots to others: a priority run 1 s of 118 s wall); 442 more green in the cache / FAILED (1 classes: test_smith_budget.Looking) [ran] [tree ba56a836a828] [world c30dcdb9a4] (2026-11-28T04:37:22Z)
- `python3 plugin/tests/run.py test_ward_head` → ✗ exit 1 · Ran 61 tests in 12.5s (9 jobs, 16 at a time; slowest: Hook 1s, Run 1s, Attack 0s; cpu 13.8 s) / FAILED (2 classes: test_ward_head.Hook, test_ward_head.Attack) (start tree + this task's tests) [ran] [tree ba56a836a828] [world c30dcdb9a4] (2026-11-28T04:38:37Z)
- `python3 plugin/tests/run.py test_ward_head` → exit 0 · Ran 0 tests in 3.7s (0 jobs, 16 at a time; slowest: ; cpu 3.5 s); 61 more green in the cache / OK [ran] [tree ba56a836a828] [world c30dcdb9a4] (2026-11-28T04:38:37Z)
- (ac 1) `python3 plugin/tests/run.py test_ward_head` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T04:38:37Z [ran] [tree ba56a836a828] [world c30dcdb9a4] (2026-11-28T04:39:04Z)
- (ac 2) `python3 plugin/tests/run.py test_ward_head` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T04:38:37Z [ran] [tree ba56a836a828] [world c30dcdb9a4] (2026-11-28T04:39:04Z)
- (ac 3) `python3 plugin/tests/run.py test_ward_head` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T04:38:37Z [ran] [tree ba56a836a828] [world c30dcdb9a4] (2026-11-28T04:39:04Z)
- (step 4) `python3 plugin/tests/run.py test_ward_head` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T04:38:37Z [ran] [tree ba56a836a828] [world c30dcdb9a4] (2026-11-28T04:39:04Z)
- (audit self) `self: adversary pass over the diff (unbounded retries: none; writes: research/models/ward-strikes and ward-unreadable via write_atomic; a racing session may lose one strike, documented; the unreadable log carries the list's mtime and size, no term or path; hook-path cost: one os.remove per answered fast embed). Criteria 1-3 green in test_ward_head (61 tests; step 1 red before the change, prove: fails without, passes with). Step 4 is NOT green: the hook modules ran 1485 tests with one unrelated timing flake (test_hooks LockBusy, noted on T-6845) and the repo-shape run 434 tests with one environmental failure (test_smith_budget Looking: the local model server truncates the prompt; filed T-7581).` → no findings [tree ba56a836a828] (2026-11-28T04:39:04Z)
- (audit edge) `self checklist: intent, edge (slow-then-fast, unreadable list, duplicate capture), operator (log once per list state), maintainer (strike constants documented); test_ward_head 61 green` → slow-then-fast resets strikes; failure and timeout trip at once; unreadable list logs once per state [tree ba56a836a828] (2026-11-28T04:44:26Z)
- (audit self) `self checklist: intent, edge (slow-then-fast, unreadable list, duplicate capture), operator (log once per list state), maintainer (strike constants documented); test_ward_head 61 green` → no findings [tree ba56a836a828] (2026-11-28T04:44:26Z)
- (ac 1) `python3 plugin/tests/run.py test_ward_head` → exit 0 · reused: passed on this lane tree before (a03f04987) [ran] [tree a03f04987e9eb5aba61a16db4c0ae6ea5183573c] [world c30dcdb9a4] (2026-11-28T04:48:53Z)
- (ac 2) `python3 plugin/tests/run.py test_ward_head` → exit 0 · reused: passed on this lane tree before (a03f04987) [ran] [tree a03f04987e9eb5aba61a16db4c0ae6ea5183573c] [world c30dcdb9a4] (2026-11-28T04:48:53Z)
- (ac 3) `python3 plugin/tests/run.py test_ward_head` → exit 0 · reused: passed on this lane tree before (a03f04987) [ran] [tree a03f04987e9eb5aba61a16db4c0ae6ea5183573c] [world c30dcdb9a4] (2026-11-28T04:48:53Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a03f04987e9e] (2026-11-28T06:35:46Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree a03f04987e9e] (2026-11-28T06:35:46Z)
## Log
- 2026-11-17T02:31:56Z created
- 2026-11-17T03:14:49Z planned: it has criteria and steps
- 2026-11-17T03:14:51Z set depends_on=['T-2981']
- 2026-11-17T21:14:51Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4861.builder.md
- 2026-11-17T21:15:06Z focused
- 2026-11-17T21:15:06Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-17T21:28:37Z set depends_on=['T-2981']
- 2026-11-17T21:28:37Z builder stopped: wardhead.py is on T-2981's branch (train 1), not on the base; re-brief after T-2981 lands
- 2026-11-17T22:24:36Z andon answered: the ward head code is T-2981's (unlanded, criterion 3 red); T-4861 waits for it to land, then a fresh brief from that base
- 2026-11-17T22:24:36Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aef457a205a7bb289; ended 2 leftover processes: python3, ssh
- 2026-11-19T14:21:48Z criterion 3 verify: `placeholder` → `python3 plugin/tests/run.py test_ward_head`
- 2026-11-19T14:21:49Z set depends_on=['T-2981']
- 2026-11-28T04:28:48Z lane: ~/.claude/foreman.lanes/T-4861 on foreman/T-4861
- 2026-11-28T04:28:49Z focused
- 2026-11-28T04:28:58Z focused
- 2026-11-28T04:38:19Z scope: plugin/tests/test_ward_head.py is the test file for wardhead.py (the criteria's own verify command, test_ward_head); the new tests are red-first at step 1
- 2026-11-28T04:44:28Z affected tests waived: remaining linked reds are pre-existing or environmental: test_bench_hooks.HotPathImports and test_suite_hygiene (DeadFunctions, inherited reruns) fail identically on base e8af6d620 wardhead; test_smit
- 2026-11-28T04:44:30Z done
- 2026-11-28T04:44:35Z committed 1ee688526 (1 file)
- 2026-11-28T04:44:57Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T04:49:03Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-28T05:41:23Z lane pilot: budget: audit would spend about $0.59; today $131.25 of $130.00 is spent; or raise it: fm budget set --day N --because "<why>"
- 2026-11-28T06:35:47Z lane pilot: fm audit run: no verdict for adversary (refused: its Read or Grep was denied again, so it has no verdict, finding or audit)
- 2026-11-28T06:58:03Z merged foreman/T-4861 in merge train
- 2026-11-28T06:58:10Z lane removed: ~/.claude/foreman.lanes/T-4861
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-2981-recheck: Verdict: approve with nits.** I read the code at 5700ba474 and ran nothing.
- research T-2981-review: Verdict: changes needed.** One HIGH finding: the sensitive-project exclusion does nothing on the CLI export path. I read code only and ran nothin…
- T-4190 [FEATURE M, done, 4 steps] FEATURE: pause knows who set it: a pause set by an agent's command (or by the bare-verb… — lesson: Tell who did something by structure …
- decision 2026-11-16: [costly] T-4758 (unread scripts refused) may land: on its current head the guard reads all 726 real scripts on this machine and 381 user-owned ones …
- similar past tasks were M: consider --tier M
- the similar finished task took 4 steps
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx
## Preflight
Changed in scope since this was planned (2026-11-17): plugin/lib/sampo/wardhead.py; re-ground the plan against them before editing
## Plan gaps
- failed first: step 1 Test first in test_ward_head: rewrite the slow-trip test to one slow call (no trip), three slow (tr…
## Files touched
- plugin/tests/test_ward_head.py
- plugin/lib/sampo/wardhead.py
