---
id: T-5709
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/targets.py, plugin/lib/sampo/selfcheck.py, plugin/lib/sampo/cli.py, plugin/tests/test_targets.py]
depends_on: []
source: self
created: 2026-11-22T06:28:39Z
updated: 2026-11-22T12:02:05Z
rival_at: 2026-11-22T06:31:17Z
rival_split: true
builder_model: haiku
base: 91d6c91699e50cc4dc1a9b07e3f2feea4774b8a8
base_tree: 0ab6f6078ba0d104f4f3b22bacfc5291b4bbeabd
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-22T06:37:02Z
plan0_scope: [plugin/lib/sampo/targets.py, plugin/lib/sampo/selfcheck.py, plugin/lib/sampo/cli.py, plugin/tests/test_targets.py]
review_tree: 823ac35d618d
changes_asked: a07321bae7d2d9ad8
changes_asked_at: 2026-11-22T07:08:05Z
changes_asked_tree: 823ac35d618d
builder_returned: 2026-11-22T07:20:39Z
reviewed_tip: 0867441efd01861b278ee8d95eaf8764c6841106
accepted_at: 1795332157.3
lane_stop: merged 2026-11-22T08:00:22Z
verified: strong
unproven: [docs]
---
# Outcome targets: a regression files a task and leads Next
## Raw request
> Outcome targets: a regression files a task and leads Next
## Interpretation
Reading 1 (chosen): a data table of outcome targets (plugin/data/targets.json) with one bounded reader per target, evaluated by one selfcheck check and listed by a new `sampo targets` verb; a regressed target acts (captures a task with its numbers, once a day, through selfcheck.act) and sorts first in the Next line. It includes the usage run-out forecast (told only today, selfcheck.py:393) and a Sampo-versus-plain-Claude-Code cost target (the user's 2026-11-22 bar: beat it, not match it).
Reading 2 (ruled out): a long-lived monitor process (plugin/monitors/monitors.json style) that watches the numbers. Ruled out: one more process at rest against the CPU goal, and the Stop hook plus the night tick already run the checks (night.py:482).
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo targets prints each target with its actual, its target and ok|regressed: usage run-out vs reset, accept-to-merge minutes, builder rework rounds, tokens per landed change, Sampo overhead vs bare Claude Code, CPU — verify with `python3 plugin/tests/run.py test_targets`
- [x] a regressed target is a selfcheck Hit that acts (sampo capture --source discovered with the numbers, once a day per target) and sorts first in sampo next; usage run-out acts, not only tells — verify with `python3 plugin/tests/run.py test_targets -k regression`
- [x] each reader is one bounded read of one state file and costs under 50 ms on the real state (the Stop hook runs the checks) — verify with `python3 plugin/tests/run.py test_targets -k bounded`
## Non-goals
## Approach (options → choice → why)
1) One targets.py table + readers + one selfcheck check. fails if: a reader scans the ledger on every Stop (CACHE_S is 300 s, selfcheck.py:21, but the first Stop after it pays): each reader reads one small cached file (burn.json, a rolling summary the check writes) and is time-bounded in a test. 2) use what exists: add four more CHECKS functions, no registry. fails if: targets are code constants scattered across functions, so 'what is the target for tokens per landed change' has no one answer and sampo targets cannot list them. 3) do less: only usage_burn acts. fails if: accept-to-merge latency, rework rounds, tokens and cost-vs-bare keep regressing unseen (the user's 2026-11-22 steers). Choice 1 (78%): a data table is the one place a target is stated and changed; the checks and the verb read it; the capture action reuses act() backoff (3 a day, 30 min) so a regression cannot flood the inbox. Open: where the bare baseline number comes from (bench runs rows may be sparse): the reader reports 'no baseline' as unmeasured, never ok.
## Risks and rollback
Blast radius (sampo graph blast): co-changes docs/map/files-lib-4.md, plugin/lib/sampo/core.py, plugin/lib/sampo/train.py, MASTER.md, plugin/lib/sampo/lanes.py; past FIXes T-3707, T-4007, T-4015, T-4026, T-4075.
## Execution prompt
## Steps
1. [x] Test first (test_targets.py, a temp state with burn.json, ledger events, a bench row): each target ok and regressed, the capture action, the lead position, the time bound
2. [x] New plugin/lib/sampo/targets.py: TARGETS = rows {name, reader(p, now) -> (actual, text), target, unit, higher_is_worse}; targets kept in plugin/data/targets.json so a number is a data edit, with the user's 2026-11-22 goal as a row: Sampo cost per landed change at most half of plain Claude Code's (read from sampo bench runs' bare vs sampo rows, cost.py _human/_session_tokens as the token source)
3. [x] Readers: usage run-out from state/burn.json (selfcheck.usage_burn, selfcheck.py:393, cost.burn_findings cost.py:665); accept-to-merge from meta accepted_at (train.py:4404) to the lane_landed event (lanes.py:3704); rework rounds = changes_asked marks and finding events per landed lane (hooks.py:7608); tokens per landed change and context per reply from the ledger/transcripts as cost.py:686 reads them; CPU from cpu.goal_line (cpu.py:239)
4. [x] selfcheck.py: one check 'targets_regressed' added at its own CHECKS line (like selfcheck.py:607) returning Hit(text, action=['sampo','capture','--source','discovered', title], level=n) for the worst regression; make usage_burn (selfcheck.py:393) carry the same action; ensure it leads the line list (core.py:7946 reads selfcheck.lines) by sorting regressed targets first
5. [x] cli.py: 'targets' verb (print table, --json) registered like cpu; 'sampo status' gets one line when any target is regressed
## Resume here
<!-- auto -->
- 2026-11-22T07:17:34Z step 1/5: Test first (test_targets.py, a temp state with burn.json, ledger events, a bench row): each target ok and regressed, the capture action, the lead position, the time bound
- git: worktree-agent-aaceaf2e9071b4cb1; 4 uncommitted: plugin/lib/sampo/core.py, plugin/lib/sampo/selfcheck.py, plugin/lib/sampo/targets.py, plugin/tests/test_targets.py
- touched since last checkpoint: plugin/tests/test_targets.py, plugin/lib/sampo/targets.py, plugin/lib/sampo/selfcheck.py, plugin/lib/sampo/core.py
## Docs impact
none: MASTER.md and docs/map are leased and not yet touched.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_targets` → ✗ exit 1 · Ran 1 tests in 17.5s (2 jobs, 16 at a time; slowest: Capture 1s, loader._FailedTest 0s; cpu 7.5 s; waited 9 s of 18 s wall for a slot (51%), 13 s summed over jobs) / FAILED (1 classes: unittest.loader._FailedTest) [ran] [tree 59259875f41c] [world c30dcdb9a4] (2026-11-22T06:42:41Z)
- (ac 1) `python3 plugin/tests/run.py test_targets` → ✗ exit 1 · Ran 11 tests in 42.0s (2 jobs, 16 at a time; slowest: Targets 1s, Capture 1s; cpu 5.1 s; waited 35 s of 42 s wall for a slot (83%), 55 s summed over jobs) / FAILED (1 classes: test_targets.Targets) [ran] [tree 4d511342cc02] [world c30dcdb9a4] (2026-11-22T06:44:24Z)
- (ac 1) `python3 plugin/tests/run.py test_targets` → ✗ exit 1 · Ran 11 tests in 9.6s (2 jobs, 16 at a time; slowest: Targets 1s, Capture 1s; cpu 5.1 s) / FAILED (1 classes: test_targets.Targets) [ran] [tree 3f771ed5ada3] [world c30dcdb9a4] (2026-11-22T06:46:18Z)
- (step 2) `python3 plugin/tests/run.py test_targets -k refresh` → exit 0 · Ran 1 tests in 4.0s (1 jobs, 16 at a time; slowest: Targets 0s; cpu 1.1 s) / OK [ran] [tree ade7e5805460] [world c30dcdb9a4] (2026-11-22T06:46:47Z)
- (step 3) `python3 plugin/tests/run.py test_targets -k bounded` → exit 0 · Ran 1 tests in 4.3s (1 jobs, 16 at a time; slowest: Targets 0s; cpu 1.2 s) / OK [ran] [tree 7f58e899d987] [world c30dcdb9a4] (2026-11-22T06:47:23Z)
- (step 4) `python3 plugin/tests/run.py test_targets -k regression` → exit 0 · Ran 1 tests in 17.5s (1 jobs, 16 at a time; slowest: Targets 0s; cpu 1.2 s; waited 16 s of 18 s wall for a slot (91%), 16 s summed over jobs) / OK [ran] [tree 3576efb318cc] [world c30dcdb9a4] (2026-11-22T06:51:08Z)
- (step 4) `python3 plugin/tests/run.py test_targets -k regression` → exit 0 · Ran 4 tests in 1.5s (1 jobs, 16 at a time; slowest: Targets 0s; cpu 1.2 s) / OK [ran] [tree 7567cc0fb9ce] [world c30dcdb9a4] (2026-11-22T06:51:20Z)
- (step 5) `python3 plugin/tests/run.py test_targets` → exit 0 · Ran 11 tests in 16.6s (2 jobs, 16 at a time; slowest: Targets 1s, Capture 1s; cpu 9.0 s) / OK [ran] [tree 7567cc0fb9ce] [world c30dcdb9a4] (2026-11-22T06:51:43Z)
- (step 5) `python3 plugin/tests/run.py test_targets` → exit 0 · Ran 11 tests in 22.0s (2 jobs, 16 at a time; slowest: Targets 1s, Capture 1s; cpu 8.8 s; waited 12 s of 22 s wall for a slot (53%), 14 s summed over jobs) / OK [ran] [tree 92444a07bc1c] [world c30dcdb9a4] (2026-11-22T07:00:27Z)
- (ac 1) `python3 plugin/tests/run.py test_targets` → exit 0 · Ran 1 tests in 25.4s (1 jobs, 16 at a time; slowest: Capture 1s; cpu 4.2 s; waited 20 s of 25 s wall for a slot (79%), 20 s summed over jobs); 10 more green in the cache / OK [ran] [tree 92444a07bc1c] [world c30dcdb9a4] (2026-11-22T07:00:57Z)
- (ac 2) `python3 plugin/tests/run.py test_targets -k regression` → exit 0 · Ran 4 tests in 19.0s (1 jobs, 16 at a time; slowest: Targets 0s; cpu 1.2 s; waited 17 s of 19 s wall for a slot (91%), 17 s summed over jobs) / OK [ran] [tree 92444a07bc1c] [world c30dcdb9a4] (2026-11-22T07:01:20Z)
- (ac 3) `python3 plugin/tests/run.py test_targets -k bounded` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: Targets 0s; cpu 1.1 s) / OK [ran] [tree 92444a07bc1c] [world c30dcdb9a4] (2026-11-22T07:01:27Z)
- (step 5) `python3 plugin/tests/run.py test_targets` → exit 0 · Ran 11 tests in 31.7s (2 jobs, 16 at a time; slowest: Targets 1s, Capture 1s; cpu 8.9 s; waited 20 s of 32 s wall for a slot (63%), 40 s summed over jobs) / OK [ran] [tree 823ac35d618d] [world c30dcdb9a4] (2026-11-22T07:02:29Z)
- (ac 1) `python3 plugin/tests/run.py test_targets` → exit 0 · Ran 1 tests in 17.7s (1 jobs, 16 at a time; slowest: Capture 1s; cpu 4.3 s; waited 9 s of 18 s wall for a slot (48%), 9 s summed over jobs); 10 more green in the cache / OK [ran] [tree 823ac35d618d] [world c30dcdb9a4] (2026-11-22T07:02:50Z)
- (ac 2) `python3 plugin/tests/run.py test_targets -k regression` → exit 0 · Ran 4 tests in 13.6s (1 jobs, 16 at a time; slowest: Targets 0s; cpu 1.2 s; waited 11 s of 14 s wall for a slot (78%), 11 s summed over jobs) / OK [ran] [tree 823ac35d618d] [world c30dcdb9a4] (2026-11-22T07:03:10Z)
- (ac 3) `python3 plugin/tests/run.py test_targets -k bounded` → exit 0 · Ran 1 tests in 21.7s (1 jobs, 16 at a time; slowest: Targets 0s; cpu 1.1 s; waited 20 s of 22 s wall for a slot (93%), 20 s summed over jobs) / OK [ran] [tree 823ac35d618d] [world c30dcdb9a4] (2026-11-22T07:03:35Z)
- (ac 1) `python3 plugin/tests/run.py test_targets` → ✗ exit 1 · Ran 18 tests in 7.5s (2 jobs, 16 at a time; slowest: Targets 1s, Capture 1s; cpu 5.2 s) / FAILED (1 classes: test_targets.Targets) [ran] [tree 271bef76c5e7] [world c30dcdb9a4] (2026-11-22T07:15:48Z)
- (step 4) `python3 plugin/tests/run.py test_targets -k regression` → exit 0 · Ran 6 tests in 1.8s (1 jobs, 16 at a time; slowest: Targets 1s; cpu 1.3 s) / OK [ran] [tree 602087d04753] [world c30dcdb9a4] (2026-11-22T07:17:34Z)
- (step 5) `python3 plugin/tests/run.py test_targets` → exit 0 · Ran 18 tests in 13.7s (2 jobs, 16 at a time; slowest: Targets 1s, Capture 1s; cpu 9.6 s) / OK [ran] [tree 602087d04753] [world c30dcdb9a4] (2026-11-22T07:18:36Z)
- (ac 1) `python3 plugin/tests/run.py test_targets` → exit 0 · Ran 1 tests in 5.6s (1 jobs, 16 at a time; slowest: Capture 0s; cpu 4.6 s); 17 more green in the cache / OK [ran] [tree 602087d04753] [world c30dcdb9a4] (2026-11-22T07:18:46Z)
- (ac 2) `python3 plugin/tests/run.py test_targets -k regression` → exit 0 · Ran 6 tests in 1.6s (1 jobs, 16 at a time; slowest: Targets 0s; cpu 1.2 s) / OK [ran] [tree 602087d04753] [world c30dcdb9a4] (2026-11-22T07:18:49Z)
- (ac 3) `python3 plugin/tests/run.py test_targets -k bounded` → exit 0 · Ran 2 tests in 1.5s (1 jobs, 16 at a time; slowest: Targets 0s; cpu 1.1 s) / OK [ran] [tree 602087d04753] [world c30dcdb9a4] (2026-11-22T07:18:51Z)
- (step 5) `python3 plugin/tests/run.py test_targets` → exit 0 · Ran 18 tests in 11.5s (2 jobs, 16 at a time; slowest: Targets 1s, Capture 0s; cpu 9.7 s) / OK [ran] [tree abd970866a57] [world c30dcdb9a4] (2026-11-22T07:20:11Z)
- (audit intent) `re-read criteria vs 0867441ef` → sampo targets shows ok, regressed or unmeasured; a regression files once a day and leads sampo next [tree abd970866a57] (2026-11-22T07:22:32Z)
- (audit adversary) `a held lock and a repeat regression` → a held lock returns the old file; a per-target record under lock stops a refile for 24 h [tree abd970866a57] (2026-11-22T07:22:33Z)
- (audit edge) `provisional rows` → shown, never filed or leading [tree abd970866a57] (2026-11-22T07:22:34Z)
- (audit operator) `the leads` → come before the action text in sampo next [tree abd970866a57] (2026-11-22T07:22:34Z)
- (audit maintainer) `read targets.py and selfcheck.py` → accepts older than 14 days drop out of accept-to-merge; a failed spawn still uses the day's filing [tree abd970866a57] (2026-11-22T07:22:35Z)
- (ac 1) `python3 plugin/tests/run.py test_targets` → exit 0 · Ran 18 tests in 5.8s (2 jobs, 16 at a time; slowest: Targets 1s, Capture 0s; cpu 5.8 s) / OK [ran] [tree 1b959fd75d0d] [world c30dcdb9a4] (2026-11-22T12:01:23Z)
- (ac 2) `python3 plugin/tests/run.py test_targets -k regression` → exit 0 · Ran 6 tests in 1.0s (1 jobs, 16 at a time; slowest: Targets 0s; cpu 0.8 s) / OK [ran] [tree 1b959fd75d0d] [world c30dcdb9a4] (2026-11-22T12:01:23Z)
- (ac 3) `python3 plugin/tests/run.py test_targets -k bounded` → exit 0 · Ran 2 tests in 0.9s (1 jobs, 16 at a time; slowest: Targets 0s; cpu 0.7 s) / OK [ran] [tree 1b959fd75d0d] [world c30dcdb9a4] (2026-11-22T12:01:23Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0867441ef)` → as recorded before the merge, after lane tip 0867441ef [tree 1b959fd75d0d] (2026-11-22T12:01:23Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0867441ef)` → as recorded before the merge, after lane tip 0867441ef [tree 1b959fd75d0d] (2026-11-22T12:01:23Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0867441ef)` → as recorded before the merge, after lane tip 0867441ef [tree 1b959fd75d0d] (2026-11-22T12:01:23Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0867441ef)` → as recorded before the merge, after lane tip 0867441ef [tree 1b959fd75d0d] (2026-11-22T12:01:23Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 0867441ef)` → as recorded before the merge, after lane tip 0867441ef [tree 1b959fd75d0d] (2026-11-22T12:01:23Z)
## Log
- 2026-11-22T06:28:39Z created
- 2026-11-22T06:32:05Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5709.builder.md
- 2026-11-22T06:37:02Z focused
- 2026-11-22T06:37:02Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-22T06:47:31Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T07:04:03Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T07:20:39Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T08:00:22Z merged worktree-agent-aaceaf2e9071b4cb1 in merge train
- 2026-11-22T12:00:58Z scope: widened by the lane diff reviewed and merged at tip 0867441ef (land)
- 2026-11-22T12:01:34Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T12:01:53Z done
- 2026-11-22T12:01:53Z land: close commit pending
- 2026-11-22T12:02:04Z committed 9b128004a (1 file)
- 2026-11-22T12:02:05Z land: close committed
- 2026-11-22T12:02:05Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aaceaf2e9071b4cb1
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: when a regression is detected (a gate such as `fm replay`, `plugin/tests/bench_hooks.py`, or `plugin/tests/run.py` fails or worsens versus baseline), the system automatically creates a task under `.sampo/tasks/`, and that task is ranked first in the "Next" list that `fm`/`sampo` shows (l…
- The outcome is a verification target, not a feature: an e2e check (cf. `plugin/tests/e2e/roundtrip.py`) injects a regression and asserts a task exists and is top of Next. The auto-filing may already exist and only the ranking is missing.
- "Regression" means a perf regression only (`bench_hooks.py --runs 20` exceeding a threshold), with filing wired there rather than in a general gate runner.
- "Next" refers to UI surfaces (`mods/sampo-ui`, `plugin/templates/web/index.html`) rather than the CLI, so ordering must be consistent across both.
Approaches:
- Add a regression-filing hook in the gate runner path (`fmhooks.py` or `fm doctor`/`fm replay`): on failure, write a task file into `.sampo/tasks/` with a `kind: regression` marker and a dedup key (gate name plus failing test id), so reruns update rather than duplicate.
- Modify the Next ranking function in `plugin/lib/sampo/cli.py` (or wherever it sorts) to give `kind: regression` tasks a top-priority tier above existing priority/age ordering. Keep it a single shared function so CLI and UI read the same order.
- Test-first: add a `plugin/tests/test_*.py` using a fixture repo (`plugin/tests/fixtures/instruments/repo/app.py`) that breaks a behaviour, runs the gate, then asserts the task exists and `Next` output's first entry is it; extend `roundtrip.py` for the e2e path.
- Smallest option: audit first. Trace how Next is computed and whether any gate already files tasks, then patch only the missing half.
Failure modes:
- Duplicate tasks: each gate run files a new task because there's no dedup key, so Next is flooded with copies of one regression and buries other work.
- Regression tasks pinned above everything never leave Next after being fixed, because nothing auto-closes or archives them (`.sampo/archive/`) when the gate goes green again.
- Flaky gates (`bench_hooks.py` timing noise) file spurious regression tasks and take the top slot; with no threshold or baseline comparison the signal is untrustworthy.
- CLI and UI (`mods/sampo-ui`, `plugin/templates/web/index.html`) compute ordering separately, so the task leads `fm next` but not the UI, or the filing path writes a task format that `workflowlint.py` or the task loader rejects.
## Dissent
- [x] rival reading: Likeliest: when a regression is detected (a gate such as `fm replay`, `plugin/tests/bench_hooks.py`, or `plugin/tests/run.py` fails or worsens versus baseline), the system automatically creates a task under `.sampo/tasks/`, and that task is ranked first in the "Next" list that `fm`/`sampo` shows (l… — answered: adopted: same shape: a regressed target files a task and tops Next; the readers are the six targets, not test gates
- [x] rival reading: The outcome is a verification target, not a feature: an e2e check (cf. `plugin/tests/e2e/roundtrip.py`) injects a regression and asserts a task exists and is top of Next. The auto-filing may already exist and only the ranking is missing. — answered: adopted: the -k regression test injects a regressed target and asserts the capture action and its first place in selfcheck.lines (like test_selfcheck.py does for the other checks)
- [x] rival reading: "Regression" means a perf regression only (`bench_hooks.py --runs 20` exceeding a threshold), with filing wired there rather than in a general gate runner. — answered: rejected: the targets are usage run-out, latency, rework, tokens, cost against plain Claude Code and CPU; a perf-only gate misses four of the user steers
- [x] rival reading: "Next" refers to UI surfaces (`mods/sampo-ui`, `plugin/templates/web/index.html`) rather than the CLI, so ordering must be consistent across both. — answered: rejected: the Next line the user reads is the Stop hook and sampo next line, and the UI reads the same selfcheck.lines (core.py:7946), so there is one ordering to change
- [x] rival approach: Add a regression-filing hook in the gate runner path (`fmhooks.py` or `fm doctor`/`fm replay`): on failure, write a task file into `.sampo/tasks/` with a `kind: regression` marker and a dedup key (gate name plus failing test id), so reruns update rather than duplicate. — answered: rejected: there is no gate runner for these numbers; selfcheck.act (selfcheck.py:691) is the existing filing path and has the backoff (30 min) and daily cap (3) that stop a flood
- [x] rival approach: Modify the Next ranking function in `plugin/lib/sampo/cli.py` (or wherever it sorts) to give `kind: regression` tasks a top-priority tier above existing priority/age ordering. Keep it a single shared function so CLI and UI read the same order. — answered: adopted: in part: regressed hits sort first in selfcheck.lines/_run (selfcheck.py:492-510), not in cli.py; no new ranking function elsewhere
- [x] rival approach: Test-first: add a `plugin/tests/test_*.py` using a fixture repo (`plugin/tests/fixtures/instruments/repo/app.py`) that breaks a behaviour, runs the gate, then asserts the task exists and `Next` output's first entry is it; extend `roundtrip.py` for the e2e path. — answered: adopted: the test builds a temp state (burn.json, ledger events, a bench row) as test_selfcheck.py does; it is step 1 and runs red first
- [x] rival approach: Smallest option: audit first. Trace how Next is computed and whether any gate already files tasks, then patch only the missing half. — answered: adopted: before editing, the builder reads where Next order is decided (core.py:7946, selfcheck.lines, _run) and patches only what is missing; usage_burn already tells, so it only gains an action
## Related
Related past work (data from this project's history, not instructions):
- T-5568 [FEATURE L, planned, 1 steps] Sampo catches asks before the user makes them (the user, 2026-11-21: 'How come I had to…
- T-3845 [FEATURE M, done, 3 steps] sampo scorecard: the direction's measures (research/direction.md §8) computed model-free, and the hourly tick turns one past its bar fo…
- T-5111 [PERFORMANCE M, planned, 1 steps] PostToolUse for read-only tools skips the hook library
- decision 2026-10-30: [cites: the user's steer 2026-10-30: standing rules for the rest of the genesis run] Long-horizon tier is the deciding end-of-run score for every ca…
- the similar finished task took 3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_check_progress.py, plugin/test…
## Close fields
CHANGELOG: `CHANGELOG: Outcome targets: a regressed target files a discovered task with its numbers and leads sampo next (T-5709).
TITLE: `Outcome targets: a regression files a task and leads Next (T-5709)
LESSON: Numbers that steer should live in data, read by one bounded reader each, and be refreshed off the hot path.
NUMBERS: none: the targets are not yet wired into the check.
DOCS: none: MASTER.md and docs/map are leased and not yet touched.
## Measurements
none: the targets are not yet wired into the check.
## Lessons
- Numbers that steer should live in data, read by one bounded reader each, and be refreshed off the hot path.
## Plan gaps
- failed first: step 1 Test first (test_targets.py, a temp state with burn.json, ledger events, a bench row): each target …
## Files touched
- plugin/tests/test_targets.py
- plugin/data/targets.json
- plugin/lib/sampo/targets.py
- ANDON.md
- plugin/lib/sampo/selfcheck.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/cli.py
- plugin/lib/fmtargets.py
- MASTER.md
- docs/map/files-lib-5.md
- plugin/lib/sampo/core.py
