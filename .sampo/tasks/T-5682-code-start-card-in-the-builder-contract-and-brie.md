---
id: T-5682
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/agents/fm-builder.md, plugin/tests/test_lanes.py, plugin/tests/test_builder.py]
depends_on: []
source: user
created: 2026-11-22T06:09:12Z
updated: 2026-11-22T20:30:07Z
builder_model: haiku
base: 91d6c91699e50cc4dc1a9b07e3f2feea4774b8a8
base_tree: 0ab6f6078ba0d104f4f3b22bacfc5291b4bbeabd
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-11-22T06:28:40Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/agents/fm-builder.md]
review_tree: c629e876edb8
changes_asked: a3c1da602d6241ee0
changes_asked_at: 2026-11-22T06:42:20Z
changes_asked_tree: c629e876edb8
builder_returned: 2026-11-22T07:10:00Z
reviewed_tip: 0bcce438e2426f77405aa3146056741c18f6e3da
accepted_at: 1795331465.6
lane_stop: merged 2026-11-22T08:00:16Z
ptier: normal
ptier_why: agent-driving prose: plugin/agents/fm-builder.md
verified: strong
unproven: [docs, perf-typed]
---
# Code-start card in the builder contract and brief: the brief carries the outline of each…
## Raw request
> PERFORMANCE: Code-start card in the builder contract and brief: the brief carries the outline of each scoped file and the callers of the named functions (sampo outline, sampo sym), so builders stop opening with grep, sed and whole-file Reads; 0 of 100 builders used sampo outline or the calling cards; grep, sed and Read turns cost 36 Mtok a day (~8 Mtok a day)
> CONTEXT: the user 2026-11-22: "automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "pedal to the metal". Mined from 331 subagent transcripts (2026-11-18 to 11-21) in ~/.cache/claude-ops/automation-builders.md; savings in Mtok a day of cache reads, ~170 a day in all.
## Interpretation
Reading 1: the brief gains a Where things are section (lanes.py code_context :3089 is the neighbour, T-5498) with, for each concrete scope file (CODE_SCOPE_MAX 8, lanes.py:2989), its outline at the base (name and first-last line of each def or class, from _defs lanes.py:3020 over _source :3009, so no checkout read) and, for each function the title or steps name, up to 4 callers (file:line and the enclosing def) found with a bounded git grep at the base; and the contract gains a card: start from the brief outline and callers, use sampo sym PATH:NAME (body, uses, callers, instr.py:174-234) or sampo outline PATH (map.py:867) then Read with offset and limit, never a whole-file Read of a file over 400 lines. Reading 2: a guard that refuses whole-file Reads. Ruled out: a note for it already exists (hooks.py:2940 _big_read_note, BIG_READ 600 lines) and refusing is a guard-level change this task is not. Today the brief carries named function bodies only and nothing when no scope function is named (code_context returns [] then).
## Assumptions (confidence)
## Acceptance criteria
- [x] the brief lists the outline (def names with first-last lines, capped with the count left out) of each concrete scope file as it stands at the base — verify with `python3 plugin/tests/run.py test_lanes -k test_brief_carries_the_outline_of_each_scope_file`
- [x] the brief lists up to 4 callers, with file:line, of each function the steps name, found at the base, and stays inside its byte caps with the existing Code to start from section unchanged — verify with `python3 plugin/tests/run.py test_lanes -k test_brief_carries_the_callers_of_the_named_functions`
- [x] the builder contract carries a code-start card: use the brief outline and callers, sampo sym, sampo outline, Read with offset and limit; and the pinned contract tests still pass — verify with `python3 plugin/tests/run.py test_builder -k test_the_contract_has_a_code_start_card`
- [x] grep, sed and Read turns cost 36 Mtok a day (aim ~8 Mtok a day): the added brief text is bounded so that saving is not paid back in brief bytes: the outline and callers sections together stay under 4,000 bytes — verify with `python3 plugin/tests/run.py test_lanes -k test_the_outline_and_callers_sections_stay_under_their_caps`
## Non-goals
No guard or hook that refuses Reads. No change to code_context bodies or CODE_MAX. No callers across repos or for a function the steps do not name. Not the contract copy (T-5595) or the opening calls (T-5594).
## Approach (options → choice → why)
1) Callers by running sampo sym per function inside builder_brief. Fails if it scans the whole repo per function (instr.py:213-232 walks files): seconds per brief on a 6,000-line module with 6 functions, and sampo lane brief is interactive.
2) Use what exists: outline lines from _defs/_source at the base (lanes.py:3009-3053, one git show per scope file, credential and binary files skipped by is_credential :2998) and callers from one bounded c._git grep call per named function (timeout 10 s as _source does), written into the brief inside their own caps: outlines at most 2,500 bytes in all (60 defs per file, nested defs dropped past that), callers at most 1,500 (4 per function, 6 functions) so CODE_MAX (:2986, asserted by test_lanes.py:974-990) stays what it is; plus the card as one rule in fm-builder.md. Fails if a scope file has hundreds of defs (lanes.py has 291): the cap cuts it and says how many were left out.
3) Do less: the card in the contract only, the brief unchanged. Costs nothing, but the builder must still ask for the outline: 0 of 100 builders called sampo outline or the calling cards, so it fails the aim.
Choice 2 (85%): everything it needs is already in lanes.py and runs from git at the base.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py; past FIXes T-3994, T-3995, T-4826, T-5444, T-5471.
## Execution prompt
## Steps
1. [x] Tests first (red) in plugin/tests/test_lanes.py beside test_brief_carries_code (:960-990, class Lanes :32; helpers _commit_files and _task_brief :992-1010): test_brief_carries_the_outline_of_each_scope_file (two scope files, one with 70 defs: capped, count named, a credential-named file skipped) and test_brief_carries_the_callers_of_the_named_functions (a caller in another file; 4 shown, more counted); plugin/tests/test_builder.py Brief class gets test_the_contract_has_a_code_start_card
2. [x] lanes.py: add outline_lines(root, base, scope) using _source (:3009) and _defs (:3020) and callers_lines(root, base, names) using one c._git grep -n -w per name with timeout 10 (the names are the same strong or underscore words code_context ranks, :3089-3143); constants OUTLINE_MAX = 2500, CALLERS_MAX = 1500 next to CODE_MAX (:2986); builder_brief adds the two sections after code_context (:3306) as Where things are and Callers of the named functions, nothing when there is nothing to list; every string through c.plain and c.fit as code_context does
3. [x] plugin/agents/fm-builder.md: one rule (the code-start card): the brief names where things are and who calls what you change; for more use sampo sym PATH:NAME or sampo outline PATH, then Read with offset and limit; a whole-file Read of a file over 400 lines costs every later turn. Keep it under 450 bytes; the rule list test (test_lanes.py:1719) follows the file
4. [x] Run test_lanes -k test_brief_carries, test_builder -k Brief, test_lanes -k BuilderContractOneSource; note one real brief size before and after for NUMBERS
## Resume here
<!-- auto -->
- 2026-11-22T06:49:31Z step 1/4: Tests first (red) in plugin/tests/test_lanes.py beside test_brief_carries_code (:960-990, class Lanes :32; helpers _commit_files and _task_brief :992-1010): test_brief_carries_the_outline_of_each_scope_file (two scope files, one with 70 defs: capped, count named, a credential-named file skipped) and test_brief_carries_the_callers_of_the_named_functions (a caller in another file; 4 shown, more counted); plugin/tests/test_builder.py Brief class gets test_the_contract_has_a_code_start_card
- git: worktree-agent-a65caa9f90be79286; 2 uncommitted: plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py
- touched since last checkpoint: plugin/tests/test_lanes.py, plugin/lib/sampo/lanes.py
## Docs impact
none: the brief text and the builder contract are unchanged this round.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes -k test_brief_carries_the_outline_of_each_scope_file` → ✗ exit 1 · Ran 1 tests in 9.6s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 4.7 s) / FAILED (1 classes: test_lanes.Lanes) [ran] [tree ac97fe064bac] [world c30dcdb9a4] (2026-11-22T06:32:06Z)
- (step 1) `python3 plugin/tests/run.py test_builder -k test_the_contract_has_a_code_start_card` → ✗ exit 1 · Ran 1 tests in 2.6s (1 jobs, 16 at a time; slowest: Brief 0s; cpu 1.1 s) / FAILED (1 classes: test_builder.Brief) [ran] [tree ac97fe064bac] [world c30dcdb9a4] (2026-11-22T06:32:13Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k test_brief_carries` → exit 0 · Ran 3 tests in 14.5s (3 jobs, 16 at a time; slowest: Lanes.test_brief_carries_code 1s, Lanes.test_brief_carries_the_outline_of_each_scope_file 1s, Lanes.test_brief_carries_the_callers_of_the_named_functions 0s; cpu 2.3 s; waited 12 s of 15 s wall for a slot (83%), 35 s summed over jobs) / OK [ran] [tree 42a1c8124d91] [world c30dcdb9a4] (2026-11-22T06:35:16Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k test_the_outline_and_callers_sections_stay_under_their_caps` → exit 0 · Ran 1 tests in 3.0s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.3 s) / OK [ran] [tree 42a1c8124d91] [world c30dcdb9a4] (2026-11-22T06:35:25Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k test_the_outline_and_callers_sections_stay_under_their_caps` → exit 0 · Ran 1 tests in 3.0s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.3 s) / OK [ran] [tree 42a1c8124d91] [world c30dcdb9a4] (2026-11-22T06:35:25Z)
- (step 3) `python3 plugin/tests/run.py test_builder -k test_the_contract_has_a_code_start_card` → exit 0 · Ran 1 tests in 5.4s (1 jobs, 16 at a time; slowest: Brief 0s; cpu 1.1 s) / OK [ran] [tree c629e876edb8] [world c30dcdb9a4] (2026-11-22T06:36:01Z)
- (step 4) `python3 plugin/tests/run.py test_builder -k Brief` → exit 0 · Ran 11 tests in 17.4s (1 jobs, 16 at a time; slowest: Brief 4s; cpu 2.9 s; waited 12 s of 17 s wall for a slot (71%), 12 s summed over jobs) / OK [ran] [tree c629e876edb8] [world c30dcdb9a4] (2026-11-22T06:36:25Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k test_brief_carries_the_outline_of_each_scope_file` → exit 0 · Ran 1 tests in 5.8s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.3 s) / OK [ran] [tree c629e876edb8] [world c30dcdb9a4] (2026-11-22T06:37:05Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k test_brief_carries_the_callers_of_the_named_functions` → exit 0 · Ran 1 tests in 2.4s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.2 s) / OK [ran] [tree c629e876edb8] [world c30dcdb9a4] (2026-11-22T06:37:09Z)
- (ac 3) `python3 plugin/tests/run.py test_builder -k test_the_contract_has_a_code_start_card` → exit 0 · Ran 1 tests in 8.4s (1 jobs, 16 at a time; slowest: Brief 0s; cpu 1.1 s; waited 7 s of 8 s wall for a slot (79%), 7 s summed over jobs) / OK [ran] [tree c629e876edb8] [world c30dcdb9a4] (2026-11-22T06:37:21Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k test_the_outline_and_callers_sections_stay_under_their_caps` → exit 0 · Ran 1 tests in 2.5s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.4 s) / OK [ran] [tree c629e876edb8] [world c30dcdb9a4] (2026-11-22T06:37:26Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k outline -k callers -k caps -k verdict -k deadline` → ✗ exit 1 · Ran 10 tests in 28.0s (10 jobs, 16 at a time; slowest: Lanes.test_brief_carries_the_callers_of_the_named_functions 1s, Lanes.test_the_outline_and_call … 28 s wall for a slot (79%), 90 s summed over jobs) / FAILED (7 classes: test_lanes.Lanes.test_a_spent_callers_deadline_lists_no_callers, test_lanes.Lanes.test_the_callers_name_only_defs_of_the_scope_files_of_four_or_more_characters, test_lanes.Lanes.test_the_callers_read_stops_at_200_lines, test_lanes.Lanes.test_the_credential_verdict_is_asked_once_per_path, test_lanes.Lanes.test_the_outline_and_callers_sections_stay_under_their_caps, +2 more) [ran] [tree 8911d413a951] [world c30dcdb9a4] (2026-11-22T06:47:14Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k outline -k callers -k caps -k verdict -k deadline` → ✗ exit 1 · Ran 10 tests in 10.5s (10 jobs, 16 at a time; slowest: Lanes.test_the_callers_read_stops_at_200_lines 1s, SelfChangeGate.test_a_branch_verdict_that_is … ons_stay_under_their_caps 1s; cpu 4.4 s) / FAILED (7 classes: test_lanes.Lanes.test_the_outline_and_callers_sections_stay_under_their_caps, test_lanes.Lanes.test_the_callers_read_stops_at_200_lines, test_lanes.Lanes.test_the_credential_verdict_is_asked_once_per_path, test_lanes.Lanes.test_the_outline_lists_top_level_defs_before_nested_ones, test_lanes.Lanes.test_the_callers_name_only_defs_of_the_scope_files_of_four_or_more_characters, +2 more) [ran] [tree 37cc89193171] [world c30dcdb9a4] (2026-11-22T06:47:35Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k outline -k callers -k caps -k verdict -k deadline` → exit 0 · Ran 10 tests in 5.8s (10 jobs, 16 at a time; slowest: Lanes.test_the_callers_name_only_defs_of_the_scope_files_of_four_or_more_characters 1s, Lanes.test_the_outline_and_callers_sections_stay_under_their_caps 1s, SelfChangeGate.test_a_branch_verdict_that_isnt_a_string_refuses_and_an_old_inability_doesnt 1s; cpu 4.0 s) / OK [ran] [tree b21302cf2fd3] [world c30dcdb9a4] (2026-11-22T06:52:36Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k test_brief_carries_the_outline_of_each_scope_file` → exit 0 · Ran 1 tests in 21.8s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 1.3 s; waited 20 s of 22 s wall for a slot (92%), 20 s summed over jobs) / OK [ran] [tree b21302cf2fd3] [world c30dcdb9a4] (2026-11-22T07:02:06Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k test_brief_carries_the_callers_of_the_named_functions` → exit 0 · Ran 1 tests in 21.9s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 1.3 s; waited 20 s of 22 s wall for a slot (92%), 20 s summed over jobs) / OK [ran] [tree b21302cf2fd3] [world c30dcdb9a4] (2026-11-22T07:02:30Z)
- (ac 3) `python3 plugin/tests/run.py test_builder -k test_the_contract_has_a_code_start_card` → exit 0 · Ran 1 tests in 8.3s (1 jobs, 16 at a time; slowest: Brief 1s; cpu 1.2 s; waited 6 s of 8 s wall for a slot (67%), 6 s summed over jobs) / OK [ran] [tree b21302cf2fd3] [world c30dcdb9a4] (2026-11-22T07:02:42Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k test_the_outline_and_callers_sections_stay_under_their_caps` → exit 0 · Ran 1 tests in 4.0s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.2 s) / OK [ran] [tree b21302cf2fd3] [world c30dcdb9a4] (2026-11-22T07:03:25Z)
- (audit intent) `read the brief's criteria against the lane's final diff` → brief carries outline and callers of scope files [tree edad69567874] (2026-11-22T07:11:04Z)
- (audit adversary) `checked the reviewer's HIGH/MED findings against the final commit` → credential verdict memoized; GIT_* stripped; one 10 s deadline [tree edad69567874] (2026-11-22T07:11:04Z)
- (audit edge) `walked the tests for empty, oversized and odd inputs` → short names dropped; caps 800 and 1200 bytes with roll-over [tree edad69567874] (2026-11-22T07:11:04Z)
- (audit operator) `read the output and refusals a user sees` → outline 2271 to 1146 B on a real task [tree edad69567874] (2026-11-22T07:11:04Z)
- (audit maintainer) `read the touched functions for clarity and shared helpers` → code_context and callers share _task_words [tree edad69567874] (2026-11-22T07:11:05Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k test_brief_carries_the_outline_of_each_scope_file` → ✗ exit 1 · Ran 1 tests in 2.3s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 1.2 s) / FAILED (1 classes: test_lanes.Lanes) [ran] [tree 520f237b54ea] [world c30dcdb9a4] (2026-11-22T08:22:19Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k test_brief_carries_the_callers_of_the_named_functions` → ✗ exit 1 · Ran 1 tests in 2.3s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 1.3 s) / FAILED (1 classes: test_lanes.Lanes) [ran] [tree 520f237b54ea] [world c30dcdb9a4] (2026-11-22T08:22:19Z)
- (ac 3) `python3 plugin/tests/run.py test_builder -k test_the_contract_has_a_code_start_card` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: Brief 0s; cpu 1.1 s) / OK [ran] [tree 520f237b54ea] [world c30dcdb9a4] (2026-11-22T08:22:19Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k test_the_outline_and_callers_sections_stay_under_their_caps` → ✗ exit 1 · Ran 1 tests in 3.2s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 1.3 s) / FAILED (1 classes: test_lanes.Lanes) [ran] [tree 520f237b54ea] [world c30dcdb9a4] (2026-11-22T08:22:19Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k test_brief_carries_the_outline_of_each_scope_file` → ✗ exit 1 · Ran 1 tests in 2.7s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.3 s) / FAILED (1 classes: test_lanes.Lanes) [ran] [tree 595cc0981255] [world c30dcdb9a4] (2026-11-22T11:57:43Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k test_brief_carries_the_callers_of_the_named_functions` → ✗ exit 1 · Ran 1 tests in 3.0s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.3 s) / FAILED (1 classes: test_lanes.Lanes) [ran] [tree 595cc0981255] [world c30dcdb9a4] (2026-11-22T11:57:43Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k test_the_outline_and_callers_sections_stay_under_their_caps` → ✗ exit 1 · Ran 1 tests in 2.6s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.3 s) / FAILED (1 classes: test_lanes.Lanes) [ran] [tree 595cc0981255] [world c30dcdb9a4] (2026-11-22T11:57:43Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k test_brief_carries_the_outline_of_each_scope_file` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.3 s) / OK [ran] [tree 3f96dd53ea08] [world c30dcdb9a4] (2026-11-22T18:44:05Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k test_brief_carries_the_callers_of_the_named_functions` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.4 s) / OK [ran] [tree 3f96dd53ea08] [world c30dcdb9a4] (2026-11-22T18:44:05Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k test_the_outline_and_callers_sections_stay_under_their_caps` → exit 0 · Ran 1 tests in 2.4s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.4 s) / OK [ran] [tree 3f96dd53ea08] [world c30dcdb9a4] (2026-11-22T18:44:05Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0bcce438e)` → as recorded before the merge, after lane tip 0bcce438e [tree 3f96dd53ea08] (2026-11-22T18:44:05Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0bcce438e)` → as recorded before the merge, after lane tip 0bcce438e [tree 3f96dd53ea08] (2026-11-22T18:44:05Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0bcce438e)` → as recorded before the merge, after lane tip 0bcce438e [tree 3f96dd53ea08] (2026-11-22T18:44:05Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0bcce438e)` → as recorded before the merge, after lane tip 0bcce438e [tree 3f96dd53ea08] (2026-11-22T18:44:05Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0bcce438e)` → as recorded before the merge, after lane tip 0bcce438e [tree 3f96dd53ea08] (2026-11-22T18:44:05Z)
## Log
- 2026-11-22T06:09:12Z created
- 2026-11-22T06:20:59Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/agents/fm-builder.md']
- 2026-11-22T06:21:04Z planned: it has criteria and steps
- 2026-11-22T06:21:17Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5682.builder.md
- 2026-11-22T06:28:40Z focused
- 2026-11-22T06:28:40Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-11-22T06:31:45Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/agents/fm-builder.md', 'plugin/tests/test_lanes.py', 'plugin/tests/test_builder.py']
- 2026-11-22T07:10:01Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T08:00:16Z merged worktree-agent-a65caa9f90be79286 in merge train
- 2026-11-22T08:22:19Z land: close refused: T-5682 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_lanes -k test_brief_carries_the_outline_of_each_scope_file → ✗ exit 1 · Ran 1 tests in 2.3s (1 jobs, 16 at a time; slowest: Lanes 0s; cpu 1.2 s) / FAILED (1 classes: test_lanes.Lanes); test_lanes.Lanes; ac 2: python3 plugin/tests/run.py test_lanes -k test_brief_carries_the_callers_of_the_named_functions → ✗ exit 1 · … @ e7ca2fdf391b 0bcce438e ce39acb3012d
- 2026-11-22T11:57:43Z land: close refused: T-5682 not finished; failing (recorded):; ac 1: python3 plugin/tests/run.py test_lanes -k test_brief_carries_the_outline_of_each_scope_file → ✗ exit 1 · Ran 1 tests in 2.7s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.3 s) / FAILED (1 classes: test_lanes.Lanes); test_lanes.Lanes; ac 2: python3 plugin/tests/run.py test_lanes -k test_brief_carries_the_callers_of_the_named_functions → ✗ exit 1 · … @ 61d1bda44530 0bcce438e 5af88468e98d
- 2026-11-22T18:44:14Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T18:44:21Z done
- 2026-11-22T18:44:21Z land: close commit pending
- 2026-11-22T20:30:05Z committed 5f788911d (1 file)
- 2026-11-22T20:30:06Z land: close committed
- 2026-11-22T20:30:07Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a65caa9f90be79286
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5685 [PERFORMANCE M, active, 4 steps] One short startup line for fm-* agents: the SessionStart and compaction context for…
- T-5597 [PERFORMANCE M, active, 4 steps] Big-Read auto-limit: a refused whole-file Read over the size cap is rewritten through…
- T-5684 [PERFORMANCE M, planned, 4 steps] Resume brief for recovered lanes: a recovered lane's brief carries what the last builder…
- decision 2026-11-22: Recommendation: build in this order: the user's own asks first (T-5494), the event-driven lane (T-5495), builders write close material (T-5496), eve…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_accept_shape.py, plugin/tests/test_affected_rules.py, plugin/tests/test_agents.py, plugin/tests/test_audi…
## Close fields
CHANGELOG: The brief's section caps are now 800 and 1200 bytes, with callers filtered to code and to strong scope defs (T-5682).
TITLE: Brief map and callers: code first, scope defs only, 800 and 1200 byte caps (T-5682)
LESSON: Cap a brief section by bytes and measure both sides on real tasks; a grep that reads docs and archives first is noise.
NUMBERS: outline bytes on T-2373 and T-3249: 2271→1146 and 2259→1152 (section bytes from the 049d4bbda code and the new code, same base); callers bytes on T-2373: 1405→0.
DOCS: none: the brief text and the builder contract are unchanged this round.
## Measurements
outline bytes on T-2373 and T-3249: 2271→1146 and 2259→1152 (section bytes from the 049d4bbda code and the new code, same base); callers bytes on T-2373: 1405→0.
## Lessons
- Cap a brief section by bytes and measure both sides on real tasks; a grep that reads docs and archives first is noise.
## Plan gaps
- failed first: step 1 Tests first (red) in plugin/tests/test_lanes.py beside test_brief_carries_code (:960-990, class Lan…
## Files touched
- plugin/tests/test_lanes.py
- plugin/tests/test_builder.py
- plugin/lib/sampo/lanes.py
- plugin/agents/fm-builder.md
- .fm-scratch/measure_brief.py
