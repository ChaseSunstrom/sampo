---
id: T-8362
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/train.py, plugin/lib/sampo/cli.py, plugin/tests/test_lanes.py, plugin/tests/test_train_ship_order.py]
depends_on: []
source: discovered
created: 2026-11-29T23:26:42Z
updated: 2026-12-02T05:43:31Z
asked: derived
batch: [T-6959, T-6960, T-7139, T-7786, T-7963, T-8103, T-8117, T-8119]
inferred_deps: [T-7665]
inferred_why: T-7665: named in its request
---
# Batch: Widen _SECRET_NAME so a changes_asked l…; A changes_asked lane that is refused ge…; pilotsig._stuck dedupes on t…
## Raw request
> T-6959: Widen _SECRET_NAME so a changes_asked lane's resume brief redacts every secret-shaped name, not only the current few (T-6305 follow-up)
> T-6960: A changes_asked lane that is refused gets a refusal stamp, so recover and lane list say why it waits (T-6305 follow-up)
> T-7139: pilotsig._stuck dedupes on the reason alone ('cap'), so a conflict cap report hides a later changes_asked cap report for the same brief; key the dedupe on reason+cause (found by T-6967's builder)
> (a follow-up captured on T-6967)
> T-7786: FIX: sampo lane recover --all skips DORMANT lanes (builder silent 6 h or more, e.g. T-7665); they sit until a hand recover. Include dormant lanes, or say why each was skipped.
> T-7963: FIX: a builder report that skipped the three cheap repo-shape scans is refused or flagged in code, not only asked for by the contract text (T-5817 follow-up)
> T-8103: FIX: T-3637 follow-up: the ship half: ship beside a train or have the train runner ship every N trains (T-6676 step 1 only names and files the unshipped commits)
> T-8117: FIX: T-3637 ship beside a train or ship every N trains: the live staleness check only files a capture; the ship itself still waits for the trains to finish
> T-8119: T-3767 follow-up: map every e2e script in plugin/tests/e2e/ to the files it exercises from recorded reads, not by hand (T-6676 step 3 hand-maps only roundtrip.py)
> (a follow-up captured on T-6676)
## Interpretation
Reading 1: do T-6959, T-6960, T-7139, T-7786, T-7963, T-8103, T-8117, T-8119 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8362. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-6959: _SECRET_NAME covers every secret-shaped name the resume brief must redact, not only the current few — verify with `python3 plugin/tests/run.py test_lane_brief -k SecretNameWidened`
- [ ] T-6960: a changes_asked lane refused by a guard gets a refusal stamp that recover and lane list print — verify with `python3 plugin/tests/run.py test_recover_cause -k RefusalStamp`
- [ ] T-7139: pilotsig dedupes _stuck on reason and cause, so a later changes_asked cap report is not hidden by a conflict cap report — verify with `python3 plugin/tests/run.py test_lanepilot_fix -k StuckKeysOnCause`
- [ ] T-7786: sampo lane recover --all includes DORMANT lanes or prints the reason each one was skipped — verify with `python3 plugin/tests/run.py test_lane_stall -k RecoverAllDormant`
- [ ] T-7963: a builder report that skips the three cheap repo-shape scans is refused or flagged in code — verify with `python3 plugin/tests/run.py test_agent_report_cap -k RepoShapeScansRequired`
- [ ] T-8103: a finished lane ships beside a running train, or the train runner ships every N trains, not only after the train ends — verify with `python3 plugin/tests/run.py test_train_ship_order -k ShipBesideTrain`
- [ ] T-8117: the live staleness check ships the commit rather than only filing a capture — verify with `python3 plugin/tests/run.py test_train_ship_order -k StaleShipsNow`
- [ ] T-8119: every e2e script in plugin/tests/e2e/ maps to the files it exercises from recorded reads — verify with `python3 plugin/tests/run.py test_docs -k E2EScriptMap`
## Non-goals
## Approach (options → choice → why)
Batch of eight FIX members, one plan, one commit; each member keeps its own criterion. Per member, the change stays in the file the brief names. 1. Reuse the existing pieces: _SECRET_NAME at plugin/lib/sampo/lanes.py:3292 (used by the resume cache filter at lanes.py:3216 and 3223) gets wider patterns; the lane recover path (recover_all at lanes.py:2990, stop_causes at lanes.py:2199), pilotsig._stuck at plugin/lib/sampo/pilotsig.py:644, the repo-shape class list at plugin/lib/sampo/cli.py:9329 and the ship closure at plugin/lib/sampo/train.py:5468 each get a narrow edit. fails if: a new helper duplicates a rule that already exists in one of these places, so the two drift apart. 2. Add one shared helper module for the batch (refusal stamps, dormant lanes, dedupe key, scan flags). fails if: it touches all eight areas at once, so a regression in one member blocks the other seven and the diff grows past the M tier. 3. Do the eight members as eight narrow edits, each with its own failing test written first, run together once per member with -k. Likelihood: the cleanest path; each member is small and its test names one behaviour. fails if: two members edit the same function in lanes.py and the second edit misses the first. 4. Defer the ship half (T-8103, T-8117) to its own task and keep only the six small members here. likely outcome: a smaller diff, but T-8103 and T-8117 stay open and the batch no longer closes its own raw request. Choice 3 (72%): each member is small and separately testable, the batch keeps one plan read and one gate run, and the shared-helper option would widen the blast radius for no gain.
## Risks and rollback
Blast radius: lanes.py, pilotsig.py, cli.py, train.py and core.py are hot files shared by every lane; a wrong edit to recover_all or the ship closure can stall the whole trunk, so each member needs its own -k test before the batch's full gates. Affected: lane recover and lane list output, the resume brief redaction (T-6959 widens it, so an over-wide pattern would hide a normal file name from a builder), pilot dedupe (T-7139), the report check for repo-shape scans (T-7963 must not refuse a valid report), and the ship order (T-8103, T-8117). Rollback: revert the batch merge commit; no state migration is involved.
## Execution prompt
## Steps
1. [ ] Write one failing test per member (eight tests, one per criterion) and run each with its -k command; all must fail for the stated reason.  <- CURRENT
2. [ ] T-6959: widen _SECRET_NAME at plugin/lib/sampo/lanes.py:3292 to the secret-shaped names listed in the request; run its -k test.
3. [ ] T-6960: stamp the refusal on a changes_asked lane in lanes.py and print it from recover and lane list; run its -k test.
4. [ ] T-7139: key the _stuck dedupe in plugin/lib/sampo/pilotsig.py:644 on reason and cause; run its -k test.
5. [ ] T-7786: let recover_all in plugin/lib/sampo/lanes.py:2990 include dormant lanes, or print the skip reason; run its -k test.
6. [ ] T-7963: flag or refuse a builder report with no repo-shape scan in plugin/lib/sampo/cli.py and the report shape; run its -k test.
7. [ ] T-8103 and T-8117: make the ship closure in plugin/lib/sampo/train.py:5468 ship beside a running train or every N trains; run its -k tests.
8. [ ] T-8119: add a map of each plugin/tests/e2e/ script to the files it exercises, read from recorded reads, in test_docs; run its -k test.
9. [ ] Full gates and one review run once at close, not per step.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:26:42Z created
- 2026-12-01T03:22:14Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/pilotsig.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_train_ship_order.py']
## Follow-ups captured
- [ ] FIX: FIX: train.py readmit() re-holds a lane with a new reason but does not replace held_why, so --first shows the old hold (T-7448 AC14). Fix it in the still-held branch and add a test that fails without it. (f-6598540f followup)
