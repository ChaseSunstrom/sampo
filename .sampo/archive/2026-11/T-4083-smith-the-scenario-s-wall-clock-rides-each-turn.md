---
id: T-4083
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/smith.py, plugin/lib/sampo/louhi.py, plugin/lib/sampo/cli.py, plugin/tests/test_code.py, plugin/tests/test_exam_taxonomy.py, site/pages.py, CHANGELOG.md]
depends_on: [T-3485]
source: discovered
created: 2026-11-09T15:34:05Z
updated: 2026-11-09T18:13:50Z
rival_at: 2026-11-09T16:45:32Z
rival_split: true
base: aa4ac4e3a36118489145344bfe948230d4894f51
base_tree: 78165f965278e5c7bb8a79cfe690c1b8bb46d6bb
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-11-09T16:45:43Z
plan0_scope: [plugin/lib/sampo/smith.py, plugin/lib/sampo/louhi.py, plugin/tests/test_code.py, plugin/tests/test_exam_taxonomy.py, CHANGELOG.md]
verified: strong
lane_stop: merged 2026-11-09T18:12:49Z
lane_verified: 67bde794d3c1beb8a5b9821492395e8a72026427
---
# Smith: fm code --deadline S: each turn says the time left, the last tenth asks it to finish or block with what it has, and past the deadline it stops itself with a resumable trail; the exam passes its wall clock so a slow profile ends 'out of time' (still the timeout class) instead of being killed
## Raw request
> Smith: the scenario's wall clock rides each turn (time left), and near its end Smith closes with the work so far, so a slow local profile ends blocked with a trail instead of a bare timeout (the one failure class with no scaffold in T-3485's registry)
## Interpretation
Reading 1 (chosen): Smith learns its wall clock (--deadline seconds from start), says the time left each turn, asks for a finish in the last tenth, and stops itself past it with a resumable trail; the exam passes its own limit minus a margin. Reading 2 (ruled out): raise the exam's wall clock for slow profiles; ruled out because it hides the slowness instead of teaching the run to end well, and it costs every scenario more time.
## Assumptions (confidence)
## Acceptance criteria
- [x] fm code --deadline 2 on a fake model that never finishes stops itself with 'out of time' and a --resume hint before any outside kill — verify with `python3 plugin/tests/run.py test_code -k deadline`
- [x] louhi's smith arm passes its wall clock as --deadline minus a margin, end_class reads 'out of time' as timeout, and SCAFFOLDS['timeout'] is closed — verify with `python3 plugin/tests/run.py test_exam_taxonomy`
## Non-goals
## Approach (options → choice → why)
1) use what exists: Smith's turn loop already raises CodeError for the turn limit (used all N turns) with a --resume hint; a deadline check beside it reuses that path; likely outcome: a small diff in run_step plus a note. fails if: a single model call outlasts the margin (the call's own timeout bounds it). 2) a SIGALRM in fm code; fails if: it fires mid-write and leaves the tree half-edited. 3) the exam sends SIGTERM early and Smith traps it; fails if: the trap runs during a tool call. 4) do less: only the time-left note, no self-stop; fails if: a model ignores it and is killed anyway. Choice 1 (75%): one check per turn on the existing stop path, no signals.
## Risks and rollback
## Execution prompt
## Steps
1. [x] red tests: the deadline stop and the taxonomy row
2. [x] smith: --deadline, time-left note, self-stop; louhi: pass it, read its end
## Resume here
## Docs impact
none: fm code --help carries the flag's text
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_code -k deadline` → ✗ exit 1 · Ran 1 tests in 4.0s (1 jobs, 16 at a time; slowest: Review 0s; cpu 0.7 s) / FAILED (1 classes: test_code.Review) [ran] [tree a568f4e42f27] [world 3c28630d6b] (2026-11-09T16:48:19Z)
- (step 2) `python3 plugin/tests/run.py test_code` → exit 0 · Ran 62 tests in 7.1s (15 jobs, 16 at a time; slowest: Extras 4s, CloseLines 1s, Hook 1s; cpu 11.7 s); 471 more green in the cache / OK [ran] [tree 321e1df8d26c] [world 3c28630d6b] (2026-11-09T16:58:47Z)
- (ac 1) `python3 plugin/tests/run.py test_code -k deadline` → exit 0 · Ran 1 tests in 3.5s (1 jobs, 16 at a time; slowest: Review 3s; cpu 1.2 s) / OK [ran] [tree 321e1df8d26c] [world 3c28630d6b] (2026-11-09T16:58:51Z)
- (ac 2) `python3 plugin/tests/run.py test_exam_taxonomy` → exit 0 · Ran 0 tests in 1.7s (0 jobs, 16 at a time; slowest: ; cpu 1.4 s); 5 more green in the cache / OK [ran] [tree 321e1df8d26c] [world 3c28630d6b] (2026-11-09T16:58:53Z)
- `python3 plugin/tests/run.py test_code -k deadline` → ✗ exit 1 · Ran 1 tests in 76.4s (1 jobs, 16 at a time; slowest: Review 0s; cpu 3.4 s) / FAILED (1 classes: test_code.Review) (start tree + this task's tests) [ran] [tree 321e1df8d26c] [world 3c28630d6b] (2026-11-09T17:00:15Z)
- `python3 plugin/tests/run.py test_code -k deadline` → exit 0 · Ran 1 tests in 3.8s (1 jobs, 16 at a time; slowest: Review 3s; cpu 1.3 s) / OK [ran] [tree 321e1df8d26c] [world 3c28630d6b] (2026-11-09T17:00:15Z)
- (ac 1) `python3 plugin/tests/run.py test_code -k deadline` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T17:00:15Z [ran] [tree 321e1df8d26c] [world 3c28630d6b] (2026-11-09T17:00:18Z)
- (ac 2) `python3 plugin/tests/run.py test_exam_taxonomy` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T16:58:53Z [ran] [tree 321e1df8d26c] [world 3c28630d6b] (2026-11-09T17:00:18Z)
- (audit intent) `self: read the diff: cli.py adds --deadline beside --max-steps; Session keeps the end time from its start; Session.phase checks it beside the turn cap, raising CodeError 'out of time (--deadline N s) ... fm code --resume ID carries on' (the task stays active), and adds 'Time left' to the sent copy only, joined to a trailing user text so strict chat templates never see two user turns; louhi's _smith_argv passes t - SMITH_MARGIN, _ENDS maps the text to timeout, SCAFFOLDS['timeout'] is closed at Session.phase; test_code and test_exam_taxonomy are green` → the brief's three parts: Smith sees the time left each turn (done), the last tenth asks for a close (done), past the deadline it stops itself with a resumable trail instead of the exam's kill (done); the exam passes its clock less a margin and the taxonomy reads the end (done) [tree 321e1df8d26c] (2026-11-09T17:00:18Z)
- (audit edge) `self: read the diff: cli.py adds --deadline beside --max-steps; Session keeps the end time from its start; Session.phase checks it beside the turn cap, raising CodeError 'out of time (--deadline N s) ... fm code --resume ID carries on' (the task stays active), and adds 'Time left' to the sent copy only, joined to a trailing user text so strict chat templates never see two user turns; louhi's _smith_argv passes t - SMITH_MARGIN, _ENDS maps the text to timeout, SCAFFOLDS['timeout'] is closed at Session.phase; test_code and test_exam_taxonomy are green` → no --deadline: no note, no check, unchanged; a resume gets a fresh clock from its own start; a last message with list content (images) gets the note as its own user turn; the check runs before a turn, so a turn already sent can run past the deadline by one model call, which SMITH_MARGIN covers and the exam's kill backs [tree 321e1df8d26c] (2026-11-09T17:00:18Z)
- (audit operator) `self: read the diff: cli.py adds --deadline beside --max-steps; Session keeps the end time from its start; Session.phase checks it beside the turn cap, raising CodeError 'out of time (--deadline N s) ... fm code --resume ID carries on' (the task stays active), and adds 'Time left' to the sent copy only, joined to a trailing user text so strict chat templates never see two user turns; louhi's _smith_argv passes t - SMITH_MARGIN, _ENDS maps the text to timeout, SCAFFOLDS['timeout'] is closed at Session.phase; test_code and test_exam_taxonomy are green` → an out-of-time stop exits 1 with the resume line on stderr, the same shape as the --max-steps stop [tree 321e1df8d26c] (2026-11-09T17:00:18Z)
- (step 2) `python3 plugin/tests/run.py test_code` → exit 0 · Ran 64 tests in 7.1s (30 jobs, 16 at a time; slowest: TreeLock 3s, Review.test_a_deadline_stops_the_run_itself_with_a_resume_hint 3s, FirstClose 3s; cpu 35.0 s); 491 more green in the cache / OK [ran] [tree adc74c473cf1] [world 3c28630d6b] (2026-11-09T17:11:05Z)
- (ac 1) `python3 plugin/tests/run.py test_code -k deadline` → exit 0 · Ran 1 tests in 3.1s (1 jobs, 16 at a time; slowest: Review 3s; cpu 1.0 s) / OK [ran] [tree adc74c473cf1] [world 3c28630d6b] (2026-11-09T17:11:08Z)
- (ac 2) `python3 plugin/tests/run.py test_exam_taxonomy` → exit 0 · Ran 0 tests in 1.0s (0 jobs, 16 at a time; slowest: ; cpu 0.9 s); 5 more green in the cache / OK [ran] [tree adc74c473cf1] [world 3c28630d6b] (2026-11-09T17:11:10Z)
- `python3 plugin/tests/run.py test_code -k deadline` → ✗ exit 1 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: Review 0s; cpu 2.0 s) / FAILED (1 classes: test_code.Review) (start tree + this task's tests) [ran] [tree adc74c473cf1] [world 3c28630d6b] (2026-11-09T17:11:16Z)
- `python3 plugin/tests/run.py test_code -k deadline` → exit 0 · Ran 1 tests in 3.0s (1 jobs, 16 at a time; slowest: Review 3s; cpu 0.9 s) / OK [ran] [tree adc74c473cf1] [world 3c28630d6b] (2026-11-09T17:11:16Z)
- (audit intent) `self: read the diff: cli.py adds --deadline beside --max-steps; Session keeps the end time from its start; Session.phase checks it beside the turn cap, raising CodeError 'out of time (--deadline N s) ... fm code --resume ID carries on' (the task stays active), and adds 'Time left' to the sent copy only, joined to a trailing user text so strict chat templates never see two user turns; louhi's _smith_argv passes t - SMITH_MARGIN, _ENDS maps the text to timeout, SCAFFOLDS['timeout'] is closed at Session.phase; test_code and test_exam_taxonomy are green` → the brief's three parts: Smith sees the time left each turn (done), the last tenth asks for a close (done), past the deadline it stops itself with a resumable trail instead of the exam's kill (done); the exam passes its clock less a margin and the taxonomy reads the end (done) [tree adc74c473cf1] (2026-11-09T17:11:18Z)
- (audit edge) `self: read the diff: cli.py adds --deadline beside --max-steps; Session keeps the end time from its start; Session.phase checks it beside the turn cap, raising CodeError 'out of time (--deadline N s) ... fm code --resume ID carries on' (the task stays active), and adds 'Time left' to the sent copy only, joined to a trailing user text so strict chat templates never see two user turns; louhi's _smith_argv passes t - SMITH_MARGIN, _ENDS maps the text to timeout, SCAFFOLDS['timeout'] is closed at Session.phase; test_code and test_exam_taxonomy are green` → no --deadline: no note, no check, unchanged; a resume gets a fresh clock from its own start; a last message with list content (images) gets the note as its own user turn; the check runs before a turn, so a turn already sent can run past the deadline by one model call, which SMITH_MARGIN covers and the exam's kill backs [tree adc74c473cf1] (2026-11-09T17:11:18Z)
- (audit operator) `self: read the diff: cli.py adds --deadline beside --max-steps; Session keeps the end time from its start; Session.phase checks it beside the turn cap, raising CodeError 'out of time (--deadline N s) ... fm code --resume ID carries on' (the task stays active), and adds 'Time left' to the sent copy only, joined to a trailing user text so strict chat templates never see two user turns; louhi's _smith_argv passes t - SMITH_MARGIN, _ENDS maps the text to timeout, SCAFFOLDS['timeout'] is closed at Session.phase; test_code and test_exam_taxonomy are green` → an out-of-time stop exits 1 with the resume line on stderr, the same shape as the --max-steps stop [tree adc74c473cf1] (2026-11-09T17:11:18Z)
## Log
- 2026-11-09T15:34:05Z created
- 2026-11-09T15:38:41Z planned from capture
- 2026-11-09T15:38:53Z set depends_on=['T-3485']
- 2026-11-09T16:44:24Z lane: ~/.claude/foreman.lanes/T-4083 on foreman/T-4083
- 2026-11-09T16:45:43Z focused
- 2026-11-09T16:45:43Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-11-09T16:48:30Z set scope=['plugin/lib/sampo/smith.py', 'plugin/lib/sampo/louhi.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_code.py', 'plugin/tests/test_exam_taxonomy.py', 'CHANGELOG.md']
- 2026-11-09T16:48:30Z scope: cli.py added: fm code's argparse lives there (--deadline beside --max-steps)
- 2026-11-09T17:10:31Z set scope=['plugin/lib/sampo/smith.py', 'plugin/lib/sampo/louhi.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_code.py', 'plugin/tests/test_exam_taxonomy.py', 'site/pages.py', 'CHANGELOG.md']
- 2026-11-09T17:10:32Z scope: site/pages.py added: test_site wants every fm code flag on the Code page
- 2026-11-09T17:16:07Z done
- 2026-11-09T17:16:12Z committed bb268dfde (1 file)
- 2026-11-09T18:12:49Z merged foreman/T-4083 in merge train
- 2026-11-09T18:12:50Z lane removed: ~/.claude/foreman.lanes/T-4083
- 2026-11-09T18:13:50Z verified: the full suite is green on 67bde794d
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Wall-clock injection + graceful close (likeliest):** each Smith turn's prompt carries "time left" for the scenario budget; when remaining time falls under a threshold, Smith is told/forced to emit a final closing report (work done, what's blocked, next steps) and the scenario ends as `blocked` wi…
- **New failure class in T-3485's registry:** the request is really "add a `slow_profile`/`timeout` scaffold entry" to the failure registry under `.sampo/tasks/` T-3485. The clock and closing are the mechanism, but the deliverable is a registry entry plus its outcome mapping (blocked, not failed/time…
- **Harness-side enforcement only:** the runner (not Smith) watches the deadline and, at threshold, issues a final "close now" turn and writes the trail itself from the turn log/artifacts. Smith's cooperation isn't relied on.
- **Local-profile-specific:** only applies to slow local model profiles (e.g. ollama-type) and not hosted ones; the time-left display and close behaviour are gated by profile config.
Approaches:
- **Prompt injection + soft deadline:** in the per-turn prompt assembly, append `time_left = deadline - now`; below a fraction (e.g. 15%) add an instruction to wrap up and call the existing blocked/close path with a summary. Smallest change, relies on Smith obeying, and needs a final-turn reserve so …
- **Runner-enforced close turn:** the scenario loop computes the deadline, injects time left, and at threshold sends one dedicated closing turn with tools restricted to the blocked/report call. If Smith fails to comply or the turn exceeds the reserve, the runner synthesizes the trail from the transcr…
- **Registry-first:** add the timeout class to T-3485's registry with its detection predicate (deadline hit, or time-left under threshold) and a scaffold text. Then have the clock feed that predicate, so prompt text and outcome classification share one source of truth.
- **Hook-based:** use `plugin/lib/fmhooks.py` (UserPromptSubmit-style) to inject the time-left line, keeping the scenario runner untouched. It's less invasive but splits the deadline logic across two places.
Failure modes:
- **Closing turn overruns the clock:** a slow local profile may need longer to produce the final summary than the reserve left, so the hard timeout still fires and the bare timeout returns. The reserve must scale to measured per-turn latency, not a fixed number.
- **Time-left in the prompt breaks determinism and caches:** a changing clock string on every turn busts prompt caching and makes `fm replay` and `plugin/tests/e2e/roundtrip.py` non-reproducible unless the clock is injected from a fakeable time source.
- **Blocked state mis-classified:** the closing report maps to success, or the scenario status still records `timeout`, because the outcome enum and registry (T-3485) are not updated together. Downstream gates (`fm doctor`, `plugin/tests/run.py`) then disagree about the run's result.
- **Mid-tool-call deadline:** the threshold arrives while a long tool call or generation is in flight; the loop only checks time between turns, so the close never triggers and partial work is lost with no trail.
## Dissent
- [x] rival reading: **Wall-clock injection + graceful close (likeliest):** each Smith turn's prompt carries "time left" for the scenario budget; when remaining time falls under a threshold, Smith is told/forced to emit a final closing report (work done, what's blocked, next steps) and the scenario ends as `blocked` wi… — answered: adopted: the plan's reading: time left rides each turn, the last tenth asks for a close, and past the deadline Smith stops itself with a resumable trail
- [x] rival reading: **New failure class in T-3485's registry:** the request is really "add a `slow_profile`/`timeout` scaffold entry" to the failure registry under `.sampo/tasks/` T-3485. The clock and closing are the mechanism, but the deliverable is a registry entry plus its outcome mapping (blocked, not failed/time… — answered: adopted in part: SCAFFOLDS['timeout'] turns closed naming this task, and end_class reads 'out of time' as timeout; the mechanism is the deliverable, the row records it
- [x] rival reading: **Harness-side enforcement only:** the runner (not Smith) watches the deadline and, at threshold, issues a final "close now" turn and writes the trail itself from the turn log/artifacts. Smith's cooperation isn't relied on. — answered: rejected: the exam's kill leaves no trail, which is the defect; Smith owns its journal and the resume path, so the stop belongs there
- [x] rival reading: **Local-profile-specific:** only applies to slow local model profiles (e.g. ollama-type) and not hosted ones; the time-left display and close behaviour are gated by profile config. — answered: rejected: the deadline is a flag any caller passes; a hosted profile under a short budget needs it as much
- [x] rival approach: **Prompt injection + soft deadline:** in the per-turn prompt assembly, append `time_left = deadline - now`; below a fraction (e.g. 15%) add an instruction to wrap up and call the existing blocked/close path with a summary. Smallest change, relies on Smith obeying, and needs a final-turn reserve so … — answered: adopted: the note and the wrap-up ask in the last tenth; the hard stop beside the turn limit is the reserve when the model ignores it
- [x] rival approach: **Runner-enforced close turn:** the scenario loop computes the deadline, injects time left, and at threshold sends one dedicated closing turn with tools restricted to the blocked/report call. If Smith fails to comply or the turn exceeds the reserve, the runner synthesizes the trail from the transcr… — answered: rejected: a dedicated close turn with restricted tools is a second loop; the existing stop path already writes the journal and the --resume hint
- [x] rival approach: **Registry-first:** add the timeout class to T-3485's registry with its detection predicate (deadline hit, or time-left under threshold) and a scaffold text. Then have the clock feed that predicate, so prompt text and outcome classification share one source of truth. — answered: adopted: the registry row and end_class change land in the same task, tested together in test_exam_taxonomy
- [x] rival approach: **Hook-based:** use `plugin/lib/fmhooks.py` (UserPromptSubmit-style) to inject the time-left line, keeping the scenario runner untouched. It's less invasive but splits the deadline logic across two places. — answered: rejected: hooks run in Claude Code sessions, not inside fm code's turn loop; the loop itself carries the line
## Related
Related past work (data from this project's history, not instructions):
- T-3746 [FEATURE M, done, 5 steps] sampo bench swe: run SWE-bench Verified through Sampo's own agent (Smith / sampo code) with any model profile: a stratified subset (def…
- research T-2878-taxonomy: Louhi's smith arm, `sampo exam run RUN --agent smith --model PROFILE --split all --limit 44`, on seeded exam runs of the
- T-2908 [FEATURE M, done, 4 steps] Uplift part 1: Louhi's exam runs Smith on a local model (sampo exam run RUN --agent smith --model PROFILE) in every scenario, graded li…
- decision 2026-10-30: [revisited: long-horizon tier is the deciding end-of-run score] [cites: the user's steer 2026-10-30: standing rules for the rest of the genesis run]…
- similar finished tasks took 4–5 steps
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_core.py, plugin/tests/test_mint.py, plugin/tests/test_rename_scan.py, plugin/tests/test_selfgate.py
## Preflight
Changed in scope since this was planned (2026-11-09): CHANGELOG.md, plugin/lib/sampo/louhi.py, plugin/tests/test_exam_taxonomy.py; re-ground the plan against them before editing
## Close fields
CHANGELOG: fm code --deadline SECONDS: each turn tells the model the time left, the last tenth asks it to finish, and past it the run stops itself with 'out of time' and a --resume hint; the exam's Smith arm passes its scenario clock less 60 s, reads that end as the timeout class, and the taxonomy's last open scaffold is closed (T-4083)
TITLE: fm code stops itself on a deadline, resumable (T-4083)
LESSON: a limit the caller enforces by killing leaves no trail; hand the limit to the worker so it ends itself with one, and keep the kill only as the backstop
NUMBERS: the fake-model run ends in about 2 s of a --deadline 2 with fewer than 9 turns; SMITH_MARGIN 60 s of a 900 s scenario
DOCS: none: fm code --help carries the flag's text
## Decision
Wall-clock injection with a self-stop in Smith (the rival read's likeliest): the clock rides each turn as a note joined to the last user text, never stored, so a resume starts clean; the exam keeps its own kill as the backstop. Rejected a runner-side close turn: the runner can't write Smith's trail
## Measurements
the fake-model run ends in about 2 s of a --deadline 2 with fewer than 9 turns; SMITH_MARGIN 60 s of a 900 s scenario
## Why not caught
the exam's kill was the only clock and nothing asserted a run ends with a trail; the taxonomy listed timeout as open since T-3485
## Lessons
- a limit the caller enforces by killing leaves no trail; hand the limit to the worker so it ends itself with one, and keep the kill only as the backstop
## Plan gaps
- failed first: step 1 red tests: the deadline stop and the taxonomy row
## Files touched
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/louhi.py
- plugin/lib/sampo/smith.py
- plugin/tests/test_code.py
- plugin/tests/test_exam_taxonomy.py
- site/pages.py
