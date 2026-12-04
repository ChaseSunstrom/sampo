---
id: T-3346
type: FEATURE
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/doctor.py, plugin/tests/test_doctor.py, CHANGELOG.md, .fm-scratch/**, .sampo/archive, .sampo/decisions.md, .sampo/fixes.md, .sampo/fleet, .sampo/fleet.md, .sampo/README.md, .sampo/research, .sampo/tasks, scripts/probe-plugin-rename.sh]
depends_on: []
source: discovered
created: 2026-11-06T05:11:39Z
updated: 2026-11-07T13:51:24Z
predict_minutes: 2
predict_attempts: 1
plan0_at: 2026-11-06T05:52:23Z
plan0_scope: [plugin/lib/sampo/doctor.py, plugin/tests/test_doctor.py, CHANGELOG.md]
builder_returned: 2026-11-06T06:33:41Z
base: 594e3403aaf7e5d4ca1a3a48c6acff56625f350f
base_tree: 82097f790409983e47cb4e6e8eec9beeb04c5edb
group: MCP 2026-07-28 protocol support
lane_stop: merged 2026-11-07T13:50:53Z
verified: ok
unproven: [typed]
---
# sampo doctor warns on MCP servers configured with the deprecated HTTP+SSE transport (MCP 2026-07-28 reclassified it Deprecated, eligible for removal)
## Raw request
> Verify MCP 2026-07-28 spec changes (stateless, no handshake, SSE deprecated, Tasks and Apps as extensions; reported by theregister.com and developersdigest.tech, not yet read from the spec) and, if confirmed, add a sampo doctor check that flags configured MCP servers on SSE or pre-2026-07-28 protocol versions
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a .claude.json fixture with one type=sse and one type=http server yields exactly one warning naming the sse server, citing https://modelcontextprotocol.io/specification/2026-07-28/changelog; project .mcp.json is read too; no network or process spawn — verify with `python3 plugin/tests/run.py test_doctor`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] fixture test, red
2. [x] check_mcp_transport walking the mcpServers dicts _supply already walks (doctor.py:2146)
## Resume here
## Docs impact
the lane diff carries its own doc edits (merged as reviewed); a CHANGELOG line is added here
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_doctor McpTransport` → ✗ exit 1 · Ran 115 tests in 64.4s (45 jobs, 16 at a time; slowest: ViewsRepair 9s, LockProbe 4s, Command 4s) / FAILED (1 classes: test_doctor.McpTransport) (ran] (tree 988967955c04] (world 2f1906870a] (2026-11-06T05:53:54Z)
- (step 2) `python3 plugin/tests/run.py test_doctor` → exit 0 · Ran 115 tests in 630.3s (45 jobs, 16 at a time; slowest: ViewsRepair 48s, Timing 4s, LockProbe 4s) / OK (ran] (tree 31d4a23afdf2] (world 2f1906870a] (2026-11-06T06:04:40Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_doctor test_left_out test_models test_rename_scan && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · Ran 217 tests in 384.0s (76 jobs, 16 at a time; slowest: ViewsRepair 7s, RenameScan.test_no_fm_only_command_regex 6s, Bench 5s) / FAILED (1 classes: test_left_out.LeftOut) (ran] (tree 31d4a23afdf2] (world 2f1906870a] (2026-11-06T06:19:15Z)
- (step 2) `python3 plugin/tests/run.py test_left_out` → ✗ exit 1 · Ran 3 tests in 4.3s (1 jobs, 16 at a time; slowest: LeftOut 0s) / FAILED (1 classes: test_left_out.LeftOut) (ran] (tree 31d4a23afdf2] (world 2f1906870a] (2026-11-06T06:21:08Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_doctor test_left_out test_models test_rename_scan && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · Ran 221 tests in 303.0s (71 jobs, 16 at a time; slowest: RenameScan.test_no_fm_only_command_regex 6s, ViewsRepair 5s, LockProbe 3s) / FAILED (1 classes: test_left_out.LeftOut) (ran] (tree 27ce7a873d3c] (world 2f1906870a] (2026-11-06T06:33:19Z)
- (audit self) `builder lane reviewed by one fm-reviewer before merge; its should-level findings fixed by the builder in a further round and committed; merged diff re-read at merge` → no open findings [tree 3a53bbf44bf9] (2026-11-07T13:50:55Z)
- (ac 1) `python3 plugin/tests/run.py test_doctor` → exit 0 · Ran 127 tests in 5.1s (52 jobs, 16 at a time; slowest: ViewsRepair 5s, LockProbe 3s, Timing.test_json_and_verbose_carry_the_timings 2s) / OK [ran] [tree 3a53bbf44bf9] [world 2f1906870a] (2026-11-07T13:51:04Z)
- (audit intent) `lane review before merge, review findings fixed in a further round; self audit after the merge` → one fm-reviewer checked each criterion against its test before merge; FIX FIRST items were fixed and committed by the builder [tree 3a53bbf44bf9] (2026-11-07T13:51:04Z)
- (audit edge) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the reviewer's edge findings were fixed in the builder's further round or captured [tree 3a53bbf44bf9] (2026-11-07T13:51:04Z)
- (audit adversary) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the lane's own diff had one fm-reviewer pass before merge (security-focused where it touched the guard or hooks); the other security-sensitive hits are .sampo/ sync-mirror task notes from the 63f19d902 mirror move (state text, no code), which the commit secret scan covers [tree 3a53bbf44bf9] (2026-11-07T13:51:04Z)
- (audit self) `lane review before merge, review findings fixed in a further round; self audit after the merge` → no findings [tree 3a53bbf44bf9] (2026-11-07T13:51:04Z)
## Log
- 2026-11-06T05:11:39Z created
- 2026-11-06T05:49:43Z planned from capture
- 2026-11-06T05:52:21Z focused
- 2026-11-06T05:52:23Z predicted from its closes: 2 min, 1 attempt(s)
- 2026-11-06T17:39:30Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-aca35f4f80860e1f6 (branch worktree-agent-aca35f4f80860e1f6 kept: not merged); dropped: relocated beside the repo: the train left it out on a conflict and the Ward refuses git merge under .claude/worktrees; its branch is kept and merged into the new lane
- 2026-11-06T17:39:31Z lane: ~/.claude/foreman.lanes/T-3346 on foreman/T-3346
- 2026-11-06T17:40:27Z focused
- 2026-11-07T13:50:53Z merged foreman/T-3346 in merge train
- 2026-11-07T13:50:55Z set scope=['plugin/lib/sampo/doctor.py', 'plugin/tests/test_doctor.py', 'CHANGELOG.md', '.fm-scratch/**', '.sampo/archive', '.sampo/decisions.md', '.sampo/fixes.md', '.sampo/fleet', '.sampo/fleet.md', '.sampo/README.md', '.sampo/research', '.sampo/tasks', 'scripts/probe-plugin-rename.sh']
- 2026-11-07T13:50:55Z scope: widened at merge to the reviewed lane's own diff (93b206104), the CHANGELOG line this close adds, the builder's gitignored .fm-scratch files, and .sampo/** (the sync mirror moved from .foreman/ in 63f19d902), and scripts/probe-plugin-rename.sh (an untracked stray copy T-3549 removed between closes; a base taken before that counts its removal)
- 2026-11-07T13:51:21Z done
- 2026-11-07T13:51:23Z committed 1a3a08f3c (1 file)
- 2026-11-07T13:51:24Z lane removed: ~/.claude/foreman.lanes/T-3346; dropped: merged and closed
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3359 [FEATURE M, planned, 2 steps] Sampo's own MCP server speaks the 2026-07-28 protocol: stateless (no initialize handshake required), server/discover, the protocol v…
- playbook Deprecation: announce, shim, remove (fm playbooks show clean/deprecation)
- T-3222 [FEATURE L, done, 5 steps] Network and filesystem sandboxing as a Sampo feature: one sampo sandbox verb that turns… — lesson: running the whole suite inside the n…
- decision 2026-10-22: [costly] Accepted the plugin supply baseline on 2026-10-22: code-review, context7, frontend-design, security-guidance, skill-creator (claude-plugins…
- similar past tasks were L: consider --tier L
- the similar finished task took 5 steps
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_doctor.py
## Preflight
Changed in scope since this was planned (2026-11-06): CHANGELOG.md, plugin/lib/sampo/doctor.py, plugin/tests/test_doctor.py; re-ground the plan against them before editing
## Lessons
- none: a reviewed builder lane; its lessons are in the builder's report and the review findings
## Plan gaps
- failed first: step 1 fixture test, red
## Files touched
- plugin/tests/test_doctor.py
- plugin/lib/sampo/doctor.py
- CHANGELOG.md
