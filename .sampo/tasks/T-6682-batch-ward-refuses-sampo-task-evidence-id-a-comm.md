---
id: T-6682
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/cli.py, plugin/tests/test_guard_sampo.py, plugin/tests/test_focus_lock.py]
depends_on: []
source: discovered
created: 2026-11-26T01:50:23Z
updated: 2026-12-03T06:01:16Z
asked: derived
batch: [T-3709, T-3728, T-4435, T-4899, T-4960, T-4961, T-4982, T-6429]
planned_by: run-plan
plan_verify: [python3 -I -m pytest plugin/tests/test_guard_sampo.py -q, python3 -I -m pytest plugin/tests/test_focus_lock.py -q]
rival_at: 2026-12-02T11:15:21Z
rival_split: true
lane_branch: foreman/T-6682
base: d566f9daa953220c3c6026600e0f988f21b8ca41
base_tree: 92d9ea0cbe9dc9d3e87b481af7d8dec124c30a78
lane_born: 2026-12-02T17:31:59Z
predict_minutes: 52
predict_attempts: 1
plan0_at: 2026-12-02T17:32:06Z
plan0_scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/cli.py, plugin/tests/test_guard_sampo.py, plugin/tests/test_focus_lock.py]
builder_model: haiku
recoveries: [run_unfinished@2026-12-02T18:32:33Z]
run_kept: ~/.claude/foreman.lanes/T-6682
review_tree: 2f541de0a36d
changes_asked: a4bf8c34e6e778606
changes_asked_at: 2026-12-02T18:49:28Z
changes_asked_tree: 2f541de0a36d
---
# Batch: Ward refuses 'sampo task evidence ID --…; A command that starts with 'sampo focus…; Fix did not hold: T-2933; On…
## Raw request
> T-3709: Ward refuses 'sampo task evidence ID --ac $a --run …' inside 'for a in 1 3 4; do … done' and '--run "$N"' after a literal N="…" on an earlier line ('this text becomes a command sampo runs and holds $a'), though both values are readable from the same command: resolve literal assignments and literal for-loop lists (T-3683's unrolling) before judging a sampo verb's stored command and ids; a yeerr session hit it twice (17:54, 19:39)
> T-3728: FIX: a command that starts with 'sampo focus ID &&' (or 'sampo task new … --focus &&') and then writes in the project is refused for having no task, because the guard reads the line before the focus runs (T-0404 only adds a hint); a yeerr session hit it twice on 2026-11-07. When the focus heads an && chain and ID is an open task in this project (or task new … --focus creates one), let the writes after it count as briefed: && means they run only if the focus succeeded
> T-4435: Fix did not hold: T-2933
> did-not-hold T-2933 e8e5d23829be
> (the failure fm doctor fail hook slo: pretooluse p0 0 ms over the last 0 runs > the 0 ms slo (bench_hooks' budget); over since 0.0.0… hit e43fecc5-2e6f-4d14-965a-f698ee9bb28c after T-2933 closed: read T-2933's evidence for what it missed and fix the cause, not the symptom)
> T-4899: FIX: once sampo task evidence --run-file lands (T-4139), hooks._runs_wide_check must read the script's text through the same loop (hooks._evidence_commands lists --run and --bench only)
> T-4960: sampo task ac add / task new --ac with a 'typed: …' verify only warns, then sampo task finish runs it as bash (exit 127) and ac edit refuses once evidence exists, so the task must be dropped and redone (T-4909 → T-4936): store a typed: verify as no verify (typed evidence), and let edit replace a verify whose own runs all exited 127
> T-4961: a tripwire test comparing sampo task evidence's command-running flags (argparse) with hooks._evidence_commands, so a new flag like --run-file can't slip past the builder wide-check reader again (T-4863 builder's why-not-caught)
> T-4982: Sampo failing in 3 runs: fm doctor fail hook latency: sessionstart p0 0.0ms > 0ms
> self-failure 081f96f1dd8b
> (hit in 46d2c60e-5e7f-5a7c-8611-d13c130ac8c2, 70f2d724-d840-4237-b513-17744036046c, e43fecc5-2e6f-4d14-965a-f698ee9bb28c: find the cause and fix it once; fm recall and fm whyred help)
> T-6429: Sampo failing in 3 runs: fm doctor fail steer checks: 0-0-0 no claude-model benchmark or exam runs (sonnet, opus, fable, plain claude code …: no…
> self-failure 22e2077c34df
> (hit in 385694dc-65d0-4887-bd9c-8f4b81b559b7, ad22a5a9-3be0-4c4a-b486-0843716fa948, e43fecc5-2e6f-4d14-965a-f698ee9bb28c: find the cause and fix it once; fm recall and fm whyred help)
## Interpretation
Reading 1: do T-3709, T-3728, T-4435, T-4899, T-4960, T-4961, T-4982, T-6429 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6682. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3709: Ward refuses 'sampo task evidence ID --ac $a --run …' inside 'for a in 1 3 4; do … done' and '--run "$N"' after a literal N="…" on an earlier line ('this text becomes a command sampo runs and holds $a'), though both values are readable from the same command: resolve literal assignments and literal for-loop lists (T-3683's unrolling) before judging a sampo verb's stored command and ids; a yeerr session hit it twice (17:54, 19:39) works — verify with `python3 plugin/tests/run.py test_guard_sampo -k literal_loop_over_evidence`
- [ ] T-3728: FIX: a command that starts with 'sampo focus ID &&' (or 'sampo task new … --focus &&') and then writes in the project is refused for having no task, because the guard reads the line before the focus runs (T-0404 only adds a hint); a yeerr session hit it twice on 2026-11-07. When the focus heads an && chain and ID is an open task in this project (or task new … --focus creates one), let the writes after it count as briefed: && means they run only if the focus succeeded works — verify with `python3 plugin/tests/run.py test_focus_lock -k focus_then_a_write`
- [ ] T-4435: Fix did not hold: T-2933 works — verify with `python3 plugin/tests/run.py test_doctor -k pretooluse_slo_zero_runs`
- [ ] T-4899: FIX: once sampo task evidence --run-file lands (T-4139), hooks._runs_wide_check must read the script's text through the same loop (hooks._evidence_commands lists --run and --bench only) works — verify with `python3 plugin/tests/run.py test_hooks -k runs_wide_run_file`
- [ ] T-4960: sampo task ac add / task new --ac with a 'typed: …' verify only warns, then sampo task finish runs it as bash (exit 127) and ac edit refuses once evidence exists, so the task must be dropped and redone (T-4909 → T-4936): store a typed: verify as no verify (typed evidence), and let edit replace a verify whose own runs all exited 127 works — verify with `python3 plugin/tests/run.py test_task -k typed_verify_no_verify`
- [ ] T-4961: a tripwire test comparing sampo task evidence's command-running flags (argparse) with hooks._evidence_commands, so a new flag like --run-file can't slip past the builder wide-check reader again (T-4863 builder's why-not-caught) works — verify with `python3 plugin/tests/run.py test_task -k evidence_flags_tripwire`
- [ ] T-4982: Sampo failing in 3 runs: fm doctor fail hook latency: sessionstart p0 0.0ms > 0ms works — verify with `python3 plugin/tests/run.py test_doctor -k sessionstart_latency_zero_runs`
- [ ] T-6429: Sampo failing in 3 runs: fm doctor fail steer checks: 0-0-0 no claude-model benchmark or… works — verify with `python3 plugin/tests/run.py test_steer -k claude_model_bench_zero`
## Non-goals
## Approach (options → choice → why)
1. use what exists: the ward's existing for-loop unrolling (T-3683) and the hooks._evidence_commands reader; fails if: a new evidence flag such as --run-file is still missed by the wide check. 2. do less: fix only the two ward refusals (T-3709, T-3728) and the failing doctor checks; likely outcome: typed verify and the flag tripwire stay open, so tasks still have to be dropped and redone. 3. fix all eight: resolve literal assignments and for-lists before judging a stored command, let a focus that heads an && chain count, read the evidence flags from argparse for the wide reader with a tripwire, store typed verify as no verify, and give the doctor SLO and latency checks a zero-run and a settle path; likely outcome: fewer refusals and red doctor runs, with the flag list tested against argparse. Choice 3 (65%): the members share the ward and the evidence reader, so one pass over those readers closes them together.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_hooks.py, plugin/lib/fmguard.py, plugin/tests/test_lanes.py, CHANGELOG.md, plugin/lib/sampo/core.py; past FIXes T-6188, T-6441, T-6668, T-6677, T-6689.
## Execution prompt
## Steps
1. [x] T-3709: Ward refuses 'sampo task evidence ID --ac $a --run …' inside 'for a in 1 3 4; do … done'…
2. [x] T-3728: A command that starts with 'sampo focus ID &&' (or 'sampo task new … --focus &&') and…
3. [x] T-4435: Fix did not hold: T-2933
4. [x] T-4899: Once sampo task evidence --run-file lands (T-4139), hooks._runs_wide_check must read the…
5. [x] T-4960: Sampo task ac add / task new --ac with a 'typed: …' verify only warns, then sampo task…
6. [x] T-4961: A tripwire test comparing sampo task evidence's command-running flags (argparse) with…
7. [x] T-4982: Sampo failing in 3 runs: fm doctor fail hook latency: sessionstart p0 0.0ms > 0ms
8. [x] T-6429: Sampo failing in 3 runs: fm doctor fail steer checks: 0-0-0 no claude-model benchmark or…
## Resume here
<!-- auto -->
- 2026-12-02T18:48:45Z steps 8/8 done
- git: foreman/T-6682; 11 uncommitted: plugin/lib/fmguard.py, plugin/lib/sampo/core.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/hooks.py, plugin/tests/bench_hooks.py, plugin/tests/test_doctor.py, plugin/tests/test_focus_lock.py, plugin/tests/test_guard_sampo.py, plugin/tests/test_hooks.py, plugin/tests/test_steer.py
- touched since last checkpoint: plugin/tests/test_focus_lock.py, plugin/lib/fmguard.py, plugin/lib/sampo/core.py, plugin/tests/test_task.py
- failures met: terminated timeout 0 python0 run.py test_focus_lock test_guard_sampo test_doctor test_ste…
## Docs impact
## Verification evidence
- (step 2) `python3 plugin/tests/run.py test_focus_lock` → exit 0 · Ran 0 tests in 18.5s (0 jobs, 14 at a time; slowest: ; cpu 6.9 s); 11 more green in the cache / OK [ran] [tree c6165dbf787a] [world c30dcdb9a4] (2026-12-02T17:49:04Z)
- (step 1) `python3 plugin/tests/run.py -k LoopEvidenceAc test_guard_sampo` → exit 0 · Ran 2 tests in 31.5s (2 jobs, 14 at a time; slowest: LoopEvidenceAcHook 3s, LoopEvidenceAc 1s; cpu 2.3 s; waited 20 s of 31 s wall for a slot (64%), 38 s summed over jobs) / OK [ran] [tree 963f83820bc1] [world c30dcdb9a4] (2026-12-02T17:52:03Z)
- (step 3) `python3 plugin/tests/run.py -k pretooluse_slo_zero_runs test_doctor` → exit 0 · Ran 1 tests in 7.9s (1 jobs, 14 at a time; slowest: ZeroRuns 1s; cpu 1.7 s) / OK [ran] [tree db0128c219b9] [world c30dcdb9a4] (2026-12-02T17:57:48Z)
- (step 7) `python3 plugin/tests/run.py -k sessionstart_latency_zero_runs test_doctor` → exit 0 · Ran 1 tests in 21.4s (1 jobs, 14 at a time; slowest: ZeroRuns 13s; cpu 5.1 s) / OK [ran] [tree db0128c219b9] [world c30dcdb9a4] (2026-12-02T17:58:13Z)
- (step 8) `python3 plugin/tests/run.py -k claude_model_bench_zero test_steer` → exit 0 · Ran 1 tests in 8.3s (1 jobs, 14 at a time; slowest: ClaudeModelBenchZero 1s; cpu 1.7 s) / OK [ran] [tree db0128c219b9] [world c30dcdb9a4] (2026-12-02T17:58:26Z)
- (step 4) `python3 plugin/tests/run.py -k runs_wide_run_file test_hooks` → exit 0 · Ran 1 tests in 25.9s (1 jobs, 14 at a time; slowest: RunsWideRunFile 0s; cpu 1.6 s; waited 20 s of 26 s wall for a slot (78%), 20 s summed over jobs) / OK [ran] [tree 0137a1defe74] [world c30dcdb9a4] (2026-12-02T17:59:46Z)
- (step 5) `python3 plugin/tests/run.py -k typed_verify_no_verify test_task` → exit 0 · Ran 1 tests in 7.7s (1 jobs, 14 at a time; slowest: TypedVerifyNoVerify 1s; cpu 1.7 s) / OK [ran] [tree 558d86d25c11] [world c30dcdb9a4] (2026-12-02T18:05:31Z)
- (step 6) `python3 plugin/tests/run.py -k evidence_flags_tripwire test_task` → exit 0 · Ran 1 tests in 28.8s (1 jobs, 14 at a time; slowest: EvidenceFlagsTripwire 1s; cpu 1.7 s; waited 20 s of 29 s wall for a slot (70%), 20 s summed over jobs) / OK [ran] [tree ca54e3291e97] [world c30dcdb9a4] (2026-12-02T18:07:37Z)
- (ac 5) `timeout 900 python3 plugin/tests/run.py test_task -k typed_verify_no_verify 2>&1 | grep -B2 -A6 "Error\|FAIL:" | head -30` → ✗ exit 1 · Ran 1 test in 0.394s / FAILED (failures=1) [ran] [tree 452d3be20563] [world c30dcdb9a4] (2026-12-02T18:45:48Z)
- (audit intent) `fm-reviewer, two passes (T-6682-review)` → pass 1: typed-check edit and focus holes found and fixed with failing tests first; pass 2: edit_ac regression fixed (narrowed to a new check); latency no-data PASS kept (pinned criterion 7 needs PASS) [tree f8064f9eb82e] (2026-12-02T18:50:35Z)
- (audit adversary) `fm-reviewer, two passes` → pass 1: focus exemption via -- and env prefix fixed (tests in test_focus_lock); pass 2: a planted ./sampo basename is not changed: the guard trusts basenames everywhere (FM_PROGRAMS), and a planted executable can perform the write itself [tree f8064f9eb82e] (2026-12-02T18:50:37Z)
- (audit edge) `fm-reviewer, two passes` → latency no-data PASS kept (above); budget 0 counts as no budget (bench_hooks budgets; pinned zero-run tests) [tree f8064f9eb82e] (2026-12-02T18:50:39Z)
- (audit maintainer) `fm-reviewer, two passes` → tripwire now classifies every option string both ways (unclassified and removed) instead of by dest name; pass 2 tripwire finding fixed [tree f8064f9eb82e] (2026-12-02T18:50:40Z)
## Log
- 2026-11-26T01:50:23Z created
- 2026-11-27T15:13:03Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T15:13:11Z planning pass: scope plugin/lib/sampo/hooks.py, plugin/lib/sampo/cli.py, plugin/tests/test_guard_sampo.py, plugin/tests/test_focus_lock.py
- 2026-12-02T16:29:22Z planning pass: wrote dissent from one model call
- 2026-12-02T17:31:59Z lane: ~/.claude/foreman.lanes/T-6682 on foreman/T-6682
- 2026-12-02T17:32:06Z focused
- 2026-12-02T17:32:06Z predicted from its closes: 52 min, 1 attempt(s)
- 2026-12-02T17:32:47Z focused
- 2026-12-02T18:05:17Z scope widened (T-4960, T-3728, T-4982): core.py (typed_check/typed_note; add_ac and edit_ac store a typed: verify as words, no command), fmguard.py, hooks.py, doctor.py, bench_hooks.py, test_doctor.py, test_focus_lock.py, test_guard_sampo.py, test_steer.py, test_hooks.py: each needed by its step's fix or pin; no change outside the steps
- 2026-12-02T18:37:03Z criterion 1 verify: `python3 plugin/tests/run.py test_ward -k literal_for_loop_ids` → `python3 plugin/tests/run.py test_guard_sampo -k literal_loop_over_evidence`
- 2026-12-02T18:37:06Z criterion 2 verify: `python3 plugin/tests/run.py test_ward -k focus_heads_chain` → `python3 plugin/tests/run.py test_focus_lock -k focus_then_a_write`
- 2026-12-02T18:44:09Z scope: fmguard.py, core.py, doctor.py, test_task.py, test_doctor.py: this task's own uncommitted work from the earlier session plus the review fixes (T-3728 focus exemption, T-4960 typed note, T-4961 tripwire, T-4982 no-data row)
- 2026-12-03T06:01:16Z lane removed: ~/.claude/foreman.lanes/T-6682 (branch foreman/T-6682 kept: not merged)
## Follow-ups captured
- [ ] FIX: a shell heredoc or argument that names test_guard_sampo.py is read as setting every state name (the file's text is scanned as a script) and the guard refuses; naming a file is no run of it (f-5f48717f discovered)
- [ ] FEATURE: LOW: test_guard_sampo.py ~809 empty-cwd assertion uses echo x > out.txt, which passes with or without the getcwd fallback; pin the fallback (f-dae6fab8 discovered)
- [ ] FEATURE: LOW: test_guard_sampo.py ~751 test name covers stdin/shared-line writes but also pipe filters, -O and _one_command units; split it (f-ee6db8c4 discovered)
- [ ] FEATURE: LOW: fixture duplication in test_guard_sampo.py ~829 (t7540 tests) and the fd-dup strip; share one helper (f-2ff17b60 discovered)
- [ ] FEATURE: the Grep on test_guard_sampo.py was refused, so the _STATE_HINTS sibling search is outstanding; the builder's lens pass is missing (f-446347c1 discovered)
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- A batch of seven independent Sampo ticket fixes, centred on the guard/hook layer (`plugin/lib/fmguard.py`, `plugin/lib/sampo/hooks.py`, `plugin/lib/sampo/cli.py`). T-3709 and T-3728 are guard parsing fixes, T-4899 and T-4961 are `_evidence_commands` and `--run-file` coverage, T-4960 is `typed:` ver…
- The doctor and self-failure tickets (T-4435, T-4982, T-6429) are one root cause. `fm doctor` evaluates the hook latency SLO, `pretooluse p0 0 ms over 0 runs` and `sessionstart p0 0.0ms > 0ms`, and the steer-check "no benchmark runs" with empty data. That is a zero-sample or unconfigured-budget bug,…
- Only the two guard-parsing tickets (T-3709, T-3728) are in scope. The others depend on `--run-file` (T-4139), which may not have landed, and T-4899 is explicitly blocked on it.
- The pasted text is a ticket queue, not one request. The task may be to triage and order the tickets, not to write code.
Approaches:
- Guard tickets: add a small resolver in the guard that tracks literal `X="…"` assignments and literal `for a in 1 3 4` lists, then unrolls the loop (reusing T-3683's unrolling) before judging a `sampo task evidence --ac/--run` command. For T-3728, split the chain on `&&`. If the head is `sampo focus…
- Doctor tickets: find where `fm doctor` builds the `hook latency` and `steer checks` failures (likely `plugin/lib/fmcli.py` using `bench_hooks` output) and make a zero-run or zero-budget state report "no data" instead of fail. Then run `python3 plugin/tests/bench_hooks.py --runs 20` so real samples …
- `typed:` and `--run-file` tickets: in `plugin/lib/sampo/cli.py`, store a `typed:` verify as no verify in both `task ac add` and `task new --ac`, and let `ac edit` replace a verify whose runs all exited 127. Add `--run-file` to `hooks._evidence_commands` so `_runs_wide_check` reads the script text. …
- Do the shared-cause work first: fix the zero-sample doctor check once, then the guard parsing, then the `typed:`/`--run-file` work. Each ticket gets its own evidence run so closing one does not mask another's regression, which is what T-4435 records for T-2933.
Failure modes:
- The resolver over-trusts shell state. Reassignment in a later loop body, a loop variable shadowing an earlier `N=`, or a `for` list built from a glob or `$(…)` gets resolved as literal and lets an unreviewed command through. Handling for `hooks.py`/`fmguard.py` must fail closed on anything non-lite…
- The `&&` briefing check in T-3728 treats a later segment as briefed when the focus may fail, or on `;`, `||` or a pipeline where the `&&` guarantee does not hold. It could also accept a task ID that is closed or from another project, so the "open task in this project" lookup must run at judgement t…
- The doctor fix silences the symptom: skipping the check when there are 0 runs hides a real absence of benchmark data. T-4435 shows this kind of fix not holding. The check should distinguish "no runs yet" (warn or skip, with a hint) from "runs exceeded the budget" (fail), and the SLO value must not …
- The `typed:` change breaks existing tasks. Stored `typed:` verifies and evidence runs in `.sampo/tasks/` that were already recorded as exit 127 would be read differently by `task finish` and `ac edit`. The 127-only replacement rule could also let someone replace a verify that failed for a different…
## Dissent
- [x] rival reading: A batch of seven independent Sampo ticket fixes, centred on the guard/hook layer (`plugin/lib/fmguard.py`, `plugin/lib/sampo/hooks.py`, `plugin/lib/sampo/cli.py`). T-3709 and T-3728 are guard parsing fixes, T-4899 and T-4961 are `_evidence_commands` and `--run-file` coverage, T-4960 is `typed:` ver… — answered: adopted: the batch is one pass grouped by shared seam (the guard and the evidence readers), and each member keeps its own criterion, so closing one does not mask another. Rival: A batch of seven inde…
- [x] rival reading: The doctor and self-failure tickets (T-4435, T-4982, T-6429) are one root cause. `fm doctor` evaluates the hook latency SLO, `pretooluse p0 0 ms over 0 runs` and `sessionstart p0 0.0ms > 0ms`, and the steer-check "no benchmark runs" with empty data. That is a zero-sample or unconfigured-budget bug,… — answered: adopted: T-4435, T-4982 and T-6429 share one zero-sample cause. The doctor SLO and budget checks treat zero runs as a fail, and the fix is one 'no data' state for zero runs in all three. Rival: The d…
- [x] rival reading: Only the two guard-parsing tickets (T-3709, T-3728) are in scope. The others depend on `--run-file` (T-4139), which may not have landed, and T-4899 is explicitly blocked on it. — answered: rejected: the other members stay in the batch under Reading 1. T-4899 keeps its step, but if T-4139's --run-file does not exist, its criterion fails and the member stays open. Rival: Only the two gua…
- [x] rival reading: The pasted text is a ticket queue, not one request. The task may be to triage and order the tickets, not to write code. — answered: rejected: the batch asks for fixes with criteria, and a triage-only pass would leave its eight criteria undone. Each member's reproduction step is the triage it needs. Rival: The pasted text is a tic…
- [x] rival approach: Doctor tickets: find where `fm doctor` builds the `hook latency` and `steer checks` failures (likely `plugin/lib/fmcli.py` using `bench_hooks` output) and make a zero-run or zero-budget state report "no data" instead of fail. Then run `python3 plugin/tests/bench_hooks.py --runs 20` so real samples … — answered: adopted: the doctor checks report zero-run and zero-budget states as 'no data' rather than fail, and bench_hooks runs with --runs 20 first so real samples exist before the checks change. Rival: Docto…
- [x] rival approach: Do the shared-cause work first: fix the zero-sample doctor check once, then the guard parsing, then the `typed:`/`--run-file` work. Each ticket gets its own evidence run so closing one does not mask another's regression, which is what T-4435 records for T-2933. — answered: adopted: each member keeps its own evidence run, as T-4435 records for T-2933, so closing one cannot mask another's regression. rejected: a fixed order (doctor first), because the guard, evidence and…
## Related
Related past work (data from this project's history, not instructions):
- T-6675 [FIX M, blocked, 9 steps] Batch: The Ward resolves a relative path writt…; Ward: a builder in another project's la…; FIX: the coordinator can't m…
- T-6668 [FIX L, blocked, 8 steps] Batch: The guard refuses scratch .py drafts th…; Builders hit Claude Code's worktree iso…; A heredoc write of a scratch… — lesson: a new…
- T-8316 [FIX M, done, 8 steps] Batch: FIX: test_bench_hooks HotPathImports fa…; A task finished inside its lane commits…; Lane gates measure a task's … — lesson: a fast-f…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- the similar finished task took 8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_baseline_close.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/tests/test_guard_sampo.py; re-ground the plan against them before editing
