---
id: T-5946
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T19:33:43Z
updated: 2026-11-22T20:19:41Z
asked: derived
builder_model: sonnet
base: 953bbaf407fc21d5517fe9e6d667b91e9fee2340
base_tree: 6d1802157e24683022a551e77d5349ae8d90cdb5
predict_minutes: 52
predict_attempts: 1
plan0_at: 2026-11-22T19:41:44Z
plan0_scope: []
pilot_for: 2026-11-22T19:54:11Z
review_tree: 6afe700fed83
builder_returned: 2026-11-22T19:54:11Z
reviewed_tip: 5b1cec89d032e578f287e3661b8c7eb05766d9f1
ptier: normal
ptier_why: claimed M; 4 files; 495 changed lines; no linked test for plugin/lib/sampo/callcards.py
accepted_at: 1795377268.0
lane_stop: merged 2026-11-22T20:07:46Z
verified: strong
---
# Card hooks: run small scripts at set points of a card call (before, after generate, after check, after apply, on fail)
## Raw request
> Card hooks: run small scripts at set points of a card call (before, after generate, after check, after apply, on fail)
## Interpretation
user 2026-11-22: 'and maybe we should allow scripts/hooks on card calls at certain points? if not already a thing, etc. still super performant' Grounded: callcards.py runs a card as gen.py then check.py (or a prompt, or a chain of up to 8 steps) in a confined scratch copy, then applies the checked bytes; no card.json key and no project-level folder runs a user script at any other point (grep for hooks/before/after/on_fail in callcards.py finds none). Reading 1 (chosen): card.json 'hooks' {before, after_gen, after_check, after_apply, on_fail} plus an optional project hooks folder, each a script run in the same jail and limits as the generator with its own short timeout; a hook's non-zero exit refuses the call with its reason; no hook declared costs nothing. Reading 2: hooks as Claude Code-style shell commands; ruled out because cards also run headless on local models and must stay confined.
## Assumptions (confidence)
## Acceptance criteria
- [x] a card with hooks runs each declared hook at its point in order (before sees and may refuse the inputs, after_gen may rewrite the scratch files before check, after_check may add a failing row, after_apply runs on the applied files, on_fail gets the failure reason); a hook's refusal fails the call with its message; a card without hooks runs exactly as before; the per-hook overhead over a no-op script is measured and printed — verify with `python3 plugin/tests/run.py test_callcards -k Hooks`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: extend callcards' own run path (_argv with the _BOOT runner, the same jail: rlimits, seccomp, Landlock, TIMEOUT) with a 'hooks' key in card.json naming a .py per point (before, after_gen, after_check, after_apply, on_fail) in the card's folder, plus an optional project hooks folder applied to every card; all hooks of one point run in one child (one fork per point, none when no hook is declared); HOOK_TIMEOUT 5 s. fails if: a hook needs the network or a tool the jail refuses (it is refused with the jail's reason, like a generator). 2) In-process Python hooks imported by the runner, no fork. fails if: an unconfined hook writes outside the card's scope, breaking the confinement every card promises. 3) Shell-command hooks like Claude Code settings hooks. fails if: headless and local-model runs have no such shell setup, and shell hooks are unconfined. 4) Do less: no new key; before/after needs become chain steps (chains already run named cards in order). fails if: a chain step can't see the generator's scratch files, and there is no on_fail or after_apply point. 5) Only after_apply and on_fail. fails if: input normalising and pre-check formatting still need a new card each. Choice 1 (80%): the same confinement and limits as generators, zero cost when unused, one fork per used point; 4 stays for whole-card composition.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first in test_callcards: a temp card with each hook point, a refusing before hook, an after_gen formatter, an on_fail collector, a chain whose steps carry their own hooks, a timeout, and a no-hook card byte-identical to today
2. [x] implement in callcards.py through the existing _argv/jail path (same seccomp and Landlock limits, a HOOK_TIMEOUT default 5 s), validate the hooks key in the card loader, document it in the card docs and MASTER.md
## Resume here
<!-- auto -->
- 2026-11-22T19:51:18Z steps 2/2 done
- git: worktree-agent-aaa1ab97dee5a74bb; 0 uncommitted
- touched since last checkpoint: MASTER.md, plugin/lib/sampo/callcards.py, plugin/tests/test_callcards.py, docs/map/files-lib-4.md
## Docs impact
callcards.py module docstring, MASTER.md fmcallcards bullet, docs/map/files-lib-4.md card hooks bullet
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_callcards -k Hooks 2>&1 | tail -60` → ✗ exit 1 · Ran 19 tests in 10.1s (1 jobs, 16 at a time; slowest: Hooks 6s; cpu 7.0 s) / FAILED (1 classes: test_callcards.Hooks) [ran] [tree 0ad32d8b9168] [world c30dcdb9a4] (2026-11-22T19:45:21Z)
- (step 1) `python3 plugin/tests/run.py test_callcards -k Hooks` → exit 0 · Ran 19 tests in 7.8s (19 jobs, 16 at a time; slowest: Hooks.test_the_overhead_of_a_hook_over_a_no_op_script_is_measured_and_printed 4s, Hooks.test_a_hook_that_runs_past_the_timeout_is_killed_and_typed 1s, Hooks.test_a_project_hook_runs_for_every_card_before_the_cards_own 1s; cpu 8.1 s) / OK [ran] [tree 0cdae320ba0c] [world c30dcdb9a4] (2026-11-22T19:46:13Z)
- (step 2) `python3 plugin/tests/run.py test_callcards` → exit 0 · Ran 175 tests in 17.3s (47 jobs, 16 at a time; slowest: Apply 4s, Confinement.test_a_process_left_behind_cant_change_the_checked_output 3s, Hooks.test_the_overhead_of_a_hook_over_a_no_op_script_is_measured_and_printed 3s; cpu 31.4 s; waited 9 s of 17 s wall for a slot (52%), 78 s summed over jobs) / OK [ran] [tree c91e72047baa] [world c30dcdb9a4] (2026-11-22T19:46:51Z)
- (audit adversary) `sampo:fm-reviewer a420faecb8dac1eff` → approve with nits, 2 findings [tree 6afe700fed83] (2026-11-22T19:50:56Z)
- (audit edge) `sampo:fm-reviewer a420faecb8dac1eff` → approve with nits, 2 findings [tree 6afe700fed83] (2026-11-22T19:50:56Z)
- (audit intent) `sampo:fm-reviewer a420faecb8dac1eff` → approve with nits, 0 findings [tree 6afe700fed83] (2026-11-22T19:50:56Z)
- (ac 1) `python3 plugin/tests/run.py test_callcards -k Hooks 2>&1 | tail -15` → exit 0 · Ran 22 tests in 10.0s (22 jobs, 16 at a time; slowest: Hooks.test_the_overhead_of_a_hook_over_a_no_op_script_is_measured_and_printed 4s, Hooks.test_a_hook_that_runs_past_the_timeout_is_killed_and_typed 1s, Hooks.test_a_hooked_card_is_never_answered_from_the_cache 1s; cpu 9.0 s; waited 8 s of 10 s wall for a slot (80%), 67 s summed over jobs) / OK [ran] [tree c8fa823c3b27] [world c30dcdb9a4] (2026-11-22T19:52:59Z)
- (step 1) `python3 plugin/tests/run.py test_callcards -k Hooks` → exit 0 · Ran 22 tests in 9.5s (22 jobs, 16 at a time; slowest: Hooks.test_the_overhead_of_a_hook_over_a_no_op_script_is_measured_and_printed 3s, Hooks.test_a_hook_that_runs_past_the_timeout_is_killed_and_typed 1s, Hooks.test_an_after_gen_hook_rewrites_the_scratch_files_before_the_check 1s; cpu 8.5 s; waited 8 s of 10 s wall for a slot (83%), 73 s summed over jobs) / OK [ran] [tree c8fa823c3b27] [world c30dcdb9a4] (2026-11-22T19:54:01Z)
- (audit adversary) `fm-reviewer round 1 (jail parameters through _spawn, after_gen/after_check through _diff and _apply, planting paths, after_apply through Session and chain) plus round 2 fixes at 5b1cec89d` → held: no jail escape, scope or after-check bypass, or plant path; the MEDIUM (after_apply confinement failure read as a machine fault without the applied note) fixed as hook_failed with the note [tree c8fa823c3b27] (2026-11-22T19:54:25Z)
- (audit edge) `fm-reviewer round 1 edge LOWs and round 2 fixes` → fixed: on_fail sees applied files; a chain keeps the failed step's hook output and changes; hook_failed counts as refused [tree c8fa823c3b27] (2026-11-22T19:54:26Z)
- (audit intent) `fm-reviewer round 1 intent` → clean: points run in order, before/after_check refuse, after_gen rewrites scratch before the checker; 22 Hooks tests and 285 module tests green [tree c8fa823c3b27] (2026-11-22T19:54:26Z)
- (ac 1) `python3 plugin/tests/run.py test_callcards -k Hooks` → exit 0 · Ran 22 tests in 6.5s (22 jobs, 16 at a time; slowest: Hooks.test_the_overhead_of_a_hook_over_a_no_op_script_is_measured_and_printed 4s, Hooks.test_a_hook_that_runs_past_the_timeout_is_killed_and_typed 1s, Hooks.test_a_chain_keeps_a_failed_steps_hook_output_and_its_applied_change 1s; cpu 8.6 s) / OK [ran] [tree 5c09be40e421] [world c30dcdb9a4] (2026-11-22T20:08:40Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5b1cec89d)` → as recorded before the merge, after lane tip 5b1cec89d [tree 5c09be40e421] (2026-11-22T20:08:40Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5b1cec89d)` → as recorded before the merge, after lane tip 5b1cec89d [tree 5c09be40e421] (2026-11-22T20:08:40Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 5b1cec89d)` → as recorded before the merge, after lane tip 5b1cec89d [tree 5c09be40e421] (2026-11-22T20:08:40Z)
## Log
- 2026-11-22T19:33:43Z created
- 2026-11-22T19:37:18Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5946.builder.md
- 2026-11-22T19:41:44Z focused
- 2026-11-22T19:41:44Z predicted from its closes: 52 min, 1 attempt(s)
- 2026-11-22T19:48:02Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-22T19:54:12Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T20:07:46Z merged worktree-agent-aaa1ab97dee5a74bb in merge train
- 2026-11-22T20:08:45Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T20:09:04Z done
- 2026-11-22T20:09:04Z land: close commit pending
- 2026-11-22T20:19:40Z committed e9f96b449 (1 file)
- 2026-11-22T20:19:41Z land: close committed
- 2026-11-22T20:19:41Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aaa1ab97dee5a74bb
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5607 [FEATURE M, planned, 4 steps] A prompt that names an existing large source file arrives with that file's outline (at…
- research T-4837-recheck: Verdict:** approve with nits. All six earlier findings are fixed, and neither of your two worries holds. I read the code at d12b07951 and ran no…
- research T-4758-review2: Re-check of T-4758 at 93a480dac.** I could only read files here, not run tests or `git show`. Verified by reading the current code and tests.
- decision 2026-11-16: [costly] T-4758: a script the command guard cannot read to the end within its hard budget is refused outright, instead of allowed after a word scan
## Close fields
CHANGELOG: A card.json hooks key runs small confined scripts at set points of a call (before, after_gen, after_check, after_apply, on_fail), one child per used point at about 22 ms, and none when nothing is declared (T-5946).
TITLE: Card hooks: scripts at set points of a card call (T-5946)
LESSON: Extend the existing confined run path with one child per used point, so a new extension point gets the generator's jail and costs nothing when unused.
NUMBERS: per-hook-point overhead: none → about 22 ms (4 no-op hooks vs none, 6 runs each, Hooks overhead test)
DOCS: callcards.py module docstring, MASTER.md fmcallcards bullet, docs/map/files-lib-4.md card hooks bullet
LENSES: cost: one fork per used point (about 22 ms) x calls x ~100 agents, zero when none declared; error: fails closed, a jail or hook failure is a typed refusal and a failing on_fail never hides the reason; races: hooked cards skip the cache, so no stale cached answer skips a hook; test: `Hooks.test_a_refusing_before_hook_fails_the_call_with_its_message_before_the_generator_runs`; input: hook scripts come only from the card folder or Sampo state (never the repo), run jailed, stdout capped at 2000 characters.
## Measurements
per-hook-point overhead: none → about 22 ms (4 no-op hooks vs none, 6 runs each, Hooks overhead test)
## Lessons
- Extend the existing confined run path with one child per used point, so a new extension point gets the generator's jail and costs nothing when unused.
## Files touched
- plugin/tests/test_callcards.py
- plugin/lib/sampo/callcards.py
- docs/map/files-lib-4.md
- MASTER.md
