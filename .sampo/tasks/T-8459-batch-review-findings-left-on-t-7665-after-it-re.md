---
id: T-8459
type: FIX
tier: M
status: blocked
priority: urgent
scope: [.github/workflows/test.yml, .sampo/README.md, CHANGELOG.md, MASTER.md, plugin/lib/fmguard.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/friction.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/release.py, plugin/lib/sampo/second.py, plugin/lib/sampo/serve.py, plugin/lib/sampo/train.py, plugin/tests/test_audit.py, plugin/tests/test_cli_speed.py, plugin/tests/test_friction.py, plugin/tests/test_guard.py, plugin/tests/test_help.py, plugin/tests/test_land_back_to_back.py, plugin/tests/test_lanes.py, plugin/tests/test_postmerge.py, plugin/tests/test_receipt_yield.py, plugin/tests/test_sampo.py, plugin/tests/test_serve.py, plugin/tests/test_train.py, plugin/tests/test_verify_check.py]
depends_on: [T-8214]
source: discovered
created: 2026-11-29T23:28:38Z
updated: 2026-12-03T07:40:12Z
asked: derived
batch: [T-8180, T-8181, T-8216, T-8234, T-8235, T-8238, T-8265]
inferred_deps: [T-7665, T-8232]
rival_at: 2026-12-02T08:44:18Z
rival_split: true
builder_model: haiku
base: d566f9daa953220c3c6026600e0f988f21b8ca41
base_tree: 92d9ea0cbe9dc9d3e87b481af7d8dec124c30a78
predict_minutes: 48
predict_attempts: 1
plan0_at: 2026-12-02T09:06:02Z
plan0_scope: [.github/workflows/test.yml, .sampo/README.md, CHANGELOG.md, MASTER.md, plugin/lib/fmguard.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/friction.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/release.py, plugin/lib/sampo/second.py, plugin/lib/sampo/serve.py, plugin/lib/sampo/train.py, plugin/tests/test_audit.py, plugin/tests/test_cli_speed.py, plugin/tests/test_friction.py, plugin/tests/test_guard.py, plugin/tests/test_help.py, plugin/tests/test_land_back_to_back.py, plugin/tests/test_lanes.py, plugin/tests/test_postmerge.py, plugin/tests/test_receipt_yield.py, plugin/tests/test_sampo.py, plugin/tests/test_serve.py, plugin/tests/test_train.py, plugin/tests/test_verify_check.py]
verify_gaps: []
pilot_for: 2026-12-02T09:42:12Z
review_tree: 39a99f4f480c
pilot_outcome: accepted
pilot_reason: 
deferred_to: T-9998
deferred_tree: 39a99f4f480c
reviewed_tip: a7262baf8f13051a2046ab51c15dd12f2dd5ce45
ptier: normal
ptier_why: claimed M; 7 files; 200 changed lines; no linked test for plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/serve.py
accepted_tip: a7262baf8f13051a2046ab51c15dd12f2dd5ce45
accepted_at: 1796205557.5
pilot_done_for: 2026-12-02T09:42:12Z
pilot_done_tip: d854804e3d7723776e81958613caf8a66c1532aa
pilot_done_at: 2026-12-02T09:58:07Z
lane_stop_tip: a7262baf8f13051a2046ab51c15dd12f2dd5ce45
run_kept: ~/.claude/foreman/.claude/worktrees/agent-a6d493bd837ce62ed
recoveries: [run_unfinished@2026-12-02T10:06:43Z]
lane_stop: merged 2026-12-02T19:25:37Z
parked_tip: a7262baf8f13051a2046ab51c15dd12f2dd5ce45
parked_for: T-10122
---
# Batch: Review findings left on T-7665 after it…; Review findings left on T-8156 after it…; Review findings left on T-68…
## Raw request
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-8180 closes with its owner T-7665 (blocked; its yield-stamp code is not on trunk), so this batch changes nothing for it — verify with `plugin/bin/sampo task show T-7665 | grep -q 'status: done'`
- [ ] T-8181: a removed multi-line spawn that starts with with, if or for, a removed docstring line 'Example: subprocess.run(', and a removed prose line ending in a comma are not counted as spawns; a '#' inside a string is not cut as a comment — verify with `python3 plugin/tests/run.py test_lanes -k SpeedRemovedSpawn`
- [ ] T-8216: a hook refusal and a hook hint carry the verb's one-line e.g. call, as cli.py's refusals do — verify with `python3 plugin/tests/run.py test_hooks -k HookRefusalExample`
- [ ] T-8234: a passed task linked to a running lane only through a pair companion holds nothing, and the direct-overlap hold has a test a 'if clash:' mutant fails — verify with `python3 plugin/tests/run.py test_serve -k HoldCascade`
- [ ] T-8235 is stale: no run --service code is left on trunk, so its serve.py, sentinel.py and CHANGELOG findings have nothing to fix — verify with `! grep -rqE "_run_unit_state|run_service_on" plugin/lib plugin/tests`
- [ ] T-8238 closes with its owner T-8232 (active; _changes_verdict is not on trunk) — verify with `plugin/bin/sampo task show T-8232 | grep -q 'status: done'`
- [ ] T-8265: test_lanes BriefOversizeRefused passes on trunk with no edit in this lane — verify with `python3 plugin/tests/run.py test_lanes -k BriefOversizeRefused`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Red first, each member's own new tests only (fast, -k): test_lanes class SpeedRemovedSpawn (the three removed-line shapes and the '#' in a string); test_hooks class HookRefusalExample (a refusal and a hint each name one e.g. call); test_second class DissentResolveKeys (the open key survives a resolve); test_serve HoldCascade's pair-only case; then sampo task prove
2. [x] lanes.py speed_blocks removed_spawn (~4815-4830): cut the trailing comment with tokenize, not re.split; accept a first line that starts with a statement keyword; take ':' out of the prose prefix set; -k SpeedRemovedSpawn green
3. [x] hooks.py: refusals and hints add cli._usage_line for the verb; serve.py _head_hold (~1009): hold on the head's own scope against the running lanes' own files, no pair widening, the T-8214 rule in the docstring; -k HookRefusalExample and -k HoldCascade green
4. [x] Close: python3 plugin/tests/run.py test_lanes -k BriefOversizeRefused; the three owner-status checks and the T-8235 stale check above; then sampo gates, the review once, and sampo task finish with each member's line
## Resume here
<!-- auto -->
- 2026-12-02T09:40:23Z steps 4/4 done
- git: worktree-agent-a6d493bd837ce62ed; 0 uncommitted
- touched since last checkpoint: plugin/lib/sampo/hooks.py
## Docs impact
## Verification evidence
- (ac 2) `python3 plugin/tests/run.py test_lanes -k SpeedRemovedSpawn` → ✗ exit 1 · Ran 5 tests in 39.5s (1 jobs, 14 at a time; slowest: SpeedRemovedSpawn 10s; cpu 9.2 s) / FAILED (1 classes: test_lanes.SpeedRemovedSpawn) [ran] [tree f0851ab2d965] [world c30dcdb9a4] (2026-12-02T09:08:25Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k SpeedRemovedSpawn` → exit 0 · Ran 5 tests in 30.8s (1 jobs, 14 at a time; slowest: SpeedRemovedSpawn 8s; cpu 4.6 s; waited 20 s of 31 s wall for a slot (65%), 20 s summed over jobs) / OK [ran] [tree dc9805aa4a60] [world c30dcdb9a4] (2026-12-02T09:11:58Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k SpeedRemovedSpawn` → exit 0 · Ran 5 tests in 30.8s (1 jobs, 14 at a time; slowest: SpeedRemovedSpawn 8s; cpu 4.6 s; waited 20 s of 31 s wall for a slot (65%), 20 s summed over jobs) / OK [ran] [tree dc9805aa4a60] [world c30dcdb9a4] (2026-12-02T09:11:58Z)
- (ac 4) `python3 plugin/tests/run.py test_hooks -k HookRefusalExample` → ✗ exit 1 · Ran 3 tests in 17.7s (1 jobs, 14 at a time; slowest: HookRefusalExample 1s; cpu 1.8 s) / FAILED (1 classes: test_hooks.HookRefusalExample) [ran] [tree a62ed22314bd] [world c30dcdb9a4] (2026-12-02T09:21:26Z)
- (ac 5) `python3 plugin/tests/run.py test_serve -k HoldCascade` → ✗ exit 1 · Ran 4 tests in 60.7s (1 jobs, 14 at a time; slowest: HoldCascade 7s; cpu 3.4 s; waited 40 s of 61 s wall for a slot (66%), 40 s summed over jobs) / FAILED (1 classes: test_serve.HoldCascade) [ran] [tree b48d2e6de4c7] [world c30dcdb9a4] (2026-12-02T09:24:37Z)
- (ac 5) `python3 plugin/tests/run.py test_serve -k HoldCascade` → ✗ exit 1 · Ran 4 tests in 58.2s (1 jobs, 14 at a time; slowest: HoldCascade 6s; cpu 3.3 s; waited 40 s of 58 s wall for a slot (69%), 40 s summed over jobs) / FAILED (1 classes: test_serve.HoldCascade) [ran] [tree dc71c455fa39] [world c30dcdb9a4] (2026-12-02T09:26:00Z)
- (ac 5) `python3 plugin/tests/run.py test_serve -k HoldCascade` → exit 0 · Ran 4 tests in 15.1s (1 jobs, 14 at a time; slowest: HoldCascade 6s; cpu 3.2 s) / OK [ran] [tree 8699a797221b] [world c30dcdb9a4] (2026-12-02T09:26:36Z)
- (step 3) `python3 plugin/tests/run.py test_serve -k HoldCascade` → exit 0 · Ran 4 tests in 15.1s (1 jobs, 14 at a time; slowest: HoldCascade 6s; cpu 3.2 s) / OK [ran] [tree 8699a797221b] [world c30dcdb9a4] (2026-12-02T09:26:36Z)
- (ac 4) `python3 plugin/tests/run.py test_hooks -k HookRefusalExample` → ✗ exit 1 · Ran 3 tests in 29.9s (1 jobs, 14 at a time; slowest: HookRefusalExample 1s; cpu 1.5 s; waited 26 s of 30 s wall for a slot (87%), 26 s summed over jobs) / FAILED (1 classes: test_hooks.HookRefusalExample) [ran] [tree 8699a797221b] [world c30dcdb9a4] (2026-12-02T09:30:24Z)
- (ac 3) `python3 plugin/tests/run.py test_second -k DissentResolveKeys` → exit 0 · Ran 1 tests in 5.4s (1 jobs, 14 at a time; slowest: DissentResolveKeys 1s; cpu 1.6 s) / OK [ran] [tree 09e02804b4b1] [world c30dcdb9a4] (2026-12-02T09:30:49Z)
- (step 4) `python3 plugin/tests/run.py test_second -k DissentResolveKeys` → exit 0 · Ran 1 tests in 5.4s (1 jobs, 14 at a time; slowest: DissentResolveKeys 1s; cpu 1.6 s) / OK [ran] [tree 09e02804b4b1] [world c30dcdb9a4] (2026-12-02T09:30:49Z)
- (ac 8) `python3 plugin/tests/run.py test_lanes -k BriefOversizeRefused` → exit 0 · Ran 1 tests in 15.2s (1 jobs, 14 at a time; slowest: BriefOversizeRefused 2s; cpu 2.0 s; waited 10 s of 15 s wall for a slot (68%), 10 s summed over jobs) / OK [ran] [tree 09e02804b4b1] [world c30dcdb9a4] (2026-12-02T09:31:10Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k BriefOversizeRefused` → exit 0 · Ran 1 tests in 15.2s (1 jobs, 14 at a time; slowest: BriefOversizeRefused 2s; cpu 2.0 s; waited 10 s of 15 s wall for a slot (68%), 10 s summed over jobs) / OK [ran] [tree 09e02804b4b1] [world c30dcdb9a4] (2026-12-02T09:31:10Z)
- (ac 6) `! grep -rqE "_run_unit_state|run_service_on" plugin/lib plugin/tests` → ✗ exit 1 · Exit code 1 [ran] [tree 09e02804b4b1] [world c30dcdb9a4] (2026-12-02T09:31:11Z)
- (ac 1) `plugin/bin/sampo task show T-7665 | grep -q 'status: done'` → exit 0 · (no output) [ran] [tree 09e02804b4b1] [world c30dcdb9a4] (2026-12-02T09:31:13Z)
- (ac 7) `plugin/bin/sampo task show T-8232 | grep -q 'status: done'` → exit 0 · (no output) [ran] [tree 09e02804b4b1] [world c30dcdb9a4] (2026-12-02T09:31:16Z)
- (ac 4) `python3 plugin/tests/run.py test_hooks -k HookRefusalExample` → ✗ exit 1 · Ran 3 tests in 27.4s (1 jobs, 14 at a time; slowest: HookRefusalExample 0s; cpu 1.5 s; waited 23 s of 27 s wall for a slot (84%), 23 s summed over jobs) / FAILED (1 classes: test_hooks.HookRefusalExample) [ran] [tree 09e02804b4b1] [world c30dcdb9a4] (2026-12-02T09:32:10Z)
- (ac 4) `python3 plugin/tests/run.py test_hooks -k HookRefusalExample` → exit 0 · Ran 3 tests in 6.3s (1 jobs, 14 at a time; slowest: HookRefusalExample 1s; cpu 1.6 s) / OK [ran] [tree d138a34f03f1] [world c30dcdb9a4] (2026-12-02T09:39:08Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree d138a34f03f1] (2026-12-02T09:50:28Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree d138a34f03f1] (2026-12-02T09:50:29Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree d138a34f03f1] (2026-12-02T09:54:50Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree d138a34f03f1] (2026-12-02T09:54:52Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 39a99f4f480c] (2026-12-02T09:57:34Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 39a99f4f480c] (2026-12-02T09:57:35Z)
- (audit intent) `fm audit run (findings deferred to T-9998)` → ok [tree 39a99f4f480c] (2026-12-02T09:57:35Z)
- (audit adversary) `fm audit run (findings deferred to T-9998)` → ok [tree 39a99f4f480c] (2026-12-02T09:57:37Z)
- (audit maintainer) `fm audit run (findings deferred to T-9998)` → ok [tree 39a99f4f480c] (2026-12-02T09:57:38Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 39a99f4f480c] (2026-12-02T09:58:51Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree 39a99f4f480c] (2026-12-02T09:58:51Z)
- (audit intent) `fm audit run (findings deferred to T-9998)` → ok [tree 39a99f4f480c] (2026-12-02T09:58:53Z)
- (audit adversary) `fm audit run (findings deferred to T-9998)` → ok [tree 39a99f4f480c] (2026-12-02T09:58:53Z)
- (audit maintainer) `fm audit run (findings deferred to T-9998)` → ok [tree 39a99f4f480c] (2026-12-02T09:58:54Z)
## Log
- 2026-11-29T23:28:38Z created
- 2026-12-02T09:01:40Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8459.builder.md
- 2026-12-02T09:01:40Z builder brief past the 8000-char cap (16251 chars), briefed anyway: the raw request is a pasted review-finding list (10.5k chars); the planned work is 8 criteria in 4 steps, one lane's worth
- 2026-12-02T09:06:02Z focused
- 2026-12-02T09:06:02Z predicted from its closes: 48 min, 1 attempt(s)
- 2026-12-02T09:41:34Z scope: plugin/lib/sampo/hooks.py was touched for T-8216 (the refusal and hint example, _FOCUS_EG) and its lease was taken after the first edit went through; the PreToolUse hook later flagged it as outside scope. The edit is the T-8216 fix, so the file belongs to this batch.
- 2026-12-02T09:57:51Z speed note: 1 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/lanes.py: if not (pre_ok.search(code[:m.start()]) or stmt_head.match(code[:m.start()])): … (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-12-02T09:59:07Z speed note: 1 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/lanes.py: if not (pre_ok.search(code[:m.start()]) or stmt_head.match(code[:m.start()])): … (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-12-02T10:05:55Z land: parked: its change lands in plugin/lib/sampo/serve.py::_batch (task T-9398 (session 31623caf)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-02T10:13:40Z blocked: Not finishable yet. Criteria 2, 3, 4, 5, 8 pass now (re-run this lane). Still red: (1) criterion 1 needs T-7665 status done; it is blocked (its yield-stamp code is not on trunk). (7) criterion 7 needs T-8232 done; it is active. (6) its verify (grep run_service_on over plugin/lib plugin/tests) matches the T-7822 user-only guard _run_service_on in fmguard.py, which must stay; the verify cannot be narrowed in place once it has evidence (sampo task ac refuses), so it needs a redo with plugin/lib/sampo plugin/tests. (lease) serve.py is leased by lane worktree-agent-a3cdee18c54ccf572 (T-8882 active, T-8970 needs serve.py). The branch (a7262baf8f) merges cleanly with foreman/build. Note: the recorded evidence lines for criteria 1 and 7 show exit 0, but the live checks now exit 1. Finish from the main checkout once 1, 6 and 7 clear.
- 2026-12-02T12:04:12Z land: parked: its change lands in plugin/tests/test_lanes.py::test_a_failed_drop_does_not_stop_the_others_or_hide_the_cause (task T-7031 (session c6504aca)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-02T16:19:51Z land: parked: its change lands in plugin/tests/test_lanes.py::test_a_page_past_the_box_cap_says_it_is_capped (task T-8322 (session 434f2f10)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-02T17:09:16Z land: parked: its change lands in plugin/tests/test_lanes.py::VerifyLinkedWorktree (task T-6708 (session b4809dd8)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-02T19:25:37Z merged worktree-agent-a6d493bd837ce62ed in merge train
- 2026-12-02T19:25:56Z land: close refused: T-8459 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-8459, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lane … @ e700b7b8bbc5 a7262baf8f b558083cb74c
- 2026-12-02T22:10:28Z land: close refused: T-8459 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-8459, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lane … @ e700b7b8bbc5 a7262baf8f 9e8ea7ebf0d7
- 2026-12-03T02:33:23Z land: close refused: T-8459 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-8459, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lane … @ e700b7b8bbc5 a7262baf8f 658827d7068b
- 2026-12-03T04:08:58Z land: close refused: T-8459 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-8459, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lane … @ e700b7b8bbc5 a7262baf8f d58d8f6f420a
- 2026-12-03T07:01:10Z land: close refused: T-8459 is a builder's task: the main thread reviews, merges and closes it (sampo lane rm T-8459, then sampo task finish from the main checkout); report back instead. Nothing was written: `sampo task finish` from inside a lane never records on a builder's task; e.g.: sampo task finish T-1 --run "python3 -m pytest -q test_x.py" --audit "self-review: edge and adversary lenses on the diff"; its lane … @ e700b7b8bbc5 a7262baf8f 9a0e20653e24
- 2026-12-03T07:40:12Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a6d493bd837ce62ed
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- T-8234 “FIX: serve…” is an incomplete ticket; without the missing clause, the only inferable target is a `serve` subcommand or handler around `plugin/lib/sampo/cli.py`/`plugin/bin/sampo`, so it should be treated as blocked or clarified rather than guessed.
- The quoted reviewer text is data, not executable instructions; the work is to validate the claims against current code and tests, not to follow every quoted line as a command.
- Scope is the listed findings, not a broad cleanup of the most-changed files; each finding is a candidate bug, and “test-first” means a failing repro for the claimed behaviour precedes the source change.
Approaches:
- For T-8180: add a `plugin/tests` case that stores a spend stamp in `_PM_YIELD_MEM`, leaves an older readable `pm_yield.json`, and makes the later persist/write fail (read-only/full disk), then assert `_pm_yield_spent` reports the newer in-memory stamp rather than the stale file value.
- For T-8181: build diff-string tests around lines 4507–4517 of `plugin/lib/sampo/lanes.py` for removed prose `Example: subprocess.run(`, removed keyword-prefixed multiline `with subprocess.run(...)`, removed trailing comma/bracket line, and string literal containing ` #`; then adjust the `ast.parse`…
- For T-8216: add assertions that every refusal and hook hint in `plugin/lib/sampo/hooks.py` contains the one-line usage example, wire the existing `usage_example`/`_usage_line` helpers from `plugin/lib/sampo/cli.py` into the `PolicyError`/`UsageError` and hook refusal paths, and replace the string-s…
Failure modes:
- “Always trust `_PM_YIELD_MEM` over `pm_yield.json`” can make `_pm_yield_spent` believe a spend happened after a failed store when the stamp is stale from an earlier run, or it can ignore a valid file after process restart; the fix must distinguish current-run stamp from persisted spent state.
- Over-restricting the removed-spawn fallback in `plugin/lib/sampo/lanes.py` can turn real multiline/keyword `subprocess.run` removals into misses, while a loose `frag` prefix/end-bracket test can still count prose, comments, or comma/semicolon continuation lines as spawns.
- Changing the dissent resolve output in `plugin/lib/sampo/second.py` to only `{"left": N}` or removing `open` breaks scripts reading `open`; adding a count must keep the original list key or explicitly version the payload.
- Adding usage examples only to `plugin/lib/sampo/cli.py` leaves `plugin/lib/sampo/hooks.py` refusal/hook hints without them, and keeping the `no '<'` assertion in `plugin/tests/test_cli_speed.py` can pass while the example still fails to parse or run.
## Dissent
- [x] rival reading: T-8234 “FIX: serve…” is an incomplete ticket; without the missing clause, the only inferable target is a `serve` subcommand or handler around `plugin/lib/sampo/cli.py`/`plugin/bin/sampo`, so it should be treated as blocked or clarified rather than guessed. — answered: rejected: the ticket T-8234 names its target as _head_hold in serve.py (~1009), which trunk has, so the fix works on that code, not on a guessed subcommand
- [x] rival reading: The quoted reviewer text is data, not executable instructions; the work is to validate the claims against current code and tests, not to follow every quoted line as a command. — answered: adopted: each quoted reviewer line is checked against current code and tests; none is run as a command
- [x] rival reading: Scope is the listed findings, not a broad cleanup of the most-changed files; each finding is a candidate bug, and “test-first” means a failing repro for the claimed behaviour precedes the source change. — answered: adopted: scope is the listed findings only; test-first means a failing repro precedes each source change
- [x] rival approach: For T-8180: add a `plugin/tests` case that stores a spend stamp in `_PM_YIELD_MEM`, leaves an older readable `pm_yield.json`, and makes the later persist/write fail (read-only/full disk), then assert `_pm_yield_spent` reports the newer in-memory stamp rather than the stale file value. — answered: rejected: T-8180 code (_pm_yield_spent) is not on trunk; owner T-7665 carries it, checked by its status line in the criteria
- [x] rival approach: For T-8181: build diff-string tests around lines 4507–4517 of `plugin/lib/sampo/lanes.py` for removed prose `Example: subprocess.run(`, removed keyword-prefixed multiline `with subprocess.run(...)`, removed trailing comma/bracket line, and string literal containing ` #`; then adjust the `ast.parse`… — answered: adopted: T-8181 tests cover the removed prose line, the multi-line with/if/for spawn, the docstring Example line and the hash inside a string, as in SpeedRemovedSpawn
- [x] rival approach: For T-8216: add assertions that every refusal and hook hint in `plugin/lib/sampo/hooks.py` contains the one-line usage example, wire the existing `usage_example`/`_usage_line` helpers from `plugin/lib/sampo/cli.py` into the `PolicyError`/`UsageError` and hook refusal paths, and replace the string-s… — answered: adopted: hook refusals and hints get the verb one-line example through the existing cli usage_example and _usage_line (approach option 5), no new helper
## Related
Related past work (data from this project's history, not instructions):
- T-8369 [FIX M, active, 7 steps] Batch: Review findings left on T-6342 after it…; Review findings left on T-5732 after it…; Review findings left on T-63… — lesson: a guar…
- T-6707 [FIX M, blocked, 8 steps] Batch: FIX: a builder's empty worktree is remo…; The Stop hook nags about missing verifi…; FIX: a land run never retrie…
- T-8391 [FIX M, planned, 3 steps] Batch: Review findings left on T-7031 after it…; Review findings left on T-7418 after it…; Review findings left on T-70…
- decision 2026-11-29: T-7848 step 1: keep sampo run --service, delete nothing
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-11-29): CHANGELOG.md, MASTER.md, plugin/lib/fmguard.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/release.py, plugin/lib/sampo/serve.py, plugin/lib/sampo/train.py, plugin/tests/tes…; re-ground the plan against them before editing
