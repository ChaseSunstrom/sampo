---
id: T-4308
type: FEATURE
tier: HUGE
status: planned
priority: normal
scope: []
depends_on: [T-4307, T-5082, T-5083, T-5084, T-5085, T-5086, T-5087, T-5088, T-5089, T-5090, T-5091]
source: user
created: 2026-11-11T16:55:57Z
updated: 2026-11-26T01:50:47Z
parent: T-4232
big_branch: big/T-4308
big_cut: ce7825e6ef0e45d0ac7f477992906fa5c9797beb
batched_in: T-6729
---
# Live at once, proved behind
## Raw request
> Milestone m2 of T-4232 (PROGRAMME 1 Fast path: a change takes effect in minutes, at a tenth of the CPU): Live at once, proved behind. Outcome: a lane whose own affected tests and the hook smoke pass is on the build branch within minutes; the full gate runs behind on the merged head; a red head is reverted automatically and the hooks can never be bricked by a bad tree
## Interpretation
a lane whose own affected tests and the hook smoke pass is on the build branch within minutes; the full gate runs behind on the merged head; a red head is reverted automatically and the hooks can never be bricked by a bad tree
This milestone is part of T-4232's Design: its own full plan (Design, Breakdown, Integration) is written when it starts: sampo big plan T-4308.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a lane whose own affected tests and the hook smoke pass is on the build branch within minutes; the full gate runs behind on the merged head; a red head is reverted automatically and the hooks can never be bricked by a bad tree
- [ ] in live mode a lane whose recorded lane check is green at its tip lands after only its interaction tests (what both it and trunk since its merge-base reach), the hook smoke and the front checks run on the merged tree; every other configured check and the whole suite run behind on the merged head
- [ ] the behind gate runs every check the front skipped, and sampo ship pushes a head only when every configured check passed on its code tree (in front, behind, or in its own run)
- [ ] a red behind run is pinned on the pending merge whose recorded reach holds the red class and that merge is reverted by code, with no bisection run when one merge alone reaches it
- [ ] when the live tree fails to import, or its guard or TaskCompleted gate raises, the hook answers from the newest tree whose hook smoke passed (the green ref), never from a red HEAD and never by blocking every call, and sampo doctor names the fallback
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] write the full plan: sampo big plan T-4308, then sampo big check T-4308  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-11T16:55:57Z created
- 2026-11-18T21:01:40Z slice: T-5040 hook smoke module
- 2026-11-18T21:01:43Z slice: T-5042 train runs hook smoke before ff (depends T-5040)
- 2026-11-19T05:04:24Z big plan: skeleton written (Design, Breakdown, Integration)
- 2026-11-19T06:10:16Z big expand: c1=T-5082, c5=T-5083, c7=T-5084, c2=T-5085, c6=T-5086, c9=T-5087, c3=T-5088, c4=T-5089, c8=T-5090, c10=T-5091
- 2026-11-19T06:22:13Z expanded by the milestone planner workflow: c1=T-5082 c5=T-5083 c7=T-5084 c2=T-5085 c6=T-5086 c9=T-5087 c3=T-5088 c4=T-5089 c8=T-5090 c10=T-5091; cross-milestone file clashes ordered T-4336 first (owns the measure registry), then by milestone number. note: deadlock, c8 and c10 wait on T-5042, whose inferred dep names T-4308; veto it with sampo relate --drop T-5042 T-4308
- 2026-11-26T01:50:47Z batched into T-6729
## Follow-ups captured
## Design
note: Done = in live mode the train lands a lane whose lane check is green at its tip after its interaction tests, the hook smoke and the front checks; the rest of the gate runs behind on the merged head; a red behind run is pinned from recorded reach and that merge is reverted by code; the hooks answer from the last smoke-green tree when the live one breaks; origin still gets only fully gated heads.
note: existing (done): T-3141 land after the fast checks, full suite behind, a red suite reverts that merge (lanes.pm_record, pm_verify, _pm_revert, pm_run); T-3544 the train gate runs only the batch affected tests (train._affected_gate); T-3800 a red HEAD run is narrowed and bisected over pending merges (lanes._pm_first_red); T-3666 ship pushes the newest commit the behind run passed (release._verified, lanes.pm_full_pass); T-4540 reverts wait for the train lock; T-3727 crash_heal.
note: existing (code): plugin/hooks/hook committed_library loads the library from HEAD when the working copy fails to import; hooks._committed does the same for fmguard; both read HEAD, which after a live landing can be the red head itself.
note: existing (code, review): train._unchecked (plugin/lib/sampo/train.py near 2925, T-4767) already holds a lane out of a train unless its check is green at its tip or its newest affected run is clean; livegate.own_green is the first half of that rule, and c8 makes _unchecked call it rather than keep a copy.
note: existing (code, review): train._run already computes each lane reach, the tests its diff reaches on the merged scratch tree (reach(i), plugin/lib/sampo/train.py near 866); c8 records that set as the merge reach and never computes it again.
note: existing (code, review): a TaskCompleted handler that raises exits 0 today (hooks.run keeps code 0 in its generic except; only the Ward internal error path near plugin/lib/sampo/hooks.py 3135 exits 2), so a raising TaskCompleted gate lets unevidenced work through; c3 marks both paths.
note: existing (code, review): doctor check_hook_errors (plugin/lib/sampo/doctor.py near 1775) already shows a committed-library fallback line as a WARN hook error; c4 adds the named FAIL for a fallback beside it.
note: in flight: T-5040 (lane) sampo.hooksmoke.run(plugin) -> (ok, why) in plugin/lib/sampo/hooksmoke.py; T-5042 (planned) train._run calls it on the merged scratch tree before the fast-forward and refuses on a red smoke. M1 (T-4307: T-5004 lane_live events, T-5005 sampo measure) gives the accept-to-live clock.
note: boundary: the entry script plugin/hooks/hook itself has no fallback (it is what reads the ref); the front hook smoke (T-5042) guards it on every landing, and a hand edit to it needs the core grant.
interface: greenref.HOOK_REF is refs/sampo/green/hook, a local ref never pushed; greenref.mark(main, sha) and greenref.read(main) -> sha or None, in plugin/lib/sampo/greenref.py
interface: plugin/hooks/hook reads the same ref name with plain git and never imports greenref (the library may be what is broken); a test holds the two names equal
decision: the hook entry load order is working tree, then HEAD, then the green ref, then fail closed (PreToolUse, TaskCompleted) or skip (other events); each fallback writes one hooks.log line naming the tree it used; a red HEAD here is one that fails to import or whose guard or gate raises (c3)
decision: a PreToolUse or TaskCompleted call that raises on the live tree is answered once by a child run of hooks/hook with --tree green (green ref library only); that answer is final, never a second retry
decision: the green child gets only what is left of the 5 s PreToolUse budget (plugin/hooks/hooks.json timeout 5); with under 1 s left no child starts and the call fails closed
interface: livegate.mode(p) -> live or gated: meta train_mode, FOREMAN_FULL_GATE=1 forces gated; default live; in plugin/lib/sampo/livegate.py
interface: livegate.split(checks, meta) -> (front, behind): front is the suite (narrowed) plus meta front_checks; behind is every other configured check, in configured order
interface: livegate.own_green(brief, tip) -> bool: check_state green and check_tip equal to tip; train._unchecked calls it (c8)
interface: livegate.interaction(p, main, base, tip) -> sorted test names that cli.affected picks both for the lane since its merge-base and for trunk from that merge-base to base
interface: lanes.pm_record(p, sha, tid, main, spawn=True, behind=None, reach=None): behind lists the checks to run after the suite on that merge; reach is the lane affected classes
interface: a pm_full_pass row gains checks, the configured checks that passed on that tree; release._verified takes a row only when it names every configured check
decision: in live mode the front set is the union, over the check-green lanes, of each lane interaction with trunk, plus every test that two or more lanes of the same train both reach (train reach(i)), so lanes landing together are tested together in front
decision: a red behind run is pinned on the one pending merge whose reach holds each red class; zero or several such merges, or a red non-suite check: the existing oldest-first bisection (T-3800) decides
decision: the hook smoke stays in front in both modes (T-5042); after every fast-forward whose smoke passed, in gated and live mode alike, the train marks the landed tip with greenref.mark
decision: nothing less proved at origin: ship pushes only a tree every configured check passed; live is the local build branch only
decision: the train turns live only once the fallback (c3), the reach revert (c6) and the ship refusal of a head whose behind checks never passed (c9) are in: c8 waits on all three
decision: a lane whose check is not green at its tip runs its whole affected set in front, as today
note: risk: a reach pin trusts the affected map; when the pinned revert leaves the same class red at HEAD, the next pass bisects as today (T-3800), and the revert note says the pin came from recorded reach with no run.
note: external deps for expand: c8 waits on T-5040, T-5042 and T-5007 (T-5007 rewrites train._run, about 250 lines in flight); c10 also waits on T-5005 for the measure. T-4986, T-5075, T-5004, T-5005, T-5023 and T-5047 touch train.py lightly (rebase only); T-5046 touches release.py outside _verified.
note: cross-milestone: T-4309 plans pm_verify and _pm_green_at changes and a ship-recorded pm_full_pass (its a2); the checks field on a pm_full_pass row (c5) is the one interface, so a ship-recorded pass names the checks that ship ran. T-4312 plans a lean path in plugin/hooks/hook that c2 and c3 rebase with.
note: T-5042 (a slice of this milestone) names no depends_on although it calls the T-5040 hooksmoke.run; its lane must wait for T-5040.
## Breakdown
[c1] Green ref: the last tree whose hook smoke passed
type: FEATURE
tier: S
files: plugin/lib/sampo/greenref.py, plugin/tests/test_greenref.py
covers: 5
criterion: greenref.mark then read gives the sha in a fixture repo; read gives None with no ref; marking a sha the repo lacks is refused; the ref lives outside refs/heads and refs/tags so pushing the branch never carries it :: python3 plugin/tests/run.py test_greenref
step: failing tests on a temp git repo, then HOOK_REF, mark (git update-ref) and read (git rev-parse --verify -q)

[c2] Hook entry falls back to the green tree, not only HEAD
type: FEATURE
tier: M
files: plugin/hooks/hook, plugin/lib/sampo/hooks.py, plugin/tests/test_hook_green_fallback.py
after: c1
covers: 5
criterion: in a fixture checkout whose working tree and HEAD both fail to import, hooks/hook answers PreToolUse from the green ref tree (block case exit 2, allow case exit 0) and logs the tree it used; with no green ref it fails closed as today; the ref name in hooks/hook equals greenref.HOOK_REF :: python3 plugin/tests/run.py test_hook_green_fallback
step: give committed_library in hooks/hook and hooks._committed a revision argument; the entry tries HEAD, then refs/sampo/green/hook, then fails closed

[c3] A guard or gate that raises on the live tree is answered by the green tree
type: FEATURE
tier: M
files: plugin/hooks/hook, plugin/lib/sampo/hooks.py, plugin/tests/test_hook_green_retry.py
after: c2
covers: 5
criterion: with a live fmguard that raises on every call, hooks/hook PreToolUse answers from one hooks/hook --tree green child (allow exit 0, block exit 2); a TaskCompleted handler that raises on the live tree (exit 0 today) is answered by the green child too; a raise in the green tree too fails closed, no call retries twice, and with under 1 s of the 5 s budget left no child starts and the call fails closed :: python3 plugin/tests/run.py test_hook_green_retry
step: hooks sets a module flag on the Ward internal error path (hooks.py near 3135) and on the generic except of hooks.run for TaskCompleted, which today keeps exit 0
step: the entry, for PreToolUse and TaskCompleted with the flag set, reruns the same payload once under --tree green with a timeout of what is left of the hook budget, before it exits 2

[c4] Doctor names a hook fallback
type: FEATURE
tier: S
files: plugin/lib/sampo/doctor.py, plugin/tests/test_doctor_hook_fallback.py
after: c3
covers: 5
criterion: a hooks.log with a fallback line in the last 24 h makes sampo doctor report hooks on fallback as FAIL naming the tree used and the error; no such line gives PASS :: python3 plugin/tests/run.py test_doctor_hook_fallback
step: check_hook_fallback reads the fallback lines c2 and c3 write and registers beside the hook errors check

[c5] The behind gate runs every check the front skipped
type: FEATURE
tier: M
files: plugin/lib/sampo/lanes.py, plugin/tests/test_pm_behind_checks.py
covers: 2, 3
criterion: a merge recorded with behind checks is verified by the suite and then each behind check on its tree; a red behind check marks the merge red naming the check and it is reverted; a green run writes a pm_full_pass row whose checks names the suite and every behind check; a green HEAD covers pending merges only when their behind checks ran green there too :: python3 plugin/tests/run.py test_pm_behind_checks
step: pm_record stores behind; pm_verify and _pm_green_at run those checks after the suite in the same worktree; pm_full_pass takes the checks that passed

[c6] A red behind run is pinned from recorded reach, with no bisection
type: FEATURE
tier: M
files: plugin/lib/sampo/lanes.py, plugin/tests/test_pm_trace_reach.py
after: c5
covers: 4
criterion: three pending merges with recorded reach and a red HEAD run whose red class only the second reaches: the second is marked red and reverted with zero bisection runs and its revert note says it was pinned from recorded reach; a class two merges reach, or none, goes to _pm_first_red as today :: python3 plugin/tests/run.py test_pm_trace_reach
step: pm_record stores reach; pm_run, once the flake rerun at HEAD stays red, maps each red class to the pending merges whose reach holds it before it calls _pm_first_red

[c7] Livegate: what a live-mode train runs in front
type: FEATURE
tier: M
files: plugin/lib/sampo/livegate.py, plugin/tests/test_livegate.py
covers: 2
criterion: mode reads meta train_mode and FOREMAN_FULL_GATE; split keeps the suite and front_checks in front and the rest behind in configured order; own_green holds only for a green check at the same tip; interaction returns the tests both the lane and trunk since their merge-base reach, in a fixture repo with an affected map :: python3 plugin/tests/run.py test_livegate
step: failing tests on a fixture repo, then mode, split, own_green and interaction over cli.affected and the brief meta

[c8] The train lands live in live mode
type: FEATURE
tier: M
files: plugin/lib/sampo/train.py, plugin/tests/test_train_live.py
after: c1, c3, c6, c7, c9
covers: 1, 2
criterion: in live mode a two-lane train of check-green lanes runs only their interaction tests, the tests both lanes reach, the front checks and the hook smoke, never a behind check, fast-forwards, records each merge with behind and reach, and marks the green ref at the tip; a test both lanes reach and trunk does not is in the front run; gated mode marks the green ref too and otherwise runs as today; a lane not check-green runs its whole affected set :: python3 plugin/tests/run.py test_train_live
step: in train._run read livegate.mode; in live mode narrow the suite names to the interaction union of check-green lanes plus the tests two or more lanes reach (reach(i)), and leave the behind checks out of gate and confirm
step: train._unchecked calls livegate.own_green for its check-green rule
step: pass behind and reach (the reach(i) set) to pm_record; after each fast-forward whose smoke passed call greenref.mark on the landed tip, in both modes

[c9] Ship pushes only a tree every configured check passed
type: FEATURE
tier: S
files: plugin/lib/sampo/release.py, plugin/tests/test_ship_behind_pass.py
after: c5
covers: 3
criterion: release._verified takes a pm_full_pass row that names every configured check, refuses one that lacks any (the ship then runs its own gate), and takes a suite-only row only when the train recorded pass covers the other checks on that tree :: python3 plugin/tests/run.py test_ship_behind_pass
step: in _verified compare the row checks with the configured checks, reading the train pass through cli._cached_pass for a suite-only row

[c10] End to end: live at once, proved behind, never bricked
type: FEATURE
tier: M
files: plugin/tests/test_live_at_once.py, docs/live-at-once.md
after: c4, c8, c9
covers: 1
criterion: in a fixture project a check-green lane that breaks a test outside its reach lands live through the front gate, the behind run goes red and reverts exactly its merge, ship _verified offers no pass for the red head, and a broken library on the live tree leaves the hook answering from the green ref; the docs page names the modes, the ref and the load order the code uses :: python3 plugin/tests/run.py test_live_at_once
step: build the fixture from the train and post-merge test helpers with fake check commands; run the train, pm_run and the hook in order
step: write docs/live-at-once.md: front, behind, revert, green ref, load order, switches
## Integration
criterion: every part green together with the slices it relies on: hook smoke, train smoke, green ref, fallback, retry, doctor, behind checks, reach trace, livegate, live train, ship pass, end to end, and the existing train and post-merge suites :: python3 plugin/tests/run.py test_hooksmoke test_train_hooksmoke test_greenref test_hook_green_fallback test_hook_green_retry test_doctor_hook_fallback test_pm_behind_checks test_pm_trace_reach test_livegate test_train_live test_ship_behind_pass test_live_at_once test_lane_train test_pm_cover_once test_land_ship
covers: 1, 2, 3, 4, 5
criterion: over a day of live-mode landings the median accept-to-live is under 15 minutes :: sampo measure accept-to-live --max 15 --window 1
covers: 1
## Children
c1 → T-5082  Green ref: the last tree whose hook smoke passed  (block 611ec342)
c5 → T-5083  The behind gate runs every check the front skipped  (block 604ad3d7)
c7 → T-5084  Livegate: what a live-mode train runs in front  (block 2006668f)
c2 → T-5085  Hook entry falls back to the green tree, not only HEAD  (block d6149213)
c6 → T-5086  A red behind run is pinned from recorded reach, with no bis…  (block f0c87b65)
c9 → T-5087  Ship pushes only a tree every configured check passed  (block ed369709)
c3 → T-5088  A guard or gate that raises on the live tree is answered by…  (block 2d7618cb)
c4 → T-5089  Doctor names a hook fallback  (block 7a4794ec)
c8 → T-5090  The train lands live in live mode  (block db4147d6)
c10 → T-5091  End to end: live at once, proved behind, never bricked  (block 0b6832b3)
