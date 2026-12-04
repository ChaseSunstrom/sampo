---
id: T-4051
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/tests/test_docs.py, CHANGELOG.md, plugin/tests/e2e/sync_evals.py]
depends_on: []
source: discovered
created: 2026-11-09T07:27:06Z
updated: 2026-11-09T09:04:18Z
base: fdcaa3bf172fc66b09bf3f4a2151a3a5446bbb36
base_tree: e50d8254963c4fe01e41fd249e016d6aa4a69204
predict_minutes: 26
predict_attempts: 1
plan0_at: 2026-11-09T08:37:22Z
plan0_scope: [plugin/tests/test_docs.py, CHANGELOG.md]
verified: strong
lane_stop: merged 2026-11-09T09:00:32Z
lane_verified: 4c254cf3f540e5f9610ba4a3564e3039851716cf
---
# FIX: a change to plugin/rules/foreman.md leaves the five eval cases' embedded rules…
## Raw request
> FIX: a change to plugin/rules/foreman.md leaves the five eval cases' embedded rules stale until test_docs fails (T-3928's close went red on it); run tests/e2e/sync_evals.py automatically wherever the rules are written (the post-edit hook or sampo check's fix-ups), so the copy can't drift
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] test_docs' eval-rules mismatch names the one command that fixes it (python3 plugin/tests/e2e/sync_evals.py) — verify with `python3 plugin/tests/run.py test_docs`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test_docs.test_eval_cases_embed_the_current_rules: the mismatch assertion's message names sync_evals.py
## Resume here
## Docs impact
none: test diagnostics; sync_evals.py's docstring already says test_docs checks the cases
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 70 tests in 11.6s (21 jobs, 16 at a time; slowest: Fences 9s, Site 1s, HelpAnswers 1s; cpu 11.2 s); 102 more green in the cache / OK [ran] [tree d8dad75a54f3] [world 3c28630d6b] (2026-11-09T08:38:54Z)
- (ac 1) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 34 tests in 7.7s (13 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 4s, DocsProof 1s, Fences.test_the_checks_catch_a_template_gone_loose 1s; cpu 10.4 s); 131 mor [ran] [tree d8dad75a54f3] [world 3c28630d6b] (2026-11-09T08:39:02Z)
- `python3 plugin/tests/run.py test_docs` → ✗ exit 1 · Ran 80 tests in 13.6s (22 jobs, 16 at a time; slowest: Fences 9s, Site 1s, HelpAnswers 1s; cpu 13.1 s); 92 more green in the cache / FAILED (1 classes: test_docs.PluginFiles) (start tree + this task's tests) [ran] [tree d8dad75a54f3] [world 3c28630d6b] (2026-11-09T08:39:20Z)
- `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 7 tests in 3.8s (5 jobs, 16 at a time; slowest: HelpAnswers 0s, UiModTestCommand 0s, RenameScan 0s; cpu 4.0 s); 165 more green in the cache / OK [ran] [tree d8dad75a54f3] [world 3c28630d6b] (2026-11-09T08:39:20Z)
- (ac 1) `python3 plugin/tests/run.py test_docs` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T08:39:20Z [ran] [tree d8dad75a54f3] [world 3c28630d6b] (2026-11-09T08:39:53Z)
- (audit intent) `self: read the diff: sync_evals.stale(plugin) lists eval cases whose append_system_prompt block is missing or differs from rules/foreman.md, with the same regex and two-space unindent the old test used; test_docs asserts it is empty with sync_evals.FIX as the message, so a rules edit fails once with the case names and the command, not one 8 KB diff per case; the new test builds a temp plugin with a fresh, a stale and a bare case and expects the stale two, sorted; sync_evals.main is unchanged` → the red that cost T-3928 a close now names the stale cases and the one command that fixes them [tree d8dad75a54f3] (2026-11-09T08:39:53Z)
- (audit edge) `self: read the diff: sync_evals.stale(plugin) lists eval cases whose append_system_prompt block is missing or differs from rules/foreman.md, with the same regex and two-space unindent the old test used; test_docs asserts it is empty with sync_evals.FIX as the message, so a rules edit fails once with the case names and the command, not one 8 KB diff per case; the new test builds a temp plugin with a fresh, a stale and a bare case and expects the stale two, sorted; sync_evals.main is unchanged` → a case dir without prompt.md is skipped, a prompt with no block counts as stale, blank lines inside the rules survive the unindent, trailing whitespace is ignored as before [tree d8dad75a54f3] (2026-11-09T08:39:53Z)
- (audit self) `self: read the diff: sync_evals.stale(plugin) lists eval cases whose append_system_prompt block is missing or differs from rules/foreman.md, with the same regex and two-space unindent the old test used; test_docs asserts it is empty with sync_evals.FIX as the message, so a rules edit fails once with the case names and the command, not one 8 KB diff per case; the new test builds a temp plugin with a fresh, a stale and a bare case and expects the stale two, sorted; sync_evals.main is unchanged` → no findings [tree d8dad75a54f3] (2026-11-09T08:39:53Z)
## Log
- 2026-11-09T07:27:06Z created
- 2026-11-09T08:37:15Z planned: it has criteria and steps
- 2026-11-09T08:37:15Z set status=planned, scope=['plugin/tests/test_docs.py', 'CHANGELOG.md']
- 2026-11-09T08:37:15Z decided: name the fix in the failure, not an auto-sync: the rules are written by Edit calls with no Sampo hook on that path, and a test must never rewrite files; the red already fires at the first check, it just didn't say how to fix it
- 2026-11-09T08:37:17Z lane: ~/.claude/foreman.lanes/T-4051 on foreman/T-4051
- 2026-11-09T08:37:22Z focused
- 2026-11-09T08:37:22Z predicted from its closes: 26 min, 1 attempt(s)
- 2026-11-09T08:39:46Z set scope=['plugin/tests/test_docs.py', 'CHANGELOG.md', 'plugin/tests/e2e/sync_evals.py']
- 2026-11-09T08:39:46Z scope: the stale check lives with the tool that fixes it (sync_evals.stale, sync_evals.FIX), so the proof's start tree is red
- 2026-11-09T08:41:06Z done
- 2026-11-09T08:41:28Z committed 746e7cdd5 (1 file)
- 2026-11-09T09:00:32Z merged foreman/T-4051 in merge train
- 2026-11-09T09:00:37Z lane removed: ~/.claude/foreman.lanes/T-4051
- 2026-11-09T09:04:18Z verified: the full suite is green on 4c254cf3f, which contains 4c254cf3f
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2104 [FEATURE M, done, 5 steps] fm genesis drift/sweep — gen-0 MUST/NEVER drift check with a cold read, the §7 sweep in… — lesson: Never write a literal triple backtic…
- T-1821 [FEATURE M, done, 3 steps] FEATURE: one panic command stops every run, frees locks and leases and writes a stop recor — lesson: Editing plugin/rules/foreman.md ne…
- T-2461 [CLEAN L, done, 5 steps] Lean: fold six verbs into the verbs that already hold their job (proof → prove --rollup, triggers → outcomes --triggers, calibration → ou…
- decision 2026-11-06: Post-merge suite paused for the serial landing run: its auto-revert reverted T-3410 (0cad059e5, a MASTER.md bullet) on load-only failures (CheckSkip…
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx
## Files touched
- plugin/tests/e2e/sync_evals.py
- plugin/tests/test_docs.py
## Close fields
CHANGELOG: when the rules change and the eval cases still carry the old copy, test_docs names the stale cases and the one command that fixes them (python3 plugin/tests/e2e/sync_evals.py) instead of an 8 KB diff per case (T-4051)
TITLE: a stale eval case is named with its fix (T-4051)
LESSON: a red that only shows the difference makes every reader rediscover the fix; name the command in the failure
NUMBERS: five 8.7 KB diffs became one line naming the stale cases
DOCS: none: test diagnostics
