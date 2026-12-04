---
id: T-5605
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:16Z
updated: 2026-11-22T20:30:00Z
builder_model: haiku
base: 91d6c91699e50cc4dc1a9b07e3f2feea4774b8a8
base_tree: 0ab6f6078ba0d104f4f3b22bacfc5291b4bbeabd
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-22T06:31:14Z
plan0_scope: []
review_tree: 6e35131f20a1
builder_returned: 2026-11-22T07:00:02Z
reviewed_tip: 9c7c4f263457a91e9dd15324baeb3a102cc214f4
accepted_at: 1795330992.4
lane_stop: merged 2026-11-22T08:00:21Z
ptier: normal
ptier_why: claimed M; 8 files; 195 changed lines; no linked test for .fm-scratch/hitrate.py, .fm-scratch/hitrate2.py, .fm-scratch/hitrate3.py, 3 left out
verified: strong
unproven: [docs, meaning]
---
# Every builder brief and non-builder subagent start names the top 3 fitting calling cards…
## Raw request
> FEATURE: every builder brief and non-builder subagent start names the top 3 fitting calling cards (name plus 80 characters), so a builder calls a card in place of its hand path and the lead reads a shorter return
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: lanes.py:3146 builder_brief assembles its sections (recipe.section at :3291, hot_files :3292, defect_classes :3295) with no card section; subagent_context (hooks.py:7396) skips fm-builder and adds only the profile, PASSING_SHAPES and macros.start_line (:7409); 0 hits for `sampo card` or callcards in plugin/agents, skills, commands, rules and lanes.py. fm code already offers cards this way (smith.py:4081 offered, :4089 callcards.pick over the request and plan title) and bench rows record offered vs card_calls (callcards.py:1586), so the pattern and the uptake count exist for the local-model harness only. Use callcards.rank, not pick (pick files a request on every miss, callcards.py:1739). Section at most 400 characters (about 100 tokens) per brief.
> CONTEXT: tier M; uptake is read through the call ledger's `via` tag (see the ledger task)
> DONE-WHEN: `sampo lane brief ID` for a task whose title matches a card's examples holds a `## Calling cards` section of at most 3 names, and one for a task that fits no card holds none :: python3 plugin/tests/run.py test_lanes -k brief_cards
> DONE-WHEN: the SubagentStart context of a scout or reviewer carries the same line within the 300-character start-line budget :: python3 plugin/tests/run.py test_hooks -k subagent_card_line
## Interpretation
Reading 1 (chosen): builder_brief (lanes.py:3146) gains one '## Calling cards' section, placed after recipe.section and hot_files (lanes.py:3291-3293), of at most 3 'name: purpose[:80]' lines and at most 400 characters, ranked by callcards.rank (callcards.py:1723, k=3, root=p.root, a look, never pick which files a request on a miss, callcards.py:1739) over the task title plus the first 300 characters of its raw request, keeping only cards that clear LEXICAL_FLOOR and are read cards; no fitting card means no section. It names the call form 'sampo card call NAME key=value' once. Reading 2 (ruled out): ranking at SubagentStart for non-builders. The SubagentStart payload holds agent_id, agent_type and cwd only (tests build it that way, test_hooks.py:4642), so there is no task text to rank; that start line can only be the repo-fit 'Cards:' line, which is T-5611's (the hooks.py:7409 slot). The second DONE-WHEN line (subagent_card_line) is therefore T-5611's, listed under Non-goals; uptake is T-5613's ledger via tag.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo lane brief ID for a task whose title matches a card's examples holds a '## Calling cards' section of at most 3 names and 400 characters, and one for a task fitting no card holds none and files no request — verify with `python3 plugin/tests/run.py test_lanes -k brief_cards`
## Non-goals
No SubagentStart line here: the payload carries no task text, and the repo-fit Cards: line at SubagentStart is T-5611's (its subagent_card_line test also closes this request's second DONE-WHEN). No ledger via tag (T-5613), no ranker change (T-5609), no change to agent definitions in plugin/agents.
## Approach (options → choice → why)
Options. 1) a small function in lanes.py (or callcards.brief_lines(text, root)) that calls callcards.rank k=3 and renders the section, appended in builder_brief when non-empty. Fails if: a task that fits no card still gets a section (test: a task titled 'rename a CSS variable' with no matching example holds none), or the section passes 400 characters. 2) a section chosen by the task's type (every FIX gets py-callers). Fails if: a FIX in a Go repo is told about a Python card that cannot run there; rank over examples avoids that, type does not. 3) use what exists: copy fm code's offered() logic (smith.py:4081 callcards.pick over request and plan title). Fails if: pick files a card request on every miss (callcards.py:1739), so every brief with no fitting card writes a request row. 4) do less: a fixed one-line pointer 'sampo card list' in every brief. Fails if: it costs about 4k tokens when the builder follows it (15,283 bytes today, T-5606) and names no fit. Choice 1 (85%): reuses rank as a look, keeps the section under 100 tokens, and omits itself when nothing fits; the brief size gate (briefs up to 8k land best) is unaffected at 400 characters.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cli.py, plugin/agents/fm-builder.md, plugin/lib/sampo/train.py; past FIXes T-3995, T-4826, T-5471.
## Execution prompt
## Steps
1. [x] RED first in plugin/tests/test_lanes.py: brief_cards tests (a fitting title gets at most 3 names, a non-fitting title gets no section and requests.jsonl is unchanged)
2. [x] lanes.py: a small card_section(p, b) using callcards.rank(k=3, root=p.root) over title plus first 300 characters of the raw request, kept to read cards over LEXICAL_FLOOR, at most 400 characters; call it in builder_brief after hot_files (lanes.py:3293)
## Resume here
<!-- auto -->
- 2026-11-22T06:58:57Z step 1/2: RED first in plugin/tests/test_lanes.py: brief_cards tests (a fitting title gets at most 3 names, a non-fitting title gets no section and requests.jsonl is unchanged)
- git: worktree-agent-ac419918f0181fbbf; 4 uncommitted: docs/map/ops-1.md, plugin/lib/sampo/callcards.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py
- touched since last checkpoint: plugin/tests/test_lanes.py, plugin/lib/sampo/lanes.py, .fm-scratch/hitrate4.py, plugin/lib/sampo/callcards.py, docs/map/ops-1.md
## Docs impact
docs/map/ops-1.md (the calling cards bullet)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes -k brief_cards` → ✗ exit 1 · Ran 4 tests in 16.4s (4 jobs, 16 at a time; slowest: Lanes.test_brief_cards_is_absent_when_no_card_fits_and_files_no_request 1s, Lanes.test_brief_card … ards 0s, Lanes.test_brief_cards_block_names_three_at_most_and_cuts_each_purpose_to_eighty 0s; cpu 5.5 s; waited 8 s of 16 s wall for a slot (52%), 18 s summed over jobs) / FAILED (3 classes: test_lanes.Lanes.test_brief_cards_block_drops_the_last_line_past_four_hundred_characters, test_lanes.Lanes.test_brief_cards_block_names_three_at_most_and_cuts_each_purpose_to_eighty, test_lanes.Lanes.test_brief_cards_names_at_most_three_fitting_read_cards) [ran] [tree 4195a4010bd6] [world c30dcdb9a4] (2026-11-22T06:33:27Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k brief_cards` → exit 0 · Ran 4 tests in 22.1s (4 jobs, 16 at a time; slowest: Lanes.test_brief_cards_names_at_most_three_fitting_read_cards 1s, Lanes.test_brief_cards_is_absent_when_no_card_fits_and_files_no_request 1s, Lanes.test_brief_cards_block_drops_the_last_line_past_four_hundred_characters 0s; cpu 2.3 s; waited 20 s of 22 s wall for a slot (91%), 51 s summed over jobs) / OK [ran] [tree 1152d745cfcf] [world c30dcdb9a4] (2026-11-22T06:34:14Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k brief --deadline 540` → exit 0 · Ran 42 tests in 237.5s (39 jobs, 16 at a time; slowest: LaneRecovery 2s, Lanes.test_brief_ready_lists_at_most_fifteen_skips_and_says_how_many_more 1s, Lanes.test_brief_code_quotes_the_narrow_command_and_prints_only_a_python_runner 1s; cpu 19.4 s; waited 236 s of 238 s wall for a slot (99%), 914 s summed over jobs) / OK [ran] [tree 4743f8890e69] [world c30dcdb9a4] (2026-11-22T06:38:39Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k brief_cards` → exit 0 · Ran 4 tests in 22.0s (4 jobs, 16 at a time; slowest: Lanes.test_brief_cards_is_absent_when_no_card_fits_and_files_no_request 1s, Lanes.test_brief_cards_names_at_most_three_fitting_read_cards 1s, Lanes.test_brief_cards_block_drops_the_last_line_past_four_hundred_characters 0s; cpu 2.2 s; waited 20 s of 22 s wall for a slot (91%), 37 s summed over jobs) / OK [ran] [tree 4743f8890e69] [world c30dcdb9a4] (2026-11-22T06:42:27Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k brief_cards` → exit 0 · Ran 4 tests in 4.3s (4 jobs, 16 at a time; slowest: Lanes.test_brief_cards_names_at_most_three_fitting_read_cards 1s, Lanes.test_brief_cards_is_absent_when_no_card_fits_and_files_no_request 0s, Lanes.test_brief_cards_block_drops_the_last_line_past_four_hundred_characters 0s; cpu 2.1 s) / OK [ran] [tree 6e35131f20a1] [world c30dcdb9a4] (2026-11-22T06:42:50Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k brief_cards` → ✗ exit 1 · Ran 11 tests in 38.6s (11 jobs, 16 at a time; slowest: Lanes.test_brief_cards_is_absent_for_a_generic_title_sharing_one_word 1s, Lanes.test_brief_card … ) / FAILED (8 classes: test_lanes.Lanes.test_brief_cards_block_defangs_a_purpose_and_keeps_it_on_its_line, test_lanes.Lanes.test_brief_cards_block_names_the_first_required_input_in_the_call_form, test_lanes.Lanes.test_brief_cards_block_skips_a_name_outside_the_card_name_rule, test_lanes.Lanes.test_brief_cards_block_tries_the_next_card_past_an_over_cap_line, test_lanes.Lanes.test_brief_cards_failure_logs_one_event_and_files_no_section, +3 more) [ran] [tree f0ea0627ef98] [world c30dcdb9a4] (2026-11-22T06:54:00Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k brief_cards` → exit 0 · Ran 11 tests in 9.6s (11 jobs, 16 at a time; slowest: Lanes.test_brief_cards_is_absent_when_no_card_fits_and_files_no_request 1s, Lanes.test_brief_cards_is_absent_for_a_generic_title_sharing_one_word 1s, Lanes.test_brief_cards_names_a_fitting_read_card_with_its_first_required_input 1s; cpu 3.7 s; waited 7 s of 10 s wall for a slot (70%), 32 s summed over jobs) / OK [ran] [tree aa16aecb360a] [world c30dcdb9a4] (2026-11-22T06:55:01Z)
- (step 2) `python3 plugin/tests/run.py test_callcards -k call_stats` → exit 0 · Ran 16 tests in 3.0s (1 jobs, 16 at a time; slowest: CallStats 1s; cpu 1.6 s) / OK [ran] [tree 4a64e633a0b8] [world c30dcdb9a4] (2026-11-22T06:56:12Z)
- (step 2) `python3 plugin/tests/run.py test_callcards -k lexical -k pick -k rank -k scor` → exit 0 · Ran 5 tests in 6.0s (4 jobs, 16 at a time; slowest: Seeds 1s, Chain 0s, CallStats 0s; cpu 2.3 s) / OK [ran] [tree 4a64e633a0b8] [world c30dcdb9a4] (2026-11-22T06:56:22Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k brief` → exit 0 · Ran 49 tests in 71.9s (46 jobs, 16 at a time; slowest: LaneRecovery 2s, Lanes.test_brief_ready_lists_at_most_fifteen_skips_and_says_how_many_more 1s, Lanes.test_brief_ready_text_prints_one_launch_line_per_brief_and_why_the_rest_wait 1s; cpu 20.8 s; waited 70 s of 72 s wall for a slot (97%), 805 s summed over jobs) / OK [ran] [tree 4a64e633a0b8] [world c30dcdb9a4] (2026-11-22T06:57:38Z)
- (step 2) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 84 tests in 44.6s (25 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 12s, DocsProof 3s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 3s; cpu 32.3 s; waited 25 s of 45 s wall for a slot (57%), 132 s summed over jobs); 38 more green in the cache; joined 1 (2 tests green in a run beside this one) / OK [ran] [tree 76f832448cbd] [world c30dcdb9a4] (2026-11-22T06:58:41Z)
- (audit intent) `read the brief's criteria against the lane's final diff` → brief names up to three cards on two rare shared words [tree 76f832448cbd] (2026-11-22T07:03:10Z)
- (audit adversary) `checked the reviewer's HIGH/MED findings against the final commit` → brief_fits reads no call_stats; names through NAME; purposes defanged [tree 76f832448cbd] (2026-11-22T07:03:11Z)
- (audit edge) `walked the tests for empty, oversized and odd inputs` → hit rate 108 to 6 of 200 titles: precision over recall [tree 76f832448cbd] (2026-11-22T07:03:11Z)
- (audit operator) `read the output and refusals a user sees` → card_section_failed event on error, no section [tree 76f832448cbd] (2026-11-22T07:03:11Z)
- (audit maintainer) `read the touched functions for clarity and shared helpers` → card corpus coverage of internal titles is a follow-up [tree 76f832448cbd] (2026-11-22T07:03:11Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k brief_cards` → ✗ exit 1 · Ran 11 tests in 2.7s (11 jobs, 16 at a time; slowest: Lanes.test_brief_cards_names_a_fitting_read_card_with_its_first_required_input 0s, Lanes.test_brief_cards_is_absent_when_no_card_fits_and_files_no_request 0s, Lanes.test_brief_cards_is_absent_for_a_generic_title_sharing_one_word 0s; cpu 3.5 s) / FAILED (2 classes: test_lanes.Lanes.test_brief_cards_names_a_fitting_read_card_with_its_first_required_input, test_lanes.Lanes.test_brief_cards_is_absent_for_a_generic_title_sharing_one_word) [ran] [tree 1f56d65a5330] [world c30dcdb9a4] (2026-11-22T11:51:45Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k brief_cards` → exit 0 · Ran 11 tests in 1.9s (11 jobs, 16 at a time; slowest: Lanes.test_brief_cards_names_a_fitting_read_card_with_its_first_required_input 0s, Lanes.test_brief_cards_is_absent_when_no_card_fits_and_files_no_request 0s, Lanes.test_brief_cards_is_absent_for_a_generic_title_sharing_one_word 0s; cpu 3.7 s) / OK [ran] [tree 236116c24401] [world c30dcdb9a4] (2026-11-22T18:29:28Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9c7c4f263)` → as recorded before the merge, after lane tip 9c7c4f263 [tree 236116c24401] (2026-11-22T18:29:28Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9c7c4f263)` → as recorded before the merge, after lane tip 9c7c4f263 [tree 236116c24401] (2026-11-22T18:29:28Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9c7c4f263)` → as recorded before the merge, after lane tip 9c7c4f263 [tree 236116c24401] (2026-11-22T18:29:28Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9c7c4f263)` → as recorded before the merge, after lane tip 9c7c4f263 [tree 236116c24401] (2026-11-22T18:29:28Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9c7c4f263)` → as recorded before the merge, after lane tip 9c7c4f263 [tree 236116c24401] (2026-11-22T18:29:28Z)
## Log
- 2026-11-22T06:07:16Z created
- 2026-11-22T06:13:25Z planned: it has criteria and steps
- 2026-11-22T06:13:28Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5605.builder.md
- 2026-11-22T06:31:14Z focused
- 2026-11-22T06:31:14Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-22T07:00:03Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T08:00:21Z merged worktree-agent-ac419918f0181fbbf in merge train
- 2026-11-22T11:51:46Z land: close refused: T-5605 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_lanes -k brief_cards → ✗ exit 1 · Ran 11 tests in 2.7s (11 jobs, 16 at a time; slowest: Lanes.test_brief_cards_names_a_fitting_read_card_with_its_first_required_input 0s, Lanes.test_brief_cards_is_absent_when_no_card_fits_and_files_no_request 0s, Lanes.test_brief_cards_is_absent_for_a_generic_title_sharing_one_word 0… @ dc75d2f03ecf 9c7c4f263 5af88468e98d
- 2026-11-22T18:29:39Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T18:29:49Z done
- 2026-11-22T18:29:49Z land: close commit pending
- 2026-11-22T20:29:58Z committed 1b54b0aa3 (1 file)
- 2026-11-22T20:30:00Z land: close committed
- 2026-11-22T20:30:00Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ac419918f0181fbbf
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5611 [FEATURE M, planned, 2 steps] SessionStart and SubagentStart carry one `Cards:` line of at most 300 characters naming…
- T-5603 [FEATURE M, active, 3 steps] `sampo mcp` serves card_find and card_call (read cards only) so a Claude Code session…
- T-5610 [FEATURE M, active, 2 steps] `sampo card suggest [N]` lists the cards that fit this repo (their `files` globs match…
- decision 2026-10-30: [cites: the user's steer 2026-10-30 (seventh): STANDING INTENT] [check: pending T-2191] The user's standing intent (on top of every earlier steer, u…
## Close fields
CHANGELOG: A builder brief names up to three read cards that fit its task on two rare shared words, under "## Calling cards" (T-5605)
TITLE: Calling cards: a brief names a card only on two rare shared words (T-5605)
LESSON: A lexical floor tuned for search over many cards over-matches short titles in a small corpus; a look needs a rule a generic word can't pass.
NUMBERS: brief hit rate on the last 200 task titles: 108 → 6 of 200 (old rank at LEXICAL_FLOOR vs brief_fits); card section time: 5.52 → 5.70 ms (best of 5, cards cached)
DOCS: docs/map/ops-1.md (the calling cards bullet)
## Measurements
brief hit rate on the last 200 task titles: 108 → 6 of 200 (old rank at LEXICAL_FLOOR vs brief_fits); card section time: 5.52 → 5.70 ms (best of 5, cards cached)
## Lessons
- A lexical floor tuned for search over many cards over-matches short titles in a small corpus; a look needs a rule a generic word can't pass.
## Plan gaps
- failed first: step 1 RED first in plugin/tests/test_lanes.py: brief_cards tests (a fitting title gets at most 3 names, a…
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/lanes.py
- docs/map/ops-1.md
- .fm-scratch/hitrate.py
- .fm-scratch/hitrate2.py
- .fm-scratch/hitrate3.py
- plugin/lib/sampo/callcards.py
- .fm-scratch/hitrate4.py
