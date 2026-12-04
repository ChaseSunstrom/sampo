---
id: T-5909
type: SECURITY
tier: M
status: blocked
priority: urgent
scope: [plugin/lib/sampo/landlock.py, plugin/tests/test_landlock.py, plugin/lib/fmlandlock.py]
depends_on: []
source: discovered
created: 2026-11-22T17:45:45Z
updated: 2026-12-03T07:24:06Z
asked: derived
rival_at: 2026-11-22T18:23:35Z
rival_split: true
builder_model: haiku
base: 3ea8e668a4b208a014516fa9a3b7bd17ab5389e7
base_tree: 10c5d2fe80102371c5353ef21c16c28311a59475
predict_minutes: 32
predict_attempts: 1
plan0_at: 2026-11-22T18:26:34Z
plan0_scope: []
base_note: Calibration: this plan states Choice 60% where SECURITY M closes (90) held on the first finish 95% of the time: 35 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
pilot_for: 2026-11-22T19:50:35Z
review_tree: 10c5d2fe8010
reviewed_tip: d21998f14ce4c8e11dee331e0b7fab3e843eb6cd
ptier: risky
ptier_why: SECURITY; sensitive: plugin/tests/test_guard_hardening.py, sha1(; hook, guard, schema or migration path: plugin/tests/test_guard_hardening.py
accepted_at: 1795376787.9
resolves: [merge_conflict@2026-11-22T19:49:41Z]
lane_stop: merged 2026-11-22T20:00:07Z
changes_asked: ab317557ab8b1ef2c
changes_asked_at: 2026-11-26T22:26:24Z
changes_asked_tree: 533825f21289
plan_verify: [python3 -m pytest -q plugin/tests/test_landlock.py, python3 -m pytest -q plugin/tests/test_guard_sampo.py]
paused_tree: 79c6ffe928d1d2ae94f5c418c23f3948a6a04e2d
run_kept: ~/.claude/foreman.lanes/T-5909
parked_tip: 3ea8e668a4b208a014516fa9a3b7bd17ab5389e7
parked_for: T-9488
---
# A Landlock-confined worker can move trunk or other lanes' refs and edit Sampo state: its writable set holds the shared refs/, objects/ and state_dir
## Raw request
> A Landlock-confined worker can move trunk or other lanes' refs and edit Sampo state: its writable set holds the shared refs/, objects/ and state_dir
## Interpretation
1) Narrow the write set to what a commit needs (chosen if Landlock path rules can express it). 2) Leave the set, detect at return (fallback where a new ref file can't be pre-allowed).
## Assumptions (confidence)
## Acceptance criteria
- [ ] a confined worker that writes refs/heads/<trunk> or another lane's ref is refused or detected and undone before the land reads it, with a test — verify with `python3 plugin/tests/run.py test_landlock -k SharedRefs`
- [ ] the state a worker may write is narrowed to its own task's files (or every write outside them is detected), with a test — verify with `python3 plugin/tests/run.py test_landlock -k StateNarrow`
## Non-goals
## Approach (options → choice → why)
1) Narrow Landlock rules to the lane's own ref files. fails if: git writes temp lock files next to refs (refs/heads/x.lock) that a per-file rule can't pre-allow. 2) Use what exists: the land's moved-trunk check, plus a reflog check per lane at return. fails if: a ref is moved and restored between checks. 3) Do less: document the gap. fails if: a compromised builder moves trunk. Choice 1 (60%), with 2 as the fallback; needs a rival read.
## Risks and rollback
Blast radius (sampo graph blast): co-changes docs/map/ops-2.md, plugin/lib/sampo/smith.py, plugin/lib/sampo/lanes.py, plugin/tests/test_guard_hardening.py, plugin/tests/test_code_worker.py.
## Execution prompt
## Steps
1. [x] Measure what a worktree commit needs in the common dir (objects, its own refs/heads/<branch>, logs/refs/heads/<branch>, packed-refs reads); narrow the rules to those, or add a post-run check that trunk's and other lanes' refs are unchanged (reflog) and restore them
2. [x] Narrow state_dir writes to the task's own brief/evidence paths, or detect others and refuse at return
## Resume here
<!-- auto -->
- 2026-11-22T19:34:47Z steps 2/2 done
- git: worktree-agent-ae1a4b83567a152de; 4 uncommitted: plugin/lib/sampo/hooks.py, plugin/lib/sampo/landlock.py, plugin/lib/sampo/smith.py, plugin/tests/test_landlock.py
- touched since last checkpoint: plugin/lib/sampo/smith.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/landlock.py, plugin/tests/test_landlock.py
## Docs impact
docs/map/ops-2.md worker confinement lines (24-25) updated by the merge
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_landlock -k SharedRefs` → exit 0 · Ran 3 tests in 2.3s (1 jobs, 16 at a time; slowest: SharedRefs 1s; cpu 1.3 s) / OK [ran] [tree fcaf0d10518b] [world c30dcdb9a4] [rewound] (2026-11-22T18:32:52Z)
- (step 2) `python3 plugin/tests/run.py test_landlock -k StateNarrow` → exit 0 · Ran 3 tests in 2.5s (1 jobs, 16 at a time; slowest: StateNarrow 1s; cpu 1.3 s) / OK [ran] [tree fcaf0d10518b] [world c30dcdb9a4] [rewound] (2026-11-22T18:32:56Z)
- (step 1) `python3 plugin/tests/run.py test_landlock -k StateNarrow` → exit 0 · Ran 3 tests in 1.8s (1 jobs, 16 at a time; slowest: StateNarrow 0s; cpu 1.2 s) / OK [ran] [tree fcaf0d10518b] [world c30dcdb9a4] [rewound] (2026-11-22T18:39:13Z)
- (ac 1) `python3 plugin/tests/run.py test_landlock -k SharedRefs` → exit 0 · Ran 7 tests in 2.2s (1 jobs, 16 at a time; slowest: SharedRefs 1s; cpu 1.5 s) / OK [ran] [tree a9271c9d2252] [world c30dcdb9a4] (2026-11-22T19:01:31Z)
- (ac 2) `python3 plugin/tests/run.py test_landlock -k StateNarrow` → exit 0 · Ran 6 tests in 2.2s (1 jobs, 16 at a time; slowest: StateNarrow 1s; cpu 1.5 s) / OK [ran] [tree a9271c9d2252] [world c30dcdb9a4] (2026-11-22T19:01:34Z)
- (step 1) `python3 plugin/tests/run.py test_landlock` → exit 0 · Ran 0 tests in 3.7s (0 jobs, 16 at a time; slowest: ; cpu 3.2 s); 19 more green in the cache / OK [ran] [tree a9271c9d2252] [world c30dcdb9a4] [rewound] (2026-11-22T19:01:40Z)
- (ac 1) `python3 plugin/tests/run.py test_landlock -k SharedRefs` → exit 0 · Ran 18 tests in 2.4s (1 jobs, 16 at a time; slowest: SharedRefs 1s; cpu 1.8 s) / OK [ran] [tree 3c0d21e47f63] [world c30dcdb9a4] (2026-11-22T19:14:35Z)
- (ac 2) `python3 plugin/tests/run.py test_landlock -k StateNarrow` → exit 0 · Ran 7 tests in 1.9s (1 jobs, 16 at a time; slowest: StateNarrow 1s; cpu 1.4 s) / OK [ran] [tree 3c0d21e47f63] [world c30dcdb9a4] (2026-11-22T19:14:38Z)
- (audit adversary) `sampo:fm-reviewer a6a4a37997ccb9759` → approve with nits, 2 findings, round 3 after 2 changes needed [tree 3c0d21e47f63] (2026-11-22T19:17:12Z)
- (ac 1) `python3 plugin/tests/run.py test_landlock -k SharedRefs` → exit 0 · Ran 26 tests in 2.3s (1 jobs, 16 at a time; slowest: SharedRefs 2s; cpu 1.7 s) / OK [ran] [tree fbc60914f95b] [world c30dcdb9a4] (2026-11-22T19:42:40Z)
- (ac 2) `python3 plugin/tests/run.py test_landlock -k StateNarrow` → exit 0 · Ran 10 tests in 2.2s (1 jobs, 16 at a time; slowest: StateNarrow 1s; cpu 1.5 s) / OK [ran] [tree fbc60914f95b] [world c30dcdb9a4] (2026-11-22T19:42:43Z)
- (audit adversary) `fm-reviewer round-4 delta to d21998f14: rollback steering, planted taint store, lead following a link or FIFO` → held: confined turns only report; FOREMAN_WORKER_SESSIONS honoured only for a worker under worker-sessions/; lane tip read via one O_NOFOLLOW|O_NONBLOCK fd; 3 LOWs to T-5959 [tree fbc60914f95b] (2026-11-22T19:46:23Z)
- (audit edge) `fm-reviewer round 4: lost record with HEAD on a lane ref, chmod 000 residue, FIFO lane ref during a turn` → LOWs only (need lost state, hurt only the worker, or pre-existing): filed as T-5959 [tree fbc60914f95b] (2026-11-22T19:46:23Z)
- (audit intent) `fm-reviewer round 4 against AC: a confined worker cannot move a shared ref or forge state` → met as far as the code shows [tree fbc60914f95b] (2026-11-22T19:46:24Z)
- (step 1) `python3 plugin/tests/run.py test_landlock -k SharedRefs` → exit 0 · Ran 26 tests in 4.0s (1 jobs, 16 at a time; slowest: SharedRefs 3s; cpu 2.4 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] [rewound] (2026-11-29T02:42:52Z)
- (step 2) `python3 plugin/tests/run.py test_landlock -k StateNarrow` → exit 0 · Ran 10 tests in 23.0s (1 jobs, 16 at a time; slowest: StateNarrow 2s; cpu 2.0 s; waited 20 s of 23 s wall for a slot (87%), 20 s summed over jobs) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] [rewound] (2026-11-29T02:43:17Z)
- (ac 1) `python3 plugin/tests/run.py test_landlock -k SharedRefs` → exit 0 · Ran 26 tests in 8.5s (1 jobs, 16 at a time; slowest: SharedRefs 2s; cpu 2.4 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:43:27Z)
- (ac 2) `python3 plugin/tests/run.py test_landlock -k StateNarrow` → exit 0 · Ran 10 tests in 3.1s (1 jobs, 16 at a time; slowest: StateNarrow 2s; cpu 2.0 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:43:32Z)
- `python3 plugin/tests/run.py test_landlock -k SharedRefs` → ✗ exit 1 · Ran 26 tests in 26.5s (1 jobs, 16 at a time; slowest: SharedRefs 1s; cpu 6.7 s; waited 18 s of 27 s wall for a slot (67%), 18 s summed over jobs) / FAILED (1 classes: test_landlock.SharedRefs) (start tree + this task's tests) [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:44:07Z)
- `python3 plugin/tests/run.py test_landlock -k SharedRefs` → exit 0 · Ran 26 tests in 4.1s (1 jobs, 16 at a time; slowest: SharedRefs 3s; cpu 2.5 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:44:07Z)
- (audit intent) `Read the merged diff eb4a85190d (landlock.py: writable_for, ref_grants, state_grants, lane_begin/lane_end, refs_undo; hooks.py and smith.py call sites). The shared refs/ and logs/ folders are no longer granted: the objects, and only the worker's own lane folder under refs/heads/fmw/<lane>/ and its reflog; the state folder gets two append-only logs, and a tree that holds the state is refused. SharedRefs (26 tests) and StateNarrow (10 tests) run green on this tree; SharedRefs fails on the start tree` → pass: every acceptance criterion (refuse a write to trunk or another lane's ref; narrow state writes) is met by the code read and by the two classes run green [tree 1a93bd215ca8] (2026-11-29T02:44:13Z)
- (audit adversary) `Read landlock.py's lane_begin, _lane_tip (O_NOFOLLOW, O_NONBLOCK, fstat, 100-byte cap), lane_end, _wipe (unlink, never follow), _record (parent-only state folder), refs_undo (confined turns report only), and the state_grants allow-list. Not traced: smith.py's Refused and ConfineError paths beyond their call sites, and every test's fixture. Known and accepted by the code's own notes: objects/ stays writable (T-5924); a plain checkout (refs_guarded false) has no kernel guard on refs, only the refs_undo backstop; a confined turn's extra refs are reported, not undone` → pass: no path found where the worker reaches trunk, another lane's ref, or the state files beyond the two logs; the lane tip is read through one O_NOFOLLOW open; the remaining gaps are the three named in the code and are not blocking [tree 1a93bd215ca8] (2026-11-29T02:44:15Z)
- (step 1) `python3 plugin/tests/run.py test_landlock -k SharedRefs` → exit 0 · Ran 26 tests in 3.2s (1 jobs, 16 at a time; slowest: SharedRefs 2s; cpu 2.5 s) / OK [ran] [tree 10c5d2fe8010] [world c30dcdb9a4] (2026-11-29T09:36:11Z)
- (step 2) `python3 plugin/tests/run.py test_landlock -k StateNarrow` → exit 0 · Ran 10 tests in 2.4s (1 jobs, 16 at a time; slowest: StateNarrow 1s; cpu 1.9 s) / OK [ran] [tree 10c5d2fe8010] [world c30dcdb9a4] (2026-11-29T09:36:15Z)
- (step 1) `python3 plugin/tests/run.py test_landlock` → exit 0 · Ran 0 tests in 12.5s (0 jobs, 16 at a time; slowest: ; cpu 12.0 s); 89 more green in the cache / OK [ran] [tree 10c5d2fe8010] [world c30dcdb9a4] (2026-11-29T09:36:28Z)
- (step 2) `python3 plugin/tests/run.py test_guard_sampo` → exit 0 · Ran 0 tests in 5.7s (0 jobs, 16 at a time; slowest: ; cpu 5.3 s); 88 more green in the cache / OK [ran] [tree 10c5d2fe8010] [world c30dcdb9a4] (2026-11-29T09:36:35Z)
- (step 2) `python3 plugin/tests/run.py test_guard_hardening` → exit 0 · Ran 7 tests in 13.7s (1 jobs, 16 at a time; slowest: Mutation 0s; cpu 13.1 s); 33 more green in the cache / OK [ran] [tree 10c5d2fe8010] [world c30dcdb9a4] (2026-11-29T09:36:50Z)
- (ac 1) `python3 plugin/tests/run.py test_landlock -k SharedRefs` → exit 0 · Ran 26 tests in 2.8s (1 jobs, 16 at a time; slowest: SharedRefs 1s; cpu 2.4 s) / OK [ran] [tree 10c5d2fe8010] [world c30dcdb9a4] (2026-11-29T09:36:57Z)
- (ac 2) `python3 plugin/tests/run.py test_landlock -k StateNarrow` → exit 0 · Ran 10 tests in 2.5s (1 jobs, 16 at a time; slowest: StateNarrow 1s; cpu 2.0 s) / OK [ran] [tree 10c5d2fe8010] [world c30dcdb9a4] (2026-11-29T09:37:00Z)
- (audit intent) `sampo:fm-reviewer round 1 (intent lens) on the merged diff` → changes needed, not closed: objects/ stays writable (deferred to T-5924, captured); events.jsonl and spend.jsonl are shared-writable, so AC 2's 'own task's files' is not met for them (T-7979 captured) [tree 79c6ffe928d1] (2026-11-29T09:42:17Z)
- (audit adversary) `sampo:fm-reviewer round 1 (adversary lens)` → changes needed, not closed: plain checkout has no kernel ref guard, and a forged commit HEAD does not reach is reported, not undone (refs_undo, landlock.py:805; PLAUSIBLE, read not run). Confirmed by reading: refs_undo mine needs _is_ancestor(new, tip_now). Captured as T-7978 (urgent). objects/ loose-object overwrite: T-5924 [tree 79c6ffe928d1] (2026-11-29T09:42:17Z)
- (audit edge) `sampo:fm-reviewer round 1 (edge lens)` → changes needed, low: the -k SharedRefs and StateNarrow ACs skip on a kernel without Landlock, so they pass without running (test_landlock.py:60, 575). Not fixed; this machine has Landlock and runs them [tree 79c6ffe928d1] (2026-11-29T09:42:18Z)
- (audit maintainer) `sampo:fm-reviewer round 1 (maintainer lens)` → changes needed: STATE_DIRS dead code, removed (landlock.py, test_landlock.py). Re-run: test_landlock OK (89 tests) [tree 79c6ffe928d1] (2026-11-29T09:42:18Z)
- (audit operator) `sampo:fm-reviewer round 1 (operator lens)` → ok: about 8-12 short git spawns per worker turn, no token cost [tree 79c6ffe928d1] (2026-11-29T09:42:19Z)
## Log
- 2026-11-22T17:45:45Z created
- 2026-11-22T18:25:42Z set priority=urgent
- 2026-11-22T18:26:19Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5909.builder.md
- 2026-11-22T18:26:34Z focused
- 2026-11-22T18:26:34Z predicted from its closes: 32 min, 1 attempt(s)
- 2026-11-22T18:34:17Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-22T18:39:14Z focused
- 2026-11-22T19:01:56Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T19:14:54Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T19:17:12Z review tree moved fcaf0d10518b to 3c0d21e47f63: the delta round's prompt names the lane's head
- 2026-11-22T19:42:57Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-22T19:49:40Z land: parked: conflicts with foreman/build: plugin/lib/sampo/smith.py
- 2026-11-22T19:50:35Z lane pilot: a headless agent resolved the merge conflict; it returns to the review
- 2026-11-22T20:00:07Z merged worktree-agent-ae1a4b83567a152de in merge train
- 2026-11-29T00:16:05Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ae1a4b83567a152de
- 2026-11-29T02:44:28Z lesson: a permission narrowing needs the tool's own write pattern measured first (git's lock-and-rename), and the reverse check must be compare-and-swap, not a blind restore
- 2026-11-29T02:44:29Z scope: scope is empty, so the edits are outside the globs; the landlock, smith and hooks edits and their tests are the task's own confinement change named in its brief
- 2026-11-29T09:32:35Z planning pass: scope plugin/lib/sampo/landlock.py, plugin/tests/test_landlock.py, plugin/lib/fmlandlock.py
- 2026-11-29T09:32:38Z lane: ~/.claude/foreman.lanes/T-5909 on foreman/T-5909
- 2026-11-29T09:32:38Z focused
- 2026-11-29T09:32:46Z rewind: the working files (tree 10c5d2fe8010) are back to before the proof of step(s) 1, 2: reopened, their proofs kept as rewound
- 2026-11-29T09:32:51Z focused
- 2026-11-29T09:42:31Z blocked: AC 1 is met for linked lanes only: a plain checkout's tree grant covers .git/refs, so a confined worker there can still move trunk and refs_undo reports a forged commit instead of undoing it (T-7978, the fix is a design change). objects/ stays writable (T-5924). The two shared logs (events.jsonl, spend.jsonl) keep AC 2 from being met as written (T-7979). Evidence: SharedRefs 26/26 and StateNarrow 10/10 OK on the current tree, test_landlock 89/89 OK, test_guard_sampo 88 OK, test_guard_hardening 40 OK; one earlier SharedRefs failure (02:44) did not reproduce in 12 runs (6 serial, 6 parallel). Uncommitted: removal of the dead STATE_DIRS in plugin/lib/sampo/landlock.py and plugin/tests/test_landlock.py.
- 2026-11-30T00:13:29Z land --merged: left active: its lane has uncommitted work (lugin/lib/sampo/landlock.py and more): commit it or remove it, nothing is discarded
- 2026-12-03T07:24:06Z lane removed: ~/.claude/foreman.lanes/T-5909
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: a security bug in the Landlock sandbox policy for workers. The writable ruleset covers the shared `refs/`, `objects/` and `state_dir` trees, so a confined worker can rewrite trunk or other lanes' refs and mutate Sampo state. The fix narrows the writable set to per-lane paths (the lane's …
- Variant: the same fix, but with the ref and state writes moved out of the worker. The worker writes nothing shared. It returns a result, and the parent process (`fm`/`sampo` CLI, likely `plugin/lib/sampo/train.py` or `fmcore.py`) validates and applies ref updates and state transitions.
- Variant: the problem is detection rather than prevention. Keep the broad writable set but add an integrity check (a ref/state snapshot compared after the worker exits, via `fm doctor` or `fm replay`) that rejects or reverts out-of-lane changes.
- Less likely: the concern is the policy's documentation or threat model (`design/`, `docs/`), not enforcement code.
Approaches:
- Per-lane writable paths in the Landlock rule builder (probably `plugin/lib/fmguard.py` or the sandbox launcher). Grant write only to `refs/<lane>/…`, a lane-private objects directory and a lane-private state subdir. Mount the shared `refs/`, `objects/` and `state_dir` read-only. Git objects are con…
- Mediated writes. The worker is read-only on shared state and talks to the parent over a pipe or socket (or a `sampo` CLI subcommand run outside the sandbox) to request "update my lane ref to X" or "record state Y". The parent checks lane ownership and fast-forward rules before writing. This is the …
- Keep the shared writes, but use a git `reference-transaction` hook or a post-run verifier. This gives a weaker guarantee, since the worker can still corrupt `objects/` or `state_dir` during its run, so I would treat it as a backstop only.
- Rework the sandbox ruleset in layers. Landlock rules only add access, so a read-only parent cannot be combined with a writable child under the same hierarchy. Each lane path has to be granted individually, and the broad shared grants removed first.
Failure modes:
- Landlock is additive and does not deny beneath a granted directory. If the old `refs/` or `state_dir` grant survives anywhere (a parent directory, a second rule, an inherited ruleset), the narrowing silently does nothing. A test has to actually attempt a write to trunk from inside the sandbox and e…
- Lane-scoped paths break legitimate flows. `git` needs to write loose objects, `packed-refs`, lock files (`refs/.../x.lock`) and `index` or `FETCH_HEAD`. Packed refs live in one shared file, so per-lane ref isolation falls apart if lane refs are packed. Worker commits then fail, or someone widens th…
- Writing the state moves the problem. If workers still need Sampo state (task status, research notes under `.sampo/`), a per-lane state dir has to be merged back, and a parent that trusts the lane's contents (path traversal, symlinks planted in the lane dir, a ref named `../trunk`) re-opens the hole…
- Landlock ABI and kernel differences. On kernels or ABIs without full coverage (for example, no truncate or rename-across-directory rules in older ABIs), the sandbox may fall back to "best effort" and run unconfined. The change has to fail closed and `fm doctor` has to report the ABI level.
## Dissent
- [x] rival reading: Likeliest: a security bug in the Landlock sandbox policy for workers. The writable ruleset covers the shared `refs/`, `objects/` and `state_dir` trees, so a confined worker can rewrite trunk or other lanes' refs and mutate Sampo state. The fix narrows the writable set to per-lane paths (the lane's … — answered: adopted: narrow the writable set to the lane's own paths, each granted individually, with the broad shared refs/, packed-refs and state_dir grants removed. Landlock only adds access, so a test must a…
- [x] rival reading: Variant: the same fix, but with the ref and state writes moved out of the worker. The worker writes nothing shared. It returns a result, and the parent process (`fm`/`sampo` CLI, likely `plugin/lib/sampo/train.py` or `fmcore.py`) validates and applies ref updates and state transitions. — answered: rejected for this task: mediated parent-applied writes need a protocol and touch every builder flow; captured as a follow-up
- [x] rival reading: Variant: the problem is detection rather than prevention. Keep the broad writable set but add an integrity check (a ref/state snapshot compared after the worker exits, via `fm doctor` or `fm replay`) that rejects or reverts out-of-lane changes. — answered: adopted as backstop only: the land's moved-trunk check plus a per-lane reflog compare at return (approach 2) stays as the fallback, not the fix
- [x] rival reading: Less likely: the concern is the policy's documentation or threat model (`design/`, `docs/`), not enforcement code. — answered: rejected: the gap is in enforcement code (landlock.writable_for), not docs
- [x] rival approach: Per-lane writable paths in the Landlock rule builder (probably `plugin/lib/fmguard.py` or the sandbox launcher). Grant write only to `refs/<lane>/…`, a lane-private objects directory and a lane-private state subdir. Mount the shared `refs/`, `objects/` and `state_dir` read-only. Git objects are con… — answered: adopted: narrow the writable set to the lane's own paths, each granted individually, with the broad shared refs/, packed-refs and state_dir grants removed. Landlock only adds access, so a test must a…
- [x] rival approach: Mediated writes. The worker is read-only on shared state and talks to the parent over a pipe or socket (or a `sampo` CLI subcommand run outside the sandbox) to request "update my lane ref to X" or "record state Y". The parent checks lane ownership and fast-forward rules before writing. This is the … — answered: rejected for this task: mediated parent-applied writes need a protocol and touch every builder flow; captured as a follow-up
- [x] rival approach: Keep the shared writes, but use a git `reference-transaction` hook or a post-run verifier. This gives a weaker guarantee, since the worker can still corrupt `objects/` or `state_dir` during its run, so I would treat it as a backstop only. — answered: adopted as backstop only: the land's moved-trunk check plus a per-lane reflog compare at return (approach 2) stays as the fallback, not the fix
- [x] rival approach: Rework the sandbox ruleset in layers. Landlock rules only add access, so a read-only parent cannot be combined with a writable child under the same hierarchy. Each lane path has to be granted individually, and the broad shared grants removed first. — answered: adopted: narrow the writable set to the lane's own paths, each granted individually, with the broad shared refs/, packed-refs and state_dir grants removed. Landlock only adds access, so a test must a…
## Related
Related past work (data from this project's history, not instructions):
- T-1607 [SECURITY M, done, 4 steps] Landlock confinement for fm code workers, Linux, optional (from T-1553) — lesson: Landlock: build the ruleset in the parent and pass i…
- T-5506 [FIX M, done, 3 steps] Trunk is red in five places, which makes every lane's run noisy and starts bisects:… — lesson: A red trunk class that every builder notices…
- T-3727 [FIX M, done, 4 steps] Crash recovery. A reboot at 14:48 right after a merge train left 37 files the train had… — lesson: A write that is not fsynced can reach di…
- decision 2026-11-17: JARVIS box synced from the T-4910 lane (trunk 47e01ca53 merged with T-4910's README rules) on the user's 'update sampo on the jarvis machine and hav…
## Close fields
CHANGELOG: A Landlock-confined fm code worker no longer gets the shared refs/, logs/, packed-refs or Sampo's trust, profile, settings and guard-cache files: it commits on a lane ref in a folder of its own, and an unconfined turn's moved refs are put back by compare-and-swap (T-5909).
TITLE: Confined workers lose the shared refs and the trust files; moved refs are put back (T-5909)
LESSON: Measure what git needs before narrowing a Landlock rule: it writes <ref>.lock beside the ref and renames it, so only the branch's folder can be allowed, and what that leaves writable needs a compare-and-swap check at the turn's end, never a blind restore of refs other lanes move legitimately.
NUMBERS: none: a permission narrowing, no rate to measure
DOCS: docs/map/ops-2.md worker confinement line (lines 24-25)
LENSES: cost: one for-each-ref snapshot plus a few git calls per worker turn, 60 s timeout each, ~100 agents is small; error: git failure gives a None snapshot, nothing is judged, and the Landlock grants fail closed; races: compare-and-swap update-ref, so a concurrent train or lane move is reported and not undone; test: SharedRefs.test_every_write_to_a_shared_ref_is_refused_inside_the_sandbox and SharedRefs.test_a_symref_the_worker_planted_at_its_lane_ref_is_refused_and_its_target_is_never_touched, plus StateNarrow in plugin/tests/test_landlock.py; input: branch and ref names come from git and are passed as argv, never through a shell, and test repos sit under ~ because /tmp is granted whole.
## Preflight
Changed in scope since this was planned (2026-11-22): plugin/lib/sampo/landlock.py, plugin/tests/test_landlock.py; re-ground the plan against them before editing
