---
id: T-8591
type: FIX
tier: S
status: blocked
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T05:25:54Z
updated: 2026-12-03T07:24:11Z
asked: derived
lane_branch: foreman/T-8274
base: c8a0d359c758fb80f5d3cd969c0390b17600111d
base_tree: 1c9122ff0fbb6d30a30ab91d0ee060bbd72e2d59
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-30T05:26:05Z
plan0_scope: []
pilot_for: tip:da11acfe5083042caea94758225359c8792b3e12
pilot_reason: the self-change gate holds it: guard: python3 - <<'EOF' import re # core.py: the shared helper beside _wait_out p = "plugin/lib/sampo/cor…: base self-authorize, branch allow; guard: cd ~/.claude/foreman.lanes/T-6808 && python3 - <<'EOF' import re # core.py: the shared he…: base self-author
pilot_done_at: 2026-12-03T03:49:38Z
pilot_exc_tip: da11acfe5083042caea94758225359c8792b3e12
pilot_exc_tries: 3
pilot_exc_code: 689ba8f5e534
pilot_exc_at: 2026-12-03T03:49:38Z
run_kept: ~/.claude/foreman.lanes/T-8274
recoveries: [run_unfinished@2026-11-30T06:55:18Z, run_unfinished@2026-11-30T16:40:04Z, run_unfinished@2026-11-30T21:21:46Z]
builder_model: sonnet
resume_why: its builder stopped with nothing running in its lane for 26.8 h and never returned (its andon: # ANDON: T-8274 review finding (friction ls no_such) not wired); its uncommitted work, if any, is still in the lane: read `git status` and continue from it
parked_tip: da11acfe5083042caea94758225359c8792b3e12
parked_for: T-9786
pilot_done_for: tip:da11acfe5083042caea94758225359c8792b3e12
pilot_done_tip: da11acfe5083042caea94758225359c8792b3e12
pilot_outcome: exception
review_tree: e50e1523af7d
---
# Fix the T-8274 review findings: heredoc refusal text, Edit count oracle, lease overflow, test flakes, friction locale
## Raw request
> Fix the T-8274 review findings: heredoc refusal text, Edit count oracle, lease overflow, test flakes, friction locale
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] the review findings are fixed and their tests pass — verify with `python3 plugin/tests/run.py test_ward_repeats test_edit_replace_all test_serve test_ls_exit test_edit_guard_paths`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] fix each finding test-first  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_ward_repeats test_edit_replace_all test_serve test_ls_exit test_edit_guard_paths` → ✗ exit 1 · run.py: no test matches test_ward_repeats, test_edit_replace_all, test_ls_exit, test_edit_guard_paths [ran] [world c30dcdb9a4] (2026-12-03T07:24:11Z)
## Log
- 2026-11-30T05:25:54Z created
- 2026-11-30T05:26:05Z focused
- 2026-11-30T05:26:05Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-30T05:26:30Z focused
- 2026-11-30T06:21:41Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-11-30T07:15:10Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-11-30T08:10:52Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-11-30T12:20:34Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-11-30T14:32:07Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-11-30T16:26:50Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-11-30T17:59:19Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-11-30T19:08:17Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-01T00:12:58Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-01T01:36:33Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-01T03:30:06Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-01T12:54:33Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-01T16:08:26Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-01T17:03:38Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-01T20:02:54Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-01T22:56:13Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-01T23:44:37Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-02T00:30:20Z blocked: its builder stopped with nothing running in its lane for 26.8 h and never returned (its andon: # ANDON: T-8274 review finding (friction ls no_such) not wired); its uncommitted work, if any, is still in the lane: read `git status` and continue from it (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-02T00:41:16Z lane pilot: the self-change gate holds it: guard: python3 - <<'EOF' f="plugin/lib/sampo/hooks.py" s=open(f).read() old=""" drive = _drive_lane_brief(…: base system, branch allow; guard: cd ~/.claude/foreman.lanes/T-6675 && python3 - <<'EOF' f="plugin/lib/sampo/hooks.py" s=op…: base system, branch allo
- 2026-12-02T02:38:24Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-02T04:37:06Z lane pilot: the self-change gate holds it: guard: (timeout 900 python3 plugin/tests/run.py test_docs test_fast_equiv test_guard > /tmp/t5930-run.txt …: base core, branch allow; guard: cd ~/.claude/foreman.lanes/T-6673 && (timeout 900 python3 plugin/tests/run.py test_docs t…: base core, branch allow; g
- 2026-12-02T05:52:38Z lane pilot: the self-change gate holds it: guard: cp plugin/tests/test_lane_train.py /tmp/tlt-backup.py && python3 - <<'EOF' p='plugin/tests/test_lan…: base core, branch allow; guard: cd ~/.claude/foreman.lanes/T-6673 && cp plugin/tests/test_lane_train.py /tmp/tlt-backup.p…: base core, branch allow; g
- 2026-12-02T06:49:38Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-02T11:07:34Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-02T14:02:02Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-02T15:11:55Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-02T16:30:01Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-02T19:33:06Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-02T21:07:49Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-02T22:27:58Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-02T23:28:57Z lane pilot: the self-change gate holds it: guard: python3 .fm-scratch/strict.py: base core, branch allow; guard: python3 .fm-scratch/diffsink.py: base core, branch allow; guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allo
- 2026-12-03T00:28:25Z lane pilot: the self-change gate holds it: guard: python3 - <<'EOF' import re p = "plugin/lib/fmguard.py" s = open(p).read() old_bs = ''' elif ch == …: base system, branch allow; guard: cd ~/.claude/foreman.lanes/T-8272 && python3 - <<'EOF' import re p = "plugin/lib/fmguard.…: base system, branch allo
- 2026-12-03T01:34:45Z lane pilot: the self-change gate holds it: guard: ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-4067" plugin/tests/*.py | head -2 …: base self-authorize, branch allow; guard: cd ~/.claude/foreman && ls scripts/probe-plugin-rename.sh 2>&1 | cut -c1-80; grep -rn "T-…: base self-author
- 2026-12-03T03:49:38Z lane pilot: the self-change gate holds it: guard: python3 - <<'EOF' import re # core.py: the shared helper beside _wait_out p = "plugin/lib/sampo/cor…: base self-authorize, branch allow; guard: cd ~/.claude/foreman.lanes/T-6808 && python3 - <<'EOF' import re # core.py: the shared he…: base self-author
- 2026-12-03T07:21:15Z lane removed: ~/.claude/foreman.lanes/T-8274 (branch foreman/T-8274 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6158 [FEATURE M, done, 3 steps] Sampo does a builder's bookkeeping, so the builder only reads, edits and runs tests. (1)… — lesson: Bookkeeping a builder does by hand …
- T-6620 [FIX M, active, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py…
- T-3538 [FIX M, active, 3 steps] Interpreter-code-driving-fm fired 16 times, 10 on a heredoc fed to python whose string… — lesson: The first loosening was too loose; the …
- decision 2026-11-30: Heredoc hint for T-7930 drops the python3 -I file route
- similar past tasks were M: consider --tier M
- the similar finished task took 3 steps
