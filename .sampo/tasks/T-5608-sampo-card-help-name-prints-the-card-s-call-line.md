---
id: T-5608
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:16Z
updated: 2026-11-22T11:52:26Z
builder_model: haiku
base: 91d6c91699e50cc4dc1a9b07e3f2feea4774b8a8
base_tree: 0ab6f6078ba0d104f4f3b22bacfc5291b4bbeabd
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-22T06:30:41Z
plan0_scope: []
builder_returned: 2026-11-22T06:54:07Z
review_tree: 09d06007080b
reviewed_tip: f84802defd04bc711600a8baa82cd0128c112776
accepted_at: 1795330990.3
lane_stop: merged 2026-11-22T08:00:21Z
verified: strong
unproven: [docs]
---
# `sampo card help NAME` prints the card's call line from its card.json schema (keys,…
## Raw request
> FEATURE: `sampo card help NAME` prints the card's call line from its card.json schema (keys, types, enums, one example) in at most 3 lines, and `sampo card call` prints facts compact with empty lists dropped
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
> CONTEXT: `sampo run` is already the headless queue runner (cli verb run), so "run NAME" cannot be the surface; the one predictable call exists: `sampo card call NAME key=value` (callcards.py:1924) refuses bad input naming the nearest valid value (_near :84). Discovery today is `card show NAME`: 993 bytes of JSON for py-callers (:1920), and no card.json-derived help exists; plugin/bin holds only fm and sampo (no sampo-NAME executables, and they would need the same confinement and guard as the CLI). The call prints facts with indent=2 (callcards.py:1937): a real py-callers payload is 366 bytes indented, 288 compact (27% more), and carries empty keys (calls, imports, references, skipped).
> CONTEXT: tier S
> DONE-WHEN: `sampo card help py-callers` prints at most 3 lines: the required `name` (string), the optional keys, and one `sampo card call py-callers name=...` example :: python3 plugin/tests/run.py test_callcards -k card_help
> DONE-WHEN: the text output of `sampo card call` for a read card is compact JSON with empty values dropped, at least 20% smaller than today's on the py-callers fixture :: python3 plugin/tests/run.py test_callcards -k compact_facts
## Interpretation
Reading 1 (chosen): two edits in callcards.cmd_card (callcards.py:1845). (a) a new action 'help': 'sampo card help NAME' prints at most 3 lines derived from the card's inputs schema (found[name]['inputs'], loaded by _load, callcards.py:182): line 1 the required keys with type; line 2 the optional keys with type, enum values or default; line 3 one 'sampo card call NAME key=value' example built from the required keys (a string gets <key>, an enum its first value); cli.py:9833 gets 'help' in the action choices. (b) the text output of 'card call' for a read card (callcards.py:1937, json.dumps indent=2) becomes compact JSON, separators (',',':'), with empty values (null, '', [], {}) dropped recursively but 0 and false kept; --json is untouched (machine form, callcards.py:1932). Reading 2 (ruled out): 'sampo run NAME' or sampo-NAME executables in plugin/bin; 'sampo run' is already the headless queue runner. The task header read tier L, but the request body says S and it touches two files, so the planner set it to M (a builder takes S or M only).
## Assumptions (confidence)
## Acceptance criteria
- [x] 'sampo card help py-callers' prints at most 3 lines: the required name (string), the optional keys, and one 'sampo card call py-callers name=...' example — verify with `python3 plugin/tests/run.py test_callcards -k card_help`
- [x] the text output of 'sampo card call' for a read card is compact JSON with empty values dropped, at least 20% smaller than indent=2 on the facts fixture, and 0 and false survive — verify with `python3 plugin/tests/run.py test_callcards -k compact_facts`
## Non-goals
No sampo run NAME, no sampo-NAME executables, no change to --json output, no change to the facts a card returns (only their printing), no ledger via tag (T-5613), no MCP (T-5603: its card_call may adopt compact output after this lands).
## Approach (options → choice → why)
Options. 1) 'help' action plus a _compact(facts) helper, both in callcards.py, used at callcards.py:1937 only. Fails if: help prints more than 3 lines for a card with many optional keys (the test uses py-callers and a wide fixture card), or compact output of a facts card is not at least 20% smaller than indent=2 on the FACTS fixture (test_callcards.py:172), or a 0 or false fact disappears. 2) make 'card show NAME' shorter instead. Fails if: show prints the whole card.json (993 bytes for py-callers) and the caller still has to read its schema, which help replaces. 3) use what exists: the nearest-value refusal _near (callcards.py:84) as the discovery path (call with no inputs, read the refusal). Fails if: it costs a failed call and a turn per card, and names only the first missing key. 4) do less: only the compact print. Fails if: the DONE-WHEN help line stays unmet and discovery stays at 993 bytes of JSON. Choice 1 (85%): smallest change meeting both DONE-WHEN lines, no change to the call path or the cache key.
## Risks and rollback
## Execution prompt
## Steps
1. [x] RED first: test_callcards card_help (required key, optional key, 3-line cap on a card with many optional keys, example line) and compact_facts (byte ratio, empty dropped, 0 and false kept, --json unchanged)
2. [x] callcards.py: help action (schema to at most 3 lines) and _compact(facts) used at callcards.py:1937; cli.py:9833 action choices and the card verb help text name help
## Resume here
<!-- auto -->
- 2026-11-22T06:43:48Z step 1/2: RED first: test_callcards card_help (required key, optional key, 3-line cap on a card with many optional keys, example line) and compact_facts (byte ratio, empty dropped, 0 and false kept, --json unchanged)
- git: worktree-agent-a1eb84008e07bc731; 4 uncommitted: docs/map/files-lib-4.md, plugin/lib/sampo/callcards.py, plugin/lib/sampo/cli.py, plugin/tests/test_callcards.py
- touched since last checkpoint: docs/map/files-lib-4.md, plugin/lib/sampo/callcards.py
## Docs impact
docs/map/files-lib-4.md (the fmcallcards verb list gains help NAME)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_callcards -k card_help` → ✗ exit 1 · Ran 4 tests in 10.6s (1 jobs, 16 at a time; slowest: Help 0s; cpu 1.3 s; waited 8 s of 11 s wall for a slot (80%), 8 s summed over jobs) / FAILED (1 classes: test_callcards.Help) [ran] [tree b65815c1e8ce] [world c30dcdb9a4] (2026-11-22T06:32:53Z)
- (step 1) `python3 plugin/tests/run.py test_callcards -k compact_facts` → ✗ exit 1 · Ran 3 tests in 6.8s (2 jobs, 16 at a time; slowest: CompactCli 1s, Compact 0s; cpu 1.7 s) / FAILED (2 classes: test_callcards.Compact, test_callcards.CompactCli) [ran] [tree b65815c1e8ce] [world c30dcdb9a4] (2026-11-22T06:33:02Z)
- (step 2) `python3 plugin/tests/run.py test_callcards -k card_help` → ✗ exit 1 · Ran 4 tests in 19.2s (1 jobs, 16 at a time; slowest: Help 0s; cpu 1.3 s; waited 17 s of 19 s wall for a slot (88%), 17 s summed over jobs) / FAILED (1 classes: test_callcards.Help) [ran] [tree 7fd646e0b048] [world c30dcdb9a4] (2026-11-22T06:34:09Z)
- (step 2) `python3 plugin/tests/run.py test_callcards -k compact_facts` → exit 0 · Ran 3 tests in 10.7s (2 jobs, 16 at a time; slowest: CompactCli 1s, Compact 0s; cpu 1.8 s; waited 8 s of 11 s wall for a slot (76%), 16 s summed over jobs) / OK [ran] [tree 7fd646e0b048] [world c30dcdb9a4] (2026-11-22T06:34:21Z)
- (step 2) `python3 plugin/tests/run.py test_callcards -k card_help` → ✗ exit 1 · Ran 4 tests in 10.4s (1 jobs, 16 at a time; slowest: Help 0s; cpu 1.3 s; waited 8 s of 10 s wall for a slot (79%), 8 s summed over jobs) / FAILED (1 classes: test_callcards.Help) [ran] [tree af0805460870] [world c30dcdb9a4] (2026-11-22T06:34:40Z)
- (step 2) `python3 plugin/tests/run.py test_callcards -k card_help` → exit 0 · Ran 5 tests in 2.2s (1 jobs, 16 at a time; slowest: Help 1s; cpu 1.3 s) / OK [ran] [tree 191921a072b6] [world c30dcdb9a4] (2026-11-22T06:35:02Z)
- (step 2) `python3 plugin/tests/run.py test_callcards -k compact_facts` → exit 0 · Ran 3 tests in 11.4s (2 jobs, 16 at a time; slowest: CompactCli 1s, Compact 0s; cpu 1.7 s; waited 9 s of 11 s wall for a slot (81%), 14 s summed over jobs) / OK [ran] [tree 191921a072b6] [world c30dcdb9a4] (2026-11-22T06:36:05Z)
- (step 2) `python3 plugin/tests/run.py test_callcards --deadline 500` → exit 0 · Ran 10 tests in 22.9s (1 jobs, 16 at a time; slowest: Inputs 1s; cpu 9.1 s; waited 5 s of 23 s wall for a slot (24%), 5 s summed over jobs); 115 more green in the cache / OK [ran] [tree 191921a072b6] [world c30dcdb9a4] (2026-11-22T06:40:21Z)
- (step 2) `python3 plugin/tests/run.py test_callcards -k card_help` → ✗ exit 1 · Ran 6 tests in 11.6s (1 jobs, 16 at a time; slowest: Help 1s; cpu 1.4 s; waited 9 s of 12 s wall for a slot (75%), 9 s summed over jobs) / FAILED (1 classes: test_callcards.Help) [ran] [tree eb6fc14f2f51] [world c30dcdb9a4] (2026-11-22T06:44:58Z)
- (step 2) `python3 plugin/tests/run.py test_callcards -k card_help` → exit 0 · Ran 6 tests in 6.1s (1 jobs, 16 at a time; slowest: Help 1s; cpu 1.3 s) / OK [ran] [tree 4fcb55ce1468] [world c30dcdb9a4] (2026-11-22T06:45:12Z)
- (step 2) `python3 plugin/tests/run.py test_callcards -k compact_facts` → exit 0 · Ran 3 tests in 13.9s (2 jobs, 16 at a time; slowest: CompactCli 2s, Compact 0s; cpu 1.8 s; waited 11 s of 14 s wall for a slot (77%), 12 s summed over jobs) / OK [ran] [tree 4fcb55ce1468] [world c30dcdb9a4] (2026-11-22T06:45:47Z)
- (step 2) `python3 plugin/tests/run.py test_callcards` → exit 0 · Ran 126 tests in 163.5s (25 jobs, 16 at a time; slowest: Apply 5s, Chain 4s, Confinement.test_a_process_left_behind_cant_change_the_checked_output 3s; cpu 26.8 s; waited 152 s of 163 s wall for a slot (93%), 831 s summed over jobs) / OK [ran] [tree 4fcb55ce1468] [world c30dcdb9a4] (2026-11-22T06:48:35Z)
- (step 2) `python3 plugin/tests/run.py test_callcards -k card_help` → exit 0 · Ran 6 tests in 21.9s (1 jobs, 16 at a time; slowest: Help 1s; cpu 1.4 s; waited 20 s of 22 s wall for a slot (91%), 20 s summed over jobs) / OK [ran] [tree 09d06007080b] [world c30dcdb9a4] (2026-11-22T06:49:41Z)
- (step 2) `python3 plugin/tests/run.py test_callcards` → exit 0 · Ran 113 tests in 57.2s (22 jobs, 16 at a time; slowest: Apply 4s, Confinement.test_a_process_left_behind_cant_change_the_checked_output 3s, Chain 3s; cpu 23.8 s; waited 39 s of 57 s wall for a slot (67%), 206 s summed over jobs); 13 more green in the cache / OK [ran] [tree 09d06007080b] [world c30dcdb9a4] (2026-11-22T06:50:43Z)
- (ac 1) `python3 plugin/tests/run.py test_callcards -k card_help` → exit 0 · Ran 6 tests in 2.1s (1 jobs, 16 at a time; slowest: Help 1s; cpu 1.3 s) / OK [ran] [tree 09d06007080b] [world c30dcdb9a4] (2026-11-22T06:51:37Z)
- (ac 2) `python3 plugin/tests/run.py test_callcards -k compact_facts` → exit 0 · Ran 3 tests in 18.8s (2 jobs, 16 at a time; slowest: Compact 1s, CompactCli 1s; cpu 1.8 s; waited 16 s of 19 s wall for a slot (86%), 21 s summed over jobs) / OK [ran] [tree 09d06007080b] [world c30dcdb9a4] (2026-11-22T06:51:58Z)
- (audit intent) `read the brief's criteria against the lane's final diff` → card help prints 3 lines from the schema; compact facts [tree 09d06007080b] (2026-11-22T07:03:08Z)
- (audit adversary) `checked the reviewer's HIGH/MED findings against the final commit` → help safe on every card kind; enum, key and line caps [tree 09d06007080b] (2026-11-22T07:03:09Z)
- (audit edge) `walked the tests for empty, oversized and odd inputs` → unknown card keeps suggestions; 0 and false kept [tree 09d06007080b] (2026-11-22T07:03:09Z)
- (audit operator) `read the output and refusals a user sees` → 21% smaller facts text on the real card [tree 09d06007080b] (2026-11-22T07:03:09Z)
- (audit maintainer) `read the touched functions for clarity and shared helpers` → residuals: bidi stripping via c.plain, docs entry drift [tree 09d06007080b] (2026-11-22T07:03:09Z)
- (ac 1) `python3 plugin/tests/run.py test_callcards -k card_help` → exit 0 · Ran 6 tests in 1.2s (1 jobs, 16 at a time; slowest: Help 0s; cpu 1.0 s) / OK [ran] [tree 1f56d65a5330] [world c30dcdb9a4] (2026-11-22T11:52:03Z)
- (ac 2) `python3 plugin/tests/run.py test_callcards -k compact_facts` → exit 0 · Ran 3 tests in 1.1s (2 jobs, 16 at a time; slowest: CompactCli 0s, Compact 0s; cpu 1.1 s) / OK [ran] [tree 1f56d65a5330] [world c30dcdb9a4] (2026-11-22T11:52:03Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f84802def)` → as recorded before the merge, after lane tip f84802def [tree 1f56d65a5330] (2026-11-22T11:52:03Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f84802def)` → as recorded before the merge, after lane tip f84802def [tree 1f56d65a5330] (2026-11-22T11:52:03Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f84802def)` → as recorded before the merge, after lane tip f84802def [tree 1f56d65a5330] (2026-11-22T11:52:03Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f84802def)` → as recorded before the merge, after lane tip f84802def [tree 1f56d65a5330] (2026-11-22T11:52:03Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip f84802def)` → as recorded before the merge, after lane tip f84802def [tree 1f56d65a5330] (2026-11-22T11:52:03Z)
## Log
- 2026-11-22T06:07:16Z created
- 2026-11-22T06:25:59Z set tier=M
- 2026-11-22T06:26:21Z planned: it has criteria and steps
- 2026-11-22T06:26:24Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5608.builder.md
- 2026-11-22T06:30:41Z focused
- 2026-11-22T06:30:41Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-22T06:44:58Z tried: `python3 plugin/tests/run.py test_callcards -k card_help` ×3 on step 2, failing the same way
- 2026-11-22T06:54:07Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T08:00:21Z merged worktree-agent-a1eb84008e07bc731 in merge train
- 2026-11-22T11:52:09Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T11:52:16Z done
- 2026-11-22T11:52:16Z land: close commit pending
- 2026-11-22T11:52:24Z committed 14541f45a (1 file)
- 2026-11-22T11:52:26Z land: close committed
- 2026-11-22T11:52:26Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a1eb84008e07bc731
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5603 [FEATURE M, active, 3 steps] `sampo mcp` serves card_find and card_call (read cards only) so a Claude Code session…
- T-5599 [PERFORMANCE M, active, 3 steps] Multi-id verbs: `sampo task show IDS --section X` and `sampo task ls IDS` take several…
- T-5604 [FEATURE M, active, 3 steps] A PostToolUse note names the fitting tool the first time a session hand-runs what a card…
- decision 2026-11-22: T-5565: every grounded brainstorm idea is built, with no checklist page; the slate is ordered by how much each cuts the lead's own tokens and contex…
## Close fields
CHANGELOG: `sampo card help NAME` prints a card's call line from its schema (required and optional keys, one example) in three lines, and `sampo card call` prints its facts as compact JSON with empty values dropped (T-5608).
TITLE: sampo card help NAME prints a card's call line; card call prints compact facts (T-5608)
LESSON: Discovery and output should come from data the tool already holds (the card's schema, the facts), and a size claim needs a measurement on the real payload, not only on a fixture.
NUMBERS: py-callers facts text: 1762 → 1387 bytes, 21.3% smaller (indent=2 vs compact, measured on the real card with `plugin/bin/sampo card call py-callers name=_compact --json`)
DOCS: docs/map/files-lib-4.md (the fmcallcards verb list gains help NAME)
## Measurements
py-callers facts text: 1762 → 1387 bytes, 21.3% smaller (indent=2 vs compact, measured on the real card with `plugin/bin/sampo card call py-callers name=_compact --json`)
## Lessons
- Discovery and output should come from data the tool already holds (the card's schema, the facts), and a size claim needs a measurement on the real payload, not only on a fixture.
## Plan gaps
- failed first: step 1 RED first: test_callcards card_help (required key, optional key, 3-line cap on a card with many opt…
- failed first: step 2 callcards.py: help action (schema to at most 3 lines) and _compact(facts) used at callcards.py:1937…
## Files touched
- plugin/tests/test_callcards.py
- plugin/lib/sampo/callcards.py
- plugin/lib/sampo/cli.py
- docs/map/files-lib-4.md
- .fm-scratch/measure.py
