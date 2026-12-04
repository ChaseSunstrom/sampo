---
id: T-4805
type: SECURITY
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-16T09:41:03Z
updated: 2026-11-16T23:18:00Z
rival_at: 2026-11-16T21:41:22Z
rival_split: true
builder_model: haiku
base: 78ac8292f94f34b850fd5579a70b2402708af5b8
base_tree: dd6838088069e1587f4dea4d09bceaea14f1f1b8
predict_minutes: 32
predict_attempts: 1
plan0_at: 2026-11-16T21:42:02Z
plan0_scope: []
builder_returned: 2026-11-16T22:34:56Z
lane_stop: merged 2026-11-16T23:07:34Z
lane_verified: 7940228aa87bfe5e955803d42ff00a0122c5c449
verified: strong
unproven: [docs]
---
# SECURITY: release _push, ship and the genesis publish (rune.py ~1708) run only the…
## Raw request
> SECURITY: release _push, ship and the genesis publish (rune.py ~1708) run only the private-term scan, not lanes.land_holds: no per-file guard check or self-change gate on those paths; decide per path whether the hold belongs there (a release carries already-gated commits) and record why where it does not (T-4785's reviewer, 2026-11-16)
## Interpretation
Commits made straight on the trunk (the main thread's own S tasks, not a lane) reach the user's GitHub main through sampo ship or sampo release without the self-change gate ever judging them, so with trust on a direct edit that makes the guard block less would ship unjudged. Reading 1: give the push paths the hold for exactly what bypassed it: the direct commits a lane did not land; the lane-landed ones were judged by land_holds and are not judged again. Chosen. Reading 2: run all of land_holds at every push over the whole range; ruled out: it re-judges every lane's guarded files under the ship task's grants and re-holds footprint growth each lane already paid for or the user approved per commit. The genesis publish commits only site data (it refuses any file outside site/genesis, the stats file and the cards), so no plugin hold belongs there: record why in the code.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo ship holds a direct trunk commit (one no recorded lane merge landed) that makes the guard allow a command it refused, before any push, naming the commit — verify with `python3 plugin/tests/run.py test_ship -k direct_guard_weakening`
- [x] sampo release --push holds the same direct commit in what it merges onto main, before the push — verify with `python3 plugin/tests/run.py test_release -k direct_guard_weakening`
- [x] a commit a lane landed (recorded in the ledger) is not judged again at ship, and a direct commit that touches no judged file runs no gate — verify with `python3 plugin/tests/run.py test_ship -k lane_landed_not_rejudged`
- [x] the genesis publish names why no plugin hold belongs there, and the map documents the push hold — verify with `grep -q T-4805 plugin/lib/sampo/rune.py && grep -q T-4805 docs/map/ops-1.md`
- [x] every place that pushes to a remote's main (release, ship, genesis, the PR train) calls the push hold or land_holds, or names its T-4805 exemption, checked by a source-scan test so a new push path can't skip both — verify with `python3 plugin/tests/run.py test_release -k every_push_path_is_held_or_exempt`
## Non-goals
No change to land_holds, the train, serve or the PR train. No per-file guard check at push (the edit-time hook and land_holds judge files). No hold on the genesis publish. Never sampo ask: a hold names the commit and what the guard now allows, and the existing per-commit core yes is the only way past.
## Approach (options → choice → why)
1) lanes.land_holds at ship and release with a synthetic brief over origin/main..head. Outcome: one function on every path. Fails if the standing core yes is off (the per-file guard check refuses every guarded file a lane already landed) or footprint grew over several lanes each approved alone.
2) The self-change gate per direct commit: each first-parent commit in what ship or release pushes that no recorded lane merge landed (the ledger's records of landed tips from the train and sampo lane merge, never commit messages) and that touches a judged file, judged against its parent, failing closed when it can't run; lane-landed commits skipped. Outcome: exactly what bypassed the gate is judged, once. Fails if a direct commit's parent tree lacks the harness (then origin/main's harness judges it) or the ledger lost a landed record (then the commit is judged: a false hold, never a miss).
3) One guard-only range gate over origin/main..head. Outcome: one run per ship. Fails if a lane's per-commit approved verdict change re-holds at every ship, since the yes was for that commit, not the range.
4) do less: record in ship, release and genesis why no hold belongs, and change no code. Outcome: nothing slower. Fails because direct commits with trust on reach GitHub with no 'guard blocks no less' judgment.
Choice 2 (75%): called from release.ship before the push (after the private refusal) and release._push over main..landed in its worktree; genesis gets a T-4805 comment naming why no hold belongs. Why: it closes the one path that skips the gate without re-judging what was judged; the 25% is the ledger's landed records not covering every lane-landed tip (serve, the PR train), which shows as a false hold in the tests.
## Risks and rollback
A false hold blocks ship until the commit is reverted or the user says yes per commit; it fails closed by design. A slow gate lengthens ship: measure seconds per judged direct commit and record it in NUMBERS. Rollback: revert the lane's merge; nothing on disk changes shape.
## Execution prompt
## Steps
1. [x] Failing tests: ship and release hold a direct guard weakening; a lane-landed commit is skipped
2. [x] The push hold: direct commits from the ledger's landed records, the self-change gate per commit, wired into ship and release._push
3. [x] Genesis comment, the source-scan test of every push path, docs/map line, NUMBERS: seconds per judged commit
## Resume here
<!-- auto -->
- 2026-11-16T22:28:29Z steps 3/3 done
- git: worktree-agent-ac8cb6b7a55b04995; 3 uncommitted: docs/map/ops-1.md, plugin/lib/sampo/release.py, plugin/tests/test_ship.py
- touched since last checkpoint: plugin/lib/sampo/selfgate.py, plugin/lib/sampo/serve.py, plugin/lib/sampo/train.py, plugin/lib/sampo/pr.py, plugin/lib/sampo/lanes.py, plugin/tests/test_release.py, .fm-scratch/time_cutoff.py, plugin/lib/sampo/release.py, docs/map/ops-1.md, plugin/tests/test_ship.py
## Docs impact
docs/map/ops-1.md
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_ship -k direct_guard_weakening 2>&1 | tail -30` → ✗ exit 1 · Ran 2 tests in 3.6s (1 jobs, 8 at a time; slowest: ShipDirectCommits 1s; cpu 3.0 s) / FAILED (1 classes: test_ship.ShipDirectCommits) [ran] [tree 9bfc2d4505a3] [world c30dcdb9a4] (2026-11-16T21:51:08Z)
- (step 1) `python3 plugin/tests/run.py test_ship -k direct_guard_weakening` → ✗ exit 1 · Ran 2 tests in 1.5s (1 jobs, 8 at a time; slowest: ShipDirectCommits 1s; cpu 1.2 s) / FAILED (1 classes: test_ship.ShipDirectCommits) [ran] [tree 9bfc2d4505a3] [world c30dcdb9a4] (2026-11-16T21:51:12Z)
- (step 2) `python3 plugin/tests/run.py test_ship -k direct_guard_weakening` → exit 0 · Ran 2 tests in 1.2s (1 jobs, 8 at a time; slowest: ShipDirectCommits 1s; cpu 1.1 s) / OK [ran] [tree 1ab39ca3fd57] [world c30dcdb9a4] (2026-11-16T21:53:36Z)
- (step 3) `python3 plugin/tests/run.py test_release -k every_push_path_is_held_or_exempt` → exit 0 · Ran 1 tests in 3.6s (1 jobs, 8 at a time; slowest: PushHold 3s; cpu 3.4 s) / OK [ran] [tree 4b81e98aca17] [world c30dcdb9a4] (2026-11-16T21:55:47Z)
- (step 2) `python3 plugin/tests/run.py test_release -k PushHold` → exit 0 · Ran 11 tests in 11.3s (11 jobs, 8 at a time; slowest: PushHold.test_every_landing_path_records_what_it_landed 8s, PushHold.test_every_push_path_is_held_or_exempt 7s, PushHold.test_direct_guard_weakening_by_moving_the_guard_or_its_cases_away_is_held 1s; cpu 13.1 s; waited 9 s of 11 s wall for a slot (81%), 50 s summed over jobs) / OK [ran] [tree 462136bdf3b3] [world c30dcdb9a4] (2026-11-16T22:21:28Z)
- (step 3) `python3 plugin/tests/run.py test_ship -k ShipDirectCommits` → exit 0 · Ran 10 tests in 3.8s (1 jobs, 8 at a time; slowest: ShipDirectCommits 3s; cpu 3.3 s) / OK [ran] [tree 462136bdf3b3] [world c30dcdb9a4] (2026-11-16T22:21:33Z)
- (step 1) `python3 plugin/tests/run.py test_ship -k direct_guard_weakening -k lane_landed_not_rejudged -k cutoff` → exit 0 · Ran 7 tests in 11.1s (1 jobs, 8 at a time; slowest: ShipDirectCommits 9s; cpu 3.7 s) / OK [ran] [tree 789b3f2de4ae] [world c30dcdb9a4] (2026-11-16T22:28:15Z)
- (step 2) `python3 plugin/tests/run.py test_release -k direct_guard_weakening` → exit 0 · Ran 2 tests in 5.4s (2 jobs, 8 at a time; slowest: PushHold.test_direct_guard_weakening_in_what_release_merges_is_held_before_the_push 1s, PushHold.test_direct_guard_weakening_by_moving_the_guard_or_its_cases_away_is_held 1s; cpu 1.8 s) / OK [ran] [tree 789b3f2de4ae] [world c30dcdb9a4] (2026-11-16T22:28:23Z)
- (step 3) `python3 plugin/tests/run.py test_release -k every_push_path_is_held_or_exempt` → exit 0 · Ran 1 tests in 4.4s (1 jobs, 8 at a time; slowest: PushHold 4s; cpu 3.7 s) / OK [ran] [tree 789b3f2de4ae] [world c30dcdb9a4] (2026-11-16T22:28:28Z)
- (step 4) `python3 plugin/tests/run.py test_ship test_release -k lane_landed_not_rejudged` → ✗ exit 1 · run.py: no test matches test_release with -k lane_landed_not_rejudged [ran] [tree 789b3f2de4ae] [world c30dcdb9a4] (2026-11-16T22:29:21Z)
- (step 4) `python3 plugin/tests/run.py test_ship -k lane_landed_not_rejudged` → exit 0 · Ran 3 tests in 2.0s (1 jobs, 8 at a time; slowest: ShipDirectCommits 1s; cpu 1.5 s) / OK [ran] [tree 789b3f2de4ae] [world c30dcdb9a4] (2026-11-16T22:29:27Z)
- (ac 1) `python3 plugin/tests/run.py test_ship -k direct_guard_weakening` → exit 0 · Ran 3 tests in 2.7s (1 jobs, 8 at a time; slowest: ShipDirectCommits 2s; cpu 1.8 s) / OK [ran] [tree a61197d8a1f3] [world c30dcdb9a4] (2026-11-16T23:17:41Z)
- (ac 2) `python3 plugin/tests/run.py test_release -k direct_guard_weakening` → exit 0 · Ran 2 tests in 1.4s (2 jobs, 8 at a time; slowest: PushHold.test_direct_guard_weakening_by_moving_the_guard_or_its_cases_away_is_held 1s, PushHold.test_direct_guard_weakening_in_what_release_merges_is_held_before_the_push 0s; cpu 1.4 s) / OK [ran] [tree a61197d8a1f3] [world c30dcdb9a4] (2026-11-16T23:17:41Z)
- (ac 3) `python3 plugin/tests/run.py test_ship -k lane_landed_not_rejudged` → exit 0 · Ran 3 tests in 2.3s (1 jobs, 8 at a time; slowest: ShipDirectCommits 2s; cpu 1.7 s) / OK [ran] [tree a61197d8a1f3] [world c30dcdb9a4] (2026-11-16T23:17:41Z)
- (ac 4) `grep -q T-4805 plugin/lib/sampo/rune.py && grep -q T-4805 docs/map/ops-1.md` → exit 0 · (no output) [ran] [tree a61197d8a1f3] [world c30dcdb9a4] (2026-11-16T23:17:41Z)
- (ac 5) `python3 plugin/tests/run.py test_release -k every_push_path_is_held_or_exempt` → exit 0 · Ran 1 tests in 4.1s (1 jobs, 8 at a time; slowest: PushHold 3s; cpu 3.4 s) / OK [ran] [tree a61197d8a1f3] [world c30dcdb9a4] (2026-11-16T23:17:41Z)
- (audit intent) `review: one fm-reviewer pass over several rounds, approved; the train 1116k gate (526 modules) passed the landed tree` → a commit made straight on the trunk (not through a lane or PR) reached GitHub unjudged; ship and release --push now run the self-change gate on each such commit, one core yes per commit [tree a61197d8a1f3] (2026-11-16T23:17:41Z)
- (audit edge) `review: one fm-reviewer pass over several rounds, approved; the train 1116k gate (526 modules) passed the landed tree` → a moved guard file is seen through rename detection; a failed git listing holds the push (fail closed); commits before the cutoff (the landing of T-4805 itself) are exempt and named a trust boundary [tree a61197d8a1f3] (2026-11-16T23:17:41Z)
- (audit adversary) `review: one fm-reviewer pass over several rounds, approved; the train 1116k gate (526 modules) passed the landed tree` → every landing path writes a lane_landed record, enforced by a source scan (every_push_path_is_held_or_exempt), so a path that skips the record is caught by a test, not trusted; approval is per sha, so one yes can't cover a later commit [tree a61197d8a1f3] (2026-11-16T23:17:41Z)
- (audit operator) `review: one fm-reviewer pass over several rounds, approved; the train 1116k gate (526 modules) passed the landed tree` → a judged commit costs about 66 s cold at ship; the base cache selfgate-base-push.json keeps a rerun cheap; the hold names the commit and the one yes it needs [tree a61197d8a1f3] (2026-11-16T23:17:41Z)
## Log
- 2026-11-16T09:41:03Z created
- 2026-11-16T21:40:58Z planned: it has criteria and steps
- 2026-11-16T21:41:37Z step 3 text: Genesis comment, docs/map line, NUMBERS: seconds per judged commit → Genesis comment, the source-scan test of every push path, docs/map line, NUMBERS: seconds per judged commit
- 2026-11-16T21:41:38Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4805.builder.md
- 2026-11-16T21:41:44Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4805.builder.md
- 2026-11-16T21:41:50Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4805.builder.md
- 2026-11-16T21:42:02Z focused
- 2026-11-16T21:42:02Z predicted from its closes: 32 min, 1 attempt(s)
- 2026-11-16T21:44:46Z focused
- 2026-11-16T21:58:06Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-16T22:24:26Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T22:34:56Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T23:07:34Z merged worktree-agent-ac8cb6b7a55b04995 in merge train
- 2026-11-16T23:16:32Z verified: the full suite is green on 7940228aa, which contains 7940228aa
- 2026-11-16T23:17:14Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ac8cb6b7a55b04995
- 2026-11-16T23:17:15Z focused
- 2026-11-16T23:18:00Z done
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: a decision-and-record task. For each of the three paths (release `_push`, `ship`, and the genesis publish near `rune.py` ~1708), decide whether `lanes.land_holds` belongs. Add it where a path carries ungated content, and write a rationale (comment or doc) where it doesn't. The rationale …
- Add `lanes.land_holds` to all three paths uniformly, with no per-path decision. This is a narrower reading that ignores the "record why" clause.
- Don't add the hold anywhere. Just document why the private-term scan is enough, as an audit response only.
- Wider scope: the private-term scan itself is the gap, so unify the scan and the hold into one shared pre-publish check that all three paths call.
Approaches:
- Read `lanes.land_holds` first to see what it needs (a per-file guard check via `fmguard.py`, plus a self-change gate). Then trace each caller path to see what it publishes. Wire the hold into `ship` and the genesis publish if they can carry new, ungated changes. Leave `release _push` unwired with a…
- Write a small helper such as `_pre_publish_checks(path_kind)` that always runs the private-term scan. It runs `land_holds` only for the kinds that need it, with the per-kind justification in one table. This keeps the decision in a single place.
- Add the hold to all three paths behind a flag, defaulting on for `ship` and genesis and off for release. Record the reasons in `.sampo/` task notes for T-4785. This is the heaviest option and leaves the most surface to maintain.
- Do the minimum: put a "why not" comment at each path that stays unguarded, and wire the hold only where the trace shows an ungated route. Back this with a test in `plugin/tests/` that fails if a publish path calls neither the hold nor carries the recorded exemption.
Failure modes:
- `release _push` may not carry only gated commits. If someone can run it with local, unreviewed commits, the "already gated" exemption is false and the comment records a wrong claim. Verify what range it pushes before writing the reason.
- The genesis publish at `rune.py` ~1708 is likely a first push with no prior gated history, so a per-file guard check may have no base to diff against. `land_holds` could then error or pass everything silently, and the hold becomes a no-op.
- The self-change gate may block `ship` when it changes the gate's own files (`fmguard.py`, `lanes`). That creates a bootstrap problem where `ship` can't ship its own fix. Check for an override path.
- Line numbers drift (~1708 is approximate, and HEAD moves). Anchoring on the line instead of the symbol puts the hold or comment in the wrong place. The `fm doctor`, `plugin/tests/run.py` and `workflowlint` gates also won't catch a missing hold unless a test asserts it.
## Dissent
- [x] rival reading: Likeliest: a decision-and-record task. For each of the three paths (release `_push`, `ship`, and the genesis publish near `rune.py` ~1708), decide whether `lanes.land_holds` belongs. Add it where a path carries ungated content, and write a rationale (comment or doc) where it doesn't. The rationale … — answered: Taken: the plan is per path; ship and release carry direct commits no lane gate judged, so they get the hold; genesis carries only site data and gets the recorded why
- [x] rival reading: Add `lanes.land_holds` to all three paths uniformly, with no per-path decision. This is a narrower reading that ignores the "record why" clause. — answered: Rejected: uniform land_holds re-judges lane files under the ship task's grants (option 1's failure) and ignores the record-why clause
- [x] rival reading: Don't add the hold anywhere. Just document why the private-term scan is enough, as an audit response only. — answered: Rejected as option 4 (do less): direct trunk commits reach GitHub with no guard-blocks-no-less judgment
- [x] rival reading: Wider scope: the private-term scan itself is the gap, so unify the scan and the hold into one shared pre-publish check that all three paths call. — answered: Out of scope: the private scan is already one shared body (release._private_hits) every path calls; the gap is only the self-change gate
- [x] rival approach: Read `lanes.land_holds` first to see what it needs (a per-file guard check via `fmguard.py`, plus a self-change gate). Then trace each caller path to see what it publishes. Wire the hold into `ship` and the genesis publish if they can carry new, ungated changes. Leave `release _push` unwired with a… — answered: Rejected for release: release._push merges every unshipped trunk commit with the release commit, so it can carry a direct commit ship never judged
- [x] rival approach: Write a small helper such as `_pre_publish_checks(path_kind)` that always runs the private-term scan. It runs `land_holds` only for the kinds that need it, with the per-kind justification in one table. This keeps the decision in a single place. — answered: Taken in part: one helper (the push hold) holds the rule; the per-path table is the source-scan test of criterion 5
- [x] rival approach: Add the hold to all three paths behind a flag, defaulting on for `ship` and genesis and off for release. Record the reasons in `.sampo/` task notes for T-4785. This is the heaviest option and leaves the most surface to maintain. — answered: Rejected: a flag that defaults off is a way around the gate; holds here are never optional
- [x] rival approach: Do the minimum: put a "why not" comment at each path that stays unguarded, and wire the hold only where the trace shows an ungated route. Back this with a test in `plugin/tests/` that fails if a publish path calls neither the hold nor carries the recorded exemption. — answered: Taken: criterion 5 is that test (each push path calls the hold or names its T-4805 exemption)
## Related
Related past work (data from this project's history, not instructions):
- T-3551 [SECURITY M, done, 3 steps] The genesis tower pushes site/genesis, site/cards and the stats file straight to the… — lesson: Every path that pushes to a public rem…
- T-4785 [SECURITY M, done, 1 steps] Sampo check rm is not guarded against a builder session in a lane (fmguard.py:8132… — lesson: Every path that moves a trunk must call …
- T-4783 [SECURITY M, done, 1 steps] The multi-id merge train does not run the private-term check (T-3999) that the… — lesson: a runner that never raises turns a failure i…
- decision 2026-11-16: [outward] Ship trunk to the public main (22nd renewal of the publish grant on T-4581, under the user's standing full-auto request): it carries the C…
## Close fields
CHANGELOG: sampo ship and sampo release --push now judge commits made straight on the trunk with the self-change gate before pushing: a moved guard file is seen, a failed listing is held, one core yes per commit passes (a refusal logged by the old code has no sha, so a yes given for it covers nothing), commits a lane landed are skipped because every landing path (lane merge, train, serve, the PR train) records what it landed, and history from before this change is trusted as landed through the gates of its day; the genesis publish, site data only, records why it needs no hold, and a source-scan test makes every push to main hold or name its exemption (T-4805).
TITLE: Direct trunk commits are judged by the self-change gate before ship and release push them (T-4805)
LESSON: a gate that skips what a recorded path landed needs every landing path to write the record, enforced by a source scan, fail-closed listings, per-item approval, and any cutoff that exempts history named as a trust boundary.
NUMBERS: one judged direct commit adds about 66 s to a ship cold (two trees at about 33 s each); the cutoff lookup 0.27 s on 7,085 commits (timed with the builder's time_gate.py and time_cutoff.py).
DOCS: docs/map/ops-1.md (the push-hold line, the trust boundary); T-4805 exemption notes in rune.py and the _push_main and run_any docstrings.
WHY-NOT-CAUGHT: land_holds covered only lane and PR landings and no test enumerated every path that pushes main; every_push_path_is_held_or_exempt now does.
## Measurements
one judged direct commit adds about 66 s to a ship cold (two trees at about 33 s each); the cutoff lookup 0.27 s on 7,085 commits
## Why not caught
land_holds covered only lane and PR landings and no test enumerated every path that pushes main; every_push_path_is_held_or_exempt now does.
## Lessons
- a gate that skips what a recorded path landed needs every landing path to write the record, enforced by a source scan, fail-closed listings, per-item approval, and any cutoff that exempts history named as a trust boundary
## Plan gaps
- failed first: step 1 Failing tests: ship and release hold a direct guard weakening; a lane-landed commit is skipped
## Files touched
- plugin/tests/test_ship.py
- plugin/tests/test_release.py
- plugin/lib/sampo/release.py
- plugin/lib/sampo/rune.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/train.py
- docs/map/ops-1.md
- .fm-scratch/time_gate.py
- plugin/lib/sampo/selfgate.py
- plugin/lib/sampo/serve.py
- plugin/lib/sampo/pr.py
- .fm-scratch/time_cutoff.py
