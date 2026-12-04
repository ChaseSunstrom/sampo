---
id: T-3606
type: PERFORMANCE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/train.py, plugin/tests/test_probe_loss.py]
depends_on: []
source: discovered
created: 2026-11-07T04:27:47Z
updated: 2026-12-03T01:36:50Z
batched_in: T-9214
---
# After T-3602, train._probe (train.py ~177) blames a lane with 'fail on the base: exit N'…
## Raw request
> PERFORMANCE: after T-3602, train._probe (train.py ~177) blames a lane with 'fail on the base: exit N' whenever _red returns [] (uncertain parse), which T-3602 makes more common; rerun the whole affected command once before blaming the base, so a flake or an unparsed failure never parks a good lane (T-3602 review)
## Interpretation
- Reading 1 (chosen): after T-3602, train._probe blames the base with 'fail on the base: exit N' whenever _red returns an empty list (an uncertain parse). Rerun the whole affected command once before blaming the base, so a flake or an unparsed failure never parks a good lane. - Reading 2 (ruled out): treat an empty parse as green. Ruled out: a real failure would pass.
## Assumptions (confidence)
## Acceptance criteria
- [ ] an unparsed failure reruns once before the base is blamed — verify with `python3 plugin/tests/run.py test_probe_loss`
- [ ] a parsed failure still blames the base without a rerun loop — verify with `python3 plugin/tests/run.py test_probe_loss`
## Non-goals
## Approach (options → choice → why)
- Option A (chosen, 85%): in _probe_once, when bad is empty, rerun the affected command once; blame the base only when the rerun still fails with a parsed failure (train.py ~1530-1556). - Option B: parse harder. Rejected: the parser is the uncertain part and it stays uncertain. - Option C: block the lane. Rejected: it parks good lanes. - use-what-exists: the existing again(bad) rerun path in the same function. - do-less: change the message only. Rejected: the lane still parks.
## Risks and rollback
A flaky failure costs one extra run per probe. Rollback: remove the rerun branch.
## Execution prompt
## Steps
1. [ ] Red first: in plugin/tests/test_probe_loss.py add a case where the command fails with no parsed names and then passes on rerun; assert the lane is not blamed; it fails now because it is blamed at once.  <- CURRENT
2. [ ] In plugin/lib/sampo/train.py rerun the affected command once when bad is empty, before the base is blamed.
3. [ ] Run test_probe_loss and test_train.
4. [ ] Close with `sampo task finish` and the lens 'edge: a rerun that fails the same way still blames the base'.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-07T04:27:47Z created
- 2026-12-01T03:52:22Z set scope=['plugin/lib/sampo/train.py', 'plugin/tests/test_probe_loss.py']
- 2026-12-01T03:54:32Z batched into T-9214
## Follow-ups captured
- [ ] FEATURE: T-9061's open-ANDON gap in train.py refuses the T-8849 fix-round ANDON tests (test_lanepilot_fix AfterSession, 2 tests) (f-abc2bfdf discovered)
- [ ] CLEAN: re-ground the moved line refs in filed rival tasks T-8900 and T-8921 (train.py _overlap_split/_shape_cull, lanes.py BATCH_CAP/resume_cause, serve.py thread pools) (f-97ce692e discovered)
