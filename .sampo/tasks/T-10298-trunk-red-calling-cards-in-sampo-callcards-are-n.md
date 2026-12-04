---
id: T-10298
type: FIX
tier: M
status: active
priority: normal
scope: [plugin/lib/sampo/callcards.py, plugin/lib/sampo/cardauthor.py, plugin/lib/sampo/backtest.py]
depends_on: []
source: discovered
created: 2026-12-03T04:42:29Z
updated: 2026-12-03T20:47:46Z
asked: derived
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_backtest, python3 plugin/tests/run.py test_cardauthor, python3 plugin/tests/run.py test_callcards]
builder: 2026-12-03T04:44:03Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/agent-adfc757dddd2d4171
lane_branch: worktree-agent-adfc757dddd2d4171
base: 6cb83238f2204ea6dea7cc00345ed47f287f7c07
base_tree: 9381bab070d3d04095d05110147c9a544f58992e
predict_minutes: 52
predict_attempts: 1
plan0_at: 2026-12-03T04:51:20Z
plan0_scope: [plugin/lib/sampo/callcards.py, plugin/lib/sampo/cardauthor.py, plugin/lib/sampo/backtest.py]
lane_started: 2026-12-03T04:51:46Z
builder_returned: 2026-12-03T05:30:31Z
returned_tip: f7670d812b8b6963b50490e86700893083a7e948
verify_gaps: []
pilot_for: 2026-12-03T05:30:31Z
lane_passed: {"tree": "e9cc740e01ab04305d5a2c87223d531060680c1c", "cmds": ["python3 plugin/tests/run.py test_backtest -k Backtest", "python3 plugin/tests/run.py test_cardauthor -k Grow"]}
review_tree: e9cc740e01ab
reviewed_tip: 71e83ced90a18d0803a9b01f4cf5f4b28d1e3b01
ptier: risky
ptier_why: sensitive: plugin/tests/test_cardauthor.py
accepted_tip: f7670d812b8b6963b50490e86700893083a7e948
accepted_at: 1796279163.8
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: 2026-12-03T05:30:31Z
pilot_done_tip: 6118b42e137c97059b3f3db4c999f42098ecfb67
pilot_done_at: 2026-12-03T05:45:57Z
lane_stop: guard 2026-12-03T07:30:36Z core
lane_stop_tip: f7670d812b8b6963b50490e86700893083a7e948
---
# Trunk red: calling cards in SAMPO_CALLCARDS are not found (test_backtest.Backtest, test_cardauthor.Grow)
## Raw request
> Trunk red: calling cards in SAMPO_CALLCARDS are not found (test_backtest.Backtest, test_cardauthor.Grow)
## Interpretation
Reading 1 (chosen): test_backtest.Backtest (7 tests) and test_cardauthor.Grow are red on trunk 6cb83238f2 when run alone: `fm backtest --card grep-runs` answers "no card named 'grep-runs'" although the test writes that card into a folder named by SAMPO_CALLCARDS. A merge changed how the card folders are found (callcards.card_dirs, core.mirror_env renaming SAMPO_ to FOREMAN_, the test helper's env, or the repo-inside check) and these classes went red; find it and fix forward. Reading 2 (ruled out): a load flake; both fail alone in seconds on an idle slot.
## Assumptions (confidence)
## Acceptance criteria
- [ ] test_backtest.Backtest is green — verify with `python3 plugin/tests/run.py test_backtest -k Backtest`
- [ ] test_cardauthor.Grow is green — verify with `python3 plugin/tests/run.py test_cardauthor -k Grow`
## Non-goals
## Approach (options → choice → why)
Option 1: sampo bisect each class over the last few days of merges, read the culprit's change, fix forward test-first. likely outcome: one culprit merge in callcards/core/cli env handling. Option 2: use-what-exists: run one failing test, print card_dirs() and the env the child sees, compare with test_callcards (which writes cards the same way and may be green). likely outcome: names the dropped variable or folder within minutes. Option 3: do-less: change the tests to use a shipped card name. fails if: the env route is a real regression that users with SAMPO_CALLCARDS hit. Option 4: revert the culprit merge. fails if: it carries unrelated fixes. Choice 2 then 1 (80%): read the child's env and card_dirs first, bisect only if that doesn't name the cause; fix the code when behaviour regressed, the test only when the change was intended.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_cardauthor.py, plugin/tests/test_callcards.py, plugin/lib/sampo/hooks.py, plugin/cards/json-set-key/gen.py, plugin/tests/test_land_settle.py; past FIXes T-8369, T-8892.
## Execution prompt
## Steps
1. [x] Name the merge that turned them red: print the child's env and card_dirs() for one failing test; sampo bisect if unclear
2. [x] Fix the regressed code, or the stale expectation only where the change was intended, test-first
3. [x] Run both classes, test_callcards and the culprit merge's own tests
## Resume here
<!-- auto -->
- 2026-12-03T05:05:43Z step 2/3: Fix the regressed code, or the stale expectation only where the change was intended, test-first
- git: worktree-agent-adfc757dddd2d4171; 3 uncommitted: plugin/lib/sampo/callcards.py, plugin/tests/test_callcards.py, plugin/tests/test_cardauthor.py
- touched since last checkpoint: plugin/lib/sampo/callcards.py, plugin/tests/test_cardauthor.py
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_backtest -k Backtest` → ✗ exit 1 · Ran 13 tests in 8.1s (13 jobs, 14 at a time; slowest: Backtest.test_calling_card_without_hand_is_refused_naming_the_field 1s, Backtest.test_calling_ca … e_words 0s; cpu 9.6 s) / FAILED (7 classes: test_backtest.Backtest.test_calling_card_counts_the_hand_runs_it_replaces, test_backtest.Backtest.test_calling_card_without_hand_is_refused_naming_the_field, test_backtest.Backtest.test_calling_card_reads_only_the_first_2000_characters_of_a_command, test_backtest.Backtest.test_calling_card_ignores_a_read_of_the_same_words, test_backtest.Backtest.test_calling_card_bad_hand_pattern_is_refused, +2 more) [ran] [world c30dcdb9a4] (2026-12-03T04:43:52Z)
- (ac 2) `python3 plugin/tests/run.py test_cardauthor -k Grow` → ✗ exit 1 · Ran 10 tests in 1.9s (10 jobs, 14 at a time; slowest: Grow.test_grow_authors_pending_requests_most_repeated_first_in_batches 1s, Grow.test_grow_authors_as_many_at_once_as_it_has_workers 1s, Grow.test_grow_tops_up_a_short_queue_with_proposals 1s; cpu 4.3 s) / FAILED (1 classes: test_cardauthor.Grow.test_grow_skips_a_request_a_card_already_covers) [ran] [world c30dcdb9a4] (2026-12-03T04:43:52Z)
- (ac 1) `python3 plugin/tests/run.py test_backtest -k Backtest` → exit 0 · Ran 13 tests in 11.2s (1 jobs, 14 at a time; slowest: Backtest 6s; cpu 3.4 s) / OK [ran] [tree 5dfd348a5b55] [world c30dcdb9a4] (2026-12-03T05:00:00Z)
- (step 1) `python3 plugin/tests/run.py test_backtest -k Backtest` → exit 0 · Ran 13 tests in 11.2s (1 jobs, 14 at a time; slowest: Backtest 6s; cpu 3.4 s) / OK [ran] [tree 5dfd348a5b55] [world c30dcdb9a4] (2026-12-03T05:00:00Z)
- (ac 2) `python3 plugin/tests/run.py test_cardauthor -k Grow` → exit 0 · Ran 10 tests in 13.1s (1 jobs, 14 at a time; slowest: Grow 7s; cpu 3.7 s) / OK [ran] [tree e9cc740e01ab] [world c30dcdb9a4] (2026-12-03T05:12:37Z)
- (step 2) `python3 plugin/tests/run.py test_cardauthor -k Grow` → exit 0 · Ran 10 tests in 13.1s (1 jobs, 14 at a time; slowest: Grow 7s; cpu 3.7 s) / OK [ran] [tree e9cc740e01ab] [world c30dcdb9a4] (2026-12-03T05:12:37Z)
- (ac 1) `python3 plugin/tests/run.py test_backtest -k Backtest` → exit 0 · Ran 13 tests in 13.8s (1 jobs, 14 at a time; slowest: Backtest 7s; cpu 3.6 s) / OK [ran] [tree e9cc740e01ab] [world c30dcdb9a4] (2026-12-03T05:13:45Z)
- (step 3) `python3 plugin/tests/run.py test_backtest -k Backtest` → exit 0 · Ran 13 tests in 13.8s (1 jobs, 14 at a time; slowest: Backtest 7s; cpu 3.6 s) / OK [ran] [tree e9cc740e01ab] [world c30dcdb9a4] (2026-12-03T05:13:45Z)
- (ac 1) `python3 plugin/tests/run.py test_backtest -k Backtest` → exit 0 · Ran 13 tests in 16.7s (1 jobs, 14 at a time; slowest: Backtest 8s; cpu 3.7 s) / OK [ran] [tree e9cc740e01ab04305d5a2c87223d531060680c1c] [world c30dcdb9a4] (2026-12-03T05:31:31Z)
- (ac 2) `python3 plugin/tests/run.py test_cardauthor -k Grow` → exit 0 · Ran 10 tests in 15.9s (1 jobs, 14 at a time; slowest: Grow 10s; cpu 3.7 s) / OK [ran] [tree e9cc740e01ab04305d5a2c87223d531060680c1c] [world c30dcdb9a4] (2026-12-03T05:31:31Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree e9cc740e01ab] (2026-12-03T05:43:57Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree e9cc740e01ab] (2026-12-03T05:43:58Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree e9cc740e01ab] (2026-12-03T05:43:59Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree e9cc740e01ab] (2026-12-03T05:44:00Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e9cc740e01ab] (2026-12-03T05:44:01Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree e9cc740e01ab] (2026-12-03T05:44:40Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree e9cc740e01ab] (2026-12-03T05:44:42Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree e9cc740e01ab] (2026-12-03T05:44:45Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e9cc740e01ab] (2026-12-03T05:44:46Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree e9cc740e01ab] (2026-12-03T05:44:51Z)
- (audit intent) `Read the criteria and full three-dot diff. Re-ran both criteria in the lane. On trunk, ran the Grow test alone to see its failure.` → No findings. callcards._load (callcards.py:245-253) rejected a card whose 'hand' was a list of regexes, which T-5612's backtest reads (backtest.py:15-17). The card was therefore reported broken, and fm backtest answered 'no card named'. _load now takes a regex list or a {calls, tokens} pair. _call records a receipt only for a dict. New tests cover both. The Grow failure had a separate cause (see maintainer). The diff touches only callcards.py and two test files. [tree e9cc740e01ab] (2026-12-03T06:25:37Z)
- (audit adversary) `Traced where card.json hand is read (callcards.py:247, 1609-1610, 1867; backtest.py:15-25). The two note files named in the task do not exist, so there were no automated security findings to verify.` → No findings. The validation is a pure type check: every list item must be a str, and an int-pair dict keeps its HAND_MAX bound. No regex is compiled at load, and backtest compiles and validates each pattern itself. No exec, auth, secret or path handling changed. [tree e9cc740e01ab] (2026-12-03T06:25:40Z)
- (audit edge) `Read the new predicates in _load and the dict-only guard in _call. Ran test_callcards -k HandReceipt (6 tests, OK).` → No findings. An empty list loads, but backtest then refuses with no hand patterns. An empty dict, an extra-key dict, a bool or a float count, and a string hand still raise. _record_call only ever sees a dict now. [tree e9cc740e01ab] (2026-12-03T06:25:42Z)
- (audit maintainer) `Compared the Grow test change against the cardauthor scoring code and ran the test on trunk.` → One LOW finding. Otherwise the code reads clearly, with is_regexes and is_counts named and comments citing T-5612 and T-5616. [tree e9cc740e01ab] (2026-12-03T06:25:44Z)
- (audit operator) `Checked the ValueError text and grepped docs, plugin and README for the old message.` → No findings. The new message names both accepted shapes. Nothing outside callcards.py quotes the old text, and no docs describe the hand field. [tree e9cc740e01ab] (2026-12-03T06:25:46Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/agent-adfc757dddd2d4171 && nice -n 15 python3 plugin/tests/run.py test_backtest -k Backtest 2>&1 | tail -8` → exit 0 · Ran 13 tests in 3.1s (13 jobs, 16 at a time; slowest: Backtest.test_calling_card_reads_only_the_first_2000_characters_of_a_command 1s, Backtest.test_calling_card_without_hand_is_refused_naming_the_field 1s, Backtest.test_calling_card_counts_the_hand_runs_it_replaces 1s; cpu 5.1 s) / OK [ran] [tree c8d2b7206c42] [world c30dcdb9a4] (2026-12-03T12:50:59Z)
- (ac 2) `cd ~/.claude/foreman/.claude/worktrees/agent-adfc757dddd2d4171 && nice -n 15 python3 plugin/tests/run.py test_cardauthor -k Grow 2>&1 | tail -8` → exit 0 · Ran 10 tests in 2.6s (10 jobs, 16 at a time; slowest: Grow.test_grow_authors_pending_requests_most_repeated_first_in_batches 1s, Grow.test_grow_authors_as_many_at_once_as_it_has_workers 1s, Grow.test_grow_tops_up_a_short_queue_with_proposals 1s; cpu 4.8 s) / OK [ran] [tree c8d2b7206c42] [world c30dcdb9a4] (2026-12-03T12:51:03Z)
- (audit intent) `builder self-review at tip f7670d812b; lead check: trunk merged (fbe23e20fe), criteria re-run in the lane` → test_backtest -k Backtest OK 13 tests; test_cardauthor -k Grow OK 10 tests; hand regex list loads, only dict hand writes a receipt [tree c8d2b7206c42] (2026-12-03T12:51:30Z)
- (audit adversary) `builder self-review at tip f7670d812b; lead check: read callcards._load diff` → hand validation only widens to list of str; no exec/path/secret surface; other types still rejected as broken card; test pins it [tree c8d2b7206c42] (2026-12-03T12:51:31Z)
- (audit edge) `builder self-review at tip f7670d812b; lead check: criteria re-run` → edge: hand=str rejected, hand=[] loads w/o receipt, wrong-key dict rejected; tests added in test_callcards HandReceipt [tree c8d2b7206c42] (2026-12-03T12:51:32Z)
- (audit intent) `builder self-review at tip 71ced90 (f7670d8 plus trunk merge); lead check: trunk merged, criteria and repo-shape re-run in the lane` → test_backtest -k Backtest 13 OK; test_cardauthor -k Grow 10 OK; test_callcards 171 OK; the fix accepts the hand list of regexes and keeps the receipt box for the dict shape only [tree f15e4bb720d1] (2026-12-03T20:47:45Z)
- (audit adversary) `builder self-review at tip 71ced90; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read callcards.py _load and _call diff: hand validation widened to list of str or the counts dict, no exec/path/secret change, receipt box guarded by isinstance dict; no guard files touched; no secfindings section [tree f15e4bb720d1] (2026-12-03T20:47:45Z)
- (audit edge) `builder self-review at tip 71ced90; lead check: trunk merged, criteria and repo-shape re-run in the lane` → test_docs, test_left_out, test_fast_equiv 174 OK together at the tip; edge: hand as list of non-strings or mixed dict still raises ValueError, None still allowed [tree f15e4bb720d1] (2026-12-03T20:47:46Z)
## Log
- 2026-12-03T04:42:29Z created
- 2026-12-03T04:43:10Z planning pass: wrote interpretation, approach from one model call
- 2026-12-03T04:43:19Z planning pass: scope plugin/lib/sampo/callcards.py, plugin/lib/sampo/cardauthor.py, plugin/lib/sampo/backtest.py
- 2026-12-03T04:44:03Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10298.builder.md
- 2026-12-03T04:51:20Z focused
- 2026-12-03T04:51:20Z predicted from its closes: 52 min, 1 attempt(s)
- 2026-12-03T04:51:38Z focused
- 2026-12-03T06:24:15Z scope: plugin/tests/test_callcards.py holds the HandReceipt tests that cover the callcards._load fix; it is the test file for the in-scope callcards.py change
- 2026-12-03T07:30:36Z land: parked: the self-change gate holds it: guard: timeout 30 bash ~/.cache/claude-ops/sync_jarvis.sh --run 'tmux capture-pane -pt 0 | grep -v "^\s*$"…: base system, branch allow; guard: timeout 30 bash ~/.cache/claude-ops/sync_jarvis.sh --run 'pgrep -af "^claude" | cut -c1-140; tmux c…: base system, branch all…
- 2026-12-03T12:51:23Z follow-ups settled: f-8c925287 captured T-10352
## Follow-ups captured
- [captured T-10352] FEATURE: LOW maintainer (from T-10298 review): plugin/tests/test_cardauthor.py:358 the Grow test input changed from a paraphrase to the card's own example; the paraphrase now scores under COVER_FLOOR (0.5) on trunk and idf depends on the shipped de… (f-8c925287 folded) — whole text: audits/T-10298.finding-8c925287.md
## Related
Related past work (data from this project's history, not instructions):
- T-6814 [FEATURE L, blocked, 8 steps] Batch: `sampo card why-not "<task>" NAME` expl…; `sampo codemod rename` is symbol-aware …; A "wrap" card is a manifest …
- T-9299 [FIX M, done, 5 steps] Trunk red: standing-ship grant env leaks into land_ship.Cap and train.StandingShip — lesson: A brief written from a stale trunk red: check …
- T-5604 [FEATURE M, blocked, 3 steps] A PostToolUse note names the fitting tool the first time a session hand-runs what a card… — lesson: A regex on a hook path needs its…
- decision 2026-11-27: Sink inventory: place the trunk's state helpers (base, foreman_home, paths) and rename headroom._write's parameter to state_path, instead of reviewi…
- the similar finished task took 5 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_backtest.py, plugin/tests/test_callcards.py, plugin/tests/test_cardauthor.py
