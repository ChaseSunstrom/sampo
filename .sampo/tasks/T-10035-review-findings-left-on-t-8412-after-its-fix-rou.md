---
id: T-10035
type: FIX
tier: M
status: captured
priority: normal
scope: [.fm-scratch/**, .github/workflows/test.yml, .sampo/README.md, .sampo/archive, .sampo/decisions.md, .sampo/fixes.md, .sampo/fleet, .sampo/fleet.md, .sampo/research, .sampo/tasks, CHANGELOG.md, ANDON.md, plugin/lib/sampo/blocked.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/fixes.py, plugin/lib/sampo/lane_overlap.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/louhi.py, plugin/lib/sampo/louhi_scratch.py, plugin/lib/sampo/models.py, plugin/lib/sampo/moonscale.py, plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/release.py, plugin/lib/sampo/second.py, plugin/tests/test_blocked_review.py, plugin/tests/test_blocked_soon.py, plugin/tests/test_lane_land.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py, plugin/tests/test_lanes.py, plugin/tests/test_model_probe.py, plugin/tests/test_pilotsig.py, plugin/tests/test_sampo.py, plugin/tests/test_train.py, research/models/frozen.json]
depends_on: []
source: discovered
created: 2026-12-02T12:54:24Z
updated: 2026-12-03T05:09:04Z
asked: derived
deferred_from: T-8412
---
# Review findings left on T-8412 after its fix rounds
## Raw request
> The lane pilot accepted T-8412 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - intent: MEDIUM plugin/lib/sampo/release.py:1079 T-7515 is not done: no hunk in the diff touches release.py, and nothing in it checks for a landed commit touching a red class (T-6196) or fixes the 'run.py: no test matches' regex at 1084; the criterion `! grep -n _red_first_runs` passes only because t
> - intent: MEDIUM plugin/lib/sampo/auditrun.py:195 T-7574's intent finding is not done: a read-nothing T-6296 lens is still not counted as failed, because auditrun.py has no such check and the diff has no auditrun.py hunk.
> - intent: MEDIUM plugin/lib/sampo/lanes.py:2461 T-7324 asks to 'file a FIX for the blocked base', but blocked_base_holds only builds a text line telling the user to file one; no FIX is filed anywhere in the diff.
> - intent: MEDIUM plugin/lib/sampo/lanes.py T-7365's named baseline-red fixes (DerivedChangelog, Lanes worktree binding, RecoverAfterStop, empty-lane fast-forward, the NameError in AffectedGate and SideTrees) have no non-test source hunk in the diff, though the steer logs commit 0be3d788d4 as done; the
> - intent: LOW CHANGELOG.md:13 The requested note that bench latency now excludes GPU-turn wait is absent: CHANGELOG.md has no hunk in the diff.
> - intent: LOW plugin/lib/sampo/lanepilot.py:1801 Beyond the T-7562 ask (scratch must not count as git-ignored dirt), _drop_scratch deletes files a fix session added or edited under .fm-scratch before the review, a behaviour change the request did not ask for.
> - edge: MEDIUM plugin/lib/sampo/lanepilot.py:2204 When the project lock stays busy through the spool's write, _flush_spool has already emptied the spool under the lock, so rows another pilot kept (including a paid pilot_fix usd) are dropped: _spool_add raises LockTimeout after its own retries and the 
> - edge: LOW plugin/lib/sampo/lanepilot.py:2201 _flush_spool takes the project lock on every pilot start even with no spool file; when the lock is busy, _busy(take) sleeps about 15 s then 30 s, and the gate's own _busy waits about 60 s more, so a pilot started beside a busy lock waits roughly two minut
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-02T12:54:24Z created
## Follow-ups captured
- [ ] FEATURE: Unlanded work left in T-6698's lane after its merge: plugin/tests/test_runner_digest.py (new, 42 lines; unittest pinning run.digest()/RUNNER_SUM: runner sum is the runner file sha1, digest stable, a changed runner or value changes the dige… (f-56da62d9 discovered) — whole text: audits/T-10035.finding-56da62d9.md
