---
id: T-5604
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/callcards.py, plugin/lib/sampo/backtest.py, plugin/cards/, plugin/tests/test_callcards.py, plugin/tests/test_hooks.py, CHANGELOG.md, MASTER.md, docs/map/, plugin/tests/test_backtest.py]
depends_on: []
source: user
created: 2026-11-22T06:07:16Z
updated: 2026-12-03T08:28:54Z
builder_model: sonnet
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-22T06:30:37Z
plan0_scope: []
review_tree: a789518b3e15
pilot_for: tip:d41666229a82c0ce61e41b0940193a2530231ba8
plan_verify: [sampo --help]
base: f2316e74e707a5b440ff9ad31ccef8b22541d0d0
base_tree: dedbe3b3a4b04bed04ccf1bd25184429c942b06e
ptier: normal
ptier_why: claimed M; 8 files; 291 changed lines; no linked test for plugin/cards/failing-frame/card.json, plugin/cards/locate-function/card.json, plugin/cards/py-callers/card.json, 3 left out
verified: strong
pilot_tip: 9d31c8469ba668dbc318f3bd2b4b0c332fde85b3
pilot_code: b7b3e25f864d
pilot_ok: [edge:9d31c8469ba668dbc318f3bd2b4b0c332fde85b3, operator:9d31c8469ba668dbc318f3bd2b4b0c332fde85b3, maintainer:9d31c8469ba668dbc318f3bd2b4b0c332fde85b3]
pilot_outcome: exception
pilot_reason: not awaiting a merge (still running, parked, or its last merge failed)
parked_tip: d41666229a82c0ce61e41b0940193a2530231ba8
parked_for: T-9485
lane_branch: worktree-agent-aab9886bf215fbd91
verify_gaps: []
deferred_to: T-9581
deferred_tree: 11e4ea79898f
pilot_inputs: df41a01de39bd2a9d21e10dac916d5a50663a3a694ee5f105528fca37d77320e
pilot_done_for: tip:d41666229a82c0ce61e41b0940193a2530231ba8
pilot_done_tip: d41666229a82c0ce61e41b0940193a2530231ba8
pilot_done_at: 2026-12-01T17:57:26Z
pilot_exc_tip: d41666229a82c0ce61e41b0940193a2530231ba8
pilot_exc_tries: 1
pilot_exc_code: c6d3dc977504
pilot_exc_at: 2026-12-01T17:57:26Z
dead_ask_said: 9d31c8469ba668dbc318f3bd2b4b0c332fde85b3
run_kept: ~/.claude/foreman/.claude/worktrees/agent-aab9886bf215fbd91
---
# A PostToolUse note names the fitting tool the first time a session hand-runs what a card…
## Raw request
> FEATURE: a PostToolUse note names the fitting tool the first time a session hand-runs what a card replaces (a multi-call grep for callers, a whole-doc Read to list headings), once per card per session, one line
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: hooks.py already does this for two other things: _by_hand_note (hooks.py:2777, macros, called at :5116) and _big_read_note (hooks.py:2940, "sampo outline PATH", called at :5144), both once per session via _first_time; hooks.py has no callcards import, so no card is ever named to the lead. Cards carry nothing to match on: card.json holds name, kind, read, purpose, examples, inputs, files (plugin/cards/py-callers/card.json), so add an optional `hand` list of regexes over the command text (the same list the backtest and receipt tasks read). py-outline duplicates `sampo outline` and py-callers overlaps `sampo sym`: name the instrument when one exists, the card otherwise. Ledger rows show py-callers at 21 to 23 s on this repo (two rows) against 0.7 s for py-outline and under 1 s for grep, so nudge only for hand paths of 3 or more calls or large output, and keep each note to 40 words.
> CONTEXT: tier M
> DONE-WHEN: a Bash call matching a card's `hand` pattern returns one additionalContext line naming `sampo card call NAME`, once per session per card, and a call matching none returns nothing :: python3 plugin/tests/run.py test_hooks -k card_hand
## Interpretation
Reading 1 (chosen): a card.json may carry an optional 'hand' list of regexes over a Bash command's text (validated in callcards._load, callcards.py:182, beside the files/creates/examples _strings check at :196, and compiled once), plus an optional 'instead' string naming the zero-token instrument when one exists (py-outline: 'sampo outline PATH', py-callers: 'sampo sym PATH:NAME'). A new hook function beside _by_hand_note (hooks.py:2777) runs in the PostToolUse Bash branch (hooks.py:5114-5119), matches the command against the hand lists, and when one matches and _first_time(sid, 'card-NAME') (hooks.py:2764) is true appends one note of at most 40 words naming 'sampo card call NAME' (or the instead line). Only the shipped code cards py-callers, py-outline, failing-frame and locate-function get a hand list. Reading 2 (ruled out): matching the lead's Grep and Read tools too, or detecting 'a multi-call' sequence across calls by state file (the lastbash file at hooks.py:2784 holds verb words only). One matched command is the trigger; the 3-call rule in the request is met by choosing hand patterns that only a whole-tree search or a whole-file heading dump matches, not by counting calls.
## Assumptions (confidence)
## Acceptance criteria
- [x] a Bash call matching a card's hand pattern returns one additionalContext line naming sampo card call NAME, once per session per card, and a call matching none (git status, ls) returns nothing — verify with `python3 plugin/tests/run.py test_hooks -k card_hand`
- [x] a card.json with a hand entry that is not a list of compilable regexes is refused by the loader naming the key, and the shipped py-callers card.json still loads — verify with `python3 plugin/tests/run.py test_callcards -k card_hand`
## Non-goals
No PreToolUse blocking, no counting of calls across turns, no Grep or Read tool matching, no change to the 36 machine-local file-fact cards, no ledger or receipt (T-5612 and T-5613 read the same hand list later).
## Approach (options → choice → why)
Options. 1) 'hand' regex list in card.json, matched in a new hooks.py function that imports callcards lazily and only when the command passes a cheap prefilter (a grep, rg, sed, cat or find word), so the 74-card deck is not read on every Bash call. Fails if: the hook adds measurable time to a non-matching Bash call (hooks run as a fresh process per call), or a hand regex matches an unrelated command (the test asserts a plain 'git status' and 'ls' return nothing). 2) a table of command shapes hard-coded in hooks.py. Fails if: a card authored later (state/callcards/cards) can never be named, and the shapes drift from the cards. 3) use what exists: extend macros.by_hand (macros.py:131) to also match card names. Fails if: it matches sampo verb words (macros.calls), not grep or Read shapes, so py-callers hand paths never match. 4) do less: name only py-callers and nothing else, in the one session-start line. Fails if: no matching call triggers it, so a session that greps for callers by hand gets no note at the moment of the waste. Choice 1 (82%): the only option that fires at the call, generalises to authored cards, and reuses _first_time and the PostToolUse note slot; the cost risk is bounded by the prefilter and by notes of 40 words once per card per session.
## Risks and rollback
Blast radius (sampo graph blast): unknown, no co-change history for .sampo/README.md.
## Execution prompt
## Steps
1. [x] RED first: test_hooks card_hand tests (match once, second call silent, non-match silent, note at most 40 words) and test_callcards card_hand loader test
2. [x] callcards._load (callcards.py:182): accept optional hand (list of regex strings, compile-checked) and instead (string); add hand to py-callers, py-outline, failing-frame and locate-function card.json under plugin/cards
3. [x] hooks.py: _card_hand_note(pl) beside _by_hand_note (hooks.py:2777), prefilter first, once-per-session key 'callcard-NAME' (NOT 'card-NAME': hooks.py:2692 already uses 'card-'+stack card name via _first_time, so the two would swallow each other), call it in the PostToolUse Bash branch (hooks.py:5114) joined into the same note
## Resume here
<!-- auto -->
- 2026-12-01T16:15:52Z steps 3/3 done
- git: worktree-agent-aab9886bf215fbd91; 10 uncommitted: CHANGELOG.md, plugin/cards/failing-frame/card.json, plugin/cards/locate-function/card.json, plugin/cards/py-callers/card.json, plugin/cards/py-outline/card.json, plugin/lib/sampo/backtest.py, plugin/lib/sampo/callcards.py, plugin/lib/sampo/hooks.py, plugin/tests/test_callcards.py, plugin/tests/test_hooks.py
- touched since last checkpoint: plugin/lib/sampo/callcards.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/backtest.py
## Docs impact
none: no doc names the hand field yet; test_callcards pins its validation
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_hooks -k card_hand` → ✗ exit 1 · Ran 2 tests in 22.7s (1 jobs, 16 at a time; slowest: CardHand 0s; cpu 4.4 s; waited 17 s of 23 s wall for a slot (73%), 17 s summed over jobs) / FAILED (1 classes: test_hooks.CardHand) [ran] [tree 3613a12364a4] [world c30dcdb9a4] (2026-11-22T06:34:39Z)
- (step 1) `python3 plugin/tests/run.py test_callcards -k card_hand` → ✗ exit 1 · Ran 1 tests in 5.6s (1 jobs, 16 at a time; slowest: CardHand 0s; cpu 1.1 s) / FAILED (1 classes: test_callcards.CardHand) [ran] [tree 3613a12364a4] [world c30dcdb9a4] (2026-11-22T06:34:50Z)
- (step 2) `python3 plugin/tests/run.py test_callcards -k card_hand` → exit 0 · Ran 1 tests in 3.4s (1 jobs, 16 at a time; slowest: CardHand 0s; cpu 1.1 s) / OK [ran] [tree bfc33809af3e] [world c30dcdb9a4] (2026-11-22T06:35:37Z)
- (step 3) `python3 plugin/tests/run.py test_hooks -k card_hand` → ✗ exit 1 · Ran 2 tests in 7.8s (1 jobs, 16 at a time; slowest: CardHand 0s; cpu 1.3 s; waited 5 s of 8 s wall for a slot (66%), 5 s summed over jobs) / FAILED (1 classes: test_hooks.CardHand) [ran] [tree 9433bc84e15f] [world c30dcdb9a4] (2026-11-22T06:36:04Z)
- (step 3) `python3 plugin/tests/run.py test_hooks -k card_hand` → exit 0 · Ran 2 tests in 3.4s (1 jobs, 16 at a time; slowest: CardHand 1s; cpu 1.3 s) / OK [ran] [tree 65b39931f62b] [world c30dcdb9a4] (2026-11-22T06:36:16Z)
- (step 4) `python3 plugin/tests/run.py test_hooks -k card_hand` → ✗ exit 1 · Ran 3 tests in 3.8s (1 jobs, 16 at a time; slowest: CardHand 0s; cpu 1.4 s) / FAILED (1 classes: test_hooks.CardHand) [ran] [tree dbc3dc8eafa7] [world c30dcdb9a4] (2026-11-22T06:37:36Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k card_hand` → exit 0 · Ran 3 tests in 3.4s (1 jobs, 16 at a time; slowest: CardHand 1s; cpu 1.2 s) / OK [ran] [tree 50edb606b0d1] [world c30dcdb9a4] (2026-11-22T06:37:48Z)
- (step 5) `python3 plugin/tests/run.py test_hooks -k card_hand` → exit 0 · Ran 3 tests in 6.6s (1 jobs, 16 at a time; slowest: CardHand 0s; cpu 1.2 s) / OK [ran] [tree 50edb606b0d1] [world c30dcdb9a4] (2026-11-22T06:38:03Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k card_hand` → exit 0 · Ran 3 tests in 3.7s (1 jobs, 16 at a time; slowest: CardHand 0s; cpu 1.2 s) / OK [ran] [tree 50edb606b0d1] [world c30dcdb9a4] (2026-11-22T06:38:12Z)
- (ac 2) `python3 plugin/tests/run.py test_callcards -k card_hand` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: CardHand 0s; cpu 1.1 s) / OK [ran] [tree 50edb606b0d1] [world c30dcdb9a4] (2026-11-22T06:38:16Z)
- (step 6) `python3 plugin/tests/run.py test_callcards -k card_hand` → ✗ exit 1 · Ran 2 tests in 1.9s (1 jobs, 16 at a time; slowest: CardHand 0s; cpu 1.2 s) / FAILED (1 classes: test_callcards.CardHand) [ran] [tree a279219c5131] [world c30dcdb9a4] (2026-11-22T06:48:15Z)
- (step 7) `python3 plugin/tests/run.py test_hooks -k card_hand` → ✗ exit 1 · Ran 6 tests in 3.1s (1 jobs, 16 at a time; slowest: CardHand 1s; cpu 1.4 s) / FAILED (1 classes: test_hooks.CardHand) [ran] [tree a279219c5131] [world c30dcdb9a4] (2026-11-22T06:48:21Z)
- (step 8) `python3 plugin/tests/run.py test_callcards -k card_hand` → exit 0 · Ran 2 tests in 1.9s (1 jobs, 16 at a time; slowest: CardHand 0s; cpu 1.2 s) / OK [ran] [tree 7fc1b1a52aec] [world c30dcdb9a4] (2026-11-22T06:49:11Z)
- (step 9) `python3 plugin/tests/run.py test_hooks -k card_hand` → exit 0 · Ran 6 tests in 5.9s (1 jobs, 16 at a time; slowest: CardHand 1s; cpu 1.3 s) / OK [ran] [tree 7fc1b1a52aec] [world c30dcdb9a4] (2026-11-22T06:49:19Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k card_hand` → exit 0 · Ran 6 tests in 3.0s (1 jobs, 16 at a time; slowest: CardHand 1s; cpu 1.3 s) / OK [ran] [tree 7fc1b1a52aec] [world c30dcdb9a4] (2026-11-22T06:49:29Z)
- (ac 2) `python3 plugin/tests/run.py test_callcards -k card_hand` → exit 0 · Ran 2 tests in 2.5s (1 jobs, 16 at a time; slowest: CardHand 0s; cpu 1.1 s) / OK [ran] [tree 7fc1b1a52aec] [world c30dcdb9a4] (2026-11-22T06:49:33Z)
- (audit intent) `re-read the brief's criteria against the round-1 fix diff` → card hand note fires on the shipped patterns [tree 7fc1b1a52aec] (2026-11-22T06:52:15Z)
- (audit adversary) `checked the reviewer's HIGH/MED findings against the fix commit` → nested repeats refused at load; 2000-char match bound [tree 7fc1b1a52aec] (2026-11-22T06:52:16Z)
- (audit edge) `walked the new tests for empty, oversized and escape inputs` → 8 patterns x 200 chars cap; near-miss 0.6 ms measured [tree 7fc1b1a52aec] (2026-11-22T06:52:16Z)
- (audit operator) `read the user-visible notes and refusals the change prints` → plain-text note, 300 char / 40 word line [tree 7fc1b1a52aec] (2026-11-22T06:52:16Z)
- (audit maintainer) `read the touched functions for clarity and shared helpers` → first-match rationale in docstring; residual (a|a)* noted [tree 7fc1b1a52aec] (2026-11-22T06:52:16Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k card_hand` → exit 0 · Ran 6 tests in 2.8s (1 jobs, 16 at a time; slowest: CardHand 1s; cpu 1.4 s) / OK [ran] [tree 279285dd8590] [world c30dcdb9a4] (2026-11-22T08:54:32Z)
- (ac 2) `python3 plugin/tests/run.py test_callcards -k card_hand` → exit 0 · Ran 2 tests in 2.2s (1 jobs, 16 at a time; slowest: CardHand 0s; cpu 1.2 s) / OK [ran] [tree 279285dd8590] [world c30dcdb9a4] (2026-11-22T08:54:35Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k card_hand` → exit 0 · Ran 6 tests in 4.0s (1 jobs, 16 at a time; slowest: CardHand 1s; cpu 1.4 s) / OK [ran] [tree 279285dd8590] [world c30dcdb9a4] (2026-11-22T08:54:49Z)
- (audit intent) `lead re-read of the recovery merge 685118d29 and both criteria runs` → a hand-run search a card replaces names its card once per session; nav and hand notes both kept in the join [tree 279285dd8590] (2026-11-22T08:57:25Z)
- (audit adversary) `read the pattern loader limits in callcards.hand_patterns` → nested repeats refused, 8 patterns x 200 chars cap, match reads at most 2000 chars; (a|a)* noted as residual, data is repo-owned card.json [tree 279285dd8590] (2026-11-22T08:57:26Z)
- (audit edge) `builder ran test_hooks -k card_hand (6) and test_callcards (138)` → silent second call, silent non-match, 40-word cap, malformed hand list refused naming the key [tree 279285dd8590] (2026-11-22T08:57:27Z)
- (audit operator) `prefilter measured` → near-miss Bash call costs 0.6 ms, so no visible hook slowdown [tree 279285dd8590] (2026-11-22T08:57:27Z)
- (audit maintainer) `conflict resolution read in hooks.py and test_callcards.py` → both sides kept; one list join, no duplicated classes [tree 279285dd8590] (2026-11-22T08:57:27Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k card_hand` → exit 0 · Ran 6 tests in 1.6s (1 jobs, 16 at a time; slowest: CardHand 0s; cpu 1.4 s) / OK [ran] [tree bc7264a49d96] [world c30dcdb9a4] (2026-11-27T08:25:00Z)
- (ac 2) `python3 plugin/tests/run.py test_callcards -k card_hand` → exit 0 · Ran 2 tests in 1.3s (1 jobs, 16 at a time; slowest: CardHand 0s; cpu 1.1 s) / OK [ran] [tree bc7264a49d96] [world c30dcdb9a4] (2026-11-27T08:25:02Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k card_hand` → exit 0 · Ran 6 tests in 1.5s (1 jobs, 16 at a time; slowest: CardHand 0s; cpu 1.3 s) / OK [ran] [tree bc7264a49d96] [world c30dcdb9a4] (2026-11-27T08:25:05Z)
- (step 2) `python3 plugin/tests/run.py test_callcards -k card_hand` → exit 0 · Ran 2 tests in 1.5s (1 jobs, 16 at a time; slowest: CardHand 0s; cpu 1.2 s) / OK [ran] [tree bc7264a49d96] [world c30dcdb9a4] (2026-11-27T08:25:30Z)
- (step 3) `python3 plugin/tests/run.py test_hooks -k card_hand` → exit 0 · Ran 6 tests in 1.7s (1 jobs, 16 at a time; slowest: CardHand 0s; cpu 1.4 s) / OK [ran] [tree bc7264a49d96] [world c30dcdb9a4] (2026-11-27T08:25:33Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k card_hand` → exit 0 · Ran 6 tests in 2.1s (1 jobs, 16 at a time; slowest: CardHand 1s; cpu 1.6 s) / OK [ran] [tree 8c690b39942b] [world c30dcdb9a4] (2026-11-27T08:32:17Z)
- (ac 2) `python3 plugin/tests/run.py test_callcards -k card_hand` → exit 0 · Ran 3 tests in 1.8s (1 jobs, 16 at a time; slowest: CardHand 0s; cpu 1.4 s) / OK [ran] [tree 8c690b39942b] [world c30dcdb9a4] (2026-11-27T08:32:20Z)
- (step 2) `python3 plugin/tests/run.py test_callcards` → exit 0 · Ran 0 tests in 5.6s (0 jobs, 16 at a time; slowest: ; cpu 5.1 s); 189 more green in the cache / OK [ran] [tree 8c690b39942b] [world c30dcdb9a4] (2026-11-27T08:32:27Z)
- (step 3) `python3 plugin/tests/run.py test_hooks -k card_hand` → exit 0 · Ran 6 tests in 1.8s (1 jobs, 16 at a time; slowest: CardHand 1s; cpu 1.5 s) / OK [ran] [tree 8c690b39942b] [world c30dcdb9a4] (2026-11-27T08:32:29Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k card_hand` → exit 0 · Ran 6 tests in 1.9s (1 jobs, 16 at a time; slowest: CardHand 1s; cpu 1.6 s) / OK [ran] [tree 8c690b39942b] [world c30dcdb9a4] (2026-11-27T08:32:32Z)
- (audit intent) `sampo:fm-reviewer intent lens` → first-match firing is the brief's chosen reading (DONE-WHEN: one line on a matching call); instead names the zero-token instrument by design; no change [tree 8c690b39942b] (2026-11-27T08:32:36Z)
- (audit adversary) `sampo:fm-reviewer adversary lens + reproduction` → (a|a)* hung >60 s: now refused as a repeat over an alternation; three .* runs refused (max 2); negated classes still allowed; tests pin both [tree 8c690b39942b] (2026-11-27T08:32:36Z)
- (audit edge) `sampo:fm-reviewer edge lens` → instead over 20 words refused at load so the 40-word note line always fits; test pins it [tree 8c690b39942b] (2026-11-27T08:32:37Z)
- (audit operator) `sampo:fm-reviewer operator lens + timing` → cold card deck read ~40 ms over bare CLI start (3 runs: 449 ms vs 336 ms), only on Bash calls with a hand verb; warm test keeps <50 ms; no change [tree 8c690b39942b] (2026-11-27T08:32:38Z)
- (audit maintainer) `sampo:fm-reviewer maintainer lens` → orphaned comment under _HAND_VERB rewritten; the verb gate's test is named right; no further change [tree 8c690b39942b] (2026-11-27T08:32:38Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k card_hand` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T08:32:32Z [ran] [tree 8c690b39942b] [world c30dcdb9a4] (2026-11-27T08:32:57Z)
- (ac 2) `python3 plugin/tests/run.py test_callcards -k card_hand` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T08:32:20Z [ran] [tree 8c690b39942b] [world c30dcdb9a4] (2026-11-27T08:32:57Z)
- (audit intent) `sampo:fm-reviewer five lenses; fixes for the ReDoS repeat-over-alternation, three .* runs, and the instead word cap; full test_callcards green (189), card_hand green in test_hooks` → first match is the brief's reading; no change [tree 8c690b39942b] (2026-11-27T08:32:57Z)
- (audit adversary) `sampo:fm-reviewer five lenses; fixes for the ReDoS repeat-over-alternation, three .* runs, and the instead word cap; full test_callcards green (189), card_hand green in test_hooks` → (a|a)* hung >60 s, now refused; three .* runs refused [tree 8c690b39942b] (2026-11-27T08:32:57Z)
- (audit edge) `sampo:fm-reviewer five lenses; fixes for the ReDoS repeat-over-alternation, three .* runs, and the instead word cap; full test_callcards green (189), card_hand green in test_hooks` → instead over 20 words refused at load [tree 8c690b39942b] (2026-11-27T08:32:57Z)
- (audit operator) `sampo:fm-reviewer five lenses; fixes for the ReDoS repeat-over-alternation, three .* runs, and the instead word cap; full test_callcards green (189), card_hand green in test_hooks` → cold deck read ~40 ms on hand-verb Bash calls only; no change [tree 8c690b39942b] (2026-11-27T08:32:57Z)
- (audit maintainer) `sampo:fm-reviewer five lenses; fixes for the ReDoS repeat-over-alternation, three .* runs, and the instead word cap; full test_callcards green (189), card_hand green in test_hooks` → orphaned comment rewritten [tree 8c690b39942b] (2026-11-27T08:32:57Z)
- (audit intent) `sampo:fm-reviewer five lenses; fixes for the ReDoS repeat-over-alternation, three .* runs, and the instead word cap; full test_callcards green (189), card_hand green in test_hooks` → first match is the brief's reading; no change [tree 8c690b39942b] (2026-11-27T08:37:09Z)
- (audit adversary) `sampo:fm-reviewer five lenses; fixes for the ReDoS repeat-over-alternation, three .* runs, and the instead word cap; full test_callcards green (189), card_hand green in test_hooks` → (a|a)* hung >60 s, now refused; three .* runs refused [tree 8c690b39942b] (2026-11-27T08:37:09Z)
- (audit edge) `sampo:fm-reviewer five lenses; fixes for the ReDoS repeat-over-alternation, three .* runs, and the instead word cap; full test_callcards green (189), card_hand green in test_hooks` → instead over 20 words refused at load [tree 8c690b39942b] (2026-11-27T08:37:09Z)
- (audit operator) `sampo:fm-reviewer five lenses; fixes for the ReDoS repeat-over-alternation, three .* runs, and the instead word cap; full test_callcards green (189), card_hand green in test_hooks` → cold deck read ~40 ms on hand-verb Bash calls only; no change [tree 8c690b39942b] (2026-11-27T08:37:09Z)
- (audit maintainer) `sampo:fm-reviewer five lenses; fixes for the ReDoS repeat-over-alternation, three .* runs, and the instead word cap; full test_callcards green (189), card_hand green in test_hooks` → orphaned comment rewritten [tree 8c690b39942b] (2026-11-27T08:37:09Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 1120380a1095] (2026-11-27T08:47:02Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 1120380a1095] (2026-11-27T08:47:18Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree bdb1960863b6] (2026-11-27T08:54:46Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree bdb1960863b6] (2026-11-27T08:54:46Z)
- (ac 2) `python3 plugin/tests/run.py test_callcards -k card_hand` → ✗ exit 1 · Ran 6 tests in 29.8s (1 jobs, 14 at a time; slowest: CardHand 0s; cpu 6.2 s; waited 20 s of 30 s wall for a slot (66%), 20 s summed over jobs) / FAILED (1 classes: test_callcards.CardHand) [ran] [tree 4c224277f129] [world c30dcdb9a4] (2026-12-01T16:16:36Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k card_hand` → ✗ exit 1 · Ran 7 tests in 8.6s (1 jobs, 14 at a time; slowest: CardHand 1s; cpu 1.8 s) / FAILED (1 classes: test_hooks.CardHand) [ran] [tree 4c224277f129] [world c30dcdb9a4] (2026-12-01T16:16:46Z)
- (ac 2) `python3 plugin/tests/run.py test_callcards -k card_hand` → exit 0 · Ran 6 tests in 3.0s (1 jobs, 14 at a time; slowest: CardHand 1s; cpu 1.5 s) / OK [ran] [tree 649dfcd56c07] [world c30dcdb9a4] (2026-12-01T16:17:01Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k card_hand` → ✗ exit 1 · Ran 7 tests in 4.1s (1 jobs, 14 at a time; slowest: CardHand 1s; cpu 1.6 s) / FAILED (1 classes: test_hooks.CardHand) [ran] [tree 649dfcd56c07] [world c30dcdb9a4] (2026-12-01T16:17:07Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k card_hand` → exit 0 · Ran 7 tests in 3.6s (1 jobs, 14 at a time; slowest: CardHand 1s; cpu 2.0 s) / OK [ran] [tree ea2e3f319897] [world c30dcdb9a4] (2026-12-01T16:18:19Z)
- (ac 2) `python3 plugin/tests/run.py test_callcards -k card_hand` → exit 0 · Ran 6 tests in 2.2s (1 jobs, 14 at a time; slowest: CardHand 0s; cpu 1.5 s) / OK [ran] [tree ea2e3f319897] [world c30dcdb9a4] (2026-12-01T16:18:20Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k card_hand` → exit 0 · Ran 7 tests in 2.8s (1 jobs, 14 at a time; slowest: CardHand 1s; cpu 1.7 s) / OK [ran] [tree 6f5bca9e1cdc] [world c30dcdb9a4] (2026-12-01T16:21:25Z)
- (ac 2) `python3 plugin/tests/run.py test_callcards -k card_hand` → exit 0 · Ran 6 tests in 2.6s (1 jobs, 14 at a time; slowest: CardHand 1s; cpu 1.5 s) / OK [ran] [tree 6f5bca9e1cdc] [world c30dcdb9a4] (2026-12-01T16:21:29Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks -k card_hand` → exit 0 · Ran 7 tests in 11.6s (1 jobs, 14 at a time; slowest: CardHand 1s; cpu 1.7 s; waited 9 s of 12 s wall for a slot (79%), 9 s summed over jobs) / OK [ran] [tree 6f5bca9e1cdc2462e7f2389acf54aa70fe2f5672] [world c30dcdb9a4] (2026-12-01T16:22:23Z)
- (ac 2) `python3 plugin/tests/run.py test_callcards -k card_hand` → exit 0 · Ran 6 tests in 19.5s (1 jobs, 14 at a time; slowest: CardHand 0s; cpu 1.5 s; waited 17 s of 20 s wall for a slot (88%), 17 s summed over jobs) / OK [ran] [tree 6f5bca9e1cdc2462e7f2389acf54aa70fe2f5672] [world c30dcdb9a4] (2026-12-01T16:22:23Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 6f5bca9e1cdc] (2026-12-01T16:27:05Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 6f5bca9e1cdc] (2026-12-01T16:27:06Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 11e4ea79898f] (2026-12-01T16:36:40Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 11e4ea79898f] (2026-12-01T16:36:41Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 11e4ea79898f] (2026-12-01T16:36:41Z)
- (audit intent) `fm audit run (findings deferred to T-9581)` → ok [tree 11e4ea79898f] (2026-12-01T16:36:42Z)
- (audit adversary) `fm audit run (findings deferred to T-9581)` → ok [tree 11e4ea79898f] (2026-12-01T16:36:42Z)
- (step 1) `python3 plugin/tests/run.py test_hooks -k card_hand` → exit 0 · Ran 8 tests in 9.0s (1 jobs, 14 at a time; slowest: CardHand 1s; cpu 6.4 s) / OK [ran] [tree f4dc79b127fd] [world c30dcdb9a4] (2026-12-01T17:02:23Z)
- (step 2) `python3 plugin/tests/run.py test_callcards -k card_hand` → ✗ exit 1 · Ran 8 tests in 3.2s (1 jobs, 14 at a time; slowest: CardHand 1s; cpu 1.6 s) / FAILED (1 classes: test_callcards.CardHand) [ran] [tree f4dc79b127fd] [world c30dcdb9a4] (2026-12-01T17:02:28Z)
- (step 2) `python3 plugin/tests/run.py test_callcards -k card_hand` → exit 0 · Ran 8 tests in 3.6s (1 jobs, 14 at a time; slowest: CardHand 1s; cpu 1.7 s) / OK [ran] [tree a789518b3e15] [world c30dcdb9a4] (2026-12-01T17:05:51Z)
- (step 3) `python3 plugin/tests/run.py test_hooks -k card_hand` → exit 0 · Ran 8 tests in 3.5s (1 jobs, 14 at a time; slowest: CardHand 1s; cpu 1.9 s) / OK [ran] [tree 40b767c08204] [world c30dcdb9a4] (2026-12-01T17:19:11Z)
- (step 2) `python3 plugin/tests/run.py test_callcards -k card_hand` → exit 0 · Ran 8 tests in 2.7s (1 jobs, 14 at a time; slowest: CardHand 1s; cpu 1.7 s) / OK [ran] [tree 40b767c08204] [world c30dcdb9a4] (2026-12-01T17:19:15Z)
- (step 1) `python3 plugin/tests/run.py test_backtest` → exit 0 · Ran 14 tests in 18.3s (1 jobs, 14 at a time; slowest: Backtest 3s; cpu 13.8 s) / OK [ran] [tree 40b767c08204] [world c30dcdb9a4] (2026-12-01T17:19:35Z)
## Log
- 2026-11-22T06:07:16Z created
- 2026-11-22T06:12:48Z planned: it has criteria and steps
- 2026-11-22T06:12:52Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5604.builder.md
- 2026-11-22T06:27:41Z step 3 text: hooks.py: _card_hand_note(pl) beside _by_hand_note (hooks.py:2777), prefilter first, _first_time key card-NAME, call it in the PostToolUse Bash branch (hooks.py:5114) joined into the same note → hooks.py: _card_hand_note(pl) beside _by_hand_note (hooks.py:2777), prefilter first, once-per-session key 'callcard-NAME' (NOT 'card-NAME': hooks.py:2692 already uses 'card-'+stack card name via _first_time, so the two would swallow each other), call it in the PostToolUse Bash branch (hooks.py:5114) joined into the same note
- 2026-11-22T06:27:43Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5604.builder.md
- 2026-11-22T06:30:37Z focused
- 2026-11-22T06:30:37Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-22T06:41:24Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T06:51:07Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T08:22:22Z land: parked: conflicts with an earlier lane in the train: plugin/lib/sampo/hooks.py
- 2026-11-22T08:49:59Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a591414377adaf8cd removed, work kept on worktree-agent-a591414377adaf8cd — recovery 1 of 2: merge conflict
- 2026-11-22T08:50:02Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5604.builder.md
- 2026-11-22T08:50:52Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-ab6b35d70d2f97bba: its start point is now this checkout's (was 19f47b5ba); work done in the other is not in this diff
- 2026-11-22T08:50:52Z focused
- 2026-11-22T08:55:06Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T16:05:32Z left out of a merge train: its merge turns the repo-shape classes red (test_fast_equiv.Passthrough)
- 2026-11-22T16:05:35Z land: parked: its merge turns the repo-shape classes red (test_fast_equiv.Passthrough)
- 2026-11-22T18:57:57Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-ab6b35d70d2f97bba removed, work kept on worktree-agent-ab6b35d70d2f97bba — recovery 2 of 2: red after merge
- 2026-11-27T08:17:09Z planning pass: scope .sampo/README.md
- 2026-11-27T08:19:05Z lane: ~/.claude/foreman.lanes/T-5604 on foreman/T-5604
- 2026-11-27T08:19:15Z focused
- 2026-11-27T08:19:29Z focused
- 2026-11-27T08:25:22Z scope: the card.json hand lists and their loader (plugin/cards/*, callcards.py), the hook note (hooks.py), and their tests are the task's own change; scope had only .sampo/README.md from the planning pass
- 2026-11-27T08:32:52Z scope: the card hand lists and their loader (plugin/cards/*, plugin/lib/sampo/callcards.py), the hook note (plugin/lib/sampo/hooks.py), and their tests are this task's own change; the planning pass scoped it to .sampo/README.md only
- 2026-11-27T08:37:03Z scope: the card hand lists and their loader (plugin/cards/*, plugin/lib/sampo/callcards.py), the hook note (plugin/lib/sampo/hooks.py), and their tests are this task's own change; the planning pass scoped it to .sampo/README.md only
- 2026-11-27T08:37:23Z affected tests waived: full gate not runnable by a run worker; the three test_hooks classes that fail here (StartRefusedPlanVerbs, SessionStart leads room, Stop) fail the same way on base 78b719df9 (run in the lane); the tr
- 2026-11-27T08:37:28Z done
- 2026-11-27T08:37:35Z committed 59c818674 (4 files)
- 2026-11-27T08:43:02Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T18:46:41Z blocked: the lane pilot asked for changes (intent, adversary, edge, operator, maintainer after 1 fix round) and nothing took them up; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it; the pilot's findings: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (tip moved during review (lane was at a92ec13dbcef, now a92ec13dbcef (resumed 2 times by the queue runner: no more resumes)
- 2026-12-01T15:55:51Z builder stopped: lane ~/.claude/foreman.lanes/T-5604 removed, work kept on foreman/T-5604
- 2026-12-01T15:56:03Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5604.builder.md
- 2026-12-01T16:12:02Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-aab9886bf215fbd91: its start point is now this checkout's (was 78b719df9); work done in the other is not in this diff
- 2026-12-01T16:12:02Z focused
- 2026-12-01T16:12:23Z focused
- 2026-12-01T16:36:47Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (sampo: refused: T-5604 not accepted, nothing recorded: the close would refuse this lane: edited outside scope [.sampo/README.md]: plugin/lib/sampo/hooks.py, plugin/lib/sampo/callcards.py, plugin/lib/sampo/backtest.py, A
- 2026-12-01T17:02:01Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/callcards.py', 'plugin/lib/sampo/backtest.py', 'plugin/cards/', 'plugin/tests/test_callcards.py', 'plugin/tests/test_hooks.py', 'CHANGELOG.md', 'MASTER.md', 'docs/map/']
- 2026-12-01T17:02:02Z scope widened: planner's scope [.sampo/README.md] was wrong; the brief's own steps name hooks.py, callcards.py, card.json files; backtest.py swaps T-5612's stopgap for the shared hand_patterns as its docstring planned
- 2026-12-01T17:18:52Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/callcards.py', 'plugin/lib/sampo/backtest.py', 'plugin/cards/', 'plugin/tests/test_callcards.py', 'plugin/tests/test_hooks.py', 'CHANGELOG.md', 'MASTER.md', 'docs/map/', 'plugin/tests/test_backtest.py']
- 2026-12-01T17:18:53Z scope: test_backtest.py pins backtest's refused-card message (review finding: folder differs from card name)
- 2026-12-01T17:57:26Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-12-02T11:12:04Z blocked: T-5604 stopped a third time (stalled 15+ min) after 3 recoveries: attempt 1 at 2026-11-22T08:49:59Z (merge conflict); attempt 2 at 2026-11-22T18:57:57Z (red after merge); attempt 3 at 2026-12-01T17:01:03Z (?)
- 2026-12-03T08:16:43Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aab9886bf215fbd91 (branch foreman/T-5604, worktree-agent-aab9886bf215fbd91 kept: not merged)
- 2026-12-03T08:28:54Z unblocked
## Follow-ups captured
- [ ] FEATURE: Time callcards.hand_index on the hook path: past a session's third search every search-verb Bash call re-reads all shipped card.json; cache beside the stamp if over ~10 ms (T-5604 operator lead) (f-5d359b13 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-5607 [FEATURE M, planned, 4 steps] A prompt that names an existing large source file arrives with that file's outline (at…
- T-5612 [FEATURE M, planned, 2 steps] `sampo backtest --card NAME` accepts a calling card and counts, over the recorded…
- T-5611 [FEATURE M, planned, 2 steps] SessionStart and SubagentStart carry one `Cards:` line of at most 300 characters naming…
- decision 2026-11-01: [cites: user steer 2026-11-01: decision on the cold-read rule: keep it, make it reliable (Haiku first, Sonnet decides on FAIL; a FAIL quotes the lin…
## Close fields
CHANGELOG: A hand-run search a card replaces (a multi-file grep for callers, a whole-file cat) now gets one line naming the card instrument, once per card per session (T-5604)
TITLE: Name the card instrument for a hand search once per session (T-5604)
LESSON: Gate a hand-pattern hook on the command's verbs, and check each pattern against the real redirect shapes (2>&1 | grep) before shipping; a class that excludes & misses them.
NUMBERS: none: a behaviour addition covered by its own tests; no timing measured
DOCS: none: no doc names the hand field yet; test_callcards pins its validation
## Measurements
none: a behaviour addition covered by its own tests; no timing measured
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- A regex on a hook path needs its worst case refused at load: a repeat over an alternation, or three .* runs, backtracks for seconds on a 2000-char head
## Files touched
- plugin/cards/failing-frame/card.json
- plugin/cards/locate-function/card.json
- plugin/cards/py-callers/card.json
- plugin/cards/py-outline/card.json
- plugin/lib/sampo/callcards.py
- plugin/lib/sampo/hooks.py
- plugin/tests/test_callcards.py
- plugin/tests/test_hooks.py
