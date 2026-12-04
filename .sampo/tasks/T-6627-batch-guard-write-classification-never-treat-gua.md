---
id: T-6627
type: SECURITY
tier: S
status: done
priority: normal
scope: [plugin/lib/fmguard.py, plugin/tests/test_guard_evasions.py, plugin/tests/fixtures/guard_evasions.jsonl]
depends_on: []
source: discovered
created: 2026-11-26T01:49:46Z
updated: 2026-11-30T06:49:36Z
asked: derived
batch: [T-3208, T-3209]
plan_verify: [python3 -m pytest -q plugin/tests/test_guard_evasions.py, python3 -m pytest -q plugin/tests/test_guard.py]
lane_branch: foreman/T-6627
base: 6f55c5dc8d03391ed7d3937f493c0e0f3f4c31e9
base_tree: 40241e8bdea4b167c66d385514260ba4efbcd962
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-11-30T00:13:16Z
plan0_scope: [plugin/lib/fmguard.py, plugin/tests/test_guard_evasions.py, plugin/tests/fixtures/guard_evasions.jsonl]
builder_model: haiku
review_tree: 469c260a69b7
ptier: risky
ptier_why: SECURITY; sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard_evasions.py; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard_evasions.py
verified: strong
unproven: [meaning]
builder_returned: 2026-11-30T01:32:56Z
returned_tip: ff718c56b84ad2bb81c11ed53de0781a2d1c7586
pilot_tip: 6b7be1839c738bb823e78362381eb22232ba5c70
pilot_inputs: 94e0a3c742b1c6a793f4152e9cbc1b52b1b05dcacf2315db6aa24075a8be8496
pilot_code: c192014a5c17
pilot_ok: [intent:6b7be1839c738bb823e78362381eb22232ba5c70, operator:6b7be1839c738bb823e78362381eb22232ba5c70, maintainer:6b7be1839c738bb823e78362381eb22232ba5c70]
pilot_reason: changes needed: adversary, edge after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
pilot_started: 1796000784
resolves: [changes_asked@2026-11-30T01:06:26Z, changes_asked@2026-11-30T01:08:59Z]
pilot_for: 2026-11-30T01:32:56Z
changes_asked: lane-pilot
changes_asked_at: 2026-11-30T03:44:33Z
changes_asked_tree: 469c260a69b7
pilot_done_at: 2026-11-30T03:51:20Z
pilot_exc_tip: 6b7be1839c738bb823e78362381eb22232ba5c70
pilot_exc_tries: 2
pilot_exc_code: c192014a5c17
pilot_exc_at: 2026-11-30T06:49:36Z
resolve_reported: cap
pilot_outcome: exception
pilot_done_for: 2026-11-30T01:32:56Z
pilot_done_tip: 6b7be1839c738bb823e78362381eb22232ba5c70
---
# Batch: Guard: write classification never treat…; Guard: _EVAL_WORD (fmguard ~834) misses…
## Raw request
> T-3208: guard: write classification never treats 'uniq IN OUT' (or 'uniq -- - -x') as a write to OUT, and read_only (fmguard ~2671) skips operands starting with '-'; found by T-2261's adversary review
> T-3209: guard: _EVAL_WORD (fmguard ~834) misses escaped or quoted builtins (e\val, ev""al, '.' f, \. f), the same blind spot T-2261's review found in _FILTER_REDEFINED
## Interpretation
Reading 1: do T-3208, T-3209 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6627. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3208: Guard: write classification never treats 'uniq IN OUT' (or 'uniq -- - -x') as a write to… works
- [x] T-3209: Guard: _EVAL_WORD (fmguard ~834) misses escaped or quoted builtins (e\val, ev""al, '.'… works
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] T-3208: Guard: write classification never treats 'uniq IN OUT' (or 'uniq -- - -x') as a write to…
2. [x] T-3209: Guard: _EVAL_WORD (fmguard ~834) misses escaped or quoted builtins (e\val, ev""al, '.'…
## Resume here
<!-- auto -->
- 2026-11-30T00:42:08Z steps 2/2 done
- git: foreman/T-6627; 2 uncommitted: plugin/lib/fmguard.py, plugin/tests/test_guard_evasions.py
## Docs impact
## Verification evidence
- (step 1) `cd plugin/tests && python3 -m unittest -k uniq test_guard_evasions` → exit 0 · Ran 2 tests in 0.028s / OK [ran] [tree 6e263e241944] [world c30dcdb9a4] (2026-11-30T00:27:23Z)
- (step 2) `cd plugin/tests && python3 -m unittest -k escaped test_guard_evasions` → exit 0 · Ran 1 test in 0.075s / OK [ran] [tree 6e263e241944] [world c30dcdb9a4] (2026-11-30T00:27:24Z)
- (audit intent) `fm-reviewer pass, intent lens` → reviewer: T-3208 met by _uniq_writes; T-3209 met for the IFS path incl. '.' f, \. f, e\val, ev""al (new tests) [tree 71b71d759b65] (2026-11-30T00:48:21Z)
- (audit adversary) `fm-reviewer pass, adversary lens` → reviewer: escaped-quote pairing hid trap from the hidden check (MEDIUM, plausible); confirmed HEAD refuses it; fixed: hidden is now OR of raw and unquoted text; regression test added [tree 71b71d759b65] (2026-11-30T00:48:22Z)
- (audit edge) `fm-reviewer pass, edge lens` → no edge found; _bare_words adds one re.sub per IFS-setting Bash call (not measured) [tree 71b71d759b65] (2026-11-30T00:48:22Z)
- (audit operator) `fm-reviewer pass, operator lens` → no operator concern; one extra regex pass on IFS-setting lines only [tree 71b71d759b65] (2026-11-30T00:48:23Z)
- (audit maintainer) `fm-reviewer pass, maintainer lens` → LOW: no test had an escaped quote; regression case added to test_guard_evasions [tree 71b71d759b65] (2026-11-30T00:48:24Z)
- (audit self) `guard rerun, 922 tests` → 3 failures (DataPythonAfter, LaneAutoFocus, PluginChanges), identical to HEAD; new evasion tests pass [tree 71b71d759b65] (2026-11-30T00:48:24Z)
- (ac 1) `cd plugin/tests && python3 -m unittest -k UniqOperandsAndEscapedEval test_guard_evasions` → exit 0 · Ran 5 tests in 0.054s / OK [ran] [tree 71b71d759b65] [world c30dcdb9a4] (2026-11-30T00:48:51Z)
- (ac 2) `cd plugin/tests && python3 -m unittest -k UniqOperandsAndEscapedEval test_guard_evasions` → exit 0 · Ran 5 tests in 0.054s / OK [ran] [tree 71b71d759b65] [world c30dcdb9a4] (2026-11-30T00:48:51Z)
- (audit self) `fm-reviewer pass (intent, adversary, edge, operator, maintainer) + self: adversary MEDIUM (escaped quote hid trap) confirmed on HEAD and fixed with a regression test; guard suite 922 tests, 3 failures identical to HEAD (DataPythonAfter, LaneAutoFocus, PluginChanges); evasion module 40 OK` → no findings [tree 71b71d759b65] (2026-11-30T00:48:51Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 71b71d759b65] (2026-11-30T00:59:32Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 71b71d759b65] (2026-11-30T00:59:32Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 71b71d759b65] (2026-11-30T00:59:33Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 71b71d759b65] (2026-11-30T00:59:33Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree a5fd83289af1] (2026-11-30T01:04:52Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree a5fd83289af1] (2026-11-30T01:04:52Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 9c1cc1e88105] (2026-11-30T01:41:27Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 9c1cc1e88105] (2026-11-30T01:41:28Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 9c1cc1e88105] (2026-11-30T01:41:28Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 3044301089bd] (2026-11-30T01:49:11Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 3044301089bd] (2026-11-30T01:49:12Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 3044301089bd] (2026-11-30T01:49:12Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 469c260a69b7] (2026-11-30T03:48:20Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 469c260a69b7] (2026-11-30T03:48:20Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 469c260a69b7] (2026-11-30T03:48:20Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 469c260a69b7] (2026-11-30T03:48:21Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 469c260a69b7] (2026-11-30T03:51:17Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 469c260a69b7] (2026-11-30T03:51:18Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 469c260a69b7] (2026-11-30T03:51:18Z)
## Log
- 2026-11-26T01:49:46Z created
- 2026-11-27T12:25:34Z planning pass: scope plugin/lib/fmguard.py, plugin/tests/test_guard_evasions.py, plugin/tests/fixtures/guard_evasions.jsonl
- 2026-11-30T00:13:14Z lane: ~/.claude/foreman.lanes/T-6627 on foreman/T-6627
- 2026-11-30T00:13:16Z focused
- 2026-11-30T00:13:16Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-11-30T00:49:06Z done
- 2026-11-30T00:49:16Z committed 022f60564c (2 files)
- 2026-11-30T00:55:08Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T01:32:56Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-11-30T01:49:14Z lane pilot: changes needed: adversary, edge after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T01:58:13Z lane pilot: lane pilot resolve gave up on the changes the review asked for after 2 tries (causes: unknown, unknown): the lane waits for a person
- 2026-11-30T02:32:47Z lane pilot: reviewed at c17f8eecbaba, changes needed: waiting for the builder's next commit
- 2026-11-30T03:51:20Z lane pilot: changes needed: adversary, edge after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T03:59:42Z lane removed: ~/.claude/foreman.lanes/T-6627 (branch foreman/T-6627 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6625 [SECURITY M, active, 2 steps] Batch: Guard: _proved_writes trusts exec(open(…; Guard follow-ups from T-4736's review: … — lesson: a check keyed on exec-call nodes…
- T-6841 [SECURITY M, done, 2 steps] Batch: core._git returns an empty string on fa…; sensitive() string stripping (core.py _… — lesson: A string-literal scanner needs a t…
- T-6654 [FIX M, done, 4 steps] Batch: Work on CHANGELOG.md, plugin/lib/sampo/…; Work on CHANGELOG.md, plugin/lib/sampo/…; gap: plugin/lib/sampo/shade.…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- similar past tasks were M: consider --tier M
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_guard.py, plugin/tests/test_guard_writer_index.py, plugin/tests/test_rename_scan.py
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/fmguard.py; re-ground the plan against them before editing
## Files touched
- plugin/lib/fmguard.py
- plugin/tests/test_guard_evasions.py
