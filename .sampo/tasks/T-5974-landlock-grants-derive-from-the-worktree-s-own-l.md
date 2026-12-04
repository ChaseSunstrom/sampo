---
id: T-5974
type: SECURITY
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T20:26:54Z
updated: 2026-11-22T23:05:16Z
asked: derived
builder_model: sonnet
base: 257fa901cf94aa7227a50dd76e85a787cda18973
base_tree: a83facedea4773ba6fb4a4365f4f22a24084a4c2
predict_minutes: 32
predict_attempts: 1
plan0_at: 2026-11-22T20:27:10Z
plan0_scope: []
pilot_for: 2026-11-22T22:18:56Z
review_tree: 5cd55c8c6598
changes_asked: adfa3b59527680e0c
changes_asked_at: 2026-11-22T20:51:53Z
changes_asked_tree: 088a5b68cfc7
lane_stop: merged 2026-11-22T22:51:34Z
pilot_tip: d9a497cc45d56103b1e35692003ebaa3768038bd
pilot_done_for: 2026-11-22T22:18:56Z
builder_returned: 2026-11-22T22:18:56Z
reviewed_tip: 8581c891a687fa8cc131c08122784914c4f1d1b0
ptier: risky
ptier_why: SECURITY
accepted_at: 1795385953.4
verified: strong
---
# Landlock grants derive from the worktree's own lane id, never from HEAD or any other path the worker can write
## Raw request
> Landlock grants derive from the worktree's own lane id, never from HEAD or any other path the worker can write
## Interpretation
Automated security review (HIGH) of d21998f14 (T-5909): writable_for grants refs/heads/<fmw/X> and its reflog folder from _branch(root), the branch named by the worktree's HEAD, which the confined worker can rewrite (its git_dir is in its own grant). A worker that points HEAD at fmw/<another lane>/tip gets that lane's ref folder writable on its next confined turn; a name with '.' or '..' parts must never reach a grant. Reading 1 (chosen): sweep the whole class — every grant or path in landlock.py (and lane_begin/lane_recover) computed from something the worker can write (HEAD, the worktree git_dir files, its lane records under state_grants, env passed through) — and derive each from lane_ref(root)/_lane_id(root) or the state record, realpath-checked to stay under <common>/refs/heads/fmw/<lane_id>; lane_recover puts back or refuses a HEAD naming a non-own fmw ref or a malformed one. Reading 2: only check _lane_folder against _lane_id; ruled out, it fixes the instance and leaves its siblings for another round.
## Assumptions (confidence)
## Acceptance criteria
- [x] a worktree whose HEAD names fmw/<another lane>/tip, fmw/../x or fmw/./x gets no ref-folder grant beyond its own lane's, writable_for's ref grants come from lane_ref(root), each granted ref folder realpaths under refs/heads/fmw/<lane_id>, and lane_recover restores or refuses a non-own fmw HEAD — verify with `python3 plugin/tests/run.py test_landlock -k Grant -k Recover`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: writable_for takes lane_ref(root) (the ref the worker must commit on) instead of _branch(root); a helper asserts each granted ref folder's realpath is under refs/heads/fmw/<_lane_id(root)>; every other HEAD-, git_dir- or record-derived input in landlock.py is listed and either derived from Sampo's own state or validated the same way. fails if: a worker legitimately on another branch (no fmw lane) loses its ref grant (it gets objects only, as now for non-lane branches). 2) Validate the HEAD name only. fails if: the next derived input is found next round. 3) Do less: refuse confinement whenever HEAD isn't the own lane ref. fails if: a recover with a moved HEAD can't run; kept as the fallback inside 1. Choice 1 (85%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: fixtures with HEAD pointed at another lane and at dotted names; then derive grants from the lane id; sweep the module's other worker-writable inputs
## Resume here
<!-- auto -->
- 2026-11-22T22:03:51Z steps 1/1 done
- git: worktree-agent-abd51b4a8fa881326; 3 uncommitted: plugin/lib/sampo/landlock.py, plugin/lib/sampo/lanes.py, plugin/tests/test_landlock.py
- touched since last checkpoint: plugin/lib/sampo/landlock.py, plugin/lib/sampo/lanes.py, plugin/tests/test_landlock.py
## Docs impact
none: the module docstring and comments carry the rule; no user-facing doc names these grants
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_landlock -k Grant -k Recover 2>&1 | tail -80` → ✗ exit 1 · Ran 22 tests in 5.2s (1 jobs, 16 at a time; slowest: LaneGrantRecover 2s; cpu 4.3 s) / FAILED (1 classes: test_landlock.LaneGrantRecover) [ran] [tree d696d4b58c5c] [world c30dcdb9a4] (2026-11-22T20:35:28Z)
- `python3 plugin/tests/run.py test_landlock -k Grant -k Recover` → ✗ exit 1 · Ran 0 tests in 483.7s (1 jobs, 16 at a time; slowest: LaneGrantRecover 480s; cpu 4.1 s) / FAILED (1 classes: test_landlock.LaneGrantRecover) (start tree + this task's tests) [ran] [tree b4f89c43f2d4] [world c30dcdb9a4] (2026-11-22T20:45:18Z)
- `python3 plugin/tests/run.py test_landlock -k Grant -k Recover` → exit 0 · Ran 22 tests in 12.6s (1 jobs, 16 at a time; slowest: LaneGrantRecover 5s; cpu 2.7 s) / OK [ran] [tree b4f89c43f2d4] [world c30dcdb9a4] (2026-11-22T20:45:18Z)
- (step 1) `python3 plugin/tests/run.py test_landlock -k Grant -k Recover` → exit 0 · Ran 22 tests in 5.2s (1 jobs, 16 at a time; slowest: LaneGrantRecover 4s; cpu 2.7 s) / OK [ran] [tree b4f89c43f2d4] [world c30dcdb9a4] (2026-11-22T20:45:28Z)
- (ac 1) `python3 plugin/tests/run.py test_landlock -k Grant -k Recover` → exit 0 · Ran 22 tests in 4.3s (1 jobs, 16 at a time; slowest: LaneGrantRecover 3s; cpu 2.5 s) / OK [ran] [tree b4f89c43f2d4] [world c30dcdb9a4] (2026-11-22T20:45:33Z)
- (ac 1) `python3 plugin/tests/run.py test_landlock -k Grant -k Recover 2>&1 | tail -40` → exit 0 · Ran 28 tests in 3.0s (1 jobs, 16 at a time; slowest: LaneGrantRecover 2s; cpu 2.3 s) / OK [ran] [tree 45c1a53c0bf5] [world c30dcdb9a4] (2026-11-22T20:58:58Z)
- `python3 plugin/tests/run.py test_landlock -k Grant -k Recover` → ✗ exit 124 · not run class: test_landlock.LaneGrantRecover / run.py: stopped at its deadline (start tree + this task's tests) [ran] [tree 32a4873c5913] [world c30dcdb9a4] (2026-11-22T21:33:57Z)
- `python3 plugin/tests/run.py test_landlock -k Grant -k Recover` → exit 0 · Ran 28 tests in 2.0s (1 jobs, 16 at a time; slowest: LaneGrantRecover 1s; cpu 1.6 s) / OK [ran] [tree 32a4873c5913] [world c30dcdb9a4] (2026-11-22T21:33:57Z)
- (ac 1) `timeout 590 python3 plugin/tests/run.py test_landlock -k Grant -k Recover 2>&1 | tail -30` → exit 0 · Ran 40 tests in 6.3s (2 jobs, 16 at a time; slowest: LaneGrantRecover 3s, LaneAnchorLifecycleGrant 1s; cpu 3.4 s; left free slots to others: a priority run 1 s of 6 s wall) / OK [ran] [tree 98ce55ce23b0] [world c30dcdb9a4] (2026-11-22T21:45:44Z)
- `python3 plugin/tests/run.py test_landlock -k Grant -k Recover` → ✗ exit 1 · not run (deadline): 1 / not run class: test_landlock.LaneGrantRecover (start tree + this task's tests) [ran] [tree 5cd55c8c6598] [world c30dcdb9a4] (2026-11-22T22:18:40Z)
- `python3 plugin/tests/run.py test_landlock -k Grant -k Recover` → exit 0 · Ran 40 tests in 4.1s (2 jobs, 16 at a time; slowest: LaneGrantRecover 3s, LaneAnchorLifecycleGrant 1s; cpu 3.7 s) / OK [ran] [tree 5cd55c8c6598] [world c30dcdb9a4] (2026-11-22T22:18:40Z)
- (audit intent) `round-1 review + adversary delta review (sonnet) found 1 MEDIUM + 4 LOW; final fix 8581c891a per builder evidence: 40 Grant/Recover tests OK, prove red->green, 826 lane/landlock + 239 cli/smith OK; the 4 base reds are fixed on trunk by T-5997` → met: git locations from Sampo's anchor written at lane new/start, every odd anchor refused, temp fallback state refused, env folders outside home only under scratch roots [tree 5cd55c8c6598] (2026-11-22T22:19:11Z)
- (audit adversary) `two adversary passes (round 1 and delta) plus the final fix; grant-source walk runs ~28 mutations and 9 env values` → ok after fix; residual: anchor is trust-on-first-use, now written at lane new before any worker [tree 5cd55c8c6598] (2026-11-22T22:19:11Z)
- (audit edge) `delta review edge items plus fix: stale anchors forgotten at rm/resume and pruned; none->plain allowed, other kind changes refused` → ok after fix [tree 5cd55c8c6598] (2026-11-22T22:19:12Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 5cd55c8c6598] (2026-11-22T22:22:51Z)
- (ac 1) `python3 plugin/tests/run.py test_landlock -k Grant -k Recover` → exit 0 · Ran 40 tests in 5.0s (2 jobs, 16 at a time; slowest: LaneGrantRecover 3s, LaneAnchorLifecycleGrant 1s; cpu 3.7 s) / OK [ran] [tree 6dcdb13f7509] [world c30dcdb9a4] (2026-11-22T22:52:36Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8581c891a)` → as recorded before the merge, after lane tip 8581c891a [tree 6dcdb13f7509] (2026-11-22T22:52:36Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8581c891a)` → as recorded before the merge, after lane tip 8581c891a [tree 6dcdb13f7509] (2026-11-22T22:52:36Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8581c891a)` → as recorded before the merge, after lane tip 8581c891a [tree 6dcdb13f7509] (2026-11-22T22:52:36Z)
## Log
- 2026-11-22T20:26:54Z created
- 2026-11-22T20:26:59Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5974.builder.md
- 2026-11-22T20:27:10Z focused
- 2026-11-22T20:27:10Z predicted from its closes: 32 min, 1 attempt(s)
- 2026-11-22T20:46:53Z close lines not stored: the sampo:fm-builder's report held changelog, title, lesson, numbers, docs, why_not_caught, lenses lines that do not end it (quoted, in a fence, or followed by prose)
- 2026-11-22T20:55:30Z merged worktree-agent-abd51b4a8fa881326 in merge train
- 2026-11-22T21:34:15Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-22T21:36:42Z lane pilot: pilot could not run: no JSON answer
- 2026-11-22T22:18:56Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T22:22:52Z lane pilot: pilot could not run: exit 1: sampo: T-5974: exception: fm audit run: no verdict for intent, operator, maintainer
- 2026-11-22T22:51:34Z merged worktree-agent-abd51b4a8fa881326 in merge train
- 2026-11-22T22:52:45Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T22:52:50Z done
- 2026-11-22T22:52:50Z land: close commit pending
- 2026-11-22T23:05:14Z committed 27a14e480 (1 file)
- 2026-11-22T23:05:15Z land: close committed
- 2026-11-22T23:05:16Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-abd51b4a8fa881326
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5959 [FIX S, planned, 1 steps] Landlock lane follow-ups: a lost record with HEAD on a lane ref blocks cleanly, a lane folder that won't empty blocks, the FIFO-ref stal…
- T-4951 [FIX M, done, 3 steps] A Rust lane that sets CARGO_TARGET_DIR to its own worktree builds a second copy beside… — lesson: A setting written where git won't ignore …
- T-2742 [FEATURE L, done, 9 steps] Rename Foreman to Sampo (SAMPO.md): sampo CLI, Smith, Rune, Moons, Louhi, Underworld and Ward, with every old name kept as an alias; a …
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
## Close fields
CHANGELOG: A confined worker's git grants now come from a Sampo-side anchor of the worktree's git dir and common dir and the worktree is checked against it, so a deleted, rewritten or fabricated .git, a forged commondir or gitdir, or an objects link is refused and reaches no grant; a grant over a home cache that would cover the state folder is refused and an env folder under the home outside the named caches is dropped (T-5974).
TITLE: Landlock git locations come from Sampo's anchor, not the worker's files (T-5974)
LESSON: Take every location a grant rests on from Sampo's side and verify the worker-writable tree against it; walking up from a path the worker can delete or rewrite lets it pick the target.
NUMBERS: none: a security fix, no measured metric
DOCS: none: the module docstring and comments carry the rule; no user-facing doc names these grants
LENSES: cost: one anchor read plus a few lstat/realpath calls per `writable_for`, a file write on the first call only, about 100 agents x once per turn; error: fails closed, since a missing, mismatched or inconsistent layout makes `_layout` return None and `writable_for` raise Refused, and `_jgit` raises Refused (an OSError) so callers fall back; races: the anchor is written before the worker runs, and the worker cannot delete a git dir whose parent `worktrees/` is not granted; test: `test_a_deleted_dot_git_in_a_worktree_nested_in_its_main_never_grants_the_mains_refs_hooks_or_config` fails without the change; input: a deleted, rewritten, folder or link `.git`, a forged commondir or gitdir, an objects link or a fake repo are all Refused with no grant, HEAD only switches the worktree's own lane folder on when Sampo's record exists, lane folder links are not granted, wiped or read, the lane record is validated, state logs are opened O_NOFOLLOW, the sessions folder gets a realpath check, env fold…
## Measurements
none: a security fix, no measured metric
## Lessons
- Take every location a grant rests on from Sampo's side and verify the worker-writable tree against it; walking up from a path the worker can delete or rewrite lets it pick the target.
## Files touched
- plugin/lib/sampo/landlock.py
- plugin/tests/test_landlock.py
- plugin/tests/helpers.py
- plugin/lib/sampo/lanes.py
