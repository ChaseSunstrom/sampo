---
id: T-5831
type: SECURITY
tier: M
status: planned
priority: urgent
scope: [plugin/lib/fmguard.py, plugin/tests/test_guard_exec_vectors.py, plugin/tests/test_guard_sampo.py, plugin/tests/test_guard.py, plugin/tests/test_guard_overrefusal.py, plugin/tests/test_guard_pipes.py, plugin/tests/test_guard_verb.py, CHANGELOG.md, docs/map/files-lib-2.md]
depends_on: [T-5766]
source: user
created: 2026-11-22T11:47:51Z
updated: 2026-12-03T05:39:48Z
asked: derived
builder_model: sonnet
predict_minutes: 9
predict_attempts: 1
plan0_at: 2026-11-22T14:15:10Z
plan0_scope: []
pilot_for: 2026-11-29T17:11:56Z
review_tree: c1300cc7b472
ptier: risky
ptier_why: SECURITY; sensitive: plugin/lib/fmguard.py, plugin/lib/sampo/cardauthor.py, plugin/tests/test_cardauthor.py, 3 left out; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard.py, plugin/tests/test_guard_overrefusal.py, 3 left out
plan_verify: [python3 plugin/tests/test_guard_exec_vectors.py, python3 plugin/tests/test_guard_sampo.py]
base: f97fe0b015b65da696266c9d02b412be54f0039a
base_tree: 40dbbca00c5c45970b87b212d822531f9d002467
pilot_started: 1795869818
resolves: [uncommitted@2026-11-28T01:59:00Z, uncommitted@2026-11-28T03:31:16Z, changes_asked@2026-11-28T12:43:39Z]
run_kept: ~/.claude/foreman/.claude/worktrees/agent-a0b5b224386133f17
pilot_reason: changes needed: intent, adversary after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
pilot_done_at: 2026-11-29T18:30:28Z
pilot_exc_tip: a03295910b6c7068c30d42edb9dd60684f939787
pilot_exc_tries: 1
pilot_tip: 8c9a5677d2d9054e8efd65b5e4c73cb9a717dd80
pilot_code: f763ae50c11c
pilot_ok: [edge:8c9a5677d2d9054e8efd65b5e4c73cb9a717dd80, operator:8c9a5677d2d9054e8efd65b5e4c73cb9a717dd80, maintainer:8c9a5677d2d9054e8efd65b5e4c73cb9a717dd80]
pilot_inputs: 965ba9d395bc9099d16eed4fafa533b8252e8df674451adfac76c5f5637d88ec
changes_asked: lane-pilot
changes_asked_tree: c1300cc7b472
resume_why: the lane pilot asked for changes (intent, adversary after 1 fix round) and nothing took them up; open findings: (intent): MEDIUM plugin/lib/fmguard.py:8261 `env -i sampo status` (and any `env -i`/`exec -c` that starts sampo) is refused as an unauthorizable self-authorize even when / +18 more findings (sampo task show T-5831); the pilot's findings: changes needed: intent, adversary after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
pilot_exc_code: f763ae50c11c
pilot_exc_at: 2026-11-29T18:30:28Z
returned_tip: 
lane_branch: worktree-agent-a0b5b224386133f17
pilot_outcome: exception
pilot_done_for: 2026-11-29T17:11:56Z
pilot_done_tip: a03295910b6c7068c30d42edb9dd60684f939787
changes_asked_at: 2026-11-29T18:26:01Z
parked_tip: c0c852f34b046dc53f517640e399405bb523f870
parked_for: T-10026
---
# fmguard: unsetting FOREMAN_PILOT_HEADLESS (unset, env -u, env -i, exec -c) before sampo is refused like CLAUDECODE
## Raw request
> fmguard: unsetting FOREMAN_PILOT_HEADLESS (unset, env -u, env -i, exec -c) before sampo is refused like CLAUDECODE
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] unset/env -u/--unset=/env -i/exec -c forms of FOREMAN_PILOT_HEADLESS with sampo are refused — verify with `python3 plugin/tests/run.py test_guard_sampo -k pilot_headless_unset`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] reuse the _CC_NAME unset handling (~fmguard.py:6264) for FOREMAN_PILOT_HEADLESS; note: the PreToolUse hook keeps the marker (Claude Code's env), only a sampo verb's in-process builder_confine could drop; after T-5766 lands
## Resume here
<!-- auto -->
- 2026-11-29T19:33:48Z steps 1/1 done
- git: worktree-agent-a0b5b224386133f17; 2 uncommitted: plugin/lib/fmguard.py, plugin/tests/test_guard_sampo.py
- touched since last checkpoint: ~/.cache/claude-ops/t5831rows.txt, ~/.cache/claude-ops/t5831edit4.py, ~/.cache/claude-ops/t5831edit5.py, ~/.cache/claude-ops/t5831rows2.txt, plugin/tests/test_guard_sampo.py, ~/.cache/claude-ops/t5831edit6.py, ~/.cache/claude-ops/t5831rows3.txt, plugin/lib/fmguard.py
- failures met: failed class: test_guard_overrefusal.heredocfiltertail; failed class: test_guard_overrefusal.interpretertext; failed class: test_guard_pipes.braces
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_guard_sampo -k pilot_headless_unset 2>&1 | tail -60` → ✗ exit 1 · Ran 5 tests in 2.3s (1 jobs, 16 at a time; slowest: PilotHeadlessUnset 0s; cpu 1.4 s) / FAILED (1 classes: test_guard_sampo.PilotHeadlessUnset) [ran] [tree 32f4660dded4] [world c30dcdb9a4] (2026-11-22T14:20:41Z)
- (step 1) `python3 plugin/tests/run.py test_guard_sampo -k pilot_headless_unset` → exit 0 · Ran 5 tests in 1.7s (1 jobs, 16 at a time; slowest: PilotHeadlessUnset 0s; cpu 1.3 s) / OK [ran] [tree 30ea459ca876] [world c30dcdb9a4] [rewound] (2026-11-22T14:26:53Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_sampo -k pilot_headless_unset` → exit 0 · Ran 5 tests in 3.0s (1 jobs, 16 at a time; slowest: PilotHeadlessUnset 1s; cpu 1.4 s) / OK [ran] [tree 30ea459ca876] [world c30dcdb9a4] (2026-11-22T14:27:00Z)
- `python3 plugin/tests/run.py test_guard_sampo -k pilot_headless_unset` → ✗ exit 1 · Ran 5 tests in 9.7s (1 jobs, 16 at a time; slowest: PilotHeadlessUnset 0s; cpu 5.7 s) / FAILED (1 classes: test_guard_sampo.PilotHeadlessUnset) (start tree + this task's tests) [ran] [tree 30ea459ca876] [world c30dcdb9a4] (2026-11-22T14:27:18Z)
- `python3 plugin/tests/run.py test_guard_sampo -k pilot_headless_unset` → exit 0 · Ran 5 tests in 2.4s (1 jobs, 16 at a time; slowest: PilotHeadlessUnset 0s; cpu 1.3 s) / OK [ran] [tree 30ea459ca876] [world c30dcdb9a4] (2026-11-22T14:27:18Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_sampo -k pilot_headless_unset 2>&1 | tail -60` → ✗ exit 1 · Ran 5 tests in 23.4s (1 jobs, 16 at a time; slowest: PilotHeadlessUnset 11s; cpu 11.1 s) / FAILED (1 classes: test_guard_sampo.PilotHeadlessUnset) [ran] [tree 90a4d761916d] [world c30dcdb9a4] (2026-11-22T14:42:12Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_sampo -k pilot_headless_unset 2>&1 | grep -v "^$" | head -70` → ✗ exit 1 · Ran 5 tests in 40.7s (1 jobs, 16 at a time; slowest: PilotHeadlessUnset 11s; cpu 11.0 s; waited 18 s of 41 s wall for a slot (43%), 18 s summed over jobs) / FAILED (1 classes: test_guard_sampo.PilotHeadlessUnset) [ran] [tree b8c4816cbfff] [world c30dcdb9a4] (2026-11-22T14:43:19Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_sampo -k pilot_headless_unset 2>&1 | grep -v "^$" | head -50` → exit 0 · Ran 5 tests in 12.4s (1 jobs, 16 at a time; slowest: PilotHeadlessUnset 11s; cpu 11.0 s) / OK [ran] [tree 542ac68ee02a] [world c30dcdb9a4] (2026-11-22T14:44:33Z)
- (step 1) `python3 plugin/tests/run.py test_guard_sampo -k PilotHeadlessUnset` → exit 0 · Ran 5 tests in 12.0s (1 jobs, 16 at a time; slowest: PilotHeadlessUnset 11s; cpu 10.1 s) / OK [ran] [tree 4561730e697b] [world c30dcdb9a4] [rewound] (2026-11-22T15:02:28Z)
- (step 1) `python3 plugin/tests/run.py test_guard_sampo -k PilotHeadlessUnset` → ✗ exit 1 · Ran 5 tests in 22.3s (1 jobs, 16 at a time; slowest: PilotHeadlessUnset 11s; cpu 10.6 s) / FAILED (1 classes: test_guard_sampo.PilotHeadlessUnset) [ran] [tree 8c8bb3e50445] [world c30dcdb9a4] [rewound] (2026-11-22T15:07:46Z)
- (step 1) `python3 plugin/tests/run.py test_guard_sampo -k PilotHeadlessUnset` → exit 0 · Ran 5 tests in 12.7s (1 jobs, 16 at a time; slowest: PilotHeadlessUnset 11s; cpu 10.6 s) / OK [ran] [tree 022670649e1c] [world c30dcdb9a4] [rewound] (2026-11-22T15:21:59Z)
- (audit intent) `builder: test_guard_sampo -k PilotHeadlessUnset 5 OK (evidence step 1); guard suite test_guard_sampo test_guard test_guard_verb test_guard_pipes test_guard_overrefusal test_left_out test_docs 869 OK; EnvClassified OK` → pass: dropping FOREMAN_PILOT_HEADLESS or CLAUDECODE before sampo is refused across arithmetic, printf -v, globs, subscripts, env -i, resetters behind wrappers, runner arguments and interpreter code [tree 022670649e1c] (2026-11-22T15:23:33Z)
- (audit adversary) `opus review round 1, automated reviews of rounds 1 and 2; all findings fixed fail-closed in rounds 2 and 3` → pass: a whole-word backstop beside the precise parse; the marker is documented as a guard-rail, and T-5860 (session ancestry + narrowed tools) is the real confinement [tree 022670649e1c] (2026-11-22T15:23:33Z)
- (audit edge) `checked must-pass commands` → pass: grep/git log -S sudo, sampo task new naming sudo, bash -o pipefail without sampo, os.environ.pop of another name all pass [tree 022670649e1c] (2026-11-22T15:23:33Z)
- (audit operator) `checked cost` → pass: regex and token scans per Bash call only [tree 022670649e1c] (2026-11-22T15:23:34Z)
- (audit maintainer) `read _clears_env_runs_sampo, _arg_is_code, _code_drops_env` → pass: residual over-refusals listed in the code; five test expectations moved to self-authorize with reasons [tree 022670649e1c] (2026-11-22T15:23:34Z)
- (step 1) `python3 plugin/tests/run.py test_guard_sampo -k pilot_headless_unset` → exit 0 · Ran 5 tests in 12.0s (1 jobs, 16 at a time; slowest: PilotHeadlessUnset 11s; cpu 11.6 s) / OK [ran] [tree cc59a78f6ca3] [world c30dcdb9a4] (2026-11-28T01:31:35Z)
- (step 1) `python3 plugin/tests/run.py test_guard_sampo -k pilot_headless_unset` → exit 0 · Ran 5 tests in 9.1s (1 jobs, 16 at a time; slowest: PilotHeadlessUnset 8s; cpu 8.7 s) / OK [ran] [tree 4bcd6632a6a6] [world c30dcdb9a4] (2026-11-28T01:42:24Z)
- (step 1) `python3 plugin/tests/run.py test_guard_sampo -k pilot_headless_unset` → exit 0 · Ran 5 tests in 6.4s (1 jobs, 16 at a time; slowest: PilotHeadlessUnset 6s; cpu 6.1 s) / OK [ran] [tree 35a7f8a4e915] [world c30dcdb9a4] (2026-11-28T01:53:36Z)
- (step 1) `python3 plugin/tests/run.py test_guard_sampo -k pilot_headless_unset` → exit 0 · Ran 5 tests in 11.9s (1 jobs, 16 at a time; slowest: PilotHeadlessUnset 11s; cpu 11.5 s) / OK [ran] [tree 4758d8cf7a2b] [world c30dcdb9a4] (2026-11-28T02:03:14Z)
- (step 1) `python3 plugin/tests/run.py test_guard_sampo -k pilot_headless_unset` → exit 0 · Ran 5 tests in 12.4s (1 jobs, 16 at a time; slowest: PilotHeadlessUnset 11s; cpu 11.9 s) / OK [ran] [tree c72502a668df] [world c30dcdb9a4] (2026-11-28T02:20:30Z)
- (step 1) `python3 plugin/tests/run.py test_guard_sampo -k pilot_headless_unset` → exit 0 · Ran 5 tests in 12.0s (1 jobs, 16 at a time; slowest: PilotHeadlessUnset 11s; cpu 11.7 s) / OK [ran] [tree c72502a668df] [world c30dcdb9a4] (2026-11-28T02:22:33Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_sampo -k pilot_headless_unset` → exit 0 · Ran 5 tests in 12.2s (1 jobs, 16 at a time; slowest: PilotHeadlessUnset 11s; cpu 11.6 s) / OK [ran] [tree c72502a668df5a0ec0333d8525d7ba66f398e2d7] [world c30dcdb9a4] (2026-11-28T02:25:08Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree c72502a668df] (2026-11-28T03:09:32Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree c72502a668df] (2026-11-28T03:09:32Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_sampo -k pilot_headless_unset` → exit 0 · Ran 5 tests in 18.6s (1 jobs, 16 at a time; slowest: PilotHeadlessUnset 12s; cpu 15.4 s) / OK [ran] [tree 19479d34302a83f0ec5e4ab0256717b2ccb87535] [world c30dcdb9a4] (2026-11-28T03:12:57Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_sampo -k pilot_headless_unset` → exit 0 · Ran 5 tests in 10.8s (1 jobs, 16 at a time; slowest: PilotHeadlessUnset 10s; cpu 10.0 s) / OK [ran] [tree 72fe7cdf09ff4f524d026efa032de64ae7ee7424] [world c30dcdb9a4] (2026-11-28T03:35:07Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_sampo -k pilot_headless_unset` → exit 0 · Ran 5 tests in 13.0s (1 jobs, 16 at a time; slowest: PilotHeadlessUnset 11s; cpu 10.4 s) / OK [ran] [tree e9966d7451e876843339c3f5b80bb78dff911bc8] [world c30dcdb9a4] (2026-11-28T04:02:38Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree e9966d7451e8] (2026-11-28T04:16:27Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree e9966d7451e8] (2026-11-28T04:16:27Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree e9966d7451e8] (2026-11-28T05:20:44Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree e9966d7451e8] (2026-11-28T05:20:44Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree e9966d7451e8] (2026-11-28T06:19:36Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree e9966d7451e8] (2026-11-28T06:19:36Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree e9966d7451e8] (2026-11-28T09:40:21Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree e9966d7451e8] (2026-11-28T09:40:22Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree e9966d7451e8] (2026-11-28T12:31:31Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree e9966d7451e8] (2026-11-28T12:31:32Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree e9966d7451e8] (2026-11-28T12:31:32Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree e93dcbb572ce] (2026-11-28T12:40:23Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree e93dcbb572ce] (2026-11-28T12:40:24Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree e93dcbb572ce] (2026-11-28T12:43:29Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree b3c96640fadc] (2026-11-28T13:15:18Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree b3c96640fadc] (2026-11-28T13:15:18Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree b3c96640fadc] (2026-11-28T13:15:19Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree b3c96640fadc] (2026-11-28T13:18:13Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree b3c96640fadc] (2026-11-28T13:18:14Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree b3c96640fadc] (2026-11-28T13:18:14Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree d05937567e72] (2026-11-28T13:30:34Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree d05937567e72] (2026-11-28T13:30:35Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree d05937567e72] (2026-11-28T13:30:35Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree d05937567e72] (2026-11-28T13:32:11Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree d05937567e72] (2026-11-28T13:32:12Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree d05937567e72] (2026-11-28T17:35:53Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree d05937567e72] (2026-11-28T17:35:53Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree d05937567e72] (2026-11-28T22:06:00Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree d05937567e72] (2026-11-28T22:06:01Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree d05937567e72] (2026-11-29T05:44:49Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree d05937567e72] (2026-11-29T05:44:50Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree d05937567e72] (2026-11-29T05:44:50Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree d05937567e72] (2026-11-29T05:44:50Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree d05937567e72] (2026-11-29T06:37:33Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree d05937567e72] (2026-11-29T06:37:33Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree d05937567e72] (2026-11-29T06:37:33Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree d05937567e72] (2026-11-29T06:37:33Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree d05937567e72] (2026-11-29T08:30:57Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree d05937567e72] (2026-11-29T08:30:57Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree d05937567e72] (2026-11-29T08:30:58Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree d05937567e72] (2026-11-29T08:30:59Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_sampo -k pilot_headless_unset` → ✗ exit 1 · run.py: no test matches test_guard_sampo with -k pilot_headless_unset [ran] [world c30dcdb9a4] (2026-11-29T17:13:35Z)
- (ac 1) `timeout 590 python3 plugin/tests/run.py test_guard_sampo -k pilot_headless_unset` → ✗ exit 1 · Ran 6 tests in 55.1s (1 jobs, 16 at a time; slowest: PilotHeadlessUnset 13s; cpu 16.7 s; waited 23 s of 55 s wall for a slot (43%), 23 s summed over jobs) / FAILED (1 classes: test_guard_sampo.PilotHeadlessUnset) [ran] [tree f4fee2a314da] [world c30dcdb9a4] (2026-11-29T17:17:09Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_sampo -k pilot_headless_unset` → exit 0 · Ran 6 tests in 16.1s (1 jobs, 16 at a time; slowest: PilotHeadlessUnset 12s; cpu 11.9 s) / OK [ran] [tree 9b98c15db13d] [world c30dcdb9a4] (2026-11-29T17:27:25Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_sampo -k pilot_headless_unset` → exit 0 · Ran 6 tests in 19.9s (1 jobs, 16 at a time; slowest: PilotHeadlessUnset 13s; cpu 12.1 s; waited 5 s of 20 s wall for a slot (26%), 5 s summed over jobs) / OK [ran] [tree a92959370b46] [world c30dcdb9a4] (2026-11-29T17:38:13Z)
- (ac 1) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_guard_sampo -k pilot_headless_unset` → exit 0 · Ran 6 tests in 9.5s (1 jobs, 16 at a time; slowest: PilotHeadlessUnset 8s; cpu 9.2 s) / OK [ran] [tree a92959370b46] [world c30dcdb9a4] (2026-11-29T17:46:18Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a92959370b46] (2026-11-29T18:24:09Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree a92959370b46] (2026-11-29T18:24:09Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree a92959370b46] (2026-11-29T18:30:23Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree a92959370b46] (2026-11-29T18:30:24Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree c1300cc7b472] (2026-11-29T18:30:46Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree c1300cc7b472] (2026-11-29T18:30:46Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree c1300cc7b472] (2026-11-29T18:30:47Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_sampo -k pilot_headless_unset 2>&1 | grep -E "^(FAIL|ERROR|AssertionError| File| )|Error" | head -30` → ✗ exit 1 · FAILED (failures=2) / FAILED (1 classes: test_guard_sampo.PilotHeadlessUnset) [ran] [tree 80be53594c89] [world c30dcdb9a4] (2026-11-29T19:19:51Z)
## Log
- 2026-11-22T11:47:51Z created
- 2026-11-22T11:47:56Z set depends_on=['T-5766'], priority=urgent
- 2026-11-22T12:20:35Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5831.builder.md
- 2026-11-22T14:14:51Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5831.builder.md
- 2026-11-22T14:15:10Z focused
- 2026-11-22T14:15:10Z predicted from its closes: 9 min, 1 attempt(s)
- 2026-11-22T14:28:45Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-22T15:02:55Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T15:22:25Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T16:05:31Z left out of a merge train: its merge turns the repo-shape classes red (test_fast_equiv.Passthrough)
- 2026-11-22T16:05:33Z land: parked: its merge turns the repo-shape classes red (test_fast_equiv.Passthrough)
- 2026-11-22T18:58:49Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a2ceb7a0ae1c8e1c4 removed, work kept on worktree-agent-a2ceb7a0ae1c8e1c4 — recovery 1 of 2: red after merge
- 2026-11-22T18:58:51Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5831.builder.md
- 2026-11-27T09:58:37Z planning pass: scope plugin/lib/fmguard.py, plugin/tests/test_guard_exec_vectors.py, plugin/tests/test_guard_sampo.py, plugin/tests/test_guard.py
- 2026-11-28T01:21:46Z lane: ~/.claude/foreman.lanes/T-5831 on foreman/T-5831
- 2026-11-28T01:21:47Z focused
- 2026-11-28T01:21:54Z rewind: the working files (tree 77b602d396a5) are back to before the proof of step(s) 1: reopened, their proofs kept as rewound
- 2026-11-28T01:31:22Z scope: the builder's merge also updates test_guard_overrefusal, test_guard_pipes, test_guard_verb (five test expectations moved to self-authorize, with reasons); in scope as the guard's own tests
- 2026-11-28T01:42:30Z follow-ups settled: f-64056148 captured T-7547
- 2026-11-28T01:52:41Z scope: test_guard_pipes IfsReview2 row for read "$n" moved to self-authorize: the shared _hides_env read rule (T-5831 round 2: read $N can set FOREMAN_PILOT_HEADLESS) is the same rule that makes the computed name self-authorize for the marker
- 2026-11-28T02:24:54Z lane pilot: a headless agent resolved the stopped lane; it returns to the review
- 2026-11-28T02:25:10Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-28T03:24:25Z lane pilot: reviewed at 4d343a2aab23, changes needed: waiting for the builder's next commit
- 2026-11-28T04:02:24Z lane pilot: a headless agent resolved the stopped lane; it returns to the review
- 2026-11-28T04:16:28Z lane pilot: fm audit run: no verdict for intent (refused: its Read or Grep was denied again, so it has no verdict, finding or audit); fm audit run: no verdict for intent (refused: its Read or Grep was denied, and the retry was not run: budget: audit would spend about $0.20; today $131.25 of $130.00 is spent; or
- 2026-11-28T05:20:45Z lane pilot: budget: audit would spend about $0.20; today $131.25 of $130.00 is spent; or raise it: fm budget set --day N --because "<why>"
- 2026-11-28T06:19:36Z lane pilot: fm audit run: no verdict for intent (refused: its Read or Grep was denied again, so it has no verdict, finding or audit)
- 2026-11-28T12:43:31Z lane pilot: changes needed: intent, adversary, edge, operator after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-28T12:58:20Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-11-28T13:30:36Z lane pilot: changes needed: intent, adversary after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-28T13:31:36Z blocked: the lane pilot asked for changes (intent, adversary after 1 fix round) and nothing took them up; open findings: (adversary): MEDIUM plugin/lib/fmguard.py:12370 In _script_verdict read(), a Python file is checked only by _spawned_com / (operator): LOW plugin/lib/fmguard.py:8162 With FOREMAN_PILOT_HEADLESS and SAMPO_PILOT_HEADLESS both unset, a Claude Bas / +11 more findings (sampo task show T-5831) (resumed 2 times by the queue runner: no more resumes)
- 2026-11-28T14:01:35Z lane pilot: reviewed at 0b438d1ea0ad, changes needed: waiting for the builder's next commit
- 2026-11-28T14:51:05Z lane pilot: reviewed at 0b438d1ea0ad, changes needed: waiting for the builder's next commit
- 2026-11-28T15:55:09Z lane pilot: reviewed at 0b438d1ea0ad, changes needed: waiting for the builder's next commit
- 2026-11-28T22:08:20Z lane pilot: reviewed at 0b438d1ea0ad, changes needed: waiting for the builder's next commit
- 2026-11-28T22:53:49Z lane pilot: reviewed at 0b438d1ea0ad, changes needed: waiting for the builder's next commit
- 2026-11-29T03:19:51Z lane pilot: reviewed at 0b438d1ea0ad, changes needed: waiting for the builder's next commit
- 2026-11-29T04:18:36Z lane pilot: reviewed at 0b438d1ea0ad, changes needed: waiting for the builder's next commit
- 2026-11-29T05:03:51Z lane pilot: reviewed at 0b438d1ea0ad, changes needed: waiting for the builder's next commit
- 2026-11-29T05:55:36Z lane pilot: reviewed at 0b438d1ea0ad, changes needed: waiting for the builder's next commit
- 2026-11-29T06:57:20Z lane pilot: reviewed at 0b438d1ea0ad, changes needed: waiting for the builder's next commit
- 2026-11-29T07:50:05Z lane pilot: reviewed at 0b438d1ea0ad, changes needed: waiting for the builder's next commit
- 2026-11-29T08:57:37Z lane pilot: reviewed at 0b438d1ea0ad, changes needed: waiting for the builder's next commit
- 2026-11-29T10:29:56Z lane pilot: reviewed at 0b438d1ea0ad, changes needed: waiting for the builder's next commit
- 2026-11-29T12:15:49Z lane pilot: reviewed at 0b438d1ea0ad, changes needed: waiting for the builder's next commit
- 2026-11-29T13:39:25Z lane pilot: reviewed at 0b438d1ea0ad, changes needed: waiting for the builder's next commit
- 2026-11-29T14:42:24Z lane pilot: reviewed at 0b438d1ea0ad, changes needed: waiting for the builder's next commit
- 2026-11-29T15:45:52Z lane pilot: reviewed at 0b438d1ea0ad, changes needed: waiting for the builder's next commit
- 2026-11-29T16:32:55Z lane pilot: reviewed at 0b438d1ea0ad, changes needed: waiting for the builder's next commit
- 2026-11-29T16:47:52Z builder stopped: lane ~/.claude/foreman.lanes/T-5831 removed, work kept on foreman/T-5831
- 2026-11-29T16:48:00Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5831.builder.md
- 2026-11-29T16:59:32Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a6eef9eef1635c0ed: its start point is now this checkout's (was b7f279318); work done in the other is not in this diff
- 2026-11-29T16:59:32Z focused
- 2026-11-29T16:59:48Z focused
- 2026-11-29T17:00:35Z lane pilot: a git attributes file names a driver: the lane's worktree could not be scanned for links and attributes
- 2026-11-29T17:11:57Z lane pilot: its lane worktree is gone
- 2026-11-29T17:13:26Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a6eef9eef1635c0ed (branch foreman/T-5831 kept: not merged)
- 2026-11-29T17:13:48Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5831.builder.md
- 2026-11-29T17:14:39Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a0b5b224386133f17: its start point is now this checkout's (was f97fe0b01); work done in the other is not in this diff
- 2026-11-29T17:14:39Z focused
- 2026-11-29T17:14:50Z focused
- 2026-11-29T18:30:28Z lane pilot: tip moved during review (lane was at a03295910b6c, now 8c9a5677d2d9); nothing accepted, rerun the pilot
- 2026-11-29T18:37:37Z hypothesis: the 7 open intent/adversary findings come from 4 roots (live gate missing for env -i/exec -c, shlex not reading env -S escapes or nested env, arithmetic $x= only checked when the marker is in the same command, script files unread); probe shows all now refused live and env -i passes with no marker
- 2026-11-29T18:38:50Z set scope=['plugin/lib/fmguard.py', 'plugin/tests/test_guard_exec_vectors.py', 'plugin/tests/test_guard_sampo.py', 'plugin/tests/test_guard.py', 'plugin/tests/test_guard_overrefusal.py', 'plugin/tests/test_guard_pipes.py', 'plugin/tests/test_guard_verb.py', 'CHANGELOG.md', 'docs/map/files-lib-2.md']
- 2026-11-29T18:38:51Z scope: CHANGELOG and the map line, asked by the operator review findings; the three guard test files already carried moved expectations
- 2026-11-29T18:48:41Z follow-ups settled: f-1970fd34 x
- 2026-11-29T18:48:46Z round 2: python-only script read (O_NONBLOCK, regular files; shell scripts are the script reader's), dynamic arithmetic gated on a sampo word or a marker part, NativeBuild/ComputedVerb rows restored (no marker set there), map line under 2000. PluginChanges (T-8062) and DataPythonAfter (T-8159) fail on base f97fe0b015 too
- 2026-11-29T19:11:11Z round 2 committed (d6ea9d662a, bdab84ff97, HEAD): security-hook findings on the arithmetic rule fixed fail-closed. Guard suites 1093 tests: only PluginChanges (T-8062) and DataPythonAfter (T-8159) red, both red on base f97fe0b015. Ready for the main thread to finish (task finish refused inside a builder lane).
- 2026-11-29T19:24:15Z hypothesis: linear_time fails only on span count: ${b[n]} is now a span of the ${ scan and of the subscript-word scan; confirmed 6 spans, timing fine
- 2026-11-29T23:58:46Z blocked: T-5831 stopped a third time (stalled 15+ min) after 3 recoveries: attempt 1 at 2026-11-22T18:58:49Z (red after merge); attempt 2 at 2026-11-28T02:21:53Z (?); attempt 3 at 2026-11-29T18:34:36Z (?)
- 2026-11-29T23:59:25Z diagnosis at the recovery cap (third stall, 263 min, its Agent builder gone): the lane holds 244 uncommitted lines in plugin/lib/fmguard.py (_paren_spans/_arith_ctxs: a linear scan of every arithmetic context replacing the quadratic regex) and 26 in test_guard_sampo.py on top of round 2 (c0c852f34b); last finding: linear_time fails only on its span count (6 spans), timing fine. Next: a builder runs test_guard_sampo and the guard suites on the lane as it is (PluginChanges T-8062 and DataPythonAfter T-8159 are red on trunk, not this lane's), fixes the span-count expectation, commits, then one adversary review. Tier S understated it: about 500 guard lines, so M
- 2026-11-29T23:59:25Z set tier=M
- 2026-11-30T04:00:18Z reopened: its dependencies are closed
- 2026-12-02T11:12:06Z blocked: T-5831 stopped a third time (stalled 15+ min) after 3 recoveries: attempt 1 at 2026-11-22T18:58:49Z (red after merge); attempt 2 at 2026-11-28T02:21:53Z (?); attempt 3 at 2026-11-29T18:34:36Z (?)
- 2026-12-03T05:36:12Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a0b5b224386133f17 (branch foreman/T-5831, worktree-agent-a0b5b224386133f17 kept: not merged)
- 2026-12-03T05:39:48Z unblocked
## Follow-ups captured
- [captured T-7547] FIX: killpg with a non-zero signal in lib/sampo/drill.py:468 and lib/sampo/shadow.py:462 fails test_killguard TheShape (T-5900 shape; not from T-5831) (f-64056148 folded)
- [x] FEATURE: test_guard.DataPythonAfter red on trunk f97fe0b015: 'BASH_ENV=<tmp>/no-such-init.sh; curl … | python3 -c …' gives pipe-shell, the test expects system (found during T-5831; also fails without its diff) (f-1970fd34 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-2742 [FEATURE L, done, 9 steps] Rename Foreman to Sampo (SAMPO.md): sampo CLI, Smith, Rune, Moons, Louhi, Underworld and Ward, with every old name kept as an alias; a …
- T-1570 [SECURITY S, done, 2 steps] Guard: env -u CLAUDECODE (or CLAUDE_CODE_ENTRYPOINT) in front of an fm command makes fm ve
- decision 2026-10-22: T-1585: the guard refuses commands that name CLAUDECODE or CLAUDE_CODE_ENTRYPOINT to unset or override them, not a whole fresh environment (env -i, …
- research T-1585-review: Verdict: changes needed.** I could not run anything, so every finding is traced by reading `~/.claude/foreman/plugin/lib/fmguard.py`. T…
- similar finished tasks took 2–9 steps
## Close fields
CHANGELOG: fmguard refuses unset, env -u, env -i, exec -c, sudo and brace or glob forms that drop FOREMAN_PILOT_HEADLESS before a sampo verb, as it does for CLAUDECODE (T-5831).
TITLE: fmguard refuses dropping FOREMAN_PILOT_HEADLESS before sampo (T-5831)
LESSON: A marker the guard relies on needs the same unset, env -u and clean-env refusals as the one it was copied from; share one body so a new name gets every form.
NUMBERS: none: a guard rule with a test table, no measured metric
DOCS: none: no doc names the CLAUDECODE unset rule
LENSES: security: gaps listed above; tests: red first on 118 forms
## Preflight
Changed in scope since this was planned (2026-11-22): plugin/lib/fmguard.py, plugin/tests/test_guard.py, plugin/tests/test_guard_exec_vectors.py, plugin/tests/test_guard_sampo.py; re-ground the plan against them before editing
