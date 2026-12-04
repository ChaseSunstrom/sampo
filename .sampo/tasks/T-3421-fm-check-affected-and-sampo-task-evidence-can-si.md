---
id: T-3421
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-06T09:57:38Z
updated: 2026-11-18T18:18:14Z
base: a929a82e53dd7d70c8b7aa807c8df48117f3f8e0
base_tree: 595525860cea1fe974e97d130b9dc6a72712151a
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-06T09:58:47Z
plan0_scope: []
builder_returned: 2026-11-06T10:15:58Z
lane_stop: merged 2026-11-18T17:20:07Z
lane_verified: 04ef09d18aea7ae6d2d11f243c230f19022d369a
verified: strong
---
# fm check --affected and sampo task evidence can sit idle up to 3600 s waiting for a CPU…
## Raw request
> FEATURE: fm check --affected and sampo task evidence can sit idle up to 3600 s waiting for a CPU slot when builders fill the pool, and hang guards read that as a timeout; print 'waiting for a test slot (N busy)' once, record the wait in the check_run event, and let the wait count against no timeout (T-3417 builder)
## Interpretation
Reading 1: notices on stderr plus recorded wait, as asked. Reading 2 (ruled out): pausing callers' outer timeouts; they live in other processes.
## Assumptions (confidence)
## Acceptance criteria
- [x] a full pool prints a waiting line and the wait is recorded — verify with `python3 plugin/tests/run.py test_slots.Slots`
## Non-goals
## Approach (options → choice → why)
1) use what exists: the slot loop in cpu_slot prints a notice, and cli check_run parses wait_s from the output; likely outcome: guards see output. 2) do less: notice only, no wait_s; fails if the wait stays unrecorded. 3) a status file the caller polls; fails if no caller reads it. Choice 1 (80%): smallest; the wait is already outside the class timeout and deadline (clock starts after cpu_slot); a caller's outer timeout cannot be paused, the notices keep its output alive.
## Risks and rollback
## Execution prompt
## Steps
1. [x] tests, then notices and wait_s
## Resume here
## Docs impact
none: a stderr line and an event field only.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_slots.Slots` → exit 0 · Ran 10 tests in 4.6s (1 jobs, 16 at a time; slowest: Slots 2s) / OK [ran] [tree 30a43af4a375] [world 2f1906870a] (2026-11-06T09:59:43Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_symbols test_ci_annotations test_cli test_core test_doctor test_kalevala test_left_out test_louhi_models test_mint test_models test_rename_scan test_run test_slots test_verify_alias test_verify_unittest_form && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · Ran 778 tests in 197.5s (202 jobs, 16 at a time; slowest: PerTestJobs 147s, AffectedPairs 147s, CheckSkip 127s) / FAILED (1 classes: test_cli.AffectedPairs) [ran] [tree 30a43af4a375] [world 2f1906870a] (2026-11-06T10:03:10Z)
- (step 1) `python3 plugin/tests/run.py test_slots.Slots` → exit 0 · Ran 13 tests in 62.7s (1 jobs, 16 at a time; slowest: Slots 4s) / OK [ran] [tree 721a68da4036] [world 2f1906870a] (2026-11-06T10:15:50Z)
- (audit intent) `read the rework diff against the criterion: run.py's told flag, core.slot_wait, cli's wait_s` → the class that printed trunk's one waiting line prints one 'got a CPU slot after N s' line; slot_wait sums trunk's waited_note W across run.py calls; the lane's own loop and repeating notice dropped for trunk's [tree 21b52b2073ae] (2026-11-18T06:31:49Z)
- (audit edge) `a short wait under 5 s, two run.py calls in one gate, a summary with no wait` → nothing printed or recorded under 5 s (trunk only says it then, noted); waits add up; no match is 0; test_slots and the slot modules 660 OK under load [tree 21b52b2073ae] (2026-11-18T06:31:49Z)
- (ac 1) `python3 plugin/tests/run.py test_slots.Slots` → exit 0 · Ran 0 tests in 1.7s (0 jobs, 8 at a time; slowest: ; cpu 1.4 s); 24 more green in the cache / OK [ran] [tree 1fa118a9a6ac] [world c30dcdb9a4] (2026-11-18T18:17:47Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree 1fa118a9a6ac] [world c30dcdb9a4] (2026-11-18T18:17:47Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8d4b81d58)` → as recorded before the merge, after lane tip 8d4b81d58 [tree 1fa118a9a6ac] (2026-11-18T18:17:47Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8d4b81d58)` → as recorded before the merge, after lane tip 8d4b81d58 [tree 1fa118a9a6ac] (2026-11-18T18:17:47Z)
## Log
- 2026-11-06T09:57:38Z created
- 2026-11-06T09:58:33Z planned: it has criteria and steps
- 2026-11-06T09:58:46Z focused
- 2026-11-06T09:58:47Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-07T13:59:42Z left out of a merge train: its merge turns the gates red: fm doctor; blamed: the failure output names plugin/tests/run.py
    WARN  fm link              ~/.local/bin/fm → ~/.claude/foreman/plugin/bin/fm, not this Sampo's /tmp/sampo-train-2w9tyfhp/plugin/bin/fm: move it aside and run fm install-user
    WARN  hook SLO             PreToolUse p95 212 ms over the last 144 runs > the 150 ms SLO (bench_hooks' budget); over since 1.2.51 at least (the oldest revision in the window); 7025 left out (load not under 0.5 per CPU, or not recorded); oldest calm sample 0.5 d old
    WARN  unloaded skills      named in sessions, never loaded in 30 days: intake ×8; reword the description or retire it
    WARN  state size           foreman-4a056f 5675 MB (most in exam: 5005 MB; fm tidy --apply prunes graded exam runs' old work copies (14+ days, a newer run graded since)) > 200 MB: fm tidy --apply prunes and rolls the rest
    WARN  briefs               config-c6930b: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-desktop-d33873: STATE.md differs from the briefs (fm tidy --apply regenerates it); foreman-improve-20260927-4cffe6: STATE.md differs from the briefs (fm tidy --apply regenerates it); gitter-588bc6: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-code-b7eb35: STATE.md differs from the briefs (fm tidy --apply regenerates it); jarvis-fa4d9b: STATE.md differs from the briefs (fm tidy --apply regenerates it); music-fndr-1bacd7: STATE.md differs from the briefs (fm tidy --apply regenerates it); nixie-40ed57: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-7c1cc3: STATE.md differs from the briefs (fm tidy --apply regenerates it); six-to-four-print-9f6635: STATE.md differs from the briefs (fm tidy --apply regenerates it); trader-feebec: STATE.md differs from the briefs (fm tidy --apply regenerates it); volt-89d78b: STATE.md differs from the briefs (fm tidy --apply regenerates it)
    WARN  views                views don't match the briefs in crest-demo-015ca9: fm doctor --fix regenerates them
    WARN  flaky tests          test_check_paths.CheckSkip.test_another_tasks_red_first_test_is_skipped_and_named 86% (6 of 7; python3 plugin/tests/run.py); test_close_gates.CloseGates.test_a_close_that_breaks_a_linked_test_is_refused 86% (6 of 7; python3 plugin/tests/run.py); test_check_paths.CheckSkip.test_a_red_test_in_this_tasks_scope_still_runs 80% (8 of 10; python3 plugin/tests/run.py)
    WARN  usage burn           context per reply averages 371k over 4722 replies → sessions compact late: your settings set a 1.0M compact window (Sampo leaves your choice alone); /compact long sessions at task boundaries; 3 sessions replied in the same hour → each one multiplies usage: fm drive off in the ones nobody watches, or fm run one queue headless; Opus subagents used 40% of the tokens → subagents on Sonnet or Haiku (model: in the agent's frontmatter, or Agent model=); weekly usage is on pace to run out 19 h before its reset → optional work already waits; fewer sessions, or the causes above; /usage names Claude Code's own causes, f applies them
    WARN  release age          379 unreleased CHANGELOG entries, 5 days since 1.2.51: fm release
    WARN  version skew         config-c6930b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); gitter-588bc6 ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); trader-feebec ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …); volt-89d78b ran 1.2.50, lacks 654 (T-0001, T-0002, T-0012, T-0042 …) — restart their sessions on the new Sampo
    WARN  statusline           checking a worktree of the installed checkout: statusLine is '~/.claude/foreman/plugin/hooks/statusline'
    WARN  rules symlink        checking a worktree of the installed checkout: ~/.claude/rules/foreman.md → ~/.claude/foreman/plugin/rules/foreman.md
    FAIL  hook latency         SessionStart p95 166.7ms > 150ms
    
    fm doctor: FAILED (59 pass, 13 warn, 1 fail)
- 2026-11-08T06:09:32Z land: parked: conflicts with foreman/build: plugin/tests/run.py
- 2026-11-18T03:23:49Z lane triage 2026-11-17: REWORK on today's trunk: A full test-slot pool prints 'waiting for a test slot (N of M busy)' and 'got a test slot after Ns', and the wait is summed (core.slot_wait, wait_s in cli). Not on trunk (no matching strings). / Conflict in plugin/tests/run.py: trunk reworked the slot scheduler (fair slots, wait- markers, T-4688/T-4789/T-4570). / Reapply the notice in the new wait loop and keep core.py/cli.py parts (clean). Task stays open.
- 2026-11-18T05:53:36Z focused
- 2026-11-18T06:31:16Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-18T17:20:07Z merged worktree-agent-a52fb904eaa0fceb9 in merge train
- 2026-11-18T17:46:24Z verified: the full suite is green on 63e4ad8b3, which contains 04ef09d18
- 2026-11-18T18:18:03Z done
- 2026-11-18T18:18:07Z committed 26addfa8d (1 file)
- 2026-11-18T18:18:14Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a52fb904eaa0fceb9
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3297 [PERFORMANCE L, done, 4 steps] PERF part 1: one slot pool for every test run on the machine, a fork server for the tests' fm calls, a perf bench, and a builder ce…
- T-3252 [PERFORMANCE L, dropped, 4 steps] PERF: Sampo's work shouldn't eat the whole CPU, and should get faster. Measured…
- T-2766 [FEATURE M, done, 3 steps] sampo's verbs, SAMPO_* env and the Sampo-Task trailer (T-2742 step 2): smith, rune, moons, louhi, underworld and ward run silently as t…
- decision 2026-11-06: No new builder lanes until T-3252's slot pool lands
- similar finished tasks took 3–4 steps
## Close fields
CHANGELOG: A test run that waits for a CPU slot now says when the wait ended, and check_run records the gate's wall wait as wait_s (T-3421).
TITLE: Test runs say when a CPU slot wait ends; check_run records wait_s (T-3421)
LESSON: When a stale lane predates a rework, check what trunk already prints and sums before re-adding a notice, and reuse its counter.
NUMBERS: none: a behaviour notice, no metric (a loaded run printed "got a CPU slot after 628 s").
DOCS: none: a stderr line and an event field only.
## Measurements
none: a behaviour notice, no metric (a loaded run printed "got a CPU slot after 628 s").
## Lessons
- When a stale lane predates a rework, check what trunk already prints and sums before re-adding a notice, and reuse its counter.
## Files touched
- plugin/tests/run.py
- plugin/lib/sampo/core.py
- plugin/tests/test_slots.py
