---
id: T-5600
type: FEATURE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:15Z
updated: 2026-11-22T20:29:56Z
builder_model: sonnet
base: 5d98f2aaf8180c24b3f45abdfcdd82a234ac68c4
base_tree: 13acb7d4a03abc4cf4d1e5f23eae367a45bfbd57
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-22T06:24:28Z
plan0_scope: []
review_tree: 36a326b6800c
changes_asked: a38aecccba8c362ba
changes_asked_at: 2026-11-22T06:37:42Z
changes_asked_tree: 36a326b6800c
builder_returned: 2026-11-22T06:49:27Z
reviewed_tip: 832e9d07a5018ee8ef06b04323f02fd586da0b06
accepted_at: 1795357067.2
lane_stop_tip: ee159a5cd2703e9a1f63f5635353b0a40603eec4
recoveries: [merge_conflict@2026-11-22T08:49:54Z, merge_conflict@2026-11-22T13:37:05Z]
pilot_for: 2026-11-22T06:49:27Z
lane_stop: merged 2026-11-22T15:10:10Z
ptier: normal
ptier_why: agent-driving prose: plugin/agents/fm-builder.md
verified: strong
unproven: [docs]
---
# Format-on-edit: after an Edit or Write of a .rs file the PostToolUse hook runs rustfmt…
## Raw request
> FEATURE: Format-on-edit: after an Edit or Write of a .rs file the PostToolUse hook runs rustfmt on that file (bounded, quiet), so builders stop running cargo fmt as separate turns. kith ran cargo fmt 532 times, 4.6 wall hours (~1.5M a day)
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
## Interpretation
Reading 1 (chosen): a built-in in the sync PostToolUseValidate path. After an Edit, Write or MultiEdit of a .rs file inside a project (plugin/lib/sampo/hooks.py:5302 post_tool_validate calls _onwrite, hooks.py:2877) run `rustfmt --edition E FILE` bounded by ONWRITE_TIMEOUT (hooks.py:2853, 5 s), quiet: nothing is said on success, and a rustfmt error, a timeout or no rustfmt on PATH is silent (never a block). E comes from the nearest Cargo.toml (its edition line, the workspace root's for a member, default 2021). A line in fm-builder.md tells builders the hook formats, so they stop running cargo fmt turns. Reading 2: register the project's own onwrite rule (`sampo check onwrite '*.rs' 'rustfmt {file}'`, hooks.py:2891-2901) in kith and write no code: ruled out, the edition would be fixed in the string, a parse error blocks the write mid-edit, and every new project must be set up by hand.
## Assumptions (confidence)
## Acceptance criteria
- [x] after an Edit or Write of a misformatted .rs file in a project the PostToolUseValidate hook runs rustfmt on it and the file on disk is formatted — verify with `python3 plugin/tests/run.py test_onwrite -k test_rust_file_is_formatted_on_write`
- [x] it is quiet and bounded: no output and no block on success, on a rustfmt error, on a timeout, or without rustfmt on PATH, and a clean file is left untouched — verify with `python3 plugin/tests/run.py test_onwrite -k test_rust_format_is_quiet_and_bounded`
- [x] the edition comes from the nearest Cargo.toml (workspace root for a member, default 2021) — verify with `python3 plugin/tests/run.py test_onwrite -k test_rust_edition_from_cargo_toml`
- [x] the builder contract tells builders the write hook formats .rs files so they stop running cargo fmt as separate turns — verify with `python3 plugin/tests/run.py test_onwrite -k test_builder_file_says_the_hook_formats_rust`
## Non-goals
No clippy, no cargo fmt of the whole workspace, no formatting of other languages. The 532 cargo fmt runs over 4.6 wall hours in kith (~1.5M a day) are the motive and the figure to re-measure, not a number a test asserts. A rustfmt failure is never a blocked write.
## Approach (options → choice → why)
1) use what exists: add _rustfmt(path) called from _onwrite (hooks.py:2877) after the built-in problem checks and before the project-rules loop (hooks.py:2889-2896), running through c.run_command (the project validators' runner, hooks.py:2896) with ONWRITE_TIMEOUT; PostToolUseValidate is already sync with a 30 s hook timeout (plugin/hooks/hooks.json:104-114) and reaches subagents too (test_onwrite.py:48). fails if: Claude Code rejects the model's next Edit of the file as modified since read after rustfmt rewrote it, which would cost more turns than cargo fmt did; so the hook runs rustfmt only when `rustfmt --check` reports a difference and a clean file is never touched. 2) the project's own onwrite rule, no code. fails if: each project must set it, the edition is a literal in the command, and a mid-edit parse error blocks the write (a non-zero exit blocks at hooks.py:2897-2900). 3) do less: a builder-contract line telling builders to run `rustfmt FILE` once before the commit instead of `cargo fmt` turns. fails if: it is still one turn per run, so kith's 532 cargo fmt runs only shrink. Choice 1 (85%): zero model turns, one bounded child process per .rs write, silent by construction; the rustfmt --check guard answers the one real risk.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_hooks.py, plugin/lib/sampo/core.py, plugin/lib/fmguard.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py; past FIXes T-3707, T-4021, T-4544, T-4826, T-4993.
## Execution prompt
## Steps
1. [x] failing tests first in plugin/tests/test_onwrite.py (class OnWrite, line 18; a stub `rustfmt` script first on PATH through self.hook(..., env={'PATH': ...}) so the tests need no toolchain): the four tests the criteria name
2. [x] hooks.py: _rust_edition(path) (walk up at most 8 folders for Cargo.toml, regex for edition, workspace fallback, default 2021) and _rustfmt(path) (shutil.which, `--check` first, then format, c.run_command with ONWRITE_TIMEOUT, all failures swallowed), called from _onwrite for .rs files inside the project root
3. [x] plugin/agents/fm-builder.md: one contract line that the write hook runs rustfmt on every .rs file written, so no separate cargo fmt turn; keep it before the 'Report in' paragraph (lanes.py:991 copies the contract into every brief)
4. [x] run test_onwrite and test_lanes -k test_every_contract_rule_is_in_the_builder_agent
## Resume here
<!-- auto -->
- 2026-11-22T06:39:08Z step 1/4: failing tests first in plugin/tests/test_onwrite.py (class OnWrite, line 18; a stub `rustfmt` script first on PATH through self.hook(..., env={'PATH': ...}) so the tests need no toolchain): the four tests the criteria name
- git: worktree-agent-aef804ac9ff11c1fd; 0 uncommitted
- touched since last checkpoint: .fm-scratch/probe/lib.rs, .fm-scratch/probe/child.rs
## Docs impact
plugin/agents/fm-builder.md (one contract line: the write hook runs rustfmt on .rs files, so no cargo fmt turn)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_onwrite -k test_rust -k test_builder_file_says_the_hook_formats_rust` → ✗ exit 1 · Ran 4 tests in 7.9s (4 jobs, 16 at a time; slowest: OnWrite.test_builder_file_says_the_hook_formats_rust 0s, OnWrite.test_rust_format_is_quiet_and_bounded 0s, OnWrite.test_rust_edition_from_cargo_toml 0s; cpu 5.0 s) / FAILED (3 classes: test_onwrite.OnWrite.test_builder_file_says_the_hook_formats_rust, test_onwrite.OnWrite.test_rust_edition_from_cargo_toml, test_onwrite.OnWrite.test_rust_file_is_formatted_on_write) [ran] [tree 372398abadf0] [world c30dcdb9a4] (2026-11-22T06:26:42Z)
- (step 2) `python3 plugin/tests/run.py test_onwrite -k test_rust` → exit 0 · Ran 3 tests in 9.7s (3 jobs, 16 at a time; slowest: OnWrite.test_rust_format_is_quiet_and_bounded 5s, OnWrite.test_rust_edition_from_cargo_toml 0s, OnWrite.test_rust_file_is_formatted_on_write 0s; cpu 1.9 s) / OK [ran] [tree b047e3528ad0] [world c30dcdb9a4] (2026-11-22T06:28:31Z)
- (step 4) `python3 plugin/tests/run.py test_onwrite test_lanes -k test_every_contract_rule_is_in_the_builder_agent -k test_rust -k test_builder_file_says_the_hook_formats_rust` → exit 0 · Ran 5 tests in 14.3s (5 jobs, 16 at a time; slowest: OnWrite.test_rust_format_is_quiet_and_bounded 5s, OnWrite.test_rust_file_is_formatted_on_write 0s, OnWrite.test_rust_edition_from_cargo_toml 0s; cpu 2.0 s; waited 10 s of 14 s wall for a slot (70%), 32 s summed over jobs) / OK [ran] [tree 6b865822c478] [world c30dcdb9a4] (2026-11-22T06:28:58Z)
- (step 4) `python3 plugin/tests/run.py test_onwrite` → exit 0 · Ran 14 tests in 30.6s (14 jobs, 16 at a time; slowest: OnWrite.test_rust_format_is_quiet_and_bounded 5s, OnWrite.test_a_project_validator_is_capped_at_five_seconds 5s, OnWrite.test_project_validator_registered_with_fm_check_onwrite 1s; cpu 12.3 s; waited 20 s of 31 s wall for a slot (66%), 142 s summed over jobs) / OK [ran] [tree 6b865822c478] [world c30dcdb9a4] (2026-11-22T06:29:35Z)
- (step 4) `python3 plugin/tests/run.py test_builder` → exit 0 · Ran 76 tests in 229.8s (53 jobs, 16 at a time; slowest: BuilderHook 11s, BuilderMark 3s, LaneMergeGate.test_merge_refuses_red 2s; cpu 47.8 s; waited 211 s of 230 s wall for a slot (92%), 2207 s summed over jobs); 34 more green in the cache / OK [ran] [tree 6b865822c478] [world c30dcdb9a4] (2026-11-22T06:33:34Z)
- (step 1) `python3 plugin/tests/run.py test_onwrite -k test_rust -k test_a_child -k test_a_symlink -k test_a_cargo -k test_the_edition` → ✗ exit 1 · Ran 7 tests in 19.2s (7 jobs, 16 at a time; slowest: OnWrite.test_rust_format_is_quiet_and_bounded 0s, OnWrite.test_rust_edition_from_cargo_toml 0s, O … red 0s; cpu 2.5 s; waited 16 s of 19 s wall for a slot (81%), 33 s summed over jobs) / FAILED (5 classes: test_onwrite.OnWrite.test_rust_format_is_quiet_and_bounded, test_onwrite.OnWrite.test_a_child_module_is_left_alone, test_onwrite.OnWrite.test_a_symlink_out_of_the_project_is_never_written_through, test_onwrite.OnWrite.test_the_edition_line_may_end_in_a_comment_or_use_single_quotes, test_onwrite.OnWrite.test_rust_file_is_formatted_on_write) [ran] [tree 356a967091b8] [world c30dcdb9a4] (2026-11-22T06:42:15Z)
- (step 2) `python3 plugin/tests/run.py test_onwrite -k test_rust -k test_a_child -k test_a_symlink -k test_a_cargo -k test_the_edition -k test_real_rustfmt` → exit 0 · Ran 8 tests in 18.5s (8 jobs, 16 at a time; slowest: OnWrite.test_rust_format_is_quiet_and_bounded 5s, OnWrite.test_the_edition_line_may_end_in_a_comment_or_use_single_quotes 0s, OnWrite.test_a_cargo_toml_above_the_project_is_ignored 0s; cpu 2.9 s; waited 16 s of 18 s wall for a slot (85%), 71 s summed over jobs) / OK [ran] [tree 6804d6c2beba] [world c30dcdb9a4] (2026-11-22T06:43:31Z)
- (step 4) `python3 plugin/tests/run.py test_onwrite` → exit 0 · Ran 19 tests in 37.5s (19 jobs, 16 at a time; slowest: OnWrite.test_a_project_validator_is_capped_at_five_seconds 6s, OnWrite.test_rust_format_is_quiet_and_bounded 6s, OnWrite.test_project_validator_registered_with_fm_check_onwrite 1s; cpu 14.0 s; waited 23 s of 37 s wall for a slot (62%), 266 s summed over jobs) / OK [ran] [tree 6804d6c2beba] [world c30dcdb9a4] (2026-11-22T06:44:15Z)
- (step 4) `python3 plugin/tests/run.py test_lanes -k test_every_contract_rule_is_in_the_builder_agent` → exit 0 · Ran 1 tests in 8.0s (1 jobs, 16 at a time; slowest: BuilderContractOneSource 0s; cpu 1.1 s; waited 6 s of 8 s wall for a slot (78%), 6 s summed over jobs) / OK [ran] [tree 6804d6c2beba] [world c30dcdb9a4] (2026-11-22T06:44:25Z)
- (audit intent) `re-read the brief's criteria against the round-1 fix diff` → format on Write/Edit as briefed; stdin only [tree 6804d6c2beba] (2026-11-22T06:52:03Z)
- (audit adversary) `checked the reviewer's HIGH/MED findings against the fix commit` → rustfmt never gets a path; symlink out of project skipped; 5 s deadline kills the group [tree 6804d6c2beba] (2026-11-22T06:52:04Z)
- (audit edge) `walked the new tests for empty, oversized and escape inputs` → parent Cargo.toml, comment and quote edition lines, child module covered [tree 6804d6c2beba] (2026-11-22T06:52:04Z)
- (audit operator) `read the user-visible notes and refusals the change prints` → reformat says 're-read before next Edit' and logs one event [tree 6804d6c2beba] (2026-11-22T06:52:05Z)
- (audit maintainer) `read the touched functions for clarity and shared helpers` → Popen direct, no run_command walk; edition walk bounded at 16 [tree 6804d6c2beba] (2026-11-22T06:52:05Z)
- (step 1) `python3 plugin/tests/run.py test_onwrite` → exit 0 · Ran 19 tests in 37.9s (19 jobs, 16 at a time; slowest: OnWrite.test_rust_format_is_quiet_and_bounded 6s, OnWrite.test_a_project_validator_is_capped_at_five_seconds 5s, OnWrite.test_foremans_own_skills_agents_and_json_pass 1s; cpu 13.6 s; waited 18 s of 38 s wall for a slot (47%), 149 s summed over jobs) / OK [ran] [tree 029dce4c32a6] [world c30dcdb9a4] (2026-11-22T08:53:43Z)
- (step 3) `python3 plugin/tests/run.py test_onwrite -k test_builder_file_says_the_hook_formats_rust` → exit 0 · Ran 1 tests in 3.2s (1 jobs, 16 at a time; slowest: OnWrite 0s; cpu 1.2 s) / OK [ran] [tree 029dce4c32a6] [world c30dcdb9a4] (2026-11-22T08:53:47Z)
- (audit intent) `lead re-audit after the conflict recovery: the original lane review stands; read the merge` → rustfmt on .rs writes; the fm-builder.md conflict kept both lines (report cap and rustfmt contract) [tree 029dce4c32a6] (2026-11-22T08:54:55Z)
- (audit adversary) `lead read _rustfmt` → argv list, stdin only (rustfmt never sees the path), symlinks out of the project skipped, 5 s timeout, process-group kill [tree 029dce4c32a6] (2026-11-22T08:54:55Z)
- (audit edge) `builder ran test_onwrite (19 tests) on the merged tip` → format on write, quiet and bounded, edition from Cargo.toml, contract line all green [tree 029dce4c32a6] (2026-11-22T08:54:55Z)
- (audit operator) `lead checked cost` → one rustfmt per .rs write only when rustfmt exists; a clean file is never rewritten [tree 029dce4c32a6] (2026-11-22T08:54:56Z)
- (audit maintainer) `lead read the diff stat` → 3 files: hooks.py +78, test_onwrite +159, one contract line [tree 029dce4c32a6] (2026-11-22T08:54:56Z)
- (audit intent) `recovery merged the accepted branch (ee159a5cd) onto trunk's fm-builder.md; test_onwrite 19 OK (4 criteria); builder-contract test green; shape trio green` → pass: an Edit or Write of a .rs file runs rustfmt quietly and bounded, edition from the nearest Cargo.toml [tree ad38bd6b987a] (2026-11-22T14:17:45Z)
- (audit adversary) `checked the path input` → pass: argv element only, never a shell [tree ad38bd6b987a] (2026-11-22T14:17:45Z)
- (audit edge) `checked a clean file and a missing rustfmt` → pass: --check first so a clean file is never rewritten; any error or timeout is silent and the write goes through [tree ad38bd6b987a] (2026-11-22T14:17:45Z)
- (audit operator) `checked cost` → pass: one 5 s-capped child per .rs write only when --check shows a diff; kith ran cargo fmt 532 times (4.6 wall hours) [tree ad38bd6b987a] (2026-11-22T14:17:45Z)
- (audit maintainer) `read _rustfmt, _rust_edition, the contract line` → pass: trunk's review-fix and LENSES lines kept beside the rustfmt line [tree ad38bd6b987a] (2026-11-22T14:17:46Z)
- (ac 1) `python3 plugin/tests/run.py test_onwrite -k test_rust_file_is_formatted_on_write` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: OnWrite 0s; cpu 1.2 s) / OK [ran] [tree 236116c24401] [world c30dcdb9a4] (2026-11-22T18:28:42Z)
- (ac 2) `python3 plugin/tests/run.py test_onwrite -k test_rust_format_is_quiet_and_bounded` → exit 0 · Ran 1 tests in 6.7s (1 jobs, 16 at a time; slowest: OnWrite 5s; cpu 1.2 s) / OK [ran] [tree 236116c24401] [world c30dcdb9a4] (2026-11-22T18:28:42Z)
- (ac 3) `python3 plugin/tests/run.py test_onwrite -k test_rust_edition_from_cargo_toml` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: OnWrite 0s; cpu 1.2 s) / OK [ran] [tree 236116c24401] [world c30dcdb9a4] (2026-11-22T18:28:42Z)
- (ac 4) `python3 plugin/tests/run.py test_onwrite -k test_builder_file_says_the_hook_formats_rust` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: OnWrite 0s; cpu 1.1 s) / OK [ran] [tree 236116c24401] [world c30dcdb9a4] (2026-11-22T18:28:42Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 832e9d07a)` → as recorded before the merge, after lane tip 832e9d07a [tree 236116c24401] (2026-11-22T18:28:42Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 832e9d07a)` → as recorded before the merge, after lane tip 832e9d07a [tree 236116c24401] (2026-11-22T18:28:42Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 832e9d07a)` → as recorded before the merge, after lane tip 832e9d07a [tree 236116c24401] (2026-11-22T18:28:42Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 832e9d07a)` → as recorded before the merge, after lane tip 832e9d07a [tree 236116c24401] (2026-11-22T18:28:42Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 832e9d07a)` → as recorded before the merge, after lane tip 832e9d07a [tree 236116c24401] (2026-11-22T18:28:42Z)
## Log
- 2026-11-22T06:07:15Z created
- 2026-11-22T06:23:50Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5600.builder.md
- 2026-11-22T06:24:28Z focused
- 2026-11-22T06:24:28Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-22T06:33:58Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T06:49:28Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T08:22:22Z land: parked: conflicts with an earlier lane in the train: plugin/agents/fm-builder.md
- 2026-11-22T08:49:54Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-aef804ac9ff11c1fd removed, work kept on worktree-agent-aef804ac9ff11c1fd — recovery 1 of 2: merge conflict
- 2026-11-22T08:49:57Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5600.builder.md
- 2026-11-22T08:50:52Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a85d1909a957d76ab: its start point is now this checkout's (was 19f47b5ba); work done in the other is not in this diff
- 2026-11-22T08:50:52Z focused
- 2026-11-22T08:54:03Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T13:20:58Z land: parked: conflicts with foreman/build: plugin/agents/fm-builder.md
- 2026-11-22T13:37:05Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a85d1909a957d76ab removed, work kept on worktree-agent-a85d1909a957d76ab — recovery 2 of 2: merge conflict
- 2026-11-22T13:39:14Z recover at 07:37 removed the lane and its re-brief was refused by the land backlog gate; the reviewed work (tip ee159a5cd) is on branch worktree-agent-a85d1909a957d76ab: the next builder merges it first, then foreman/build (conflict in plugin/agents/fm-builder.md)
- 2026-11-22T14:14:29Z set priority=urgent
- 2026-11-22T14:14:31Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5600.builder.md
- 2026-11-22T14:14:52Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-ab415976e1c99ac55: its start point is now this checkout's (was 3044b01d7); work done in the other is not in this diff
- 2026-11-22T14:14:52Z focused
- 2026-11-22T14:17:31Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T15:10:10Z merged worktree-agent-ab415976e1c99ac55 in merge train
- 2026-11-22T18:28:49Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T18:28:55Z done
- 2026-11-22T18:28:55Z land: close commit pending
- 2026-11-22T20:29:54Z committed a78566e79 (1 file)
- 2026-11-22T20:29:56Z land: close committed
- 2026-11-22T20:29:56Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ab415976e1c99ac55
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5592 [PERFORMANCE M, active, 4 steps] Nav-batching nudge: a PostToolUse counter notes after 3 back-to-back single-read turns…
- T-5597 [PERFORMANCE M, active, 4 steps] Big-Read auto-limit: a refused whole-file Read over the size cap is rewritten through…
- T-5593 [PERFORMANCE M, active, 4 steps] One-call waits: a `sampo wait` verb (job id, pid or file condition, up to 570 s, returns…
- decision 2026-11-22: T-5565: every grounded brainstorm idea is built, with no checklist page; the slate is ordered by how much each cuts the lead's own tokens and contex…
## Close fields
CHANGELOG: The write hook runs rustfmt on a .rs file after an Edit or Write, quietly and bounded, so builders stop running cargo fmt as turns (T-5600).
TITLE: Format-on-edit: the write hook runs rustfmt on a changed .rs file (T-5600)
LESSON: A formatter that runs on every write must never block it or say anything, must cap its own time, and should check before it writes so a clean file is never touched.
NUMBERS: none: the cargo fmt savings (532 runs, 4.6 wall hours in kith) are re-measured after the land, not asserted by a test
DOCS: plugin/agents/fm-builder.md (one contract line: the write hook runs rustfmt on .rs files, so no cargo fmt turn)
## Measurements
none: the cargo fmt savings (532 runs, 4.6 wall hours in kith) are re-measured after the land, not asserted by a test
## Lessons
- A formatter that runs on every write must never block it or say anything, must cap its own time, and should check before it writes so a clean file is never touched.
## Plan gaps
- failed first: step 1 failing tests first in plugin/tests/test_onwrite.py (class OnWrite, line 18; a stub `rustfmt` scrip…
## Files touched
- plugin/tests/test_onwrite.py
- ANDON.md
- plugin/lib/sampo/hooks.py
- plugin/agents/fm-builder.md
- .fm-scratch/probe/lib.rs
- .fm-scratch/probe/child.rs
