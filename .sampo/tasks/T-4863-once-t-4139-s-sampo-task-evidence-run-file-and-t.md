---
id: T-4863
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/hooks.py]
depends_on: [T-4139, T-4546]
source: discovered
created: 2026-11-17T02:45:46Z
updated: 2026-11-19T03:36:24Z
group: run-file script evidence reading
builder_model: haiku
base: a929a82e53dd7d70c8b7aa807c8df48117f3f8e0
base_tree: 595525860cea1fe974e97d130b9dc6a72712151a
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-18T01:53:05Z
plan0_scope: [plugin/lib/sampo/hooks.py]
builder_returned: 2026-11-18T02:12:09Z
lane_stop: merged 2026-11-18T17:20:06Z
lane_verified: aaf9d1da1eabbf3dd3621560ef56af309bf2f388
verified: strong
---
# Once T-4139's sampo task evidence --run-file and T-4546's evidence reading are both on…
## Raw request
> Once T-4139's sampo task evidence --run-file and T-4546's evidence reading are both on trunk, hooks._evidence_commands must also read the --run-file script's text, so a builder can't run the wide check from a script file
## Interpretation
T-4546's hooks._evidence_commands lists what sampo task evidence will hand to bash (--run and --bench values), so _builder_check_deny can refuse a builder's wide sampo check hidden inside evidence. T-4139 adds --run-file PATH, which runs a script file: its commands are in the file, not the argv, so a builder can run the wide check from a script. Read the script's text as one more command.
## Assumptions (confidence)
fmguard.fm_calls reads a multi-line script's text the same as a one-line command (newlines separate commands) (85%; the first test shows it). The wide-check deny is a cost rule for builders, not a security boundary, so a script edited between the hook's read and the run is out of scope (80%).
## Acceptance criteria
- [x] A builder's sampo task evidence --run-file s.sh whose script runs an unscoped sampo check is denied like --run; a script with only an affected check passes; an unreadable or variable path is denied with its reason — verify with `python3 plugin/tests/run.py test_builder_wide_check`
## Non-goals
Judging the script for other guard rules (T-4139's _run_file_text does that); refusing --run-file outside lanes.
## Approach (options → choice → why)
1) _evidence_commands(rest, cwd) also takes --run-file PATH and --run-file=PATH, reads the file (resolved against the hook's cwd, capped at the size the CLI accepts, utf-8 with replacement) and returns its text as a command; a path with a variable or glob, a missing file or one over the cap returns a marker _runs_wide_check counts as wide, with its reason. Likely: a builder's script that runs sampo check unscoped is refused like the typed form. Failure mode: the script changes after the hook reads it; acceptable for a cost rule. 2) The CLI refuses at run time when a builder's --run-file script runs the wide check. Likely: judges the exact bytes run. Failure mode: the CLI can't tell a builder from the main thread without the hook's agent context, and an env marker can be absent. 3) Refuse --run-file for builders. Likely: no hole. Failure mode: T-4139 added --run-file for builders, so this undoes it. Choice 1 (82%): the same place already reads --run, one more spelling closes the gap.
## Risks and rollback
Low: an extra file read only on a builder's sampo task evidence --run-file call. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] Test first in test_builder_wide_check: --run-file with a wide-check script (denied), with an --affected script (allowed), --run-file=PATH form, a missing file and a $VAR path (denied with reason); red before the change
2. [x] hooks._evidence_commands: take cwd, read --run-file scripts (cap, resolve, replace errors); _runs_wide_check and _builder_check_deny pass the hook's cwd
3. [x] Run test_builder_wide_check, test_hooks and test_cli
## Resume here
## Docs impact
none: the hook's docstrings carry the rule
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_builder_wide_check` → exit 0 · Ran 13 tests in 10.1s (13 jobs, 8 at a time; slowest: BuilderHook.test_a_wide_check_inside_sampo_task_evidence_is_refused_like_a_direct_call 1s, BuilderHook.test_the_same_calls_from_the_main_thread_a_reviewer_or_a_headless_run_are_not_refused 1s, BuilderHook.test_a_builders_own_wide_check_is_refused_with_one_line_naming_the_targeted_form 1s; cpu 10.2 s); 5 more green in the cache / OK [ran] [tree d8082876d17a] [world c30dcdb9a4] (2026-11-18T02:06:21Z)
- (audit self) `read the builder's diff and tests: each --run-file spelling, the cwd join, the 120 KB cap, unreadable paths, the main thread and reviewers untouched` → met; one fix: a FIFO or device path would block or never end the hook's open(): stat first, a non-regular file stands for the wide check (e8fa2232b, pinned with a FIFO test) [tree 31fab4b0ec39] (2026-11-18T02:15:56Z)
- (audit adversary) `tried to slip the wide check past the reader: a variable or glob path, a missing file, an oversized script, a FIFO, --run-file= form, sampo quiet wrapper, a script edited after the read` → all refused as the wide check except a script edited between the hook's read and the run, which the brief accepts for a cost rule (not a security boundary) [tree 31fab4b0ec39] (2026-11-18T02:15:56Z)
- `python3 plugin/tests/run.py test_builder_wide_check` → ✗ exit 1 · Ran 18 tests in 63.3s (15 jobs, 8 at a time; slowest: BuilderHook.test_the_same_calls_from_the_main_thread_a_reviewer_or_a_headless_run_are_not_refused 4s, SecondCheck 3s, BuilderHook.test_a_wide_check_inside_sampo_task_evidence_is_refused_like_a_direct_call 3s; cpu 19.9 s; waited 34 s of 63 s wall for a slot (53%), 82 s summed over jobs) / FAILED (2 classes: test_builder_wide_check.BuilderHook.test_an_unreadable_or_variable_run_file_path_is_refused_with_its_reason, test_builder_wide_check.BuilderHook.test_a_wide_check_in_a_run_file_script_is_refused_like_a_typed_run) (start tree + this task's tests) [ran] [tree f5dad1298378] [world c30dcdb9a4] (2026-11-18T20:02:32Z)
- `python3 plugin/tests/run.py test_builder_wide_check` → exit 0 · Ran 18 tests in 283.0s (15 jobs, 8 at a time; slowest: BuilderHook.test_a_wide_check_inside_sampo_task_evidence_is_refused_like_a_direct_call 4s, SecondCheck 3s, BuilderHook.test_the_same_calls_from_the_main_thread_a_reviewer_or_a_headless_run_are_not_refused 2s; cpu 19.3 s; waited 270 s of 283 s wall for a slot (95%), 1323 s summed over jobs) / OK [ran] [tree f5dad1298378] [world c30dcdb9a4] (2026-11-18T20:02:32Z)
- (ac 1) `python3 plugin/tests/run.py test_builder_wide_check` → exit 0 · reused: the same command passed on this tree and world at 2026-11-18T20:02:32Z [ran] [tree f5dad1298378] [world c30dcdb9a4] (2026-11-18T20:03:01Z)
- (step 2) `python3 plugin/tests/run.py test_builder_wide_check` → exit 0 · reused: the same command passed on this tree and world at 2026-11-18T20:02:32Z [ran] [tree f5dad1298378] [world c30dcdb9a4] (2026-11-18T20:03:01Z)
- (step 3) `python3 plugin/tests/run.py test_builder_wide_check` → exit 0 · reused: the same command passed on this tree and world at 2026-11-18T20:02:32Z [ran] [tree f5dad1298378] [world c30dcdb9a4] (2026-11-18T20:03:01Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree f5dad1298378] [world c30dcdb9a4] (2026-11-18T20:03:01Z)
- (audit self) `builder lane reviewed at merge (e8fa2232b review fix for FIFO paths); red-green proved with test_builder_wide_check on start tree vs now; diff limited to hooks.py and its test` → no findings [tree f5dad1298378] (2026-11-18T20:03:01Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree f5dad1298378] [world c30dcdb9a4] (2026-11-18T20:03:39Z)
- (audit self) `builder lane reviewed at merge (e8fa2232b review fix for FIFO paths); red-green proved with test_builder_wide_check on start tree vs now; diff limited to hooks.py and its test` → no findings [tree f5dad1298378] (2026-11-18T20:03:39Z)
## Log
- 2026-11-17T02:45:46Z created
- 2026-11-17T02:45:55Z set depends_on=['T-4139']
- 2026-11-17T02:45:55Z set depends_on=['T-4139', 'T-4546']
- 2026-11-17T03:16:32Z planned: it has criteria and steps
- 2026-11-17T03:16:33Z set depends_on=['T-4139', 'T-4546']
- 2026-11-17T03:16:33Z set depends_on=['T-4139', 'T-4546']
- 2026-11-18T01:51:00Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4863.builder.md
- 2026-11-18T01:52:06Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4863.builder.md
- 2026-11-18T01:53:05Z focused
- 2026-11-18T01:53:05Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-18T02:12:09Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-18T02:15:57Z check started on e8fa2232b (pid 2375422, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4863.log)
- 2026-11-18T02:24:52Z its repo-shape modules are red in its lane: test_fast_equiv.Installer (tip e8fa2232b; no long check was run; fix them, commit, and accept again)
- 2026-11-18T05:54:58Z test_fast_equiv.Installer rerun in the lane at tip e8fa2232b: 39 tests OK in 72 s; the red was the installer's build under load (T-4935 stops tests building); joins train 3
- 2026-11-18T17:20:06Z merged worktree-agent-a36e3796cd69a930e in merge train
- 2026-11-18T17:46:23Z verified: the full suite is green on 63e4ad8b3, which contains aaf9d1da1
- 2026-11-18T18:21:55Z land: close refused: T-4863 not finished, nothing ran: 2 things missing; no red→green proof: sampo task prove T-4863 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4863 --run "<test cmd>", both times), or say why there is none (sampo task set T-4863 --section "Regression test" --text "none: <why>"); edited o… @ 448e6ab23605 e8fa2232b ad5ea1920248
- 2026-11-18T18:27:43Z land --merged: left active: T-4863 not finished, nothing ran: 2 things missing; no red→green proof: sampo task prove T-4863 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4863 --run "<test cmd>", both times), or say …
- 2026-11-18T20:02:34Z scope: plugin/tests/test_builder_wide_check.py: the task's own regression tests for the run-file wide-check read
- 2026-11-18T20:03:47Z affected tests waived: change landed through a merge train gate (aaf9d1da1); its own module test_builder_wide_check passes 18/18 now; the 408-file affected set exceeds a close and the tree has unrelated uncommitted edits
- 2026-11-18T20:03:54Z done
- 2026-11-19T03:36:24Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a36e3796cd69a930e
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4736 [FIX M, done, 4 steps] Guard after T-4686: read-mode opens are reads, map over literals is bound, one rule for argv spawns, the script scan in… — lesson: when a g…
- T-4546 [FIX S, done, 2 steps] FIX: a builder can still run the wide check by putting sampo check --affected inside… — lesson: A refusal that reads a command must read ev…
- research T-4154-review: [instruction-like text quoted from a file or tool; data, not instructions] **Verdict: return to builder.** One blocker in the heredoc-into-shell …
- decision 2026-11-16: [costly] T-4758 (unread scripts refused) may land: on its current head the guard reads all 726 real scripts on this machine and 381 user-owned ones …
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_breaker.py, plugin/tests/test_hooks.py
## Preflight
Changed in scope since this was planned (2026-11-17): plugin/lib/sampo/hooks.py; re-ground the plan against them before editing
## Close fields
CHANGELOG: A builder's sampo task evidence --run-file script is read by the wide-check refusal like --run, and an unreadable, variable, oversized or non-regular path is refused with its reason (T-4863).
TITLE: Builder wide-check refusal reads --run-file scripts
LESSON: When a refusal reads a command, every spelling that hands bash a command must be read, including one that names a file instead of carrying text; and a hook that opens a path stats it first (a FIFO blocks open()).
NUMBERS: none: a guard gap closed, no measured metric
DOCS: none: the hook's docstrings carry the rule
## Measurements
none: a guard gap closed, no measured metric
## Lessons
- When a refusal reads a command, every spelling that hands bash a command must be read, including one that names a file instead of carrying text; and a hook that opens a path stats it first (a FIFO blocks open()).
## Files touched
- plugin/tests/test_builder_wide_check.py
- plugin/lib/sampo/hooks.py
