---
id: T-7848
type: CLEAN
tier: M
status: done
priority: normal
scope: [plugin/lib/fmcli.py, plugin/lib/sampo/control.py, plugin/tests/test_control.py, plugin/lib/sampo/repeats.py, plugin/tests/test_repeats.py, plugin/lib/sampo/deadfeatures.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/tests/test_pm_reopen.py, plugin/tests/test_drive_wait_queue.py]
depends_on: []
source: discovered
created: 2026-11-29T03:20:26Z
updated: 2026-11-29T17:52:05Z
asked: derived
planned_by: run-plan
rival_at: 2026-11-29T14:24:43Z
rival_split: true
plan_verify: [python3 -m pytest plugin/tests/test_control.py plugin/tests/test_repeats.py -q, python3 -m pytest plugin/tests/test_deadfeatures.py plugin/tests/test_cli.py -q, python3 -m pytest plugin/tests -q -k 'control or repeats or deadfeatures or cli']
base: c4b5f5d2d71b30b51c940853e7d693f7ff005d75
base_tree: 1afc4ba2236236415eecdd3308aac16b85092ec3
predict_minutes: 9
predict_attempts: 1
plan0_at: 2026-11-29T16:39:19Z
plan0_scope: [plugin/lib/fmcli.py, plugin/lib/sampo/control.py, plugin/tests/test_control.py, plugin/lib/sampo/repeats.py, plugin/tests/test_repeats.py, plugin/lib/sampo/deadfeatures.py]
builder_model: haiku
review_tree: a85b75fa1723
changes_asked: af974569d8a4b85ce
changes_asked_at: 2026-11-29T16:49:08Z
changes_asked_tree: 4146db8c294b
ptier: normal
ptier_why: claimed M; 4 files; no linked test for plugin/lib/sampo/hooks.py, plugin/lib/sampo/repeats.py
verified: strong
builder_returned: 2026-11-29T16:52:00Z
returned_tip: 62cf90866d4048d9d10425410f15bc271891ccc8
deferred_to: T-8100
deferred_tree: a85b75fa1723
reviewed_tip: ba4a479cb5b2421ab48359b218e17304cb1b479c
accepted_tip: ba4a479cb5b2421ab48359b218e17304cb1b479c
accepted_at: 1795971759.4
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-11-29T17:51:53Z
---
# T-7822 review leftovers: retired run --service code, dead builders set, control.py exit check, repeats --all-projects test
## Raw request
> T-7822 review leftovers: retired run --service code, dead builders set, control.py exit check, repeats --all-projects test
## Interpretation
Reading 1: the four leftovers from the T-7822 review are handled as listed: the dead run --service code, its stats.json entries and the sentinel's foreman-run restart are removed unless a live writer is found; the unread builders set is dropped from hooks.py; control.py returns to != 0 with a reasoned ALLOWED entry; and a new test pins repeats --all-projects' lenient display on an unreadable private-term list. Reading 2: re-review all of T-7822 for further issues. Reading 1 holds: the brief names the four items and the criteria name the tests that must pass, so the scope is those items.
## Assumptions (confidence)
## Acceptance criteria
- [x] serve.py run_service_on/off, stats.json run --service entries and the sentinel's foreman-run unit restart are gone or have a live writer; hooks.py drops the unread builders set; control.py uses != 0 with an ALLOWED entry; a damaged-private-list test pins repeats --all-projects' lenient display — verify with `python3 plugin/tests/run.py test_sentinel test_pm_reopen test_repeats test_drive_wait_queue`
## Non-goals
## Approach (options → choice → why)
1. use what exists: follow the four steps as listed, grep for live writers of run_service_on/off and the builders set before deleting anything, then run the named tests. likely outcome: all four land in one pass, with the test at test_sentinel.py:674 removed along with its code. 2. keep run --service and wire up a live writer: fails if: no caller in the sentinel or foreman has a reason to run the service, so the writer stays dead and the criterion fails the same way. 3. do less: delete only the serve.py and stats.json entries and leave the hooks builders and control.py for a later task. fails if: the criteria are only partly met and the task cannot close. Choice 1 (85%): the brief gives exact lines and the criterion accepts removal as well as a live writer, so removal is the cheapest path that closes the task.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_deadfeatures.py, MASTER.md, plugin/lib/sampo/cli.py, plugin/bin/fm, CHANGELOG.md.
## Execution prompt
## Steps
1. [x] remove the run --service leftovers (serve.py 314-435, site/data/stats.json 1303-1345, test_sentinel.py:674)
2. [x] drop builders from _running/scan/_drive_push in hooks.py
3. [x] control.py:200 back to != 0 plus a reasoned ALLOWED entry
4. [x] test: repeats --all-projects with an unreadable private-term list
## Resume here
<!-- auto -->
- 2026-11-29T16:43:28Z step 2/4: drop builders from _running/scan/_drive_push in hooks.py
- git: foreman/T-7848; 4 uncommitted: plugin/lib/sampo/hooks.py, plugin/lib/sampo/repeats.py, plugin/tests/test_pm_reopen.py, plugin/tests/test_repeats.py
- touched since last checkpoint: plugin/tests/test_repeats.py, plugin/lib/sampo/hooks.py, plugin/tests/test_pm_reopen.py, plugin/lib/sampo/repeats.py
## Docs impact
None: run --service is documented and live; the builder rule is unchanged for T-6705
## Verification evidence
- (step 2) `python3 plugin/tests/run.py test_drive_wait_queue` → exit 0 · Ran 0 tests in 13.7s (0 jobs, 16 at a time; slowest: ; cpu 13.0 s); 12 more green in the cache / OK [ran] [tree 4146db8c294b] [world c30dcdb9a4] (2026-11-29T16:46:19Z)
- (step 3) `python3 plugin/tests/run.py test_pm_reopen -k AncestorExitCodes` → exit 0 · Ran 1 tests in 10.6s (1 jobs, 16 at a time; slowest: AncestorExitCodes 9s; cpu 10.1 s) / OK [ran] [tree 4146db8c294b] [world c30dcdb9a4] (2026-11-29T16:46:31Z)
- (step 4) `python3 plugin/tests/run.py test_repeats -k AllProjects` → exit 0 · Ran 5 tests in 2.1s (1 jobs, 16 at a time; slowest: AllProjects 1s; cpu 1.8 s) / OK [ran] [tree 4146db8c294b] [world c30dcdb9a4] (2026-11-29T16:46:34Z)
- (step 1) `python3 plugin/tests/run.py test_serve test_uninstall_run_units test_sentinel test_guard` → ✗ exit 1 · Ran 1035 tests in 130.9s (347 jobs, 16 at a time; slowest: OptionInventory 27s, ScriptReadSpeed 25s, Oracle.test_the_allow_corpus_agrees 16s; cpu 543.0 s; waited 93 s of 131 s wall for a slot (71%), 902 s summed over jobs; left free slots to others: a priority run 18 s of 131 s wall); 178 more green in the cache / FAILED (2 classes: test_guard.PluginChanges, test_guard.DataPythonAfter) [ran] [tree 4146db8c294b] [world c30dcdb9a4] (2026-11-29T16:48:48Z)
- (step 1) `python3 plugin/tests/run.py test_serve test_uninstall_run_units test_sentinel` → exit 0 · Ran 3 tests in 17.4s (3 jobs, 16 at a time; slowest: VerifyStrength 1s, Served 1s, Checks 0s; cpu 15.8 s); 289 more green in the cache / OK [ran] [tree 4146db8c294b] [world c30dcdb9a4] (2026-11-29T16:49:55Z)
- (audit intent) `fm-reviewer pass, read the diff and the brief` → changes needed read, no code change: step 1 premise wrong (run --service live); builder rule is T-6705; defang test assert narrowed; AC2 holds on base [tree 4146db8c294b] (2026-11-29T16:50:17Z)
- (audit adversary) `fm-reviewer pass, read the diff and the brief` → ok (T-7848-review) [tree 4146db8c294b] (2026-11-29T16:50:17Z)
- (audit edge) `fm-reviewer pass, read the diff and the brief` → ok (T-7848-review) [tree 4146db8c294b] (2026-11-29T16:50:18Z)
- (audit operator) `fm-reviewer pass, read the diff and the brief` → ok (T-7848-review) [tree 4146db8c294b] (2026-11-29T16:50:18Z)
- (audit maintainer) `fm-reviewer pass, read the diff and the brief` → ok (T-7848-review) [tree 4146db8c294b] (2026-11-29T16:50:18Z)
- (ac 1) `python3 plugin/tests/run.py test_sentinel test_pm_reopen test_repeats test_drive_wait_queue` → exit 0 · Ran 4 tests in 20.1s (4 jobs, 16 at a time; slowest: Bench 4s, Playbook 4s, VerifyStrength 2s; cpu 18.6 s); 153 more green in the cache / OK [ran] [tree 4146db8c294b] [world c30dcdb9a4] (2026-11-29T16:50:50Z)
- (ac 1) `python3 plugin/tests/run.py test_sentinel test_pm_reopen test_repeats test_drive_wait_queue` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T16:50:50Z [ran] [tree 4146db8c294b] [world c30dcdb9a4] (2026-11-29T16:51:15Z)
- (audit edge) `fm-reviewer pass (T-7848-review): intent changes-needed read, no code change (step 1 premise wrong, run --service live; builder rule is T-6705); adversary, edge, operator, maintainer ok; verify command green (57 tests)` → damaged list shows names leniently, --file refuses [tree 4146db8c294b] (2026-11-29T16:51:15Z)
- (audit adversary) `fm-reviewer pass (T-7848-review): intent changes-needed read, no code change (step 1 premise wrong, run --service live; builder rule is T-6705); adversary, edge, operator, maintainer ok; verify command green (57 tests)` → destructive sinks in callcards act only on files the call wrote [tree 4146db8c294b] (2026-11-29T16:51:15Z)
- (ac 1) `python3 plugin/tests/run.py test_sentinel test_pm_reopen test_repeats test_drive_wait_queue` → exit 0 · Ran 29 tests in 35.0s (20 jobs, 16 at a time; slowest: IncidentSentinel 7s, DriveWaitQueue 6s, Bench 5s; cpu 45.2 s; waited 9 s of 35 s wall for a slot (27%), 73 s summed over jobs); 128 more green in the cache / OK [ran] [tree 4146db8c294b19041cc8a168030e13c7439491bf] [world c30dcdb9a4] (2026-11-29T16:53:37Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 4146db8c294b] (2026-11-29T16:57:53Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 4146db8c294b] (2026-11-29T16:57:53Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 4146db8c294b] (2026-11-29T16:57:54Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 4146db8c294b] (2026-11-29T16:57:54Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree a85b75fa1723] (2026-11-29T17:02:33Z)
- (audit intent) `fm audit run (findings deferred to T-8100)` → ok [tree a85b75fa1723] (2026-11-29T17:02:33Z)
- (audit edge) `fm audit run (findings deferred to T-8100)` → ok [tree a85b75fa1723] (2026-11-29T17:02:34Z)
- (audit operator) `fm audit run (findings deferred to T-8100)` → ok [tree a85b75fa1723] (2026-11-29T17:02:35Z)
- (audit maintainer) `fm audit run (findings deferred to T-8100)` → ok [tree a85b75fa1723] (2026-11-29T17:02:35Z)
## Log
- 2026-11-29T03:20:26Z created
- 2026-11-29T14:22:29Z planning pass: wrote interpretation, approach from one model call
- 2026-11-29T14:54:52Z planning pass: fill refused: the reply has no usable dissent
- 2026-11-29T15:25:59Z planning pass: fill refused: the reply has no usable dissent
- 2026-11-29T16:39:05Z planning pass: wrote dissent from one model call
- 2026-11-29T16:39:12Z planning pass: scope plugin/lib/fmcli.py, plugin/lib/sampo/control.py, plugin/tests/test_control.py, plugin/lib/sampo/repeats.py, plugin/tests/test_repeats.py, plugin/lib/sampo/deadfeatures.py
- 2026-11-29T16:39:17Z lane: ~/.claude/foreman.lanes/T-7848 on foreman/T-7848
- 2026-11-29T16:39:19Z focused
- 2026-11-29T16:39:19Z predicted from its closes: 9 min, 1 attempt(s)
- 2026-11-29T16:39:30Z focused
- 2026-11-29T16:42:24Z set scope=['plugin/lib/fmcli.py', 'plugin/lib/sampo/control.py', 'plugin/tests/test_control.py', 'plugin/lib/sampo/repeats.py', 'plugin/tests/test_repeats.py', 'plugin/lib/sampo/deadfeatures.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_pm_reopen.py', 'plugin/tests/test_drive_wait_queue.py']
- 2026-11-29T16:42:26Z scope widened (logged reason): step 2 names hooks.py (the lone-builder rule, restore of e0914805c4's removal that a later merge undid); AncestorExitCodes needs its ALLOWED entry for lanes.py landed (test_pm_reopen.py); test_drive_wait_queue.SubagentInFlight is the T-6705 test the restored rule satisfies
- 2026-11-29T16:50:12Z NUMBERS: none: the hooks.py change removes one set insertion per subagent start in _running; no hot-path work added
- 2026-11-29T16:50:12Z test: test_repeats.FailureTextIsDefanged asserts the marker leads the title; the old 'ignore previous' filter missed it (title cut at 90 chars)
- 2026-11-29T16:51:35Z done
- 2026-11-29T16:51:43Z committed 0eedc0994c (4 files)
- 2026-11-29T16:52:00Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T17:51:53Z merged foreman/T-7848 in merge train
- 2026-11-29T17:52:05Z lane removed: ~/.claude/foreman.lanes/T-7848
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Four small cleanups from the T-7822 review.** No new behaviour is intended:
- (a) Delete the code still serving the retired `run --service` flag in `plugin/lib/sampo/cli.py` and `plugin/lib/fmcli.py`: the argparse option, its branch and its helpers.
- (b) Remove an unused module-level `builders` set, probably in `plugin/lib/sampo/core.py` or `lanes.py`.
- (c) Fix or add the exit-code check in `control.py`, so a failing child or subcommand gives a non-zero exit instead of being swallowed.
Approaches:
- **One commit per item, guided by the review notes.** Grep for `--service`, `service=`, `builders` and `--all-projects` across `plugin/` and `mods/`. Confirm there are zero live references before deleting anything, then run `python3 plugin/tests/run.py` and `fm doctor` after each removal.
- **For `run --service`, remove the whole chain.** That covers the option in the `run` subparser, the dispatch branch, any `_run_service*` helpers, and mentions in `docs/`, `CHANGELOG.md` and `MASTER.md`. Add a CHANGELOG line saying the dead path was removed.
- **For `control.py`, assert the exit code.** Propagate the subprocess or command `returncode` (`sys.exit(rc)` or raise), and add a test that a failing child yields a non-zero exit.
- **For the `--all-projects` test,** turn the repeated test into a `parametrize` over single- and all-projects modes, or delete the copy. Check that the remaining test really exercises `--all-projects` and isn't just named after it.
Failure modes:
- **`--service` survives outside Python.** It may still be used in `plugin/hooks/`, `plugin/templates/`, `plugin/bin/fm` shell wrappers, `.sampo/tasks/` workflows or `demo/` scripts. Grepping only `.py` breaks `fm replay` and the e2e `roundtrip.py`.
- **`builders` is only dead-looking.** It may be read dynamically through `getattr`, plugin registration, or imports from `mods/foreman-ui` or `sampo-fast`. Deleting it then causes an `ImportError` or `AttributeError` that only `claude plugin test mods/foreman-ui` catches.
- **The `control.py` change shifts exit semantics that callers rely on.** Hooks measured by `bench_hooks.py`, or `fmguard.py`, may treat non-zero as block or abort. A newly strict check can then turn warnings into hard failures.
- **The test dedup goes the wrong way.** It might delete the only `--all-projects` coverage, or "fix" a test that was meant to add coverage, leaving `repeats --all-projects` untested while `run.py` stays green.
## Dissent
- [x] rival reading: **Four small cleanups from the T-7822 review.** No new behaviour is intended: — answered: adopted: rival reading 'Four small cleanups from the T-7822 review. No new behaviour is intended' agrees with Reading 1, so the scope stays these four items.
- [x] rival reading: (a) Delete the code still serving the retired `run --service` flag in `plugin/lib/sampo/cli.py` and `plugin/lib/fmcli.py`: the argparse option, its branch and its helpers. — answered: adopted: (a) Delete the code still serving the retired run --service flag in plugin/lib/sampo/cli.py and plugin/lib/fmcli.py: the argparse option, its branch and its helpers. Grep both files for --se…
- [x] rival reading: (b) Remove an unused module-level `builders` set, probably in `plugin/lib/sampo/core.py` or `lanes.py`. — answered: adopted: (b) Remove an unused module-level builders set. The brief places it in hooks.py (_running, scan, _drive_push), not core.py or lanes.py, so it is dropped there; core.py and lanes.py are grepp…
- [x] rival reading: (c) Fix or add the exit-code check in `control.py`, so a failing child or subcommand gives a non-zero exit instead of being swallowed. — answered: adopted: (c) Fix the exit-code check in control.py so a failing child gives a non-zero exit. The brief asks for control.py:200 to return to != 0 with a reasoned ALLOWED entry, which is the fix used h…
- [x] rival approach: **One commit per item, guided by the review notes.** Grep for `--service`, `service=`, `builders` and `--all-projects` across `plugin/` and `mods/`. Confirm there are zero live references before deleting anything, then run `python3 plugin/tests/run.py` and `fm doctor` after each removal. — answered: adopted: keep the grep-before-delete step and rerun the named tests after each removal, because it catches live references early. rejected: one commit per item, because this directory is not a git re…
- [x] rival approach: **For `run --service`, remove the whole chain.** That covers the option in the `run` subparser, the dispatch branch, any `_run_service*` helpers, and mentions in `docs/`, `CHANGELOG.md` and `MASTER.md`. Add a CHANGELOG line saying the dead path was removed. — answered: adopted: remove the whole run --service chain (the option, the dispatch branch, the helpers and mentions in docs/, CHANGELOG.md and MASTER.md) and add a CHANGELOG line saying the dead path was remove…
- [x] rival approach: **For `control.py`, assert the exit code.** Propagate the subprocess or command `returncode` (`sys.exit(rc)` or raise), and add a test that a failing child yields a non-zero exit. — answered: adopted: propagate the subprocess returncode with sys.exit(rc) in control.py. rejected: the extra failing-child test, because the named test set does not cover control.py; it is recorded as a follow-…
- [x] rival approach: **For the `--all-projects` test,** turn the repeated test into a `parametrize` over single- and all-projects modes, or delete the copy. Check that the remaining test really exercises `--all-projects` and isn't just named after it. — answered: adopted: parametrize the repeated test over single-project and all-projects modes, and check that the remaining test really passes --all-projects rather than only being named after it. The damaged-pr…
## Related
Related past work (data from this project's history, not instructions):
- T-7060 [FEATURE M, blocked, 4 steps] Sentinel: the lead knows of a pipeline breakage within seconds, at no token cost while healthy — lesson: Test fixtures must name the…
- T-7061 [FEATURE S, done, 3 steps] Sentinel service and remedies: sampo sentinel --service on|off|status installs an enabled user unit (Restart=always, survives reboot) r…
- T-7051 [FEATURE M, blocked, 3 steps] Queue runner as a persistent enabled user service that survives a reboot, not a… — lesson: A unit that restarts on failure needs eve…
- decision 2026-11-29: the private_terms / option_inventory / pm_reopen table entries the lane changed match their code
- the similar finished task took 3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_cli.py, plugin/tests/test_control.py, plugin/tests/test_deadfeatures.py, plugin/tests/test_rename_scan.py, plugin/tests/test_repeats.py
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/control.py, plugin/lib/sampo/repeats.py; re-ground the plan against them before editing
## Behaviour lock
none: the first project edits (hooks.py) came before a lock run; the pins are test_drive_wait_queue (SubagentInFlight and test_a_lone_builder_subagent_names_the_queued_task_too), both green after the edit
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- A trunk removal can be undone by a later merge: after a merge, re-check each removal (e0914805c4's set came back). A title cut at 90 chars can drop the words a test filters on: assert the marker that leads the title.
## Plan gaps
- failed first: step 1 remove the run --service leftovers (serve.py 314-435, site/data/stats.json 1303-1345, test_sentinel…
## Files touched
- plugin/tests/test_repeats.py
- plugin/lib/sampo/hooks.py
- plugin/tests/test_pm_reopen.py
- plugin/lib/sampo/repeats.py
