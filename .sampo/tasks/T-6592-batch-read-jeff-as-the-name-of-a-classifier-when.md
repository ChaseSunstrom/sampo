---
id: T-6592
type: FEATURE
tier: M
status: blocked
priority: normal
scope: [plugin/lib/sampo/miss.py, plugin/lib/sampo/userwords.py, plugin/lib/sampo/jeffexport.py, plugin/tests/test_misses_catches.py, plugin/tests/test_jeff_export.py, plugin/tests/misses_golden.json]
depends_on: []
source: steer
created: 2026-11-26T01:49:21Z
updated: 2026-11-29T21:51:22Z
asked: derived
batch: [T-2881, T-3121, T-3601, T-3738, T-3865, T-4186, T-4434, T-4987]
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_misses_catches.py -q, python3 -m pytest plugin/tests/test_jeff_export.py -q, python3 -m pytest plugin/tests/test_userwords.py -q]
base: bb7eb764be5532f62c3f7cb2996be7ca3e2a1914
base_tree: f6b074118588cd2ad99a59a8847d48a904fdca0c
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-29T21:49:59Z
plan0_scope: [plugin/lib/sampo/miss.py, plugin/lib/sampo/userwords.py, plugin/lib/sampo/jeffexport.py, plugin/tests/test_misses_catches.py, plugin/tests/test_jeff_export.py, plugin/tests/misses_golden.json]
builder_model: haiku
paused_tree: f6b074118588cd2ad99a59a8847d48a904fdca0c
---
# Batch: Read "jeff" as the name of a classifier…; When the user points out a miss, a corr…; Capture the full output of e…
## Raw request
> T-2881: I meant jeff as the classifier or whatever, similar to jev, there might be other ones
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3121: also think about how to make yourself more self aware and capture things like that in the future so I don't need to point them out, and fo everything thing
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3601: why do you need to rerun tests to figure out which oine failed, why cant you just see it? again, why do I even need to say this
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3738: and maybe allow customizing/resizing in projects/globally too? etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3865: skills also need to be auto loaded by sampo itself, same with playbooks, if you weren't already thinking of that, I don't want to have to say something for skills to be used where needed, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-4186: like I want YOU to see all of the messages and responses and why I had to keep steering it and telling it to do things, and fix Sampo and what not to make it so I don't need to do that, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-4434: stop testing fable, there's no need for it
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-4987: why don't you limit all of the tests to 1 thread, so everything else is usable
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
Reading 1: do T-2881, T-3121, T-3601, T-3738, T-3865, T-4186, T-4434, T-4987 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6592. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-2881: Read "jeff" as the name of a classifier in Sampo, not a person, a typo, or an unrelated… works — verify with `pytest -q -k jeff_classifier`
- [ ] T-3121: When the user points out a miss, a correction, or a preference, generalize it into the… works — verify with `pytest -q -k generalize_correction`
- [ ] T-3601: Capture the full output of every test run the first time it runs (to a log file or by… works — verify with `pytest -q -k test_output_capture`
- [ ] T-3738: For any user-facing UI element or feature I build or change in Sampo (panels, views,… works — verify with `pytest -q -k ui_resize_customize`
- [ ] T-3865: Sampo must select and load relevant skills on its own, at the point of need, in every… works — verify with `pytest -q -k skill_autoload`
- [ ] T-4186: Treat every correction, redirect, or "do X" the user gives mid-session as evidence of a… works — verify with `pytest -q -k correction_evidence`
- [ ] T-4434: Stop running any tests, evals, benchmarks, smoke checks or verification passes against… works — verify with `pytest -q -k no_fable_tests`
- [ ] T-4987: Run every test suite in the project (unit, integration, e2e, doc tests, benchmarks that… works — verify with `pytest -q -k single_thread_suites`
## Non-goals
## Approach (options → choice → why)
1. use what exists: extend the existing pytest suite and the fm decide --check gate that records standing rules; fails if: the current test layout cannot hold the new cases without a refactor. 2. one plan read and one gate run for all eight members, each member writing its own failing -k test first; fails if: one member's tests change shared state that another member's tests depend on. 3. do less: close only T-2881 and T-4987 now and defer the other six; likely outcome: six tasks stay open and the user has to repeat the same steering. 4. one commit per member, each with its own review and gate run; likely outcome: eight reviews and eight gate runs, most of the cost this batch is meant to avoid. Choice 2 (70%): one plan read and one gate run serve all eight members at the lowest cost, and per-member -k tests keep each criterion checkable on its own, so the shared state risk in option 2 is the one to watch.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/selfaware.py, plugin/tests/test_userwords.py, plugin/tests/test_hooks.py, CHANGELOG.md, plugin/lib/sampo/hooks.py; past FIXes T-6359.
## Execution prompt
## Steps
1. [ ] T-2881: Read "jeff" as the name of a classifier in Sampo, not a person, a typo, or an unrelated…  <- CURRENT
2. [ ] T-3121: When the user points out a miss, a correction, or a preference, generalize it into the…
3. [ ] T-3601: Capture the full output of every test run the first time it runs (to a log file or by…
4. [ ] T-3738: For any user-facing UI element or feature I build or change in Sampo (panels, views,…
5. [ ] T-3865: Sampo must select and load relevant skills on its own, at the point of need, in every…
6. [ ] T-4186: Treat every correction, redirect, or "do X" the user gives mid-session as evidence of a…
7. [ ] T-4434: Stop running any tests, evals, benchmarks, smoke checks or verification passes against…
8. [ ] T-4987: Run every test suite in the project (unit, integration, e2e, doc tests, benchmarks that…
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:49:21Z created
- 2026-11-29T11:05:11Z planning pass: wrote approach, criteria from one model call
- 2026-11-29T11:05:17Z planning pass: scope plugin/lib/sampo/miss.py, plugin/lib/sampo/userwords.py, plugin/lib/sampo/jeffexport.py, plugin/tests/test_misses_catches.py, plugin/tests/test_jeff_export.py, plugin/tests/misses_golden.json
- 2026-11-29T21:49:56Z lane: ~/.claude/foreman.lanes/T-6592 on foreman/T-6592
- 2026-11-29T21:49:59Z focused
- 2026-11-29T21:49:59Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-29T21:51:11Z blocked: Not finishable in this lane as one batch. 0 of 8 steps started. The 8 member tests do not exist yet (checked: jeff_classifier, generalize_correction, test_output_capture, ui_resize_customize, skill_autoload, correction_evidence, no_fable_tests, single_thread_suites). The criteria's verify commands use python3 -m pytest, which is not installed here (/usr/bin/python3 has no pytest), so they cannot run as written. The tests run under unittest from plugin/tests (test_userwords 25 OK, test_misses_catches 23 OK, test_jeff_export OK at base bb7eb764be). Each member needs code outside this lane's six-file scope: T-2881 the classifier prompt in lib/sampo/selfaware.py local_ask; T-3865 skill and playbook autoload in hooks; T-3738 UI resize in mods/sampo-ui; T-4434 and T-4987 test and guard gates; T-3121 and T-4186 correction capture in selfaware. Recommend splitting into 8 FEATURE tasks, one per member, each with its own scope and a pytest-free verify.
- 2026-11-29T21:51:22Z lane removed: ~/.claude/foreman.lanes/T-6592
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6607 [FEATURE M, blocked, 8 steps] Batch: Build on what already exists. Before ma…; Treat the framework itself (its catalog…; After finishing a task, don'…
- T-6599 [FEATURE M, blocked, 8 steps] Batch: **Gate on small models first.** Before …; Treat the smaller local models as a sta…; Treat local-model evaluation…
- T-6634 [FEATURE M, planned, 8 steps] Batch: Now: list every blocked item in the Sam…; Before calling any piece of work done, …; Any rule, discipline or stan…
- decision 2026-11-27: [costly] Parked T-6598 at a one-way, ambiguous step: T-3708: Never disable a useful capability outright (`rm`, `mv`, `git clean`, `truncate`, `dd`,…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_export.py, plugin/tests/test_userwords.py
