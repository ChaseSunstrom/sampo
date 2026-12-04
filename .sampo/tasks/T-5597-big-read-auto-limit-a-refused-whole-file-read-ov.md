---
id: T-5597
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T06:07:15Z
updated: 2026-11-30T06:55:23Z
builder_model: haiku
base: 91d6c91699e50cc4dc1a9b07e3f2feea4774b8a8
base_tree: 0ab6f6078ba0d104f4f3b22bacfc5291b4bbeabd
predict_minutes: 44
predict_attempts: 1
plan0_at: 2026-11-22T06:24:22Z
plan0_scope: []
review_tree: 435e1ba91935
changes_asked: af618be391837f045
changes_asked_at: 2026-11-22T06:38:22Z
changes_asked_tree: 435e1ba91935
builder_returned: 2026-11-22T06:45:02Z
reviewed_tip: 2406cb518640ca52f086e80e9e1ccea5f3a210c3
accepted_at: 1795329983.7
lane_stop: merged 2026-11-22T08:00:15Z
verified: strong
unproven: [docs, meaning, perf-typed, red]
---
# Big-Read auto-limit: a refused whole-file Read over the size cap is rewritten through…
## Raw request
> PERFORMANCE: Big-Read auto-limit: a refused whole-file Read over the size cap is rewritten through updatedInput to limit=250 with a trailer naming sampo outline and the next offset; subagent whole-file Reads over 8 KB get the same. 330 whole-file Reads over 8 KB; cuts builder compactions (~1.4M a day)
> CONTEXT: the user 2026-11-22: "read all of your past tool calls and turns and all of the other sessions too, and see how we can automate as much as possible with cards, hooks, etc. So you dont get fed unnecessary context and waste turns, same with builders" and "I want to hit the pedal to the metal". Mined in ~/.cache/claude-ops/automation-lead.md and automation-sessions.md (savings in input-equivalent tokens a day; the lead spends ~31M a day, kith ~166M).
## Interpretation
Reading 1 (chosen): replace the Read hook's outline refusal with a rewrite. In bypass mode a whole-file Read the hook would refuse (plugin/lib/sampo/hooks.py:4508 _outline_first, wired in the Read branch at hooks.py:3216-3232: no offset, limit, pages or allow_large, 600+ lines, first time per agent) is answered with updatedInput limit 250 plus an additionalContext trailer naming `sampo outline PATH`, the next offset (251) and allow_large for the whole file; and a subagent's whole-file Read of a file over 8 KB and over 250 lines gets the same every time. Elsewhere (other permission modes) the refusal stays as it is today. Reading 2: the 'size cap' is Claude Code's own Read error at 25k tokens, rewritten after it fails: ruled out, no hook can rewrite a call that already failed, and PostToolUseFailure only sees the error.
## Assumptions (confidence)
## Acceptance criteria
- [x] in bypass mode a whole-file Read of a file over the cap is answered with updatedInput limit 250 and a trailer naming `sampo outline` and the next offset — verify with `python3 plugin/tests/run.py test_big_read -k test_whole_read_is_rewritten_to_250_lines`
- [x] a subagent's whole-file Read over 8 KB (and over 250 lines) gets the same rewrite every time — verify with `python3 plugin/tests/run.py test_big_read -k test_subagent_whole_read_over_8kb_is_rewritten`
- [x] no rewrite for allow_large true, an offset, limit or pages, a small file, a credential file (still the guard's refusal), or another permission mode, where the outline refusal still applies — verify with `python3 plugin/tests/run.py test_big_read -k test_no_rewrite_elsewhere`
- [x] the outline refusal tests still pass — verify with `python3 plugin/tests/run.py test_outline_first`
## Non-goals
No change to the first-read outline text, allow_large or the range reads. The 330 whole-file Reads over 8 KB and the builder compactions they cause (~1.4M a day) are the motive and the figure to re-measure, not a number a test asserts.
## Approach (options → choice → why)
1) use what exists: keep _outline_first's guards and outline text (hooks.py:4508-4562: the allow_large/offset/limit/pages checks, the byte floor, the per-agent seen file) and add _big_read_rewrite(pl) beside it that returns (updated_input, trailer); in the Read branch the credential check (hooks.py:3099 _credential_read) still runs first; the output is permissionDecision allow with updatedInput (the tool input plus limit 250) and additionalContext. fails if: Claude Code ignores updatedInput for Read or needs a different decision value (T-0724 found it worked in bypass mode only), so the rewrite is gated on permission_mode being bypassPermissions and everywhere else the old refusal runs. 2) rewrite only for subagents and leave the lead's refusal. fails if: the lead's own whole-file reads stay two turns each (the refusal, then the same Read again), the cost this task exists to remove. 3) do less: lower OUTLINE_LINES from 600 to 250 (hooks.py:4505) and tell subagents about `sampo outline` in the agent files. fails if: every medium file now costs a refusal turn, which spends the tokens the outline was meant to save. Choice 1 (80%): one turn instead of two for every big whole-file read, with today's refusal kept wherever updatedInput isn't proven; the trailer carries the same outline pointer the refusal gave.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/fmguard.py, plugin/lib/sampo/core.py, docs/map/ops-1.md, plugin/tests/test_run.py, plugin/lib/sampo/cli.py; past FIXes T-3707, T-4021, T-4993, T-5386.
## Execution prompt
## Steps
1. [x] failing tests first in a new plugin/tests/test_big_read.py (HookCase, plugin/tests/test_hooks.py:261; test_outline_first.py:10 shows a fixture file): the three tests the criteria name
2. [x] hooks.py: _big_read_rewrite(pl) beside _outline_first (hooks.py:4508): returns (updated_input, trailer) for the main session's first whole read of a 600+ line file and a subagent's whole read over 8 KB and 250 lines; the trailer is one short line: `Sampo: N lines, showing 1-250; sampo outline PATH lists definitions; next offset=251, or allow_large: true`
3. [x] hooks.py: the Read branch (hooks.py:3216-3232): after the credential check, if permission_mode is bypassPermissions print permissionDecision allow + updatedInput + additionalContext and return 0, else the existing _outline_first deny; reuse T-5593's print helper if it has landed, else a local one
4. [x] python3 plugin/tests/run.py test_big_read, test_outline_first and test_hooks -k Read once for the neighbours
## Resume here
<!-- auto -->
- 2026-11-22T06:31:36Z step 1/4: failing tests first in a new plugin/tests/test_big_read.py (HookCase, plugin/tests/test_hooks.py:261; test_outline_first.py:10 shows a fixture file): the three tests the criteria name
- git: worktree-agent-a3772832f3d144bc0; 4 uncommitted: docs/map/guide-1.md, plugin/lib/sampo/hooks.py, ANDON.md, plugin/tests/test_big_read.py
- touched since last checkpoint: .fm-scratch/t5597-draft.md, ANDON.md, docs/map/guide-1.md, plugin/lib/sampo/hooks.py, plugin/tests/test_big_read.py
## Docs impact
docs/map/guide-1.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_big_read` → ✗ exit 1 · Ran 4 tests in 25.7s (1 jobs, 16 at a time; slowest: BigRead 1s; cpu 8.5 s; waited 14 s of 26 s wall for a slot (53%), 14 s summed over jobs) / FAILED (1 classes: test_big_read.BigRead) [ran] [tree aeffac389eed] [world c30dcdb9a4] (2026-11-22T06:27:07Z)
- (step 2) `python3 plugin/tests/run.py test_big_read` → exit 0 · Ran 4 tests in 17.1s (1 jobs, 16 at a time; slowest: BigRead 1s; cpu 9.1 s; waited 6 s of 17 s wall for a slot (33%), 6 s summed over jobs) / OK [ran] [tree 4da2388eadf9] [world c30dcdb9a4] (2026-11-22T06:29:29Z)
- (step 3) `python3 plugin/tests/run.py test_outline_first` → exit 0 · Ran 2 tests in 9.7s (1 jobs, 16 at a time; slowest: OutlineFirst 0s; cpu 8.0 s) / OK [ran] [tree 4da2388eadf9] [world c30dcdb9a4] (2026-11-22T06:29:44Z)
- (step 4) `python3 plugin/tests/run.py test_firewall -k OutlineFirst` → exit 0 · Ran 4 tests in 2.5s (1 jobs, 16 at a time; slowest: OutlineFirst 1s; cpu 1.6 s) / OK [ran] [tree 4da2388eadf9] [world c30dcdb9a4] (2026-11-22T06:29:50Z)
- (step 2) `python3 plugin/tests/run.py test_big_read` → exit 0 · Ran 4 tests in 18.7s (1 jobs, 16 at a time; slowest: BigRead 1s; cpu 9.3 s; waited 6 s of 19 s wall for a slot (30%), 6 s summed over jobs) / OK [ran] [tree 435e1ba91935] [world c30dcdb9a4] (2026-11-22T06:31:35Z)
- (step 3) `python3 plugin/tests/run.py test_outline_first` → exit 0 · Ran 0 tests in 5.2s (0 jobs, 16 at a time; slowest: ; cpu 3.9 s); 2 more green in the cache / OK [ran] [tree 435e1ba91935] [world c30dcdb9a4] (2026-11-22T06:32:23Z)
- (step 4) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 80 tests in 119.2s (24 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 10s, DocsProof 4s, Site 3s; cpu 34.5 s; waited 99 s of 119 s wall for a slot (83%), 611 s summed over jobs); 44 more green in the cache / OK [ran] [tree 435e1ba91935] [world c30dcdb9a4] (2026-11-22T06:34:25Z)
- (step 3) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_outline_first` → exit 0 · Ran 2 tests in 7.8s (1 jobs, 16 at a time; slowest: OutlineFirst 0s; cpu 1.1 s; waited 6 s of 8 s wall for a slot (79%), 6 s summed over jobs) / OK [ran] [tree 435e1ba91935] [world c30dcdb9a4] (2026-11-22T06:34:38Z)
- (step 5) `python3 plugin/tests/run.py test_big_read` → ✗ exit 1 · Ran 7 tests in 42.0s (1 jobs, 16 at a time; slowest: BigRead 2s; cpu 5.7 s; waited 31 s of 42 s wall for a slot (73%), 31 s summed over jobs) / FAILED (1 classes: test_big_read.BigRead) [ran] [tree 85185824ba93] [world c30dcdb9a4] (2026-11-22T06:41:14Z)
- (step 6) `python3 plugin/tests/run.py test_big_read` → ✗ exit 1 · Ran 7 tests in 30.8s (1 jobs, 16 at a time; slowest: BigRead 2s; cpu 5.7 s; waited 20 s of 31 s wall for a slot (66%), 20 s summed over jobs) / FAILED (1 classes: test_big_read.BigRead) [ran] [tree 1fda6ea1009d] [world c30dcdb9a4] (2026-11-22T06:42:19Z)
- (step 6) `python3 plugin/tests/run.py test_big_read` → ✗ exit 1 · Ran 7 tests in 9.0s (1 jobs, 16 at a time; slowest: BigRead 1s; cpu 5.3 s) / FAILED (1 classes: test_big_read.BigRead) [ran] [tree f2a5f920ff6e] [world c30dcdb9a4] (2026-11-22T06:42:40Z)
- (step 7) `python3 plugin/tests/run.py test_big_read` → exit 0 · Ran 7 tests in 12.8s (1 jobs, 16 at a time; slowest: BigRead 2s; cpu 9.4 s) / OK [ran] [tree 2823982f8d20] [world c30dcdb9a4] (2026-11-22T06:43:35Z)
- (step 8) `python3 plugin/tests/run.py test_fast_equiv -k test_read_cases` → exit 0 · Ran 1 tests in 22.2s (1 jobs, 16 at a time; slowest: Reads 18s; cpu 14.6 s) / OK [ran] [tree 2823982f8d20] [world c30dcdb9a4] (2026-11-22T06:44:01Z)
- (step 9) `python3 plugin/tests/run.py test_fast_equiv -k test_mirrored_python_is_unchanged` → ✗ exit 1 · Ran 1 tests in 14.4s (1 jobs, 16 at a time; slowest: Passthrough 2s; cpu 1.4 s; waited 10 s of 14 s wall for a slot (71%), 10 s summed over jobs) / FAILED (1 classes: test_fast_equiv.Passthrough) [ran] [tree 2823982f8d20] [world c30dcdb9a4] (2026-11-22T06:44:22Z)
- (step 10) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_fast_equiv -k test_mirrored` → exit 0 · Ran 2 tests in 5.8s (2 jobs, 16 at a time; slowest: Passthrough.test_mirrored_constants_match_python 2s, Passthrough.test_mirrored_python_is_unchanged 1s; cpu 2.5 s) / OK [ran] [tree 49d03866ea93] [world c30dcdb9a4] (2026-11-22T06:44:37Z)
- (step 11) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_outline_first` → exit 0 · Ran 2 tests in 5.1s (1 jobs, 16 at a time; slowest: OutlineFirst 0s; cpu 1.2 s) / OK [ran] [tree 49d03866ea93] [world c30dcdb9a4] (2026-11-22T06:44:51Z)
- (audit intent) `fm-reviewer Sonnet on 1640065f6 + round-1 fix 2406cb518` → approve: bypass-mode whole Read answered with 250 lines + sampo outline trailer [tree 49d03866ea93] (2026-11-22T06:45:50Z)
- (audit adversary) `fm-reviewer Sonnet on 1640065f6 + round-1 fix 2406cb518` → approve after fix: credential check first; trailer path shlex-quoted; sampo-fast defers subagent big reads [tree 49d03866ea93] (2026-11-22T06:45:50Z)
- (audit edge) `fm-reviewer Sonnet on 1640065f6 + round-1 fix 2406cb518` → approve: granted credential, raising rewrite, auto/dontAsk modes tested [tree 49d03866ea93] (2026-11-22T06:45:50Z)
- (audit operator) `fm-reviewer Sonnet on 1640065f6 + round-1 fix 2406cb518` → approve with residual: up to 5 MB line count per whole Read in bypass mode [tree 49d03866ea93] (2026-11-22T06:45:50Z)
- (audit maintainer) `fm-reviewer Sonnet on 1640065f6 + round-1 fix 2406cb518` → approve: MIRRORS hashes updated, equivalence cases added [tree 49d03866ea93] (2026-11-22T06:45:51Z)
- (audit intent) `fm-reviewer Sonnet on 1640065f6 + round-1 fix 2406cb518` → approve: bypass-mode whole Read answered with 250 lines + sampo outline trailer [tree 6d19f468637f] (2026-11-22T06:46:21Z)
- (audit adversary) `fm-reviewer Sonnet on 1640065f6 + round-1 fix 2406cb518` → approve after fix: credential check first; trailer path shlex-quoted; sampo-fast defers subagent big reads [tree 6d19f468637f] (2026-11-22T06:46:22Z)
- (audit edge) `fm-reviewer Sonnet on 1640065f6 + round-1 fix 2406cb518` → approve: granted credential, raising rewrite, auto/dontAsk modes tested [tree 6d19f468637f] (2026-11-22T06:46:22Z)
- (audit operator) `fm-reviewer Sonnet on 1640065f6 + round-1 fix 2406cb518` → approve with residual: up to 5 MB line count per whole Read in bypass mode [tree 6d19f468637f] (2026-11-22T06:46:22Z)
- (audit maintainer) `fm-reviewer Sonnet on 1640065f6 + round-1 fix 2406cb518` → approve: MIRRORS hashes updated, equivalence cases added [tree 6d19f468637f] (2026-11-22T06:46:23Z)
- (ac 1) `python3 plugin/tests/run.py test_big_read -k test_whole_read_is_rewritten_to_250_lines` → exit 0 · Ran 1 tests in 2.3s (1 jobs, 16 at a time; slowest: BigRead 0s; cpu 1.2 s) / OK [ran] [tree 1de3fa781d93] [world c30dcdb9a4] (2026-11-22T08:15:51Z)
- (ac 2) `python3 plugin/tests/run.py test_big_read -k test_subagent_whole_read_over_8kb_is_rewritten` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: BigRead 0s; cpu 1.2 s) / OK [ran] [tree 1de3fa781d93] [world c30dcdb9a4] (2026-11-22T08:15:51Z)
- (ac 3) `python3 plugin/tests/run.py test_big_read -k test_no_rewrite_elsewhere` → exit 0 · Ran 1 tests in 2.4s (1 jobs, 16 at a time; slowest: BigRead 1s; cpu 1.3 s) / OK [ran] [tree 1de3fa781d93] [world c30dcdb9a4] (2026-11-22T08:15:51Z)
- (ac 4) `python3 plugin/tests/run.py test_outline_first` → exit 0 · Ran 2 tests in 16.1s (1 jobs, 16 at a time; slowest: OutlineFirst 0s; cpu 8.3 s) / OK [ran] [tree 1de3fa781d93] [world c30dcdb9a4] (2026-11-22T08:15:51Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2406cb518)` → as recorded before the merge, after lane tip 2406cb518 [tree 1de3fa781d93] (2026-11-22T08:15:51Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2406cb518)` → as recorded before the merge, after lane tip 2406cb518 [tree 1de3fa781d93] (2026-11-22T08:15:51Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2406cb518)` → as recorded before the merge, after lane tip 2406cb518 [tree 1de3fa781d93] (2026-11-22T08:15:51Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2406cb518)` → as recorded before the merge, after lane tip 2406cb518 [tree 1de3fa781d93] (2026-11-22T08:15:51Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 2406cb518)` → as recorded before the merge, after lane tip 2406cb518 [tree 1de3fa781d93] (2026-11-22T08:15:51Z)
## Log
- 2026-11-22T06:07:15Z created
- 2026-11-22T06:23:42Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5597.builder.md
- 2026-11-22T06:24:22Z focused
- 2026-11-22T06:24:22Z predicted from its closes: 44 min, 1 attempt(s)
- 2026-11-22T06:34:56Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T08:00:15Z merged worktree-agent-a3772832f3d144bc0 in merge train
- 2026-11-22T08:16:05Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T08:16:19Z done
- 2026-11-22T08:16:19Z land: close commit pending
- 2026-11-22T09:08:32Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a3772832f3d144bc0
- 2026-11-30T06:55:23Z overlap: T-8686 (in T-8690) puts the last three commit subjects of each touched range in the brief; 163 escapes were in code an earlier task changed (brainstorm T-8623)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5596 [PERFORMANCE M, planned, 4 steps] Self-healing refusals: when the guard or a gate refuses a call it names the exact…
- T-5598 [PERFORMANCE M, planned, 4 steps] Agent reports capped: a subagent's final report over ~1.5 KB is cut to 1.5 KB plus a…
- T-5592 [PERFORMANCE M, active, 4 steps] Nav-batching nudge: a PostToolUse counter notes after 3 back-to-back single-read turns…
- decision 2026-11-22: T-5565: every grounded brainstorm idea is built, with no checklist page; the slate is ordered by how much each cuts the lead's own tokens and contex…
## Close fields
CHANGELOG: Bypass-mode whole-file Reads are answered with the first 250 lines and a `sampo outline` trailer instead of a refusal (T-5597).
TITLE: Bypass-mode whole Read is answered with 250 lines and a sampo outline trailer (T-5597)
LESSON: A refusal that a mode can route around should be rewritten into a bounded answer, and the test should assert the rewrite's exact shape.
NUMBERS: none: the per-day whole-read count was not re-measured here.
DOCS: docs/map/guide-1.md
## Measurements
none: the per-day whole-read count was not re-measured here.
## Lessons
- A refusal that a mode can route around should be rewritten into a bounded answer, and the test should assert the rewrite's exact shape.
## Plan gaps
- failed first: step 1 failing tests first in a new plugin/tests/test_big_read.py (HookCase, plugin/tests/test_hooks.py:26…
## Files touched
- plugin/tests/test_big_read.py
- .fm-scratch/t5597-draft.md
- ANDON.md
- plugin/lib/sampo/hooks.py
- docs/map/guide-1.md
- plugin/tests/test_fast_equiv.py
- plugin/native/crates/sampo-fast/src/main.rs
