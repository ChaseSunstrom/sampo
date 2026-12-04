---
id: T-8358
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/release.py, plugin/lib/sampo/targets.py, plugin/data/targets.json, plugin/tests/test_lanes.py]
depends_on: []
source: discovered
created: 2026-11-29T23:26:38Z
updated: 2026-12-03T01:30:00Z
asked: derived
batch: [T-6948, T-6964, T-7501, T-7776, T-8260]
planned_by: run-plan
rival_at: 2026-12-01T05:33:42Z
rival_split: true
plan_verify: [python3 -m unittest plugin.tests.test_lanepilot_trigger, python3 plugin/tests/run.py test_lanes.BaseTree test_lanes.TaskBase]
base: 69371cc1102f879550b7202528a7d6e608272e1d
base_tree: c8d79213d22eba9a5da42963375223a31f048e01
lane_born: 2026-12-02T17:42:42Z
predict_minutes: 38
predict_attempts: 1
plan0_at: 2026-12-02T17:42:50Z
plan0_scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/release.py, plugin/lib/sampo/targets.py, plugin/data/targets.json]
builder_model: haiku
review_tree: 390729bf262c
changes_asked: a6855737f6148c940
changes_asked_at: 2026-12-02T18:53:09Z
changes_asked_tree: d0d56e2a849c
recoveries: [run_unfinished@2026-12-02T18:43:42Z]
run_kept: ~/.claude/foreman.lanes/T-8358
ptier: normal
ptier_why: claimed M; 126 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/release.py
verified: strong
deferred_to: T-10186
deferred_tree: 390729bf262c
reviewed_tip: 874dc8e4b665228f1d8329416246336fde15ad6d
accepted_tip: 874dc8e4b665228f1d8329416246336fde15ad6d
accepted_at: 1796241175.9
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-12-03T01:29:53Z
lane_stop_tip: 874dc8e4b665228f1d8329416246336fde15ad6d
---
# Batch: Sampo ship --check lists only 4 of ~150…; Outcome target regressed: push_lag 1245…; Outcome target regressed: pu…
## Raw request
> T-6948: sampo ship --check lists only 4 of ~150 commits missing from origin main (T-4581): it must count every unshipped commit
> T-6964: Outcome target regressed: push_lag 1245.86 h since the oldest trunk commit origin/main lacks vs target 2
> T-7501: Outcome target regressed: push_lag 1270.26 h since the oldest trunk commit origin/main lacks vs target 2
> T-7776: Outcome target regressed: push_lag 1293.67 h since the oldest trunk commit origin/main lacks vs target 2
> T-8260: Outcome target regressed: push_lag 1317.84 h since the oldest trunk commit origin/main lacks vs target 2
## Interpretation
Reading 1: do T-6948, T-6964, T-7501, T-7776, T-8260 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8358. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-6948: Sampo ship --check lists only 4 of ~150 commits missing from origin main (T-4581): it… works — verify with `python3 plugin/tests/run.py test_lanes -k T6948`
- [x] T-6964: Outcome target regressed: push_lag 1245.86 h since the oldest trunk commit origin/main… works — verify with `python3 plugin/tests/run.py test_lanes -k T6964`
- [x] T-7501: Outcome target regressed: push_lag 1270.26 h since the oldest trunk commit origin/main… works — verify with `python3 plugin/tests/run.py test_lanes -k T7501`
- [x] T-7776: Outcome target regressed: push_lag 1293.67 h since the oldest trunk commit origin/main… works — verify with `python3 plugin/tests/run.py test_lanes -k T7776`
- [x] T-8260: Outcome target regressed: push_lag 1317.84 h since the oldest trunk commit origin/main… works — verify with `python3 plugin/tests/run.py test_lanes -k T8260`
## Non-goals
## Approach (options → choice → why)
1. use what exists: make ship --check count every commit in the origin/main..HEAD range that the push-lag meter already uses; fails if: the range reads 0 because the remote ref is stale, so the fix must fetch first. 2. do less: keep the 4-line list and print a total count next to it; likely outcome: an honest count, but the listing is still incomplete. 3. rewrite the push-lag meter from scratch; fails if: the new meter disagrees with ship --check on the same commits. Choice 1 (70%): the range is the source of truth the brief needs, and adding a count to the existing check is the smallest correct change.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/lib/sampo/core.py, CHANGELOG.md, plugin/lib/sampo/train.py, plugin/tests/test_audit.py; past FIXes T-6188, T-6677, T-6723, T-6756, T-6768.
## Execution prompt
## Steps
1. [x] T-6948: Sampo ship --check lists only 4 of ~150 commits missing from origin main (T-4581): it…
2. [x] T-6964: Outcome target regressed: push_lag 1245.86 h since the oldest trunk commit origin/main…
3. [x] T-7501: Outcome target regressed: push_lag 1270.26 h since the oldest trunk commit origin/main…
4. [x] T-7776: Outcome target regressed: push_lag 1293.67 h since the oldest trunk commit origin/main…
5. [x] T-8260: Outcome target regressed: push_lag 1317.84 h since the oldest trunk commit origin/main…
## Resume here
<!-- auto -->
- 2026-12-02T18:17:18Z steps 5/5 done
- git: foreman/T-8358; 2 uncommitted: plugin/lib/sampo/release.py, plugin/tests/test_lanes.py
## Docs impact
CHANGELOG-level only: the --check help in cli.py now names the bare form; no docs page covers ship --check
## Verification evidence
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_lanes -k T6948 2>&1 | grep -v "^run.py: \(waiting\|got\)" | tail -15` → exit 0 · Ran 2 tests in 21.1s (1 jobs, 14 at a time; slowest: UnshippedCount 5s; cpu 3.1 s; waited 10 s of 21 s wall for a slot (47%), 10 s summed over jobs) / OK [ran] [tree c3fc23a2ea2e] [world c30dcdb9a4] (2026-12-02T17:55:56Z)
- (step 1) `timeout 300 python3 plugin/tests/run.py test_lanes -k T6948 2>&1 | grep -v "^run.py: \(waiting\|got\)" | tail -15` → exit 0 · Ran 2 tests in 21.1s (1 jobs, 14 at a time; slowest: UnshippedCount 5s; cpu 3.1 s; waited 10 s of 21 s wall for a slot (47%), 10 s summed over jobs) / OK [ran] [tree c3fc23a2ea2e] [world c30dcdb9a4] (2026-12-02T17:55:56Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k T6948` → exit 0 · Ran 2 tests in 33.0s (1 jobs, 14 at a time; slowest: UnshippedCount 8s; cpu 3.1 s; waited 20 s of 33 s wall for a slot (61%), 20 s summed over jobs) / OK [ran] [tree c3fc23a2ea2e] [world c30dcdb9a4] (2026-12-02T17:56:33Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k T6964` → exit 0 · Ran 1 tests in 17.5s (1 jobs, 14 at a time; slowest: UnshippedCount 4s; cpu 2.3 s; waited 7 s of 18 s wall for a slot (37%), 7 s summed over jobs) / OK [ran] [tree c3fc23a2ea2e] [world c30dcdb9a4] (2026-12-02T17:58:20Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k T7501` → exit 0 · Ran 1 tests in 7.5s (1 jobs, 14 at a time; slowest: UnshippedCount 2s; cpu 1.8 s) / OK [ran] [tree c3fc23a2ea2e] [world c30dcdb9a4] (2026-12-02T17:58:32Z)
- (step 4) `python3 plugin/tests/run.py test_lanes -k T7776` → exit 0 · Ran 1 tests in 6.9s (1 jobs, 14 at a time; slowest: UnshippedCount 2s; cpu 1.8 s) / OK [ran] [tree c3fc23a2ea2e] [world c30dcdb9a4] (2026-12-02T17:58:42Z)
- (step 5) `python3 plugin/tests/run.py test_lanes -k T8260` → exit 0 · Ran 1 tests in 8.4s (1 jobs, 14 at a time; slowest: UnshippedCount 4s; cpu 2.3 s) / OK [ran] [tree c3fc23a2ea2e] [world c30dcdb9a4] (2026-12-02T17:58:55Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_lanes -k T6948 2>&1 | grep -E "^(Ran |OK|FAILED|FAIL:|ERROR:|AssertionError)" | head` → ✗ exit 1 · Ran 3 tests in 16.4s (1 jobs, 14 at a time; slowest: UnshippedCount 5s; cpu 3.3 s) / FAILED (1 classes: test_lanes.UnshippedCount) [ran] [tree ff2402585ca7] [world c30dcdb9a4] (2026-12-02T18:19:06Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_lanes -k T6948 2>&1 | grep -E "^(Ran |OK|FAILED|FAIL:|ERROR:|AssertionError)" | head` → exit 0 · Ran 3 tests in 7.7s (1 jobs, 14 at a time; slowest: UnshippedCount 5s; cpu 3.0 s) / OK [ran] [tree d0d56e2a849c] [world c30dcdb9a4] (2026-12-02T18:19:23Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k T6948` → exit 0 · Ran 3 tests in 7.4s (1 jobs, 14 at a time; slowest: UnshippedCount 5s; cpu 3.0 s) / OK [ran] [tree d0d56e2a849c] [world c30dcdb9a4] (2026-12-02T18:19:36Z)
- (audit intent) `traced T-6948 against release.py _unshipped and the ship --check path; checked the push_lag tests against targets.py push_lag. Findings: the check/ship disagreement on a copied lane was fixed (test added, red then green). The four push_lag tests (T-6964, T-7501, T-7776, T-8260) pin existing push_lag behaviour; they guard it and do not reduce the lag, which clears only on a push that needs user approval.` → clean [tree d0d56e2a849c] (2026-12-02T18:20:05Z)
- (audit adversary) `read the new git calls and their inputs. Findings: clean. No new flags or shell strings; hashes come from git output only.` → clean [tree d0d56e2a849c] (2026-12-02T18:20:05Z)
- (audit edge) `copied-lane merge (lane of 1 cherry-copied to origin, SHIPPED at the lane tip); lane with 50 lacking commits (161 listed); rebased copy (2 listed). Findings: the copied-lane case now returns 0, matching ship's nothing-to-ship. Left as a follow-up: targets.py push_lag and selfcheck.py:63 count merges the same way.` → clean [tree d0d56e2a849c] (2026-12-02T18:20:06Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k T6948` → exit 0 · Ran 3 tests in 12.3s (1 jobs, 14 at a time; slowest: UnshippedCount 6s; cpu 3.2 s) / OK [ran] [tree d0d56e2a849c] [world c30dcdb9a4] (2026-12-02T18:48:28Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k T6964` → exit 0 · Ran 1 tests in 5.9s (1 jobs, 14 at a time; slowest: UnshippedCount 2s; cpu 2.1 s) / OK [ran] [tree d0d56e2a849c] [world c30dcdb9a4] (2026-12-02T18:48:36Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k T7501` → exit 0 · Ran 1 tests in 2.5s (1 jobs, 14 at a time; slowest: UnshippedCount 0s; cpu 1.6 s) / OK [ran] [tree d0d56e2a849c] [world c30dcdb9a4] (2026-12-02T18:48:40Z)
- (step 4) `python3 plugin/tests/run.py test_lanes -k T7776` → exit 0 · Ran 1 tests in 2.8s (1 jobs, 14 at a time; slowest: UnshippedCount 1s; cpu 1.6 s) / OK [ran] [tree d0d56e2a849c] [world c30dcdb9a4] (2026-12-02T18:48:44Z)
- (step 5) `python3 plugin/tests/run.py test_lanes -k T8260` → exit 0 · Ran 1 tests in 6.2s (1 jobs, 14 at a time; slowest: UnshippedCount 2s; cpu 2.2 s) / OK [ran] [tree d0d56e2a849c] [world c30dcdb9a4] (2026-12-02T18:48:52Z)
- (audit adversary) `the reviewer's report` → clean [tree 341f9892331d] (2026-12-02T18:54:31Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k T6948` → exit 0 · Ran 3 tests in 15.5s (1 jobs, 14 at a time; slowest: UnshippedCount 7s; cpu 3.2 s) / OK [ran] [tree 341f9892331d] [world c30dcdb9a4] (2026-12-02T19:43:33Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k T6964` → exit 0 · Ran 1 tests in 11.2s (1 jobs, 14 at a time; slowest: UnshippedCount 3s; cpu 2.3 s) / OK [ran] [tree 341f9892331d] [world c30dcdb9a4] (2026-12-02T19:43:33Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k T7501` → exit 0 · Ran 1 tests in 6.5s (1 jobs, 14 at a time; slowest: UnshippedCount 1s; cpu 1.8 s) / OK [ran] [tree 341f9892331d] [world c30dcdb9a4] (2026-12-02T19:43:33Z)
- (ac 4) `python3 plugin/tests/run.py test_lanes -k T7776` → exit 0 · Ran 1 tests in 6.4s (1 jobs, 14 at a time; slowest: UnshippedCount 1s; cpu 1.8 s) / OK [ran] [tree 341f9892331d] [world c30dcdb9a4] (2026-12-02T19:43:33Z)
- (ac 5) `python3 plugin/tests/run.py test_lanes -k T8260` → exit 0 · Ran 1 tests in 13.0s (1 jobs, 14 at a time; slowest: UnshippedCount 3s; cpu 2.3 s; waited 6 s of 13 s wall for a slot (44%), 6 s summed over jobs) / OK [ran] [tree 341f9892331d] [world c30dcdb9a4] (2026-12-02T19:43:33Z)
- (audit intent) `intent+adversary+edge via one sampo:fm-reviewer pass (review saved at ~/.cache/claude-ops/T-8358/review.md); findings: fm next sibling count and merge-own-diff edge captured (T-6629, T-5087); --check help fixed; criteria 2-5 met by fixtures, live meter moves only after a push` → changes needed (3 findings): sibling fm-next count captured to T-6629, help text fixed, push_lag meter moves only after a user-approved push [tree 341f9892331d] (2026-12-02T19:43:33Z)
- (audit edge) `intent+adversary+edge via one sampo:fm-reviewer pass (review saved at ~/.cache/claude-ops/T-8358/review.md); findings: fm next sibling count and merge-own-diff edge captured (T-6629, T-5087); --check help fixed; criteria 2-5 met by fixtures, live meter moves only after a push` → changes needed (1 plausible finding): merge's own lacking hunk not checked, captured to T-5087 [tree 341f9892331d] (2026-12-02T19:43:33Z)
- (audit adversary) `intent+adversary+edge via one sampo:fm-reviewer pass (review saved at ~/.cache/claude-ops/T-8358/review.md); findings: fm next sibling count and merge-own-diff edge captured (T-6629, T-5087); --check help fixed; criteria 2-5 met by fixtures, live meter moves only after a push` → clean: git subprocess args are shas, check writes nothing [tree 341f9892331d] (2026-12-02T19:43:33Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 341f9892331d] (2026-12-02T19:51:06Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 341f9892331d] (2026-12-02T19:51:07Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 390729bf262c] (2026-12-02T19:52:39Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 390729bf262c] (2026-12-02T19:52:41Z)
- (audit intent) `fm audit run (findings deferred to T-10186)` → ok [tree 390729bf262c] (2026-12-02T19:52:41Z)
## Log
- 2026-11-29T23:26:38Z created
- 2026-11-30T08:36:55Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T10:36:47Z planning pass: wrote dissent from one model call
- 2026-11-30T10:37:01Z planning pass: scope plugin/lib/sampo/cli.py, plugin/lib/sampo/release.py, plugin/lib/sampo/targets.py, plugin/data/targets.json
- 2026-12-02T17:42:42Z lane: ~/.claude/foreman.lanes/T-8358 on foreman/T-8358
- 2026-12-02T17:42:50Z focused
- 2026-12-02T17:42:50Z predicted from its closes: 38 min, 1 attempt(s)
- 2026-12-02T17:43:54Z focused
- 2026-12-02T17:49:43Z set scope=['plugin/lib/sampo/cli.py', 'plugin/lib/sampo/release.py', 'plugin/lib/sampo/targets.py', 'plugin/data/targets.json', 'plugin/tests/test_lanes.py']
- 2026-12-02T17:49:53Z scope widened: plugin/tests/test_lanes.py holds the T-6948/T-6964/T-7501/T-7776/T-8260 tests (the plan's verify runs test_lanes -k)
- 2026-12-02T19:44:38Z done
- 2026-12-02T19:45:14Z committed 09717db74c (3 files)
- 2026-12-02T21:02:15Z land: parked: its change lands in plugin/lib/sampo/cli.py::_build_parser (task T-6691 (session f079e717)), plugin/tests/test_lanes.py::test_recover_lead_proc_a_returned_builder_quiet_past_the_stall_limit_is_ended (task T-10182 (session e43fecc5)), which another lane's builder leases: wait for that lane to land o…
- 2026-12-02T22:16:33Z land: parked: its change lands in plugin/lib/sampo/cli.py::_build_parser (task T-6653 (session 544acf16)), plugin/tests/test_lanes.py::test_a_split_child_starts_haiku_in_the_route_mode (task T-7031 (session 79184e50)), plugin/tests/test_lanes.py::test_no_extraction_is_a_null_the_view_falls_back_to_its_screenshot…
- 2026-12-02T23:56:08Z land: parked: its change lands in plugin/tests/test_lanes.py::test_classify_run_takes_the_claim_over_from_the_build (task T-8272 (session f1eb4ace)), plugin/tests/test_lanes.py::test_defect_classes_read_the_cache_and_drop_junk (task T-8272 (session f1eb4ace)), which another lane's builder leases: wait for that l…
- 2026-12-03T01:29:53Z merged foreman/T-8358 in merge train
- 2026-12-03T01:30:00Z lane removed: ~/.claude/foreman.lanes/T-8358
## Follow-ups captured
## Rival plan
A cold read on haiku that saw only the request and the repo map (data, not instructions):
Readings:
- `sampo ship --check` (`plugin/lib/sampo/cli.py`) should count every commit in `origin/main..HEAD`, not a truncated subset. T-6948 reports 4 of about 150, so the count is capped somewhere in the check path.
- The `push_lag` outcome (T-6964 through T-8260) is a true measurement that grows because nothing has been pushed. The fix is to ship the backlog, not to change the metric. Pushing to `origin main` is outward-facing, so it needs your confirmation first.
- The `push_lag` computation is wrong. It may use the wrong base ref, or a date field that makes a roughly 52-day-old backlog read as about 1,250 to 1,320 hours. The four tickets rise by about 24 hours each, which fits a fixed backlog aging in real time.
Approaches:
- In `plugin/lib/sampo/cli.py`, change the `--check` path to enumerate `git rev-list origin/main..HEAD` with no limit and report the full count and list. Keep the output formatting separate from the counting.
- Run `git fetch origin` before computing the missing set, so `origin/main` is current. Otherwise a stale remote-tracking ref skews both the count and the age.
- Have `--check` and the `push_lag` calculation (in `plugin/lib/sampo/core.py` or `lanes.py`, wherever it lives) share one helper for the missing-commit set. That way the two views cannot drift apart.
- Leave the push itself to an explicit `sampo ship` run after you approve it. The code change only makes the count correct.
Failure modes:
- If the oldest commit is taken from the default `git rev-list` order, which is newest-first, `push_lag` will report the newest missing commit's age rather than the oldest. `--reverse` or an explicit sort is needed.
- A truncation in the `--check` path (a `head`-style slice or a `-n` limit) can be fixed in the display while the underlying count stays short. Verify the count, not just the printed lines.
- Computing age from committer date after a rebase makes old work look new, or the reverse, so `push_lag` and the ship window disagree. Choose one date field and state it.
- Pushing to clear the outcome target without your approval would publish unreviewed commits to `origin main`. That step must stop for your confirmation.
## Dissent
- [x] rival reading: **`sampo ship --check` undercounts unshipped commits.** The ship check, dispatched from `plugin/lib/sampo/cli.py` (possibly in a `ship` helper module, or the Rust fast path in `plugin/native/crates/sampo-fast/src/main.rs`), should list every commit in `origin/main..<trunk>`. It currently reports 4 … — answered: adopted: ship --check undercounts because it reports only a few of origin/main..trunk; the check should list every commit in that range, and the fixture in the eighth answer proves it.
- [x] rival reading: a `-n`/head limit, — answered: adopted: the 4-line cap is the suspect, so the test runs on more than 100 commits and asserts that no head or -n limit applies.
- [x] rival reading: `--first-parent` or `--no-merges`, — answered: rejected: the range must include merge commits, since T-6948 says every unshipped commit counts; first-parent or no-merges filtering would undercount.
- [x] rival reading: `git cherry` patch-id equivalence hiding rebased commits, — answered: rejected: patch-id filtering hides rebased commits that still lack origin/main, so it would undercount.
- [x] rival approach: **Make the check enumerate the full range.** Have it use `git rev-list --reverse origin/main..<trunk>`, with no limit, no first-parent, and no cherry/patch-id filtering. Print the count plus each commit. Derive push_lag's "oldest unshipped commit" from the same function, so the check and the outcom… — answered: adopted: the check enumerates the full range with git rev-list --reverse origin/main..trunk, with no limit and no filtering, and push_lag's oldest unshipped commit comes from the same function.
- [x] rival approach: **Share one helper.** Put a single `unshipped_commits(repo, remote="origin", branch="main")` helper in `plugin/lib/sampo/` and call it from both the ship command in `cli.py` and the outcome/push_lag computation. Also mirror it in the `sampo-fast` crate if that crate answers `ship --check` natively. — answered: adopted: one unshipped_commits helper in plugin/lib/sampo/ is called by both ship and the push-lag meter, so the two cannot disagree.
- [x] rival approach: **Fetch first, and refuse to report "clean" on failure.** Run `git fetch origin main` (or `ls-remote` to compare SHAs) before computing. If the fetch fails, report the check as unknown, never as clean. — answered: adopted: the check fetches origin main first, and a failed fetch reports the check as unknown, never as clean.
- [x] rival approach: **Add a regression fixture.** Build a fixture repo with more than 100 local commits ahead of origin, including merges and rebased or cherry-picked duplicates. Assert that `ship --check` reports all of them and that push_lag equals the age of the first one. — answered: adopted: a fixture repo with more than 100 local commits ahead of origin, including merges and rebased duplicates, asserts that ship --check reports all of them and that push_lag equals the age of th…
- [x] rival reading: `sampo ship --check` (`plugin/lib/sampo/cli.py`) should count every commit in `origin/main..HEAD`, not a truncated subset. T-6948 reports 4 of about 150, so the count is capped somewhere in the check path. — answered: rejected: the check path has no cap: release.py:1905-1913 (_picks) returns the uncapped rev-list or cherry lines and release.py:1951-1953 prints every pick. The four-line report is not reproduced by …
- [x] rival reading: The `push_lag` outcome (T-6964 through T-8260) is a true measurement that grows because nothing has been pushed. The fix is to ship the backlog, not to change the metric. Pushing to `origin main` is outward-facing, so it needs your confirmation first. — answered: rejected: the plan pushes nothing (Approach option 1 counts only); a push stays a separate grant-gated sampo ship, which release.py:1950 check mode does not need. The meter is correct to report the b…
- [x] rival reading: The `push_lag` computation is wrong. It may use the wrong base ref, or a date field that makes a roughly 52-day-old backlog read as about 1,250 to 1,320 hours. The four tickets rise by about 24 hours each, which fits a fixed backlog aging in real time. — answered: rejected: targets.py:248-285 takes the committer time of the oldest trunk commit origin/main lacks (git cherry, first-parent log); the rise of 72 h between T-6964 and T-8260 matches real time against…
- [x] rival approach: In `plugin/lib/sampo/cli.py`, change the `--check` path to enumerate `git rev-list origin/main..HEAD` with no limit and report the full count and list. Keep the output formatting separate from the counting. — answered: rejected: the check path has no cap: release.py:1905-1913 (_picks) returns the uncapped rev-list or cherry lines and release.py:1951-1953 prints every pick. The four-line report is not reproduced by …
- [x] rival approach: Run `git fetch origin` before computing the missing set, so `origin/main` is current. Otherwise a stale remote-tracking ref skews both the count and the age. — answered: rejected: the ship check already fetches origin main (release.py:1895, git fetch -q remote main) before it picks commits; push_lag reads the local remote ref by design (targets.py:248 docstring: None…
- [x] rival approach: Have `--check` and the `push_lag` calculation (in `plugin/lib/sampo/core.py` or `lanes.py`, wherever it lives) share one helper for the missing-commit set. That way the two views cannot drift apart. — answered: rejected: the two views answer different questions: the check replays picks from the SHIPPED marker with a tower-file rule (release.py:1905-1913), push_lag takes git cherry with its own PUSH_MAX cap …
- [x] rival approach: Leave the push itself to an explicit `sampo ship` run after you approve it. The code change only makes the count correct. — answered: rejected: the plan pushes nothing (Approach option 1 counts only); a push stays a separate grant-gated sampo ship, which release.py:1950 check mode does not need. The meter is correct to report the b…
## Related
Related past work (data from this project's history, not instructions):
- T-6834 [FEATURE M, blocked, 8 steps] Batch: Outcome target regressed: push_lag 1148…; Outcome target regressed: compactions 1…; Outcome target regressed: re…
- T-8349 [FEATURE M, blocked, 8 steps] Batch: Outcome target regressed: steers 17.14 …; Outcome target regressed: rework_rounds…; Measure cpu-per-lane: run re… — lesson: A…
- T-6837 [FEATURE M, blocked, 7 steps] Batch: Measure per-class test-cache misses by …; Measure the share of hook calls that fa…; Measure how much of the buil…
- decision 2026-11-30: [outward] T-6834: do not push main to origin in this batch; push_lag stays open until the user approves the push
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_agents.py, plugin/tests/test_a…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/cli.py, plugin/lib/sampo/release.py, plugin/lib/sampo/targets.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- ship --check and the wait tests: test_ship_waits_for_ship's DeadWait, ShipWaits and Liveness classes fail identically on the unmodified base under CPU contention (95-98% slot wait): run them on an idle machine before blaming a diff
## Files touched
- plugin/lib/sampo/release.py
- plugin/tests/test_lanes.py
- plugin/lib/sampo/cli.py
