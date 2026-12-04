---
id: T-5088
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/hooks/hook, plugin/lib/sampo/hooks.py, plugin/tests/test_hook_green_retry.py]
depends_on: [T-5085]
source: user
created: 2026-11-19T06:10:16Z
updated: 2026-11-26T08:45:01Z
parent: T-4308
big_key: c3
big_sig: 2d7618cb
harness_plan: big
builder_model: haiku
lane_branch: foreman/T-5088
base: 39f7aa73c5a2af9b6fb34cab0b6c785bae81ef0d
base_tree: c2158bd21c9fbe23ba629ca7e16785a0fae44e7f
predict_minutes: 32
predict_attempts: 1
plan0_at: 2026-11-25T18:34:52Z
plan0_scope: [plugin/hooks/hook, plugin/lib/sampo/hooks.py, plugin/tests/test_hook_green_retry.py]
review_tree: 9ee645394718
changes_asked: lane-pilot
changes_asked_at: 2026-11-26T03:03:06Z
changes_asked_tree: 9ee645394718
ptier: risky
ptier_why: sensitive: exec(; hook, guard, schema or migration path: plugin/hooks/hook
verified: strong
unproven: [docs]
builder_returned: 2026-11-25T19:16:57Z
pilot_tip: 8924352a60d7118fd7a63dbdc1afd713139164b0
pilot_code: 39d00cbaae73
pilot_ok: [edge:8924352a60d7118fd7a63dbdc1afd713139164b0, operator:8924352a60d7118fd7a63dbdc1afd713139164b0]
pilot_outcome: exception
---
# A guard or gate that raises on the live tree is answered by the green tree
## Raw request
> Child c3 of T-4308 (Live at once, proved behind): A guard or gate that raises on the live tree is answered by the green tree
## Interpretation
T-4308's Design, the interfaces this child touches:
- note: Done = in live mode the train lands a lane whose lane check is green at its tip after its interaction tests, the hook smoke and the front checks; the rest of the gate runs behind on the merged head; a red behind run is pinned from recorded reach and that merge is reverted by code; the hooks answer from the last smoke-green tree when the live one breaks; origin still gets only fully gated heads.
- note: existing (code): plugin/hooks/hook committed_library loads the library from HEAD when the working copy fails to import; hooks._committed does the same for fmguard; both read HEAD, which after a live landing can be the red head itself.
- note: existing (code, review): a TaskCompleted handler that raises exits 0 today (hooks.run keeps code 0 in its generic except; only the Ward internal error path near plugin/lib/sampo/hooks.py 3135 exits 2), so a raising TaskCompleted gate lets unevidenced work through; c3 marks both paths.
- note: existing (code, review): doctor check_hook_errors (plugin/lib/sampo/doctor.py near 1775) already shows a committed-library fallback line as a WARN hook error; c4 adds the named FAIL for a fallback beside it.
- note: in flight: T-5040 (lane) sampo.hooksmoke.run(plugin) -> (ok, why) in plugin/lib/sampo/hooksmoke.py; T-5042 (planned) train._run calls it on the merged scratch tree before the fast-forward and refuses on a red smoke. M1 (T-4307: T-5004 lane_live events, T-5005 sampo measure) gives the accept-to-live clock.
- note: boundary: the entry script plugin/hooks/hook itself has no fallback (it is what reads the ref); the front hook smoke (T-5042) guards it on every landing, and a hand edit to it needs the core grant.
- interface: greenref.HOOK_REF is refs/sampo/green/hook, a local ref never pushed; greenref.mark(main, sha) and greenref.read(main) -> sha or None, in plugin/lib/sampo/greenref.py
- interface: plugin/hooks/hook reads the same ref name with plain git and never imports greenref (the library may be what is broken); a test holds the two names equal
## Assumptions (confidence)
## Acceptance criteria
- [x] with a live fmguard that raises on every call, hooks/hook PreToolUse answers from one hooks/hook --tree green child (allow exit 0, block exit 2); a TaskCompleted handler that raises on the live tree (exit 0 today) is answered by the green child too; a raise in the green tree too fails closed, no call retries twice, and with under 1 s of the 5 s budget left no child starts and the call fails closed — verify with `python3 plugin/tests/run.py test_hook_green_retry`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_hooks.py, plugin/lib/fmguard.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py.
## Execution prompt
## Steps
1. [x] hooks sets a module flag on the Ward internal error path (hooks.py near 3135) and on the generic except of hooks.run for TaskCompleted, which today keeps exit 0
2. [x] the entry, for PreToolUse and TaskCompleted with the flag set, reruns the same payload once under --tree green with a timeout of what is left of the hook budget, before it exits 2
## Resume here
<!-- auto -->
- 2026-11-25T19:08:29Z steps 2/2 done
- git: foreman/T-5088; 7 uncommitted: CHANGELOG.md, docs/map/files-1.md, docs/map/ops-3.md, plugin/hooks/hook, plugin/lib/sampo/hooks.py, plugin/native/crates/sampo-fast/src/main.rs, plugin/tests/test_hook_green_retry.py
- touched since last checkpoint: plugin/tests/test_hook_green_retry.py, plugin/hooks/hook, plugin/lib/sampo/hooks.py
## Docs impact
docs/map/ops-3.md and docs/map/files-1.md (hooks/hook row) describe the green child answer and its fail-closed cases.
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_hook_green_retry 2>&1 | tail -60` → exit 0 · Ran 7 tests in 36.8s (1 jobs, 16 at a time; slowest: GreenRetry 20s; cpu 21.5 s) / OK [ran] [tree f9f899e9077e] [world c30dcdb9a4] (2026-11-25T18:41:20Z)
- (step 1) `timeout 600 python3 plugin/tests/run.py test_hook_green_retry 2>&1 | tail -60` → exit 0 · Ran 7 tests in 36.8s (1 jobs, 16 at a time; slowest: GreenRetry 20s; cpu 21.5 s) / OK [ran] [tree f9f899e9077e] [world c30dcdb9a4] (2026-11-25T18:41:20Z)
- (step 2) `python3 plugin/tests/run.py test_hook_green_retry` → exit 0 · Ran 7 tests in 23.9s (7 jobs, 16 at a time; slowest: GreenRetry.test_with_under_one_second_of_budget_left_no_green_child_starts 6s, GreenRetry.test_a_green_tree_that_runs_past_the_budget_fails_closed_in_time 6s, GreenRetry.test_a_live_raise_on_a_protected_write_is_answered_by_the_green_tree 3s; cpu 20.4 s; waited 12 s of 24 s wall for a slot (48%), 47 s summed over jobs) / OK [ran] [tree 81ca7cb3a6ab] [world c30dcdb9a4] (2026-11-25T19:00:27Z)
- (step 1) `python3 plugin/tests/run.py test_hooks test_hook_green_fallback test_greenref test_fast_equiv` → exit 0 · Ran 431 tests in 178.8s (204 jobs, 16 at a time; slowest: Stop 68s, PreToolUse 29s, NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_takes_0_4_s 10s; cpu 272.5 s; waited 139 s of 179 s wall for a slot (78%), 1022 s summed over jobs); 274 more green in the cache / OK [ran] [tree 81ca7cb3a6ab] [world c30dcdb9a4] (2026-11-25T19:03:30Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_hook_green_retry 2>&1 | grep -v "^$" | tail -25` → exit 0 · Ran 8 tests in 23.8s (8 jobs, 16 at a time; slowest: GreenRetry.test_with_under_one_second_of_budget_left_no_green_child_starts 6s, GreenRetry.test_a_green_tree_that_runs_past_the_budget_fails_closed_in_time 6s, GreenRetry.test_a_live_raise_on_a_protected_write_is_answered_by_the_green_tree 3s; cpu 21.4 s; waited 9 s of 24 s wall for a slot (37%), 40 s summed over jobs) / OK [ran] [tree 1e1695dd124a] [world c30dcdb9a4] (2026-11-25T19:08:26Z)
- (ac 1) `python3 plugin/tests/run.py test_hook_green_retry 2>&1 | tail -40` → ✗ exit 1 · Ran 8 tests in 19.3s (8 jobs, 16 at a time; slowest: GreenRetry.test_a_green_tree_that_runs_past_the_budget_fails_closed_in_time 6s, GreenRetry.test_with_under_one_second_of_budget_left_no_green_child_starts 6s, GreenRetry.test_a_live_raise_on_a_protected_write_is_answered_by_the_green_tree 3s; cpu 14.6 s; waited 8 s of 19 s wall for a slot (43%), 40 s summed over jobs) / FAILED (2 classes: test_hook_green_retry.GreenRetry.test_a_live_raise_on_task_completed_is_answered_by_the_green_tree, test_hook_green_retry.GreenRetry.test_a_raise_in_the_green_tree_on_task_completed_fails_closed) [ran] [tree e92b42bcc14a] [world c30dcdb9a4] (2026-11-25T19:09:27Z)
- (ac 1) `python3 plugin/tests/run.py test_hook_green_retry` → exit 0 · Ran 0 tests in 2.8s (0 jobs, 16 at a time; slowest: ; cpu 2.3 s); 8 more green in the cache / OK [ran] [tree 1e1695dd124a] [world c30dcdb9a4] (2026-11-25T19:14:46Z)
- (audit intent) `Lens audits by sampo:fm-reviewer (maintainer, adversary, edge, intent, operator) over the diff; findings fixed or captured. Mutation check: TaskCompleted flag removed in _run, and both TaskCompleted tests went red. Ran: test_hook_green_retry 8 OK; test_fast_equiv 65 OK (MIRRORS unchanged after the final edits); test_hook_green_fallback and test_greenref OK; test_hooks 631 OK (earlier run). test_bench_hooks HotPathImports fails (T-6510).` → acceptance met: live PreToolUse raise answered once by the green child (allow 0 / block 2); TaskCompleted live raise answered by green; green raise fails closed; under 1 s of budget no child starts; green slow fails inside 5 s. One reword applied (log says asking the green tree). [tree 1e1695dd124a] (2026-11-25T19:14:46Z)
- (audit adversary) `Lens audits by sampo:fm-reviewer (maintainer, adversary, edge, intent, operator) over the diff; findings fixed or captured. Mutation check: TaskCompleted flag removed in _run, and both TaskCompleted tests went red. Ran: test_hook_green_retry 8 OK; test_fast_equiv 65 OK (MIRRORS unchanged after the final edits); test_hook_green_fallback and test_greenref OK; test_hooks 631 OK (earlier run). test_bench_hooks HotPathImports fails (T-6510).` → a permissive green ref planted with Bash git update-ref refs/sampo/* is not refused by the guard (from T-5085, widened here); captured as T-6508. A live raise cannot be steered to allow without that ref write. [tree 1e1695dd124a] (2026-11-25T19:14:46Z)
- (audit edge) `Lens audits by sampo:fm-reviewer (maintainer, adversary, edge, intent, operator) over the diff; findings fixed or captured. Mutation check: TaskCompleted flag removed in _run, and both TaskCompleted tests went red. Ran: test_hook_green_retry 8 OK; test_fast_equiv 65 OK (MIRRORS unchanged after the final edits); test_hook_green_fallback and test_greenref OK; test_hooks 631 OK (earlier run). test_bench_hooks HotPathImports fails (T-6510).` → the green child timeout kills only the child; its committed_library git calls (5 s each) can outlive it. The answer still returns inside the budget (test: green sleeps 10 s, elapsed < 5 s). Accepted. [tree 1e1695dd124a] (2026-11-25T19:14:46Z)
- (audit operator) `Lens audits by sampo:fm-reviewer (maintainer, adversary, edge, intent, operator) over the diff; findings fixed or captured. Mutation check: TaskCompleted flag removed in _run, and both TaskCompleted tests went red. Ran: test_hook_green_retry 8 OK; test_fast_equiv 65 OK (MIRRORS unchanged after the final edits); test_hook_green_fallback and test_greenref OK; test_hooks 631 OK (earlier run). test_bench_hooks HotPathImports fails (T-6510).` → a green raise logs and fails closed; the child's log names the green sha and ref; no new environment knob. [tree 1e1695dd124a] (2026-11-25T19:14:46Z)
- (audit maintainer) `Lens audits by sampo:fm-reviewer (maintainer, adversary, edge, intent, operator) over the diff; findings fixed or captured. Mutation check: TaskCompleted flag removed in _run, and both TaskCompleted tests went red. Ran: test_hook_green_retry 8 OK; test_fast_equiv 65 OK (MIRRORS unchanged after the final edits); test_hook_green_fallback and test_greenref OK; test_hooks 631 OK (earlier run). test_bench_hooks HotPathImports fails (T-6510).` → one answer path. The first TaskCompleted test compared 0 with 0 and was rewritten with a green-side counter plus a green-raise test. [tree 1e1695dd124a] (2026-11-25T19:14:46Z)
- (audit intent) `Lens audits by sampo:fm-reviewer (maintainer, adversary, edge, intent, operator) over the diff; findings fixed or captured. Mutation check: TaskCompleted flag removed in _run, and both TaskCompleted tests went red. Ran: test_hook_green_retry 8 OK; test_fast_equiv 65 OK; test_hook_green_fallback and test_greenref OK; test_bench_hooks 29 of 30 OK, HotPathImports fails (T-6510).` → acceptance met: live PreToolUse raise answered once by the green child (allow 0 / block 2); TaskCompleted live raise answered by green; green raise fails closed; under 1 s of budget no child starts; green slow fails inside 5 s. One reword applied (log says asking the green tree). [tree 1e1695dd124a] (2026-11-25T19:15:25Z)
- (audit adversary) `Lens audits by sampo:fm-reviewer (maintainer, adversary, edge, intent, operator) over the diff; findings fixed or captured. Mutation check: TaskCompleted flag removed in _run, and both TaskCompleted tests went red. Ran: test_hook_green_retry 8 OK; test_fast_equiv 65 OK; test_hook_green_fallback and test_greenref OK; test_bench_hooks 29 of 30 OK, HotPathImports fails (T-6510).` → a permissive green ref planted with Bash git update-ref refs/sampo/* is not refused by the guard (from T-5085, widened here); captured as T-6508. A live raise cannot be steered to allow without that ref write. [tree 1e1695dd124a] (2026-11-25T19:15:25Z)
- (audit edge) `Lens audits by sampo:fm-reviewer (maintainer, adversary, edge, intent, operator) over the diff; findings fixed or captured. Mutation check: TaskCompleted flag removed in _run, and both TaskCompleted tests went red. Ran: test_hook_green_retry 8 OK; test_fast_equiv 65 OK; test_hook_green_fallback and test_greenref OK; test_bench_hooks 29 of 30 OK, HotPathImports fails (T-6510).` → the green child timeout kills only the child; its committed_library git calls (5 s each) can outlive it. The answer still returns inside the budget (test: green sleeps 10 s, elapsed < 5 s). Accepted. [tree 1e1695dd124a] (2026-11-25T19:15:25Z)
- (audit operator) `Lens audits by sampo:fm-reviewer (maintainer, adversary, edge, intent, operator) over the diff; findings fixed or captured. Mutation check: TaskCompleted flag removed in _run, and both TaskCompleted tests went red. Ran: test_hook_green_retry 8 OK; test_fast_equiv 65 OK; test_hook_green_fallback and test_greenref OK; test_bench_hooks 29 of 30 OK, HotPathImports fails (T-6510).` → a green raise logs and fails closed; the child's log names the green sha and ref; no new environment knob. [tree 1e1695dd124a] (2026-11-25T19:15:25Z)
- (audit maintainer) `Lens audits by sampo:fm-reviewer (maintainer, adversary, edge, intent, operator) over the diff; findings fixed or captured. Mutation check: TaskCompleted flag removed in _run, and both TaskCompleted tests went red. Ran: test_hook_green_retry 8 OK; test_fast_equiv 65 OK; test_hook_green_fallback and test_greenref OK; test_bench_hooks 29 of 30 OK, HotPathImports fails (T-6510).` → one answer path. The first TaskCompleted test compared 0 with 0 and was rewritten with a green-side counter plus a green-raise test. [tree 1e1695dd124a] (2026-11-25T19:15:25Z)
- (audit intent) `Lens audits by sampo:fm-reviewer (maintainer, adversary, edge, intent, operator) over the diff; findings fixed or captured. Mutation check: TaskCompleted flag removed in _run, and both TaskCompleted tests went red. Ran: test_hook_green_retry 8 OK; test_fast_equiv 65 OK; test_hook_green_fallback and test_greenref OK; test_bench_hooks 29 of 30 OK, HotPathImports fails (T-6510).` → acceptance met: live PreToolUse raise answered once by the green child (allow 0 / block 2); TaskCompleted live raise answered by green; green raise fails closed; under 1 s of budget no child starts; green slow fails inside 5 s. One reword applied (log says asking the green tree). [tree 1e1695dd124a] (2026-11-25T19:15:58Z)
- (audit adversary) `Lens audits by sampo:fm-reviewer (maintainer, adversary, edge, intent, operator) over the diff; findings fixed or captured. Mutation check: TaskCompleted flag removed in _run, and both TaskCompleted tests went red. Ran: test_hook_green_retry 8 OK; test_fast_equiv 65 OK; test_hook_green_fallback and test_greenref OK; test_bench_hooks 29 of 30 OK, HotPathImports fails (T-6510).` → a permissive green ref planted with Bash git update-ref refs/sampo/* is not refused by the guard (from T-5085, widened here); captured as T-6508. A live raise cannot be steered to allow without that ref write. [tree 1e1695dd124a] (2026-11-25T19:15:58Z)
- (audit edge) `Lens audits by sampo:fm-reviewer (maintainer, adversary, edge, intent, operator) over the diff; findings fixed or captured. Mutation check: TaskCompleted flag removed in _run, and both TaskCompleted tests went red. Ran: test_hook_green_retry 8 OK; test_fast_equiv 65 OK; test_hook_green_fallback and test_greenref OK; test_bench_hooks 29 of 30 OK, HotPathImports fails (T-6510).` → the green child timeout kills only the child; its committed_library git calls (5 s each) can outlive it. The answer still returns inside the budget (test: green sleeps 10 s, elapsed < 5 s). Accepted. [tree 1e1695dd124a] (2026-11-25T19:15:58Z)
- (audit operator) `Lens audits by sampo:fm-reviewer (maintainer, adversary, edge, intent, operator) over the diff; findings fixed or captured. Mutation check: TaskCompleted flag removed in _run, and both TaskCompleted tests went red. Ran: test_hook_green_retry 8 OK; test_fast_equiv 65 OK; test_hook_green_fallback and test_greenref OK; test_bench_hooks 29 of 30 OK, HotPathImports fails (T-6510).` → a green raise logs and fails closed; the child's log names the green sha and ref; no new environment knob. [tree 1e1695dd124a] (2026-11-25T19:15:58Z)
- (audit maintainer) `Lens audits by sampo:fm-reviewer (maintainer, adversary, edge, intent, operator) over the diff; findings fixed or captured. Mutation check: TaskCompleted flag removed in _run, and both TaskCompleted tests went red. Ran: test_hook_green_retry 8 OK; test_fast_equiv 65 OK; test_hook_green_fallback and test_greenref OK; test_bench_hooks 29 of 30 OK, HotPathImports fails (T-6510).` → one answer path. The first TaskCompleted test compared 0 with 0 and was rewritten with a green-side counter plus a green-raise test. [tree 1e1695dd124a] (2026-11-25T19:15:58Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 1e1695dd124a] (2026-11-25T19:24:04Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 1e1695dd124a] (2026-11-25T19:24:37Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 1e1695dd124a] (2026-11-25T19:24:37Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 1e1695dd124a] (2026-11-25T20:39:20Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree 1e1695dd124a] (2026-11-25T20:39:20Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 1e1695dd124a] (2026-11-25T20:39:32Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree 1e1695dd124a] (2026-11-25T20:39:32Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 1e1695dd124a] (2026-11-25T21:39:02Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 1e1695dd124a] (2026-11-25T21:39:02Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree f6374e7f912c] (2026-11-25T21:47:41Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree f6374e7f912c] (2026-11-26T02:59:36Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 9ee645394718] (2026-11-26T03:10:11Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 9ee645394718] (2026-11-26T03:10:12Z)
## Log
- 2026-11-19T06:10:16Z created
- 2026-11-25T18:34:41Z lane: ~/.claude/foreman.lanes/T-5088 on foreman/T-5088
- 2026-11-25T18:34:52Z focused
- 2026-11-25T18:34:52Z predicted from its closes: 32 min, 1 attempt(s)
- 2026-11-25T18:34:57Z focused
- 2026-11-25T19:03:36Z scope: plugin/native/crates/sampo-fast/src/main.rs: MIRRORS hashes for hooks.run and hooks/hook updated (test_fast_equiv); the native path only answers allow for calls Python allows, so a raise never reaches it. The dependency merge ed6117e9f brings T-5085's files (CHANGELOG.md, docs/map, build.rs, test_fast_equiv, test_hook_green_fallback, committed_library) onto this branch, which the brief's T-5085 dependency needs
- 2026-11-25T19:04:19Z scope: CHANGELOG.md, docs/map/ops-3.md, docs/map/files-1.md: the changelog entry and the two map rows that describe the fallback (docs impact of this change; the close needs the changelog)
- 2026-11-25T19:14:08Z follow-ups settled: f-ca866359 captured T-6510
- 2026-11-25T19:16:09Z affected tests waived: sampo run worker: the full check is refused in a lane (T-6441) and the affected set is 79% of tests; the train runs the full gate at merge. Known red there: test_bench_hooks HotPathImports (T-6510), s
- 2026-11-25T19:16:22Z done
- 2026-11-25T19:16:30Z committed 2b5ef1660 (7 files)
- 2026-11-25T19:16:57Z fm run: its session returned; the lane pilot reviews it
- 2026-11-26T08:45:01Z lane removed: ~/.claude/foreman.lanes/T-5088 (branch foreman/T-5088 kept: not merged)
## Follow-ups captured
- [captured T-6510] FIX: FIX: test_bench_hooks HotPathImports fails: PreToolUse:Bash loads tempfile, shutil, bz2, lzma, random via 'import fmguard' in _pre_tool_use (same import on foreman/build, so not from T-5088's diff; base run not measured) (f-ca866359 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-5085 [FEATURE M, done, 1 steps] Hook entry falls back to the green tree, not only HEAD — lesson: a fallback that reads a second copy needs its own mirror-hash and WATC…
- T-6158 [FEATURE M, done, 3 steps] Sampo does a builder's bookkeeping, so the builder only reads, edits and runs tests. (1)… — lesson: Bookkeeping a builder does by hand …
- T-4239 [PERFORMANCE M, done, 4 steps] Fast path part 1: the land never waits for a ship; every land line carries its time — lesson: core.mirror_env renames SAMPO_X to FO…
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_rules.py, plugin/tests/test_agents.py, plugin/tests/test_audit.py, plugin/tests/test_audit_run.…
## Preflight
Changed in scope since this was planned (2026-11-19): plugin/lib/sampo/hooks.py; re-ground the plan against them before editing
## Lessons
- Test a raise path with a counting second tree, not a clean-vs-clean comparison: the first TaskCompleted test passed with zero calls and proved nothing.
## Files touched
- plugin/lib/sampo/hooks.py
- plugin/hooks/hook
- plugin/tests/test_hook_green_retry.py
- plugin/native/crates/sampo-fast/src/main.rs
- CHANGELOG.md
- docs/map/ops-3.md
- docs/map/files-1.md
- plugin/native/crates/sampo-fast/build.rs
- plugin/tests/test_fast_equiv.py
- plugin/tests/test_hook_green_fallback.py
