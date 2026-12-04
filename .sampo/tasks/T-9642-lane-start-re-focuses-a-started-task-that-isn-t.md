---
id: T-9642
type: FIX
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T18:56:25Z
updated: 2026-12-03T07:01:12Z
asked: derived
lane_branch: worktree-agent-ae7b67b19c00509ba
base: d7218bb8a4af2c93f4d4fa0416d131fd9bec44db
base_tree: ba54498c33aab5601d9dc32b4732d498845c5c87
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-12-01T18:56:33Z
plan0_scope: []
builder_returned: 2026-12-01T18:59:34Z
returned_tip: a10a9991d9bb1ce8b9f8ba058b54c414d7aa3bb7
verify_gaps: []
pilot_for: 2026-12-01T18:59:34Z
pilot_reason: the self-change gate holds it: guard: python3 - <<'EOF' import re # core.py: the shared helper beside _wait_out p = "plugin/lib/sampo/cor…: base self-authorize, branch allow; guard: cd ~/.claude/foreman.lanes/T-6808 && python3 - <<'EOF' import re # core.py: the shared he…: base self-author
pilot_done_at: 2026-12-03T03:49:36Z
pilot_exc_tip: a10a9991d9bb1ce8b9f8ba058b54c414d7aa3bb7
pilot_exc_tries: 3
pilot_exc_code: 689ba8f5e534
pilot_exc_at: 2026-12-03T03:49:36Z
pilot_done_for: 2026-12-01T18:59:34Z
pilot_done_tip: a10a9991d9bb1ce8b9f8ba058b54c414d7aa3bb7
pilot_outcome: exception
---
# Lane start re-focuses a started task that isn't the lane's active one
## Raw request
> Lane start re-focuses a started task that isn't the lane's active one
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a started non-active lane task is focused again by sampo lane start — verify with `python3 plugin/tests/run.py test_lanes`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test then fix _start's lane_started branch  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 915 tests in 2260.7s (647 jobs, 14 at a time; slowest: BuilderChores 32s, Land 15s, HaikuDefault 10s; cpu 600.8 s; waited 2220 s of 2261 s wall for a slot (98%), 29744 s summed over jobs; left free slots to others: a priority run 224 s of 2261 s wall) / OK [ran] [tree d51a90d090e18cf9ff7666bf4b7d66aaa9a1df6a] [world c30dcdb9a4] (2026-12-01T19:37:19Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes` → ✗ exit 124 (timed out after 595.416s) · run.py: got a CPU slot after 94 s / timed out after 595.416s [ran] [world c30dcdb9a4] (2026-12-03T07:01:12Z)
## Log
- 2026-12-01T18:56:25Z created
- 2026-12-01T18:56:33Z focused
- 2026-12-01T18:56:33Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-12-01T18:56:43Z focused
- 2026-12-01T19:38:10Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-01T20:03:31Z lane pilot: the self-change gate holds it: guard: git log -2000 --format=%s HEAD > /tmp/t9304-subjects.txt 2>/dev/null; wc -l < /tmp/t9304-subjects.t…: base core, branch allow; guard: cd ~/.claude/foreman.lanes/T-9304 && git log -2000 --format=%s HEAD > /tmp/t9304-subjects…: base core, branch allow; g
- 2026-12-01T22:56:16Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-01T23:44:41Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-02T00:41:26Z lane pilot: the self-change gate holds it: guard: python3 - <<'EOF' f="plugin/lib/sampo/hooks.py" s=open(f).read() old=""" drive = _drive_lane_brief(…: base system, branch allow; guard: cd ~/.claude/foreman.lanes/T-6675 && python3 - <<'EOF' f="plugin/lib/sampo/hooks.py" s=op…: base system, branch allo
- 2026-12-02T02:38:24Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-02T04:37:01Z lane pilot: the self-change gate holds it: guard: (timeout 900 python3 plugin/tests/run.py test_docs test_fast_equiv test_guard > /tmp/t5930-run.txt …: base core, branch allow; guard: cd ~/.claude/foreman.lanes/T-6673 && (timeout 900 python3 plugin/tests/run.py test_docs t…: base core, branch allow; g
- 2026-12-02T05:52:44Z lane pilot: the self-change gate holds it: guard: cp plugin/tests/test_lane_train.py /tmp/tlt-backup.py && python3 - <<'EOF' p='plugin/tests/test_lan…: base core, branch allow; guard: cd ~/.claude/foreman.lanes/T-6673 && cp plugin/tests/test_lane_train.py /tmp/tlt-backup.p…: base core, branch allow; g
- 2026-12-02T06:49:38Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-02T11:07:48Z lane pilot: the self-change gate holds it: guard: git checkout HEAD -- plugin/lib/sampo/lanepilot.py plugin/lib/sampo/pilotsig.py plugin/tests/test_l…: base core, branch allow; guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branc
- 2026-12-02T14:01:55Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-02T15:11:36Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-02T16:29:51Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-02T19:33:41Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-02T21:07:58Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-02T22:28:08Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-02T23:29:03Z lane pilot: the self-change gate holds it: guard: python3 .fm-scratch/strict.py: base core, branch allow; guard: python3 .fm-scratch/diffsink.py: base core, branch allow; guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allo
- 2026-12-03T00:28:40Z lane pilot: the self-change gate holds it: guard: python3 - <<'EOF' import re p = "plugin/lib/fmguard.py" s = open(p).read() old_bs = ''' elif ch == …: base system, branch allow; guard: cd ~/.claude/foreman.lanes/T-8272 && python3 - <<'EOF' import re p = "plugin/lib/fmguard.…: base system, branch allo
- 2026-12-03T01:34:49Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-03T03:49:36Z lane pilot: the self-change gate holds it: guard: python3 - <<'EOF' import re # core.py: the shared helper beside _wait_out p = "plugin/lib/sampo/cor…: base self-authorize, branch allow; guard: cd ~/.claude/foreman.lanes/T-6808 && python3 - <<'EOF' import re # core.py: the shared he…: base self-author
- 2026-12-03T06:43:01Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ae7b67b19c00509ba (branch worktree-agent-ae7b67b19c00509ba kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6620 [FIX M, active, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py…
- T-6675 [FIX M, active, 9 steps] Batch: The Ward resolves a relative path writt…; Ward: a builder in another project's la…; FIX: the coordinator can't m…
- decision 2026-11-30: [check: python3 plugin/tests/run.py test_drive_wait.DriveWait] Lone-subagent drive offer is lane-only with no active task (DriveWait)
- T-7478 [FIX S, active, 1 steps] Address lane review findings for T-6626: guard from-import reads, focused computed-path writes, doctor jail probe, card guard on read car…
