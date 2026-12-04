---
id: T-5612
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:16Z
updated: 2026-11-22T11:53:17Z
builder_model: haiku
base: 91d6c91699e50cc4dc1a9b07e3f2feea4774b8a8
base_tree: 0ab6f6078ba0d104f4f3b22bacfc5291b4bbeabd
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-22T06:30:45Z
plan0_scope: []
review_tree: 8d777e2ce227
builder_returned: 2026-11-22T06:53:03Z
reviewed_tip: 3728d97300f21bca12f89208fc162801335e0972
accepted_at: 1795330393.7
lane_stop: merged 2026-11-22T08:00:21Z
verified: strong
unproven: [docs]
---
# `sampo backtest --card NAME` accepts a calling card and counts, over the recorded…
## Raw request
> FEATURE: `sampo backtest --card NAME` accepts a calling card and counts, over the recorded sessions, the by-hand call runs it would have replaced and the result bytes they read (tokens at 4 bytes), so cards are built and kept by the lead tokens they would have saved
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: backtest.py:8 cmd_backtest takes --rule, --fix or --card but --card accepts only stack-library cards (backtest.py:23 checks lib.cards() and refuses a calling card name) and matches by the card's name in call text; replay.events (replay.py:55) yields every recorded call as text, result and errored (no tool name), which is enough to size a hand path by len(result); cardmine._tool_sequences (cardmine.py:219) mines repeated tool-name runs but cannot tell which command ran; there is no git-history backtest and no admission backtest (cardauthor's gate is tests and a unique name only, cardauthor.py:241). Needs the same optional `hand` regex list as the nudge task. `sampo exam --from-repo PATH` already exists for the foreign-repo transfer check.
> CONTEXT: tier S
> DONE-WHEN: `sampo backtest --card py-callers --json` returns fires, sessions and result_bytes from replayed sessions, and a card with no `hand` list answers with a clear refusal :: python3 plugin/tests/run.py test_backtest -k calling_card
## Interpretation
Reading 1 (chosen): in backtest.cmd_backtest (backtest.py:8) the --card branch (backtest.py:23-26) first tries the stack library (lib.cards(), unchanged, so test_json_keys_for_card at test_backtest.py:35 stays green), then callcards.cards(root)[0][NAME]; a calling card with a non-empty 'hand' list of regexes (the optional card.json field T-5604 adds; callcards._load passes unknown keys through, callcards.py:199, so this task reads card.get('hand') itself) fires on every replayed call whose text matches any pattern. Output adds result_bytes (sum of len(e['result']) over the fired calls) and tokens_saved_est (result_bytes // 4) to the existing {fires, sessions, errored, calls, scanned_sessions}, and the text says 'reading B bytes (about T tokens)'. A calling card with no hand list is refused with a UsageError naming the field ('card NAME has no hand patterns: add "hand": [regex, ...] to its card.json'); a name in neither shelf keeps today's refusal, now naming both lists. replay.events (replay.py:55) gets a 'tool' key (b.get('name'), additive; backtest is its only consumer) so a Bash-shaped hand pattern never fires on a Read of the same words. Reading 2 (ruled out): mining repeated tool-name runs (cardmine._tool_sequences, cardmine.py:219), which cannot tell which command ran, and a git-history or admission backtest (a later task).
## Assumptions (confidence)
## Acceptance criteria
- [x] 'sampo backtest --card NAME --json' for a calling card with a hand list returns fires, sessions and result_bytes from replayed sessions, a card with no hand list is refused naming the field, and a Read event of the same words does not fire it — verify with `python3 plugin/tests/run.py test_backtest -k calling_card`
## Non-goals
No hand matcher in hooks (T-5604), no loader validation of hand (T-5604), no change to the stack-card path, no admission gate or git-history backtest, no write anywhere (backtest stays read-only).
## Approach (options → choice → why)
Options. 1) extend the --card branch as above, with events carrying the tool name. Fails if: a stack card named like a calling card changes behaviour (stack wins; test), a hand pattern fires on a non-Bash tool (test with a Read event), or result_bytes counts a call that did not match. 2) a new verb 'sampo card backtest NAME'. Fails if: it duplicates backtest's log reading and flags; two commands to learn. 3) use what exists: --rule REGEX with the card's example commands typed by hand. Fails if: it returns fires but no result bytes, and the lead types the regex each time. 4) do less: fires only, no bytes. Fails if: the saving, the reason a card is kept (tokens the hand path read), stays unmeasured. Choice 1 (85%): about 25 lines in backtest.py plus one key in replay.py; the test builds a temp card with a hand list in a SAMPO_CALLCARDS folder (docs/map/files-1.md names that env) and a session log like test_backtest.py's write() helper. The DONE-WHEN's py-callers run needs T-5604's hand field on the shipped card; until it lands the builder proves the same behaviour on the fixture card and reports the py-callers refusal text as the proof of the no-hand path.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/callcards.py, plugin/tests/test_callcards.py, plugin/native/DECISIONS.json, plugin/tests/test_native_decisions.py, plugin/lib/sampo/hooks.py; past FIXes T-3707.
## Execution prompt
## Steps
1. [x] RED first in plugin/tests/test_backtest.py: calling_card tests (fixture card with hand via SAMPO_CALLCARDS, fires and result_bytes, no-hand refusal, Read event ignored, stack card path unchanged)
2. [x] replay.py:72 adds the 'tool' key; backtest.py --card branch tries the stack library then callcards.cards; adds result_bytes and tokens_saved_est to the JSON and text
## Resume here
<!-- auto -->
- 2026-11-22T06:46:52Z step 1/2: RED first in plugin/tests/test_backtest.py: calling_card tests (fixture card with hand via SAMPO_CALLCARDS, fires and result_bytes, no-hand refusal, Read event ignored, stack card path unchanged)
- git: worktree-agent-a29b0873f4bba8010; 0 uncommitted
## Docs impact
docs/map/ops-3.md (the Backtest line), the --card help text in cli.py
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_backtest -k calling_card` → ✗ exit 1 · Ran 5 tests in 9.5s (1 jobs, 16 at a time; slowest: Backtest 1s; cpu 4.9 s) / FAILED (1 classes: test_backtest.Backtest) [ran] [tree dfee2dcad6e7] [world c30dcdb9a4] (2026-11-22T06:32:33Z)
- (step 1) `python3 plugin/tests/run.py test_backtest -k calling_card` → ✗ exit 1 · Ran 5 tests in 5.2s (1 jobs, 16 at a time; slowest: Backtest 1s; cpu 1.5 s) / FAILED (1 classes: test_backtest.Backtest) [ran] [tree dfee2dcad6e7] [world c30dcdb9a4] (2026-11-22T06:32:47Z)
- (ac 1) `python3 plugin/tests/run.py test_backtest -k calling_card` → ✗ exit 1 · Ran 5 tests in 5.9s (1 jobs, 16 at a time; slowest: Backtest 1s; cpu 1.7 s) / FAILED (1 classes: test_backtest.Backtest) [ran] [tree 9354dfca43f6] [world c30dcdb9a4] (2026-11-22T06:33:18Z)
- (ac 1) `python3 plugin/tests/run.py test_backtest -k calling_card` → exit 0 · Ran 5 tests in 12.5s (1 jobs, 16 at a time; slowest: Backtest 1s; cpu 1.8 s; waited 10 s of 12 s wall for a slot (80%), 10 s summed over jobs) / OK [ran] [tree 54e9dd022bd9] [world c30dcdb9a4] (2026-11-22T06:34:06Z)
- (step 2) `python3 plugin/tests/run.py test_backtest -k calling_card` → exit 0 · Ran 5 tests in 12.5s (1 jobs, 16 at a time; slowest: Backtest 1s; cpu 1.8 s; waited 10 s of 12 s wall for a slot (80%), 10 s summed over jobs) / OK [ran] [tree 54e9dd022bd9] [world c30dcdb9a4] (2026-11-22T06:34:06Z)
- (step 2) `python3 plugin/tests/run.py test_backtest -k calling_card` → exit 0 · Ran 5 tests in 4.4s (1 jobs, 16 at a time; slowest: Backtest 1s; cpu 1.8 s) / OK [ran] [tree 7f38e4b8763b] [world c30dcdb9a4] (2026-11-22T06:34:49Z)
- (ac 1) `python3 plugin/tests/run.py test_backtest -k calling_card` → exit 0 · Ran 5 tests in 4.7s (1 jobs, 16 at a time; slowest: Backtest 1s; cpu 1.8 s) / OK [ran] [tree 8d777e2ce227] [world c30dcdb9a4] (2026-11-22T06:40:44Z)
- (ac 1) `python3 plugin/tests/run.py test_backtest -k calling_card` → exit 0 · Ran 5 tests in 14.5s (1 jobs, 16 at a time; slowest: Backtest 1s; cpu 1.8 s; waited 11 s of 14 s wall for a slot (78%), 11 s summed over jobs) / OK [ran] [tree 8d777e2ce227] [world c30dcdb9a4] (2026-11-22T06:41:03Z)
- (step 2) `python3 plugin/tests/run.py test_backtest -k calling_card` → ✗ exit 1 · Ran 8 tests in 5.6s (1 jobs, 16 at a time; slowest: Backtest 1s; cpu 2.0 s) / FAILED (1 classes: test_backtest.Backtest) [ran] [tree d3c1a92d9122] [world c30dcdb9a4] (2026-11-22T06:48:29Z)
- (step 2) `python3 plugin/tests/run.py test_backtest -k calling_card` → ✗ exit 1 · Ran 8 tests in 10.6s (1 jobs, 16 at a time; slowest: Backtest 2s; cpu 2.2 s; waited 6 s of 11 s wall for a slot (53%), 6 s summed over jobs) / FAILED (1 classes: test_backtest.Backtest) [ran] [tree 25adbea87e0a] [world c30dcdb9a4] (2026-11-22T06:49:07Z)
- (step 2) `python3 plugin/tests/run.py test_backtest -k calling_card` → exit 0 · Ran 8 tests in 17.0s (1 jobs, 16 at a time; slowest: Backtest 2s; cpu 2.2 s; waited 14 s of 17 s wall for a slot (84%), 14 s summed over jobs) / OK [ran] [tree 83fd8ef49ff4] [world c30dcdb9a4] (2026-11-22T06:49:36Z)
- (step 2) `python3 plugin/tests/run.py test_backtest` → exit 0 · Ran 13 tests in 31.6s (1 jobs, 16 at a time; slowest: Backtest 2s; cpu 9.4 s; waited 20 s of 32 s wall for a slot (64%), 20 s summed over jobs) / OK [ran] [tree 83fd8ef49ff4] [world c30dcdb9a4] (2026-11-22T06:50:11Z)
- (step 2) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 103 tests in 62.0s (29 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 8s, DocsProof 3s, Site 2s; cpu 31.4 s; waited 48 s of 62 s wall for a slot (77%), 283 s summed over jobs); 20 more green in the cache; joined 1 (1 tests green in a run beside this one) / OK [ran] [tree 7c1e137630d6] [world c30dcdb9a4] (2026-11-22T06:51:20Z)
- (step 2) `python3 plugin/tests/run.py test_replay` → exit 0 · Ran 12 tests in 63.3s (5 jobs, 16 at a time; slowest: Replay 3s, Replay 0s, GuardCases 0s; cpu 13.1 s; waited 45 s of 63 s wall for a slot (71%), 106 s summed over jobs) / OK [ran] [tree 7c1e137630d6] [world c30dcdb9a4] (2026-11-22T06:52:37Z)
- (audit intent) `re-read criteria against round-1 fix 3728d9730` → backtest --card counts fires, sessions, result bytes from replayed Bash commands [tree 7c1e137630d6] (2026-11-22T06:53:11Z)
- (audit adversary) `checked description-match and size findings` → command field only, 2000-char cut; regex time unbounded is the residual, bounded by T-5604 load checks [tree 7c1e137630d6] (2026-11-22T06:53:12Z)
- (audit edge) `walked the new tests` → Read of same words ignored; UTF-8 bytes; no-hand card refused naming the field [tree 7c1e137630d6] (2026-11-22T06:53:12Z)
- (audit operator) `read refusal text` → names the missing hand field and the fix [tree 7c1e137630d6] (2026-11-22T06:53:12Z)
- (audit maintainer) `read _hand` → marked as stopgap until T-5604's hand_patterns; reconcile captured [tree 7c1e137630d6] (2026-11-22T06:53:12Z)
- (ac 1) `python3 plugin/tests/run.py test_backtest -k calling_card` → exit 0 · Ran 8 tests in 4.0s (1 jobs, 16 at a time; slowest: Backtest 2s; cpu 2.2 s) / OK [ran] [tree a01eaf4972e2] [world c30dcdb9a4] (2026-11-22T11:52:48Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3728d9730)` → as recorded before the merge, after lane tip 3728d9730 [tree a01eaf4972e2] (2026-11-22T11:52:48Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3728d9730)` → as recorded before the merge, after lane tip 3728d9730 [tree a01eaf4972e2] (2026-11-22T11:52:48Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3728d9730)` → as recorded before the merge, after lane tip 3728d9730 [tree a01eaf4972e2] (2026-11-22T11:52:48Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3728d9730)` → as recorded before the merge, after lane tip 3728d9730 [tree a01eaf4972e2] (2026-11-22T11:52:48Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3728d9730)` → as recorded before the merge, after lane tip 3728d9730 [tree a01eaf4972e2] (2026-11-22T11:52:48Z)
## Log
- 2026-11-22T06:07:16Z created
- 2026-11-22T06:28:20Z planned: it has criteria and steps
- 2026-11-22T06:28:26Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5612.builder.md
- 2026-11-22T06:30:45Z focused
- 2026-11-22T06:30:45Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-22T06:41:40Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T06:53:03Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T08:00:21Z merged worktree-agent-a29b0873f4bba8010 in merge train
- 2026-11-22T11:52:59Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T11:53:06Z done
- 2026-11-22T11:53:06Z land: close commit pending
- 2026-11-22T11:53:15Z committed 4dc5ecb0e (1 file)
- 2026-11-22T11:53:17Z land: close committed
- 2026-11-22T11:53:17Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a29b0873f4bba8010
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5604 [FEATURE M, active, 3 steps] A PostToolUse note names the fitting tool the first time a session hand-runs what a card…
- T-5608 [FEATURE M, active, 2 steps] `sampo card help NAME` prints the card's call line from its card.json schema (keys,…
- T-5603 [FEATURE M, active, 3 steps] `sampo mcp` serves card_find and card_call (read cards only) so a Claude Code session…
- decision 2026-11-22: T-5565: every grounded brainstorm idea is built, with no checklist page; the slate is ordered by how much each cuts the lead's own tokens and contex…
## Close fields
CHANGELOG: `sampo backtest --card NAME` accepts a calling card with a "hand" list of regexes and reports how many by-hand Bash runs it would have replaced in the recorded sessions, with the result bytes and tokens (bytes // 4) those runs read (T-5612).
TITLE: sampo backtest --card counts a calling card's hand runs and the result bytes they read (T-5612)
LESSON: a measurement that picks a tool must read the tool's name, not its words: a hand pattern over a Read of the same text counts a run that never happened.
NUMBERS: none: a new counter; no before value exists to compare against
DOCS: docs/map/ops-3.md (the Backtest line), the --card help text in cli.py
## Measurements
none: a new counter; no before value exists to compare against
## Lessons
- a measurement that picks a tool must read the tool's name, not its words: a hand pattern over a Read of the same text counts a run that never happened.
## Plan gaps
- failed first: step 1 RED first in plugin/tests/test_backtest.py: calling_card tests (fixture card with hand via SAMPO_CA…
## Files touched
- plugin/tests/test_backtest.py
- plugin/lib/sampo/replay.py
- plugin/lib/sampo/backtest.py
- .fm-scratch/cards/py-callers/card.json
- .fm-scratch/cards/py-callers/gen.py
- .fm-scratch/cards/py-callers/check.py
- plugin/lib/sampo/cli.py
- docs/map/ops-3.md
