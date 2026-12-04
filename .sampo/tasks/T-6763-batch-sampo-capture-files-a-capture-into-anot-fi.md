---
id: T-6763
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/capture.py, plugin/lib/sampo/triggers.py, plugin/lib/sampo/bus.py, plugin/lib/sampo/hooks.py, plugin/tests/test_triggers.py, plugin/tests/test_leases.py]
depends_on: []
source: discovered
created: 2026-11-26T01:51:04Z
updated: 2026-12-01T03:24:08Z
asked: derived
batch: [T-4836, T-5428, T-5923, T-5957, T-6110, T-6144, T-6330, T-6397]
builder_model: haiku
review_freed: 2026-11-27T04:34:22Z
inferred_deps: [T-5884]
inferred_why: T-5884: named in its request
---
# Batch: Sampo capture files a capture into anot…; FIX: sampo capture folds a discovered i…; A task's own builder is bloc…
## Raw request
> T-4836: sampo capture files a capture into another task's follow-ups when its text quotes a file that task scopes, even as an example: a fmguard.py relaxation that quoted install.sh in sample commands went to T-3369 (install docs). Match on the capture's --scope or the file it would edit, not every file name in the prose
> T-5428: FIX: sampo capture folds a discovered item into any open task whose scope holds a file the text merely names as an example (2026-11-19: a lane-accept bug went to T-4931's Ward follow-ups and needed task follow --capture to become T-5341); route by the subject's own files or ask the text's verb, not any path mention
> T-5923: A task's own builder is blocked by Edit-hook leases on its task held by another session (5161f09b vs e43fecc5 on T-5884); re-taking with --warn did not clear it, so the builder fell back to sed. Leases held under the same task id should not block that task's builder.
> T-5957: FIX: a resumed builder (SendMessage to the same subagent) runs under a new session id and is denied leases its own earlier round took under the lead's session id (T-5937 and T-5936 on test_train.py, 2026-11-22 13:45); key a lane's leases by task, or let the same task's session take them over
> T-6110: FIX: a local builder's test run inside its own lane is refused by Smith's guard ('this command sets TMPDIR and runs Sampo's code') though it ran the brief's own verify; fm-resolver hit the same refusal earlier: the run tool's own TMPDIR is read as the agent's; exempt the run tool's env or set it outside the guarded command (stub-lane test). Also: capture folds any line that names an unlanded lane's id into that lane's next round, even when the finding is general (this one was folded into an unrelated lane first)
> T-6144: Captures fold into a planned task only when they belong to it: a capture that merely names a file in that task's scope folded 9 unrelated findings into T-5093 and 7 into T-5107 (land summary, test cache counts, parity research, guard false positive…), hiding them until a hand --drain
> T-6330: sampo capture folds an unrelated defect into a planned task because the text names a file in that task's scope (3 wrong folds on 2026-11-25); a file match alone must not fold
> T-6397: FIX: sampo capture folds a capture into an unlanded lane's next fix round whenever its text names that task, even when the task is only cited as an example, so a general feature became a T-N follow-up (2026-11-25). Fold only when the capture is about that task's own change (its files or its criteria), else file it.
## Interpretation
Reading 1: do T-4836, T-5428, T-5923, T-5957, T-6110, T-6144, T-6330, T-6397 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6763. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-4836: a capture whose text quotes a file a task scopes, as an example, is not filed onto that task's follow-ups — verify with `python3 plugin/tests/run.py test_triggers -k QuotedFileNotFolded`
- [ ] T-5428: a discovered item that names a scoped file only as an example goes to its own subject's files, not the first open task whose scope holds it — verify with `python3 plugin/tests/run.py test_triggers -k ExampleNamedFileNotFolded`
- [ ] T-5923: a task's own builder is not blocked by an Edit-hook lease that another session holds on the same task id — verify with `python3 plugin/tests/run.py test_leases -k OwnTaskLeaseNotBlocked`
- [ ] T-5957: a resumed builder under a new session id keeps the leases its earlier round took under the lead's session id, keyed by task — verify with `python3 plugin/tests/run.py test_leases -k ResumedBuilderKeepsLeases`
- [ ] T-6110: a run tool's own TMPDIR is not read as the agent's TMPDIR by the guard in hooks.py, so a builder's test run in its lane is not refused — verify with `python3 plugin/tests/run.py test_guard_sampo -k RunToolTmpdirAllowed`
- [ ] T-6144: a capture naming only a file in a planned task's scope files its own task; a capture naming the task id or an unlanded lane's id still folds; sampo capture says which and why — verify with `python3 plugin/tests/run.py test_capture -k FoldOnlyWhenItBelongs`
- [ ] T-6330: a capture naming only a file in another task's scope is filed as a new task; one naming that task's id or its title words still folds — verify with `python3 plugin/tests/run.py test_cli -k CaptureFileFold`
- [ ] T-6397: a capture folds into an unlanded lane's next fix round only when it is about that task's own files or criteria — verify with `python3 plugin/tests/run.py test_lanepilot_trigger -k FoldOnlyOwnChange`
## Non-goals
## Approach (options → choice → why)
1. One lane, one builder pass over the eight members, a failing test first for each, then the fixes in brief order (fold routing in triggers._place, then the leases in bus.py, then the guard in hooks.py near the TMPDIR rule at line 6791). Fails if: the pass budget runs out with the fold fixes done and the lease and guard fixes red, leaving a half-merged batch. 2. Two lanes split by subsystem: lane A takes the fold members (T-4836, T-5428, T-6144, T-6330, T-6397) in triggers.py, lane B takes the lease and guard members (T-5923, T-5957, T-6110) in bus.py and hooks.py. Fails if: lane B's guard change needs the same test module (test_guard_sampo) as lane A's CLI test, so both lanes touch test_cli and the second merge needs a resolver pass. 3. Fold members only (routing fixes that stop wrong folds, 3 of them seen on 2026-11-25). Does less: the lease refusals and the builder TMPDIR refusal keep blocking builders on their own tasks. Likely outcome: the sessions keep falling back to sed and the builder restarts keep hitting leases. 4. Use what already exists: keep triggers._in_scope, _scope_rank and _is_example, and change only the callers in triggers._place and lane_target so a file match counts only with the task id or title overlap that _near_host already scores. Likely outcome: the fold fixes land in about 30 lines, but the lease and guard members still need their own fixes in bus.py and hooks.py. 5. Do nothing: keep the batch planned. Likely outcome: each capture keeps folding into an unrelated task's follow-ups and each builder run keeps losing its leases. Choice 2 (55%): two lanes, because the fold routing and the lease and guard code share no function, so the split keeps each merge small, and the batch-overflow split does the same job only after a failed pass.
## Risks and rollback
Fold routing in triggers._place decides where every discovered capture goes, so a too-strict match files real follow-ups as new tasks (noise, not loss); a too-loose one hides them again. Leases in bus.py gate every Edit hook, so a key change in _me or the lease map can refuse legitimate edits or let a clash through. The guard in hooks.py is on the command path of every Bash call. Rollback: git revert of each lane's merge commit; no state migration is needed. Note: the scope entry plugin/lib/sampo/capture.py is not a tracked file; the fold code lives in plugin/lib/sampo/triggers.py.
## Execution prompt
## Steps
1. [ ] T-4836: failing test in test_triggers for a quoted-example file; then the example check in triggers._is_example used by _place  <- CURRENT
2. [ ] T-5428: failing test in test_triggers; then route by the subject's own files in triggers._near_host and _place
3. [ ] T-6144: failing test in test_capture; then the file-only match in triggers._place requires the task id or title overlap
4. [ ] T-6330: failing test in test_cli; then the same rule in triggers.fold (the cli.py capture branch around line 457 calls it)
5. [ ] T-6397: failing test in test_lanepilot_trigger; then triggers.lane_target and fold_into_lane fold only own-change captures
6. [ ] T-5923: failing test in test_leases; then bus.py lease check ignores a lease whose task id is the builder's own
7. [ ] T-5957: failing test in test_leases; then bus._me and the lease keys by task id, not only session id
8. [ ] T-6110: failing test in test_guard_sampo; then hooks.py Rule B (around line 6791 to 6804) exempts the run tool's own TMPDIR
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:51:04Z created
- 2026-11-26T02:43:34Z lane: ~/.claude/foreman.lanes/T-6763 on foreman/T-6763
- 2026-11-26T02:45:45Z lane removed: ~/.claude/foreman.lanes/T-6763
- 2026-11-26T02:45:48Z blocked: fm run: no progress in its lane (exit 0)
- 2026-11-26T04:12:39Z unblocked: blocked review: capacity is never a block (the reason read as capacity only, 95%)
- 2026-11-26T04:30:11Z lane: ~/.claude/foreman.lanes/T-6763 on foreman/T-6763
- 2026-11-26T04:31:29Z lane removed: ~/.claude/foreman.lanes/T-6763
- 2026-11-26T04:31:32Z blocked: fm run: no progress in its lane (exit 0)
- 2026-11-27T04:34:31Z unblocked: blocked review: capacity is never a block (the reason read as capacity only, 95%)
- 2026-12-01T03:24:08Z set scope=['plugin/lib/sampo/capture.py', 'plugin/lib/sampo/triggers.py', 'plugin/lib/sampo/bus.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_triggers.py', 'plugin/tests/test_leases.py']
## Follow-ups captured
