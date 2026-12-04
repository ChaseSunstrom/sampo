---
id: T-5603
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:16Z
updated: 2026-11-22T11:51:20Z
builder_model: haiku
base: 91d6c91699e50cc4dc1a9b07e3f2feea4774b8a8
base_tree: 0ab6f6078ba0d104f4f3b22bacfc5291b4bbeabd
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-22T06:30:34Z
plan0_scope: []
review_tree: e6e32920ea35
changes_asked: a1d57f48626bae628
changes_asked_at: 2026-11-22T06:46:01Z
changes_asked_tree: e6e32920ea35
builder_returned: 2026-11-22T06:53:13Z
reviewed_tip: 5c795351981fa0754d9e9798778f73f8b47206db
accepted_at: 1795330438.4
lane_stop: merged 2026-11-22T08:00:21Z
verified: strong
unproven: [docs]
---
# `sampo mcp` serves card_find and card_call (read cards only) so a Claude Code session…
## Raw request
> FEATURE: `sampo mcp` serves card_find and card_call (read cards only) so a Claude Code session finds and runs a card in one native tool call instead of listing the deck and shelling out
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: mcp.py:53 TOOLS has no calling-card tool (only stack-library lib_* at mcp.py:73); the `do` tool (mcp.py:129) is the template: a fixed argv map and a name pattern. The CLI one-call surface already exists (`sampo card call NAME k=v`, callcards.py:1924), so the saving is discovery: `sampo card list` costs 15,283 bytes (about 4k tokens; 80 KB as --json) and no hook, agent, skill or rule names a card (0 hits). card_find must use callcards.rank (callcards.py:1723, a look), not pick (:1739 files a request on every miss): mcp is read-only. card_call takes read cards only (cmd_card's call passes no write guard, callcards.py:1270 guard=None). py-callers took 21 to 23 s in two ledger rows (py-outline 0.7 s), so say so in the tool text. No sampo MCP server is registered in this Claude Code, so the wiring includes `sampo mcp register claude`.
> CONTEXT: tier M; shares callcards.rank and the one-line summary with the card-suggest task
> DONE-WHEN: tools/list of `sampo mcp` names card_find and card_call, card_call refuses a card that writes files, and card_find "who calls parse" answers in at most 3 lines under 600 bytes :: python3 plugin/tests/run.py test_mcp -k card
## Interpretation
Reading 1 (chosen): two new read-only MCP tools in plugin/lib/sampo/mcp.py TOOLS: card_find(text) answers from callcards.rank (callcards.py:1723, a look, files no request) as at most 3 lines 'name: purpose[:80]' of cards that clear LEXICAL_FLOOR and are read cards, and card_call(name, inputs) runs 'fm card call NAME --inputs JSON' through _fm (mcp.py:188) after an in-process check that the card's read flag (callcards.py:199) is true; its tool text says py-callers takes 21 to 23 s. The 'sampo mcp register claude' line already prints the claude mcp add command (mcp.py:481); the lead registers after merge, the builder never does. Reading 2 (ruled out): one meta-tool card(name,args) that also lists, or promoting hot cards to named tools: both leave discovery (card names) to the caller, or add schema per card to every tools/list, which costs input tokens each session; and card_find must not call pick (callcards.py:1739), which files a request on every miss, because mcp is read-only.
## Assumptions (confidence)
## Acceptance criteria
- [x] tools/list of sampo mcp names card_find and card_call, and card_call refuses a card whose read flag is false — verify with `python3 plugin/tests/run.py test_mcp -k card`
- [x] card_find 'who calls parse' answers in at most 3 lines under 600 bytes and files no request in state/callcards/requests.jsonl — verify with `python3 plugin/tests/run.py test_mcp -k card_find`
## Non-goals
No write cards over MCP (card_call refuses read false). No pick (files requests). No per-card tools and no remote MCP. The builder does not run 'claude mcp add' or register anything in a live Claude Code config; after merge the lead runs the printed 'sampo mcp register claude' line. No ledger via tag here (that is T-5613); no compact output change here (that is T-5608).
## Approach (options → choice → why)
Options. 1) card_find + card_call as two TOOLS rows: find ranks in-process (callcards.rank, k=3, root=p.root), call shells _fm(['card','call',NAME,'--inputs',JSON]) after the read check. Fails if: the 3-line card_find line exceeds 600 bytes (80-char cap per line prevents), or a non-read card slips through (test calls a write card and expects the refusal). 2) one meta-tool card(op,name,inputs). Fails if: the model has to know op values and gets no schema per card, so a mistyped op costs a turn. 3) use what exists: add a 'cards' shelf to the existing which tool (mcp.py:129 area, which.search) and let the lead shell out 'sampo card call'. Fails if: which returns up to 5 rows from every shelf as JSON (far over 600 bytes) and the call still costs a Bash turn plus a permission prompt. 4) do less: card_find only, no card_call. Fails if: discovery is solved but the run still needs a shell-out, so a turn per call is not saved. Choice 1 (82%): it is the only option meeting both DONE-WHEN lines; it reuses rank, summary and _fm unchanged; risk is value not correctness (research/callcards/slice.md:5 says pilots are unproven on local models), so tool text steers to hand paths of 3+ calls or big output and says py-callers is slow.
## Risks and rollback
Blast radius (sampo graph blast): co-changes docs/map/ops-1.md, plugin/tests/test_run.py, plugin/tests/test_run_cache.py, plugin/tests/test_run_lend.py, plugin/tests/test_slot_priority.py; past FIXes T-5386.
## Execution prompt
## Steps
1. [x] RED first in plugin/tests/test_mcp.py: tools/list names card_find and card_call; card_find answers 3 lines under 600 bytes and writes no request; card_call of a write card is refused; card_call of py-outline answers
2. [x] Add two TOOLS rows in plugin/lib/sampo/mcp.py (after 'do', mcp.py:129): card_find via callcards.rank k=3 filtered to read cards over LEXICAL_FLOOR, card_call via _fm argv card call NAME --inputs JSON after an in-process read check; tool text notes py-callers 21 to 23 s
3. [x] Run python3 plugin/tests/run.py test_mcp -k card and test_mcp -k tools_are_listed; check 'sampo mcp register claude' still prints its line (test_register_lines)
## Resume here
<!-- auto -->
- 2026-11-22T06:40:12Z step 1/3: RED first in plugin/tests/test_mcp.py: tools/list names card_find and card_call; card_find answers 3 lines under 600 bytes and writes no request; card_call of a write card is refused; card_call of py-outline answers
- git: worktree-agent-a61bcbc7bbd497bd2; 0 uncommitted
- touched since last checkpoint: plugin/lib/sampo/mcp.py
## Docs impact
README.md (the MCP tool list) and docs/map/ops-1.md (the MCP tools line)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_mcp -k card` → ✗ exit 1 · Ran 5 tests in 10.2s (2 jobs, 16 at a time; slowest: McpCards 1s, Review 1s; cpu 5.6 s) / FAILED (1 classes: test_mcp.McpCards) [ran] [tree 9aadf712d2b0] [world c30dcdb9a4] (2026-11-22T06:32:19Z)
- (step 2) `python3 plugin/tests/run.py test_mcp -k card` → exit 0 · Ran 5 tests in 21.1s (2 jobs, 16 at a time; slowest: McpCards 2s, Review 1s; cpu 2.9 s; waited 18 s of 21 s wall for a slot (85%), 24 s summed over jobs) / OK [ran] [tree 54d27b90fcca] [world c30dcdb9a4] (2026-11-22T06:33:29Z)
- (step 3) `python3 plugin/tests/run.py test_mcp -k tools_are_listed` → exit 0 · Ran 2 tests in 22.0s (2 jobs, 16 at a time; slowest: McpCards 0s, McpTools 0s; cpu 1.5 s; waited 20 s of 22 s wall for a slot (91%), 25 s summed over jobs) / OK [ran] [tree 54d27b90fcca] [world c30dcdb9a4] (2026-11-22T06:34:02Z)
- (step 3) `python3 plugin/tests/run.py test_mcp -k register_lines` → exit 0 · Ran 1 tests in 8.0s (1 jobs, 16 at a time; slowest: McpNew 0s; cpu 1.2 s; waited 6 s of 8 s wall for a slot (77%), 6 s summed over jobs) / OK [ran] [tree 54d27b90fcca] [world c30dcdb9a4] (2026-11-22T06:34:13Z)
- (step 3) `python3 plugin/tests/run.py test_mcp` → exit 0 · Ran 38 tests in 89.5s (19 jobs, 16 at a time; slowest: McpTools 3s, McpNew 2s, McpCards 2s; cpu 25.4 s; waited 72 s of 89 s wall for a slot (81%), 456 s summed over jobs) / OK [ran] [tree ff67753cc57d] [world c30dcdb9a4] (2026-11-22T06:36:18Z)
- (ac 1) `python3 plugin/tests/run.py test_mcp -k card` → exit 0 · Ran 6 tests in 24.2s (2 jobs, 16 at a time; slowest: McpCards 2s, Review 1s; cpu 3.2 s; waited 20 s of 24 s wall for a slot (83%), 40 s summed over jobs) / OK [ran] [tree ff67753cc57d] [world c30dcdb9a4] (2026-11-22T06:36:49Z)
- (ac 2) `python3 plugin/tests/run.py test_mcp -k card_find` → exit 0 · Ran 2 tests in 7.7s (1 jobs, 16 at a time; slowest: McpCards 1s; cpu 1.4 s; waited 6 s of 8 s wall for a slot (72%), 6 s summed over jobs) / OK [ran] [tree ff67753cc57d] [world c30dcdb9a4] (2026-11-22T06:36:59Z)
- (step 3) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 119 tests in 128.6s (35 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 14s, DocsProof 3s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 3s; cpu 37.4 s; waited 109 s of 129 s wall for a slot (85%), 1009 s summed over jobs); 3 more green in the cache; joined 1 (2 tests green in a run beside this one) / OK [ran] [tree ff67753cc57d] [world c30dcdb9a4] (2026-11-22T06:39:11Z)
- (step 2) `python3 plugin/tests/run.py test_mcp -k card` → exit 0 · Ran 6 tests in 24.4s (2 jobs, 16 at a time; slowest: McpCards 2s, Review 1s; cpu 3.1 s; waited 20 s of 24 s wall for a slot (82%), 24 s summed over jobs) / OK [ran] [tree e6e32920ea35] [world c30dcdb9a4] (2026-11-22T06:39:54Z)
- (step 4) `python3 plugin/tests/run.py test_mcp -k card` → ✗ exit 1 · Ran 9 tests in 8.9s (2 jobs, 16 at a time; slowest: McpCards 2s, Review 1s; cpu 3.2 s) / FAILED (1 classes: test_mcp.McpCards) [ran] [tree 78718099247c] [world c30dcdb9a4] (2026-11-22T06:48:32Z)
- (ac 2) `python3 plugin/tests/run.py test_mcp -k card_find` → exit 0 · Ran 3 tests in 2.0s (1 jobs, 16 at a time; slowest: McpCards 1s; cpu 1.4 s) / OK [ran] [tree c422637825e6] [world c30dcdb9a4] (2026-11-22T06:48:44Z)
- (step 4) `python3 plugin/tests/run.py test_mcp -k card` → ✗ exit 1 · Ran 9 tests in 6.8s (2 jobs, 16 at a time; slowest: McpCards 2s, Review 1s; cpu 3.2 s) / FAILED (1 classes: test_mcp.McpCards) [ran] [tree ce2e3cbab2b0] [world c30dcdb9a4] (2026-11-22T06:49:03Z)
- (step 4) `python3 plugin/tests/run.py test_mcp -k card` → ✗ exit 1 · Ran 9 tests in 9.3s (2 jobs, 16 at a time; slowest: McpCards 2s, Review 1s; cpu 3.2 s) / FAILED (1 classes: test_mcp.McpCards) [ran] [tree 7b70129369e6] [world c30dcdb9a4] (2026-11-22T06:49:23Z)
- (step 5) `python3 plugin/tests/run.py test_mcp -k card` → exit 0 · Ran 9 tests in 14.3s (2 jobs, 16 at a time; slowest: McpCards 3s, Review 1s; cpu 3.8 s; waited 10 s of 14 s wall for a slot (72%), 13 s summed over jobs) / OK [ran] [tree 111dd8a9e458] [world c30dcdb9a4] (2026-11-22T06:50:14Z)
- (step 5) `python3 plugin/tests/run.py test_mcp test_docs` → exit 0 · Ran 146 tests in 74.9s (49 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 9s, Site 3s, DocsProof 3s; cpu 44.7 s; waited 49 s of 75 s wall for a slot (66%), 336 s summed over jobs); 19 more green in the cache / OK [ran] [tree 111dd8a9e458] [world c30dcdb9a4] (2026-11-22T06:51:34Z)
- (step 5) `python3 plugin/tests/run.py test_callcards -k card` → exit 0 · Ran 117 tests in 69.8s (22 jobs, 16 at a time; slowest: Calls 4s, ModelStep 4s, Apply 4s; cpu 15.1 s; waited 64 s of 70 s wall for a slot (92%), 305 s summed over jobs) / OK [ran] [tree 111dd8a9e458] [world c30dcdb9a4] (2026-11-22T06:52:49Z)
- (audit intent) `re-read criteria against round-1 fix 5c7953519` → MCP card_find and card_call serve the card catalogue; card_call read-only [tree 111dd8a9e458] (2026-11-22T06:53:56Z)
- (audit adversary) `checked the write-card bypass finding` → child gets --read-only and refuses a write card from its own load [tree 111dd8a9e458] (2026-11-22T06:53:57Z)
- (audit edge) `walked byte-cap and exit-1 tests` → non-ASCII purposes capped at 600 bytes (was 743); stdout error kept on exit 1 [tree 111dd8a9e458] (2026-11-22T06:53:57Z)
- (audit operator) `read README and ops-1 lines` → say card_call runs read cards only and records the call [tree 111dd8a9e458] (2026-11-22T06:53:57Z)
- (audit maintainer) `read _read_card` → one shared loader for both tools [tree 111dd8a9e458] (2026-11-22T06:53:57Z)
- (ac 1) `python3 plugin/tests/run.py test_mcp -k card` → exit 0 · Ran 9 tests in 3.7s (2 jobs, 16 at a time; slowest: McpCards 2s, Review 1s; cpu 3.3 s) / OK [ran] [tree 24d3ece41872] [world c30dcdb9a4] (2026-11-22T11:50:40Z)
- (ac 2) `python3 plugin/tests/run.py test_mcp -k card_find` → exit 0 · Ran 3 tests in 1.2s (1 jobs, 16 at a time; slowest: McpCards 0s; cpu 1.0 s) / OK [ran] [tree 24d3ece41872] [world c30dcdb9a4] (2026-11-22T11:50:40Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5c7953519)` → as recorded before the merge, after lane tip 5c7953519 [tree 24d3ece41872] (2026-11-22T11:50:40Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5c7953519)` → as recorded before the merge, after lane tip 5c7953519 [tree 24d3ece41872] (2026-11-22T11:50:40Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5c7953519)` → as recorded before the merge, after lane tip 5c7953519 [tree 24d3ece41872] (2026-11-22T11:50:40Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5c7953519)` → as recorded before the merge, after lane tip 5c7953519 [tree 24d3ece41872] (2026-11-22T11:50:40Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5c7953519)` → as recorded before the merge, after lane tip 5c7953519 [tree 24d3ece41872] (2026-11-22T11:50:40Z)
## Log
- 2026-11-22T06:07:16Z created
- 2026-11-22T06:11:28Z planned: it has criteria and steps
- 2026-11-22T06:11:32Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5603.builder.md
- 2026-11-22T06:30:34Z focused
- 2026-11-22T06:30:34Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-22T06:40:48Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T06:49:23Z tried: `python3 plugin/tests/run.py test_mcp -k card` ×3 on step 4, failing the same way
- 2026-11-22T06:53:13Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-22T08:00:21Z merged worktree-agent-a61bcbc7bbd497bd2 in merge train
- 2026-11-22T11:50:47Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T11:50:57Z done
- 2026-11-22T11:50:57Z land: close commit pending
- 2026-11-22T11:51:13Z committed d8d34cdeb (1 file)
- 2026-11-22T11:51:19Z land: close committed
- 2026-11-22T11:51:20Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a61bcbc7bbd497bd2
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5606 [PERFORMANCE M, planned, 2 steps] `sampo card list` and `--json` stop printing the whole deck: the default is the 12 cards…
- T-5605 [FEATURE M, planned, 2 steps] Every builder brief and non-builder subagent start names the top 3 fitting calling cards…
- T-5607 [FEATURE M, planned, 4 steps] A prompt that names an existing large source file arrives with that file's outline (at…
- decision 2026-11-04: [cites: user steer 2026-11-04: MOON CATALOGUE AT SCALE: grow the Moons catalogue to 10,000 candidate moons, all about what Sampo can do for its user…
## Close fields
CHANGELOG: MCP clients can now find a read calling card with card_find and run it with card_call, in one native call each (T-5603).
TITLE: sampo mcp serves card_find and card_call: a session finds a read card and runs it in one native call (T-5603)
LESSON: A read-only server should answer discovery from a look (rank, never pick), and refuse anything that writes in-process before it shells out.
NUMBERS: card discovery reply: 15,283 bytes (sampo card list, as the brief measured it) → at most 600 bytes for 'who calls parse' (card_find, asserted by test_mcp -k card_find)
DOCS: README.md (the MCP tool list) and docs/map/ops-1.md (the MCP tools line)
## Measurements
card discovery reply: 15,283 bytes (sampo card list, as the brief measured it) → at most 600 bytes for 'who calls parse' (card_find, asserted by test_mcp -k card_find)
## Lessons
- A read-only server should answer discovery from a look (rank, never pick), and refuse anything that writes in-process before it shells out.
## Plan gaps
- failed first: step 1 RED first in plugin/tests/test_mcp.py: tools/list names card_find and card_call; card_find answers …
## Files touched
- plugin/tests/test_mcp.py
- plugin/lib/sampo/mcp.py
- docs/map/ops-1.md
- README.md
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/callcards.py
