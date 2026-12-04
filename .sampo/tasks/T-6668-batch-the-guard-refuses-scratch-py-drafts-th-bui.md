---
id: T-6668
type: FIX
tier: L
status: blocked
priority: normal
scope: [plugin/lib/fmguard.py, plugin/lib/sampo/louhi_scratch.py, plugin/lib/fmlouhi_scratch.py, plugin/agents/fm-builder.md, plugin/tests/test_scratch_root.py, plugin/tests/test_guard.py, plugin/tests/test_guard_diff.py, plugin/lib/sampo/hooks.py, plugin/tests/test_state_write_inventory.py]
depends_on: []
source: self
created: 2026-11-26T01:50:15Z
updated: 2026-12-03T20:12:02Z
asked: derived
batch: [T-3610, T-3720, T-3721, T-3722, T-3723, T-3911, T-4400, T-4955]
planned_by: run-plan
rival_at: 2026-11-29T14:32:52Z
rival_split: true
plan_verify: [python3 -m pytest plugin/tests/test_scratch_root.py -q, python3 -m pytest plugin/tests/test_guard.py -q, python3 -m pytest plugin/tests/test_train_scratch.py -q]
lane: ~/.claude/foreman.lanes/T-6668
lane_branch: foreman/T-6668
base: f17d058778a8d7c24e3772b7c663ae749f04a703
base_tree: d40410c340402c9291e51fefd4ba8555dc3627dc
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-30T11:22:29Z
plan0_scope: [plugin/lib/fmguard.py, plugin/lib/sampo/louhi_scratch.py, plugin/lib/fmlouhi_scratch.py, plugin/agents/fm-builder.md, plugin/tests/test_scratch_root.py, plugin/tests/test_guard.py]
lane_started: 2026-11-30T11:22:33Z
builder_model: sonnet
review_tree: 20c6b695ca1f
ptier: risky
ptier_why: claimed L; sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard.py, plugin/tests/test_guard_diff.py; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard.py, plugin/tests/test_guard_diff.py
verified: strong
unproven: [docs, meaning]
pilot_inputs: 18a8a2185b556bfdefb88c7d6fe1074ca20c0b5a2f4a9e81826411f9f736d385
pilot_ok: []
pilot_reason: 
recoveries: [run_unfinished@2026-11-30T12:44:38Z, run_unfinished@2026-11-30T16:39:44Z, run_unfinished@2026-11-30T21:21:31Z]
pilot_exc_tip: f2a9e2bf0ab501e5a5bdab99bee620391f11bf4b
pilot_exc_tries: 3
pilot_exc_code: a17b29229de6
pilot_exc_at: 2026-11-30T21:53:07Z
pilot_for: tip:f2a9e2bf0ab501e5a5bdab99bee620391f11bf4b
pilot_done_at: 2026-12-01T00:27:36Z
lane_passed: {"tree": "87ef927b2ef6c319e9f03a8c7a83c77a8e65f933", "cmds": ["python3 -I plugin/tests/run.py -k t3610", "python3 -I plugin/tests/run.py -k t3720", "python3 -I plugin/tests/run.py -k t3721", "python3 -I plugin/tests/run.py -k t3722", "python3 -I plugin/tests/run.py -k t3723", "python3 -I plugin/tests/run.py -k t3911", "python3 -I plugin/tests/run.py -k t4400", "python3 -I plugin/tests/run.py -k t4955"]}
run_kept: ~/.claude/foreman.lanes/T-6668
pilot_started: 1796084863
resolves: [changes_asked@2026-11-30T19:13:22Z, changes_asked@2026-11-30T19:56:28Z, merge_conflict@2026-12-01T00:27:43Z, merge_conflict@2026-12-01T00:28:10Z]
changes_asked: a682e92188e235e25
changes_asked_at: 2026-11-30T21:49:09Z
changes_asked_tree: f16158009817
resolve_causes: [no-commit, no-commit, no-commit]
deferred_to: T-9164
deferred_tree: 20c6b695ca1f
reviewed_tip: c0df1d78b71aa857c98cc3a64a8f50142fca4b56
accepted_tip: c0df1d78b71aa857c98cc3a64a8f50142fca4b56
accepted_at: 1796328722.2
pilot_outcome: accepted
pilot_done_for: tip:f2a9e2bf0ab501e5a5bdab99bee620391f11bf4b
pilot_done_tip: f2a9e2bf0ab501e5a5bdab99bee620391f11bf4b
lane_stop: conflict 2026-12-01T00:27:43Z
lane_stop_tip: f2a9e2bf0ab501e5a5bdab99bee620391f11bf4b
pilot_kind: resolve
resolve_shape: same-line
resolve_sides: plugin/lib/fmguard.py (main L5273, L5276-5277, L5375 +2 more; lane L30, L5304-5305, L5358-5362 +29 more)
resolve_reported: cap
resume_why: the land parked the lane: merge_conflict; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it; conflict shape: same-line
parked_tip: f2a9e2bf0ab501e5a5bdab99bee620391f11bf4b
parked_for: T-9752
---
# Batch: The guard refuses scratch .py drafts th…; Builders hit Claude Code's worktree iso…; A heredoc write of a scratch…
## Raw request
> T-3610: FIX: the guard refuses scratch .py drafts that import Sampo's modules (9x 'shell text it can't read as python names Sampo's modules'): _DRAFT_EXT (fmguard.py ~2041) lacks .py. Add .py with adversarial tests: running the draft in the same command, -m, PYTHONPATH, sitecustomize/usercustomize/conftest names and a later python of a script in the draft's folder all stay refused (self-improvement pass; loosens the guard: review it security-first)
> T-3720: FIX: builders hit Claude Code's worktree isolation 62x today (sampo task evidence --run 'bash /tmp/…', nice -n 19 sampo …, ~/.cache venv python, ~/.claude/settings.json reads): Sampo's guard still treats /tmp and the scratchpad as a confined builder's scratch (hooks.py ~2745, fmguard.py ~811) and the brief (fm-builder.md 41-53) misses the nice wrapper and ~/.cache/~/.claude forms; when ctx.confine is set, PreToolUse names the harness rule first and points to .fm-scratch/ (self-improvement pass 2026-11-07)
> T-3721: FIX: a heredoc write of a scratch .py that names sampo (cd X && cat > s/x.py <<'EOF' … from sampo import …) is refused as 'interpreter code driving Sampo's modules' though nothing runs it in that command, and the refusal's own hint says 'the write alone is data': _writes_unrun_draft (fmguard.py ~2162-2192) accepts only Sampo sources and .txt/.patch/.diff/.md/.json drafts, and a leading cd X && keeps the body; accept any file the command never runs, and only print that hint when it holds (9 stops today)
> T-3722: FIX: curl … | python3 -c 'json.load(sys.stdin)' is refused when curl carries -d/--data*/--json/-u/--retry (_CURL_SAFE, fmguard.py ~2958, voids _writes_nothing for any other flag), though they write no local file, and the hint just says curl -s passes; accept those value flags, and have the hint name the flags that do write (-c cookie jar, -o, -D) (yeerr login flows, 3 stops today)
> T-3723: FIX: python3 -I -c 'sys.path.insert(…); from sampo import X; print(X.read…())' is refused as driving Sampo's modules for read-only calls (_FM_MUTATORS matches any module.fn( call, fmguard.py ~1772; ~2295 refuses any from sampo import); accept calls to non-mutating names or point the hint at sampo verbs / plugin/tests/run.py (4 stops today)
> T-3911: Guard: python's 'run folder unknown' (5 fires) and 'run folder holds a file named like its import' (3) refuse read-only python after a cd the guard can resolve, or cd plugin/lib; skip the folder check when the cd target resolves and the code calls no _FM_MUTATORS, else point the hint at python3 -I (fmguard.py:2302-2326)
> T-4400: FIX: the guard's draft-heredoc exemption does not cover .fm-scratch/, the folder fm-builder.md sends drafts to: ctx.scratch is the session scratchpad and the temp folders (hooks.py), so cat > .fm-scratch/edits.json with a body naming Sampo's modules is refused as interpreter code (4 of 11 guard blocks in the 2026-11-11 digest). One shared set of sanctioned draft folders, with the project's and the lane's .fm-scratch by realpath, read by every door; test in test_guard_diff FORMS with its refused twin (the draft later run as python). Loosens a guard: the self-change gate decides
> T-4955: Guard over-refusal: in 'echo $(( 1 )) $(python3 -c ...)' a python from-import of the bare package reads the word sampo as a sampo command the shell fills in ('$ in a sampo command…', system), while the plain dotted import passes; the computed-name check (fmguard ~6505, _fm_by_subst) should not read a word inside python -c code as a command. Seen while testing T-4893.
## Interpretation
Reading 1: do T-3610, T-3720, T-3721, T-3722, T-3723, T-3911, T-4400, T-4955 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6668. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3610: The guard refuses scratch .py drafts that import Sampo's modules (9x 'shell text it… works — verify with `python3 -I plugin/tests/run.py -k t3610`
- [x] T-3720: Builders hit Claude Code's worktree isolation 62x today (sampo task evidence --run 'bash… works — verify with `python3 -I plugin/tests/run.py -k t3720`
- [x] T-3721: A heredoc write of a scratch .py that names sampo (cd X && cat > s/x.py <<'EOF' … from… works — verify with `python3 -I plugin/tests/run.py -k t3721`
- [x] T-3722: Curl … | python3 -c 'json.load(sys.stdin)' is refused when curl carries… works — verify with `python3 -I plugin/tests/run.py -k t3722`
- [x] T-3723: Python3 -I -c 'sys.path.insert(…); from sampo import X; print(X.read…())' is refused as… works — verify with `python3 -I plugin/tests/run.py -k t3723`
- [x] T-3911: Guard: python's 'run folder unknown' (5 fires) and 'run folder holds a file named like… works — verify with `python3 -I plugin/tests/run.py -k t3911`
- [x] T-4400: FIX: the guard's draft-heredoc exemption does not cover .fm-scratch/, the folder… works — verify with `python3 -I plugin/tests/run.py -k t4400`
- [x] T-4955: Guard over-refusal: in 'echo $(( 1 )) $(python3 -c ...)' a python from-import of the… works — verify with `python3 -I plugin/tests/run.py -k t4955`
## Non-goals
## Approach (options → choice → why)
1. use what exists: extend _DRAFT_EXT, _writes_unrun_draft and _CURL_SAFE in fmguard.py where they are, with one test per member and adversarial cases for the .py draft exemption; fails if: a loosened match lets a draft that a later command runs through, and the adversarial tests do not catch it. 2. do less: take only the .py extension and the curl value flags (T-3610, T-3722) and leave the worktree, heredoc and python-folder items for later; likely outcome: the 62x worktree stops and the run-folder refusals remain. 3. rewrite the guard's classifier as one parse of the file references in each command; fails if: the rewrite changes the outcome of the known stops and breaks current refusals. Choice 1 (65%): the seams exist and the security-first tests can be written against them; option 3 changes every refusal at once and is too large for one review.
## Risks and rollback
If a loosened exemption is wrong, a scratch draft that a later command runs gets through the guard (T-3610, T-3721, T-3723, T-4955), and the worktree relaxation (T-3720) lets a confined builder reach /tmp; the adversarial tests in T-3610 are the tripwire for the first case. Undo: revert the batch commit, which is one commit by design, and the guard returns to its prior refusals.
Blast radius (sampo graph blast): co-changes plugin/tests/test_guard_sampo.py, plugin/lib/sampo/hooks.py, CHANGELOG.md, plugin/lib/sampo/lanes.py, plugin/tests/test_guard_overrefusal.py; past FIXes T-3538, T-6689, T-7903, T-8406.
## Execution prompt
## Steps
1. [x] T-3610: The guard refuses scratch .py drafts that import Sampo's modules (9x 'shell text it…
2. [x] T-3720: Builders hit Claude Code's worktree isolation 62x today (sampo task evidence --run 'bash…
3. [x] T-3721: A heredoc write of a scratch .py that names sampo (cd X && cat > s/x.py <<'EOF' … from…
4. [x] T-3722: Curl … | python3 -c 'json.load(sys.stdin)' is refused when curl carries…
5. [x] T-3723: Python3 -I -c 'sys.path.insert(…); from sampo import X; print(X.read…())' is refused as…
6. [x] T-3911: Guard: python's 'run folder unknown' (5 fires) and 'run folder holds a file named like…
7. [x] T-4400: FIX: the guard's draft-heredoc exemption does not cover .fm-scratch/, the folder…
8. [x] T-4955: Guard over-refusal: in 'echo $(( 1 )) $(python3 -c ...)' a python from-import of the…
## Resume here
<!-- auto -->
- 2026-11-30T21:45:53Z steps 8/8 done
- git: foreman/T-6668; 6 uncommitted: plugin/agents/fm-builder.md, plugin/lib/fmguard.py, plugin/lib/sampo/hooks.py, plugin/tests/test_builder.py, plugin/tests/test_guard.py, plugin/tests/test_guard_writer_index.py
- touched since last checkpoint: plugin/tests/test_guard.py
- failures met: run `sampo task evidence t-0 --step 0 --run "python0 -m unittest plugin.tests.test_audit …; 0 failed, 0 passed, 0 deselected in 0.0s; python0: no module named pytest
## Docs impact
none: guard internals, no user-facing docs change; the guard's behavior is documented in its own docstrings
## Verification evidence
- (ac 1) `python3 -I plugin/tests/run.py -k t3610 2>&1 | tail -40` → ✗ exit 1 · Ran 1 tests in 12.3s (1 jobs, 16 at a time; slowest: Batch6668 11s; cpu 11.9 s) / FAILED (1 classes: test_guard.Batch6668) [ran] [tree a149e76ea396] [world c30dcdb9a4] (2026-11-30T11:29:44Z)
- (ac 1) `python3 -I plugin/tests/run.py -k t3610 2>&1 | tail -4` → exit 0 · Ran 1 tests in 12.7s (1 jobs, 16 at a time; slowest: Batch6668 11s; cpu 11.8 s) / OK [ran] [tree 8d97561be707] [world c30dcdb9a4] (2026-11-30T11:31:33Z)
- (step 1) `python3 -I plugin/tests/run.py -k t3610 2>&1 | tail -4` → exit 0 · Ran 1 tests in 12.7s (1 jobs, 16 at a time; slowest: Batch6668 11s; cpu 11.8 s) / OK [ran] [tree 8d97561be707] [world c30dcdb9a4] (2026-11-30T11:31:33Z)
- (step 1) `python3 -I plugin/tests/run.py -k t3610` → exit 0 · Ran 1 tests in 12.6s (1 jobs, 16 at a time; slowest: Batch6668 11s; cpu 11.7 s) / OK [ran] [tree 8d97561be707] [world c30dcdb9a4] (2026-11-30T11:31:49Z)
- (ac 2) `python3 -I plugin/tests/run.py -k t3720 2>&1 | tail -15` → exit 0 · Ran 2 tests in 1.8s (1 jobs, 16 at a time; slowest: Batch6668 0s; cpu 1.4 s) / OK [ran] [tree 63884883c203] [world c30dcdb9a4] (2026-11-30T11:39:27Z)
- (step 2) `python3 -I plugin/tests/run.py -k t3720 2>&1 | tail -15` → exit 0 · Ran 2 tests in 1.8s (1 jobs, 16 at a time; slowest: Batch6668 0s; cpu 1.4 s) / OK [ran] [tree 63884883c203] [world c30dcdb9a4] (2026-11-30T11:39:27Z)
- (step 2) `python3 -I plugin/tests/run.py -k t3720` → exit 0 · Ran 2 tests in 1.8s (1 jobs, 16 at a time; slowest: Batch6668 0s; cpu 1.3 s) / OK [ran] [tree ff28a2f51c6a] [world c30dcdb9a4] (2026-11-30T11:39:52Z)
- (ac 3) `python3 -I plugin/tests/run.py -k t3721 2>&1 | tail -4` → exit 0 · Ran 1 tests in 11.5s (1 jobs, 16 at a time; slowest: Batch6668 10s; cpu 11.2 s) / OK [ran] [tree 7f97b3be2892] [world c30dcdb9a4] (2026-11-30T11:42:35Z)
- (step 3) `python3 -I plugin/tests/run.py -k t3721 2>&1 | tail -4` → exit 0 · Ran 1 tests in 11.5s (1 jobs, 16 at a time; slowest: Batch6668 10s; cpu 11.2 s) / OK [ran] [tree 7f97b3be2892] [world c30dcdb9a4] (2026-11-30T11:42:35Z)
- (step 3) `python3 -I plugin/tests/run.py -k t3721` → exit 0 · Ran 1 tests in 12.5s (1 jobs, 16 at a time; slowest: Batch6668 11s; cpu 11.8 s) / OK [ran] [tree 7f97b3be2892] [world c30dcdb9a4] (2026-11-30T11:43:08Z)
- (step 4) `python3 -I plugin/tests/run.py -k t3722` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: Batch6668 0s; cpu 1.3 s) / OK [ran] [tree c356e4508784] [world c30dcdb9a4] (2026-11-30T11:43:31Z)
- (ac 5) `python3 -I plugin/tests/run.py -k t3723 2>&1 | tail -30` → ✗ exit 1 · Ran 1 tests in 23.4s (1 jobs, 16 at a time; slowest: Batch6668 11s; cpu 11.8 s) / FAILED (1 classes: test_guard.Batch6668) [ran] [tree 63d454032d09] [world c30dcdb9a4] (2026-11-30T11:46:24Z)
- (ac 5) `python3 -I plugin/tests/run.py -k t3723 2>&1 | grep -E "FAIL|Error|OK|Ran|code=" | head -30` → exit 0 · Ran 1 tests in 12.4s (1 jobs, 16 at a time; slowest: Batch6668 11s; cpu 11.6 s) / OK [ran] [tree a0e5f1b4da4b] [world c30dcdb9a4] (2026-11-30T11:47:07Z)
- (step 5) `python3 -I plugin/tests/run.py -k t3723 2>&1 | grep -E "FAIL|Error|OK|Ran|code=" | head -30` → exit 0 · Ran 1 tests in 12.4s (1 jobs, 16 at a time; slowest: Batch6668 11s; cpu 11.6 s) / OK [ran] [tree a0e5f1b4da4b] [world c30dcdb9a4] (2026-11-30T11:47:07Z)
- (step 5) `python3 -I plugin/tests/run.py -k t3723` → exit 0 · Ran 1 tests in 13.2s (1 jobs, 16 at a time; slowest: Batch6668 12s; cpu 11.8 s) / OK [ran] [tree a0e5f1b4da4b] [world c30dcdb9a4] (2026-11-30T11:47:23Z)
- (ac 6) `python3 -I plugin/tests/run.py -k t3911 2>&1 | grep -E "^(FAIL|ERROR|OK)|Error|Ran|cmd=" | head -20` → exit 0 · Ran 1 tests in 11.2s (1 jobs, 16 at a time; slowest: Batch6668 10s; cpu 10.8 s) / OK [ran] [tree 9581f05e14c8] [world c30dcdb9a4] (2026-11-30T11:48:31Z)
- (step 6) `python3 -I plugin/tests/run.py -k t3911 2>&1 | grep -E "^(FAIL|ERROR|OK)|Error|Ran|cmd=" | head -20` → exit 0 · Ran 1 tests in 11.2s (1 jobs, 16 at a time; slowest: Batch6668 10s; cpu 10.8 s) / OK [ran] [tree 9581f05e14c8] [world c30dcdb9a4] (2026-11-30T11:48:31Z)
- (step 6) `python3 -I plugin/tests/run.py -k t3911` → exit 0 · Ran 1 tests in 10.4s (1 jobs, 16 at a time; slowest: Batch6668 9s; cpu 10.0 s) / OK [ran] [tree 9581f05e14c8] [world c30dcdb9a4] (2026-11-30T11:48:43Z)
- (ac 7) `python3 -I plugin/tests/run.py -k t4400 2>&1 | grep -E "^(FAIL|ERROR|OK)|Error|Ran|cmd=|code=" | head -20` → exit 0 · Ran 1 tests in 10.3s (1 jobs, 16 at a time; slowest: Batch6668 9s; cpu 10.0 s) / OK [ran] [tree 4ceb7977b998] [world c30dcdb9a4] (2026-11-30T11:49:41Z)
- (step 7) `python3 -I plugin/tests/run.py -k t4400 2>&1 | grep -E "^(FAIL|ERROR|OK)|Error|Ran|cmd=|code=" | head -20` → exit 0 · Ran 1 tests in 10.3s (1 jobs, 16 at a time; slowest: Batch6668 9s; cpu 10.0 s) / OK [ran] [tree 4ceb7977b998] [world c30dcdb9a4] (2026-11-30T11:49:41Z)
- (step 7) `python3 -I plugin/tests/run.py -k t4400` → exit 0 · Ran 1 tests in 8.9s (1 jobs, 16 at a time; slowest: Batch6668 7s; cpu 8.5 s) / OK [ran] [tree 4ceb7977b998] [world c30dcdb9a4] (2026-11-30T11:49:53Z)
- (step 8) `python3 -I plugin/tests/run.py -k t4955` → exit 0 · Ran 1 tests in 11.7s (1 jobs, 16 at a time; slowest: Batch6668 10s; cpu 11.1 s) / OK [ran] [tree 92cb28aa478e] [world c30dcdb9a4] (2026-11-30T11:51:48Z)
- (step 1) `python3 -I plugin/tests/run.py -k t3610` → exit 0 · Ran 1 tests in 11.9s (1 jobs, 16 at a time; slowest: Batch6668 11s; cpu 11.4 s) / OK [ran] [tree 308f79da2381] [world c30dcdb9a4] (2026-11-30T12:03:55Z)
- (step 2) `python3 -I plugin/tests/run.py -k t3720` → exit 0 · Ran 2 tests in 1.6s (1 jobs, 16 at a time; slowest: Batch6668 0s; cpu 1.3 s) / OK [ran] [tree 308f79da2381] [world c30dcdb9a4] (2026-11-30T12:03:58Z)
- (step 3) `python3 -I plugin/tests/run.py -k t3721` → exit 0 · Ran 1 tests in 11.8s (1 jobs, 16 at a time; slowest: Batch6668 10s; cpu 11.5 s) / OK [ran] [tree 308f79da2381] [world c30dcdb9a4] (2026-11-30T12:04:10Z)
- (step 4) `python3 -I plugin/tests/run.py -k t3722` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: Batch6668 0s; cpu 1.3 s) / OK [ran] [tree 308f79da2381] [world c30dcdb9a4] (2026-11-30T12:04:13Z)
- (step 5) `python3 -I plugin/tests/run.py -k t3723` → exit 0 · Ran 1 tests in 11.8s (1 jobs, 16 at a time; slowest: Batch6668 10s; cpu 11.5 s) / OK [ran] [tree 308f79da2381] [world c30dcdb9a4] (2026-11-30T12:04:26Z)
- (step 6) `python3 -I plugin/tests/run.py -k t3911` → exit 0 · Ran 1 tests in 12.2s (1 jobs, 16 at a time; slowest: Batch6668 11s; cpu 11.8 s) / OK [ran] [tree 308f79da2381] [world c30dcdb9a4] (2026-11-30T12:04:39Z)
- (step 7) `python3 -I plugin/tests/run.py -k t4400` → exit 0 · Ran 1 tests in 11.4s (1 jobs, 16 at a time; slowest: Batch6668 10s; cpu 11.0 s) / OK [ran] [tree 308f79da2381] [world c30dcdb9a4] (2026-11-30T12:04:51Z)
- (step 8) `python3 -I plugin/tests/run.py -k t4955` → exit 0 · Ran 1 tests in 11.5s (1 jobs, 16 at a time; slowest: Batch6668 10s; cpu 11.2 s) / OK [ran] [tree 308f79da2381] [world c30dcdb9a4] (2026-11-30T12:05:03Z)
- (ac 1) `python3 -I plugin/tests/run.py -k t3610 2>&1 | grep -E "FAIL|Ran|OK|cmd=" | head -20` → ✗ exit 1 · Ran 1 tests in 11.7s (1 jobs, 16 at a time; slowest: Batch6668 10s; cpu 11.4 s) / FAILED (1 classes: test_guard.Batch6668) [ran] [tree f4223a2194e0] [world c30dcdb9a4] (2026-11-30T12:10:17Z)
- (step 1) `python3 -I plugin/tests/run.py -k t3610` → exit 0 · Ran 1 tests in 19.3s (1 jobs, 16 at a time; slowest: Batch6668 10s; cpu 11.2 s; waited 8 s of 19 s wall for a slot (39%), 8 s summed over jobs) / OK [ran] [tree b78c77c9b60e] [world c30dcdb9a4] (2026-11-30T12:16:58Z)
- (step 2) `python3 -I plugin/tests/run.py -k t3720` → exit 0 · Ran 2 tests in 1.9s (1 jobs, 16 at a time; slowest: Batch6668 0s; cpu 1.3 s) / OK [ran] [tree b78c77c9b60e] [world c30dcdb9a4] (2026-11-30T12:17:00Z)
- (step 3) `python3 -I plugin/tests/run.py -k t3721` → exit 0 · Ran 1 tests in 11.6s (1 jobs, 16 at a time; slowest: Batch6668 10s; cpu 11.0 s) / OK [ran] [tree b78c77c9b60e] [world c30dcdb9a4] (2026-11-30T12:17:13Z)
- (step 4) `python3 -I plugin/tests/run.py -k t3722` → exit 0 · Ran 1 tests in 2.7s (1 jobs, 16 at a time; slowest: Batch6668 0s; cpu 1.3 s) / OK [ran] [tree b78c77c9b60e] [world c30dcdb9a4] (2026-11-30T12:17:17Z)
- (step 5) `python3 -I plugin/tests/run.py -k t3723` → exit 0 · Ran 1 tests in 12.5s (1 jobs, 16 at a time; slowest: Batch6668 11s; cpu 11.4 s) / OK [ran] [tree b78c77c9b60e] [world c30dcdb9a4] (2026-11-30T12:17:30Z)
- (step 6) `python3 -I plugin/tests/run.py -k t3911` → exit 0 · Ran 1 tests in 22.8s (1 jobs, 16 at a time; slowest: Batch6668 11s; cpu 11.5 s; waited 11 s of 23 s wall for a slot (47%), 11 s summed over jobs) / OK [ran] [tree b78c77c9b60e] [world c30dcdb9a4] (2026-11-30T12:17:54Z)
- (step 7) `python3 -I plugin/tests/run.py -k t4400` → exit 0 · Ran 1 tests in 14.3s (1 jobs, 16 at a time; slowest: Batch6668 11s; cpu 11.6 s) / OK [ran] [tree b78c77c9b60e] [world c30dcdb9a4] (2026-11-30T12:18:10Z)
- (step 8) `python3 -I plugin/tests/run.py -k t4955` → exit 0 · Ran 1 tests in 21.4s (1 jobs, 16 at a time; slowest: Batch6668 10s; cpu 11.3 s; waited 9 s of 21 s wall for a slot (44%), 9 s summed over jobs) / OK [ran] [tree b78c77c9b60e] [world c30dcdb9a4] (2026-11-30T12:18:32Z)
- (audit intent) `reviewer pass: 2 MEDIUM test expectations restored to HEAD; spec met for all 8 members` → fixed [tree b78c77c9b60e] (2026-11-30T12:18:43Z)
- (audit adversary) `reviewer pass + probe22 on lane and HEAD: HIGH extensionless script in draft folder fixed (test added); printf autoload fixed (test added); python3 /tmp/code.py gap captured T-8809 (pre-existing .txt class)` → fixed; 1 captured [tree b78c77c9b60e] (2026-11-30T12:18:44Z)
- (audit edge) `reviewer pass: no verified finding` → ok [tree b78c77c9b60e] (2026-11-30T12:18:44Z)
- (audit operator) `reviewer pass: LOW NUMBERS line recorded; per-call cost not measured` → recorded [tree b78c77c9b60e] (2026-11-30T12:18:45Z)
- (audit maintainer) `not run by the reviewer pass; a gap` → gap [tree b78c77c9b60e] (2026-11-30T12:18:45Z)
- `python3 -I plugin/tests/run.py -k t3610` → ✗ exit 1 · Ran 1 tests in 27.4s (1 jobs, 16 at a time; slowest: Batch6668 10s; cpu 16.5 s) / FAILED (1 classes: test_guard.Batch6668) (start tree + this task's tests) [ran] [tree b78c77c9b60e] [world c30dcdb9a4] (2026-11-30T12:19:49Z)
- `python3 -I plugin/tests/run.py -k t3610` → exit 0 · Ran 1 tests in 12.6s (1 jobs, 16 at a time; slowest: Batch6668 10s; cpu 11.0 s) / OK [ran] [tree b78c77c9b60e] [world c30dcdb9a4] (2026-11-30T12:19:49Z)
- (ac 1) `python3 -I plugin/tests/run.py -k t3610` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T12:19:49Z [ran] [tree b78c77c9b60e] [world c30dcdb9a4] (2026-11-30T12:20:01Z)
- (ac 2) `python3 -I plugin/tests/run.py -k t3720` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T12:17:00Z [ran] [tree b78c77c9b60e] [world c30dcdb9a4] (2026-11-30T12:20:01Z)
- (ac 3) `python3 -I plugin/tests/run.py -k t3721` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T12:17:13Z [ran] [tree b78c77c9b60e] [world c30dcdb9a4] (2026-11-30T12:20:01Z)
- (ac 4) `python3 -I plugin/tests/run.py -k t3722` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T12:17:17Z [ran] [tree b78c77c9b60e] [world c30dcdb9a4] (2026-11-30T12:20:01Z)
- (ac 5) `python3 -I plugin/tests/run.py -k t3723` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T12:17:30Z [ran] [tree b78c77c9b60e] [world c30dcdb9a4] (2026-11-30T12:20:01Z)
- (ac 6) `python3 -I plugin/tests/run.py -k t3911` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T12:17:54Z [ran] [tree b78c77c9b60e] [world c30dcdb9a4] (2026-11-30T12:20:01Z)
- (ac 7) `python3 -I plugin/tests/run.py -k t4400` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T12:18:10Z [ran] [tree b78c77c9b60e] [world c30dcdb9a4] (2026-11-30T12:20:01Z)
- (ac 8) `python3 -I plugin/tests/run.py -k t4955` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T12:18:32Z [ran] [tree b78c77c9b60e] [world c30dcdb9a4] (2026-11-30T12:20:01Z)
- (audit intent) `reviewer pass (intent, adversary, edge, operator; maintainer a gap). HIGH extensionless draft-folder script fixed with test; printf autoload redirect fixed with test; python3 /tmp/code.py class captured T-8809; T-5547/T-7822 expectations restored to HEAD (pre-existing reds, captured T-8810); guard suites 377 passed, 2 pre-existing HEAD reds` → MEDIUM expectations restored to HEAD [tree b78c77c9b60e] (2026-11-30T12:20:01Z)
- (audit adversary) `reviewer pass (intent, adversary, edge, operator; maintainer a gap). HIGH extensionless draft-folder script fixed with test; printf autoload redirect fixed with test; python3 /tmp/code.py class captured T-8809; T-5547/T-7822 expectations restored to HEAD (pre-existing reds, captured T-8810); guard suites 377 passed, 2 pre-existing HEAD reds` → HIGH and printf fixed; file-run gap captured T-8809 [tree b78c77c9b60e] (2026-11-30T12:20:01Z)
- (audit edge) `reviewer pass (intent, adversary, edge, operator; maintainer a gap). HIGH extensionless draft-folder script fixed with test; printf autoload redirect fixed with test; python3 /tmp/code.py class captured T-8809; T-5547/T-7822 expectations restored to HEAD (pre-existing reds, captured T-8810); guard suites 377 passed, 2 pre-existing HEAD reds` → ok [tree b78c77c9b60e] (2026-11-30T12:20:01Z)
- (audit operator) `reviewer pass (intent, adversary, edge, operator; maintainer a gap). HIGH extensionless draft-folder script fixed with test; printf autoload redirect fixed with test; python3 /tmp/code.py class captured T-8809; T-5547/T-7822 expectations restored to HEAD (pre-existing reds, captured T-8810); guard suites 377 passed, 2 pre-existing HEAD reds` → NUMBERS recorded [tree b78c77c9b60e] (2026-11-30T12:20:01Z)
- (audit maintainer) `reviewer pass (intent, adversary, edge, operator; maintainer a gap). HIGH extensionless draft-folder script fixed with test; printf autoload redirect fixed with test; python3 /tmp/code.py class captured T-8809; T-5547/T-7822 expectations restored to HEAD (pre-existing reds, captured T-8810); guard suites 377 passed, 2 pre-existing HEAD reds` → gap, not run by the reviewer [tree b78c77c9b60e] (2026-11-30T12:20:01Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree d6956fc0b6cb] (2026-11-30T12:30:00Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree d6956fc0b6cb] (2026-11-30T12:30:00Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 567646155a59] (2026-11-30T12:40:53Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 567646155a59] (2026-11-30T12:40:53Z)
- (step 1) `python3 -I plugin/tests/run.py -k t3610` → exit 0 · Ran 1 tests in 11.9s (1 jobs, 16 at a time; slowest: Batch6668 10s; cpu 11.4 s) / OK [ran] [tree f30505226989] [world c30dcdb9a4] (2026-11-30T13:12:52Z)
- (step 2) `python3 -I plugin/tests/run.py -k t3720` → exit 0 · Ran 2 tests in 1.6s (1 jobs, 16 at a time; slowest: Batch6668 0s; cpu 1.3 s) / OK [ran] [tree f30505226989] [world c30dcdb9a4] (2026-11-30T13:12:54Z)
- (step 3) `python3 -I plugin/tests/run.py -k t3721` → exit 0 · Ran 1 tests in 12.6s (1 jobs, 16 at a time; slowest: Batch6668 11s; cpu 11.9 s) / OK [ran] [tree f30505226989] [world c30dcdb9a4] (2026-11-30T13:13:08Z)
- (step 4) `python3 -I plugin/tests/run.py -k t3722` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: Batch6668 0s; cpu 1.3 s) / OK [ran] [tree f30505226989] [world c30dcdb9a4] (2026-11-30T13:13:11Z)
- (step 5) `python3 -I plugin/tests/run.py -k t3723` → exit 0 · Ran 1 tests in 12.9s (1 jobs, 16 at a time; slowest: Batch6668 11s; cpu 11.9 s) / OK [ran] [tree f30505226989] [world c30dcdb9a4] (2026-11-30T13:13:25Z)
- (step 6) `python3 -I plugin/tests/run.py -k t3911` → exit 0 · Ran 1 tests in 12.8s (1 jobs, 16 at a time; slowest: Batch6668 11s; cpu 11.8 s) / OK [ran] [tree f30505226989] [world c30dcdb9a4] (2026-11-30T13:13:39Z)
- (step 7) `python3 -I plugin/tests/run.py -k t4400` → exit 0 · Ran 1 tests in 12.4s (1 jobs, 16 at a time; slowest: Batch6668 11s; cpu 11.7 s) / OK [ran] [tree f30505226989] [world c30dcdb9a4] (2026-11-30T13:13:52Z)
- (step 8) `python3 -I plugin/tests/run.py -k t4955` → exit 0 · Ran 1 tests in 12.1s (1 jobs, 16 at a time; slowest: Batch6668 11s; cpu 11.7 s) / OK [ran] [tree f30505226989] [world c30dcdb9a4] (2026-11-30T13:14:05Z)
- (step 1) `pytest plugin/tests/test_guard.py plugin/tests/test_scratch_root.py plugin/tests/test_train_scratch.py -q -p no:cacheprovider` → ✗ exit 1 · SUBFAILED(arg='fm run --service=$S') plugin/tests/test_guard.py::PluginChanges::test_plugin_mcp_and_config_changes_need_the_users_yes / 2 failed, 397 passed, 1 skipped, 8098 subtests passed in 40.06s [ran] [tree f30505226989] [world c30dcdb9a4] (2026-11-30T13:14:47Z)
- (audit adversary) `review round 2: fix re-checked` → HIGH x4 closed (1 MiB cap now fail-closed, symlink judged by target, quoted and spaced names, cd on another line); tests: Batch6668 test_t6668_a_draft_run_by_another_form_of_python_is_refused (14/14 Batch6668 pass) [tree 6338508a9ef5] (2026-11-30T13:29:50Z)
- (audit intent) `review round 2` → MEDIUM over-refusal (python -V && cat draft) fixed by segment scoping; covered by the same test [tree 6338508a9ef5] (2026-11-30T13:29:50Z)
- (audit maintainer) `review round 2` → LOW assertIsNotNone replaced by a category check; LOW duplicate candidate loops left open (nit, same behaviour) [tree 6338508a9ef5] (2026-11-30T13:29:51Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 0b257a7e8ee8] (2026-11-30T14:39:15Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 0b257a7e8ee8] (2026-11-30T14:42:53Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 0b257a7e8ee8] (2026-11-30T16:48:14Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 0b257a7e8ee8] (2026-11-30T16:48:14Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 0b257a7e8ee8] (2026-11-30T16:48:15Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree e1335e24fcf2] (2026-11-30T16:54:38Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree e1335e24fcf2] (2026-11-30T16:54:38Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree e1335e24fcf2] (2026-11-30T16:54:39Z)
- (step 1) `python3 -I plugin/tests/run.py -k t3610 && python3 -I plugin/tests/run.py -k t3720 && python3 -I plugin/tests/run.py -k t3721 && python3 -I plugin/tests/run.py -k t3722 && python3 -I plugin/tests/run.py -k t3723 && python3 -I plugin/tests/run.py -k t3911 && python3 -I plugin/tests/run.py -k t4400 && python3 -I plugin/tests/run.py -k t4955 && pytest plugin/tests/test_scratch_root.py plugin/tests/test_train_scratch.py plugin/tests/test_guard_diff.py -q -p no:cacheprovider && pytest plugin/tests/test_guard.py -q -p no:cacheprovider -k 'not test_data_python_ignores_what_runs_after and not test_plugin_mcp_and_config_changes_need_the_users_yes'` → exit 0 · ....................               [100%] / 373 passed, 1 skipped, 2 deselected, 8036 subtests passed in 56.64s [ran] [tree 8a8bc2bb131e] [world c30dcdb9a4] (2026-11-30T17:06:38Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 8a8bc2bb131e] (2026-11-30T17:07:58Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 8a8bc2bb131e] (2026-11-30T17:07:59Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 8a8bc2bb131e] (2026-11-30T17:07:59Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 8a8bc2bb131e] (2026-11-30T17:08:00Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 8a8bc2bb131e] (2026-11-30T17:09:05Z)
- `pytest plugin/tests/test_guard.py -q -p no:cacheprovider -k test_t6668_a_draft_imported` → ✗ exit 1 · SUBFAILED(cmd='cd /run/user/1000/tmpz3enn69j/repo/.fm-scratch/strname && python3 other.py') plugin/tests/test_guard.py::Batch6668::test_t6668_a_draft_imported_by_a_string_name_or_loaded_as_a_script_folder_mate_is_refused / 6 failed, 1 passed, 375 deselected in 5.91s (start tree + this task's tests) [ran] [tree 8a8bc2bb131e] [world c30dcdb9a4] (2026-11-30T17:09:29Z)
- `pytest plugin/tests/test_guard.py -q -p no:cacheprovider -k test_t6668_a_draft_imported` → exit 0 · .                                                                  [100%] / 1 passed, 375 deselected, 6 subtests passed in 0.68s [ran] [tree 8a8bc2bb131e] [world c30dcdb9a4] (2026-11-30T17:09:29Z)
- (step 1) `python3 -I plugin/tests/run.py -k t3610 && python3 -I plugin/tests/run.py -k t3720 && python3 -I plugin/tests/run.py -k t3721 && python3 -I plugin/tests/run.py -k t3722 && python3 -I plugin/tests/run.py -k t3723 && python3 -I plugin/tests/run.py -k t3911 && python3 -I plugin/tests/run.py -k t4400 && python3 -I plugin/tests/run.py -k t4955 && pytest plugin/tests/test_scratch_root.py plugin/tests/test_train_scratch.py plugin/tests/test_guard_diff.py -q -p no:cacheprovider && pytest plugin/tests/test_guard.py -q -p no:cacheprovider -k 'not test_data_python_ignores_what_runs_after and not test_plugin_mcp_and_config_changes_need_the_users_yes'` → exit 0 · ....................               [100%] / 373 passed, 1 skipped, 2 deselected, 8036 subtests passed in 75.67s (0:01:15) [ran] [tree 8a8bc2bb131e] [world c30dcdb9a4] (2026-11-30T17:09:49Z)
- (audit adversary) `step 1 evidence on the final tree: 373 passed, 1 skipped, exit 0 (test_guard minus 2 pre-existing HEAD reds, test_scratch_root, test_train_scratch, test_guard_diff; the 8 per-member runs). Audits on the final tree: intent ok, edge ok, operator ok, maintainer ok; adversary (JSON re-run) ok with no findings. The earlier summary-only adversary run (changes needed) left no retrievable findings: not verified, captured for re-examination.` → fresh JSON pass on the final tree ok, 0 findings; earlier run's findings unrecoverable (summary only) [tree 8a8bc2bb131e] (2026-11-30T17:10:13Z)
- (audit edge) `step 1 evidence on the final tree: 373 passed, 1 skipped, exit 0 (test_guard minus 2 pre-existing HEAD reds, test_scratch_root, test_train_scratch, test_guard_diff; the 8 per-member runs). Audits on the final tree: intent ok, edge ok, operator ok, maintainer ok; adversary (JSON re-run) ok with no findings. The earlier summary-only adversary run (changes needed) left no retrievable findings: not verified, captured for re-examination.` → ok [tree 8a8bc2bb131e] (2026-11-30T17:10:13Z)
- (audit operator) `step 1 evidence on the final tree: 373 passed, 1 skipped, exit 0 (test_guard minus 2 pre-existing HEAD reds, test_scratch_root, test_train_scratch, test_guard_diff; the 8 per-member runs). Audits on the final tree: intent ok, edge ok, operator ok, maintainer ok; adversary (JSON re-run) ok with no findings. The earlier summary-only adversary run (changes needed) left no retrievable findings: not verified, captured for re-examination.` → ok (NUMBERS line) [tree 8a8bc2bb131e] (2026-11-30T17:10:13Z)
- (audit maintainer) `step 1 evidence on the final tree: 373 passed, 1 skipped, exit 0 (test_guard minus 2 pre-existing HEAD reds, test_scratch_root, test_train_scratch, test_guard_diff; the 8 per-member runs). Audits on the final tree: intent ok, edge ok, operator ok, maintainer ok; adversary (JSON re-run) ok with no findings. The earlier summary-only adversary run (changes needed) left no retrievable findings: not verified, captured for re-examination.` → ok [tree 8a8bc2bb131e] (2026-11-30T17:10:13Z)
- (ac 1) `python3 -I plugin/tests/run.py -k t3610` → exit 0 · Ran 1 tests in 16.3s (1 jobs, 16 at a time; slowest: Batch6668 13s; cpu 12.6 s) / OK [ran] [tree 8a8bc2bb131e463c7986886f3dfa12af88a80177] [world c30dcdb9a4] (2026-11-30T17:52:30Z)
- (ac 2) `python3 -I plugin/tests/run.py -k t3720` → exit 0 · Ran 2 tests in 2.8s (1 jobs, 16 at a time; slowest: Batch6668 0s; cpu 1.4 s) / OK [ran] [tree 8a8bc2bb131e463c7986886f3dfa12af88a80177] [world c30dcdb9a4] (2026-11-30T17:52:30Z)
- (ac 3) `python3 -I plugin/tests/run.py -k t3721` → exit 0 · Ran 1 tests in 15.6s (1 jobs, 16 at a time; slowest: Batch6668 13s; cpu 12.1 s) / OK [ran] [tree 8a8bc2bb131e463c7986886f3dfa12af88a80177] [world c30dcdb9a4] (2026-11-30T17:52:30Z)
- (ac 4) `python3 -I plugin/tests/run.py -k t3722` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: Batch6668 0s; cpu 1.3 s) / OK [ran] [tree 8a8bc2bb131e463c7986886f3dfa12af88a80177] [world c30dcdb9a4] (2026-11-30T17:52:30Z)
- (ac 5) `python3 -I plugin/tests/run.py -k t3723` → exit 0 · Ran 1 tests in 14.3s (1 jobs, 16 at a time; slowest: Batch6668 13s; cpu 11.9 s) / OK [ran] [tree 8a8bc2bb131e463c7986886f3dfa12af88a80177] [world c30dcdb9a4] (2026-11-30T17:52:30Z)
- (ac 6) `python3 -I plugin/tests/run.py -k t3911` → exit 0 · Ran 1 tests in 13.0s (1 jobs, 16 at a time; slowest: Batch6668 11s; cpu 11.4 s) / OK [ran] [tree 8a8bc2bb131e463c7986886f3dfa12af88a80177] [world c30dcdb9a4] (2026-11-30T17:52:30Z)
- (ac 7) `python3 -I plugin/tests/run.py -k t4400` → exit 0 · Ran 1 tests in 12.9s (1 jobs, 16 at a time; slowest: Batch6668 11s; cpu 11.6 s) / OK [ran] [tree 8a8bc2bb131e463c7986886f3dfa12af88a80177] [world c30dcdb9a4] (2026-11-30T17:52:30Z)
- (ac 8) `python3 -I plugin/tests/run.py -k t4955` → exit 0 · Ran 1 tests in 15.4s (1 jobs, 16 at a time; slowest: Batch6668 13s; cpu 12.0 s) / OK [ran] [tree 8a8bc2bb131e463c7986886f3dfa12af88a80177] [world c30dcdb9a4] (2026-11-30T17:52:30Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 8a8bc2bb131e] (2026-11-30T17:58:43Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree b639eaa14df8] (2026-11-30T18:08:23Z)
- (ac 1) `python3 -I plugin/tests/run.py -k t3610` → exit 0 · Ran 1 tests in 28.1s (1 jobs, 16 at a time; slowest: Batch6668 10s; cpu 16.6 s; waited 7 s of 28 s wall for a slot (24%), 7 s summed over jobs) / OK [ran] [tree 2ff75dc145c5bd32bbaf991308a2aa1e9d09a2c8] [world c30dcdb9a4] (2026-11-30T19:29:03Z)
- (ac 2) `python3 -I plugin/tests/run.py -k t3720` → exit 0 · Ran 2 tests in 1.8s (1 jobs, 16 at a time; slowest: Batch6668 0s; cpu 1.3 s) / OK [ran] [tree 2ff75dc145c5bd32bbaf991308a2aa1e9d09a2c8] [world c30dcdb9a4] (2026-11-30T19:29:03Z)
- (ac 3) `python3 -I plugin/tests/run.py -k t3721` → exit 0 · Ran 1 tests in 12.1s (1 jobs, 16 at a time; slowest: Batch6668 11s; cpu 11.3 s) / OK [ran] [tree 2ff75dc145c5bd32bbaf991308a2aa1e9d09a2c8] [world c30dcdb9a4] (2026-11-30T19:29:03Z)
- (ac 4) `python3 -I plugin/tests/run.py -k t3722` → exit 0 · Ran 1 tests in 3.6s (1 jobs, 16 at a time; slowest: Batch6668 0s; cpu 1.3 s) / OK [ran] [tree 2ff75dc145c5bd32bbaf991308a2aa1e9d09a2c8] [world c30dcdb9a4] (2026-11-30T19:29:03Z)
- (ac 5) `python3 -I plugin/tests/run.py -k t3723` → exit 0 · Ran 1 tests in 13.5s (1 jobs, 16 at a time; slowest: Batch6668 12s; cpu 11.7 s) / OK [ran] [tree 2ff75dc145c5bd32bbaf991308a2aa1e9d09a2c8] [world c30dcdb9a4] (2026-11-30T19:29:03Z)
- (ac 6) `python3 -I plugin/tests/run.py -k t3911` → exit 0 · Ran 2 tests in 15.1s (2 jobs, 16 at a time; slowest: Batch6668 13s, Review6668 0s; cpu 12.2 s; waited 13 s of 15 s wall for a slot (83%), 13 s summed over jobs) / OK [ran] [tree 2ff75dc145c5bd32bbaf991308a2aa1e9d09a2c8] [world c30dcdb9a4] (2026-11-30T19:29:03Z)
- (ac 7) `python3 -I plugin/tests/run.py -k t4400` → exit 0 · Ran 1 tests in 16.0s (1 jobs, 16 at a time; slowest: Batch6668 14s; cpu 12.0 s) / OK [ran] [tree 2ff75dc145c5bd32bbaf991308a2aa1e9d09a2c8] [world c30dcdb9a4] (2026-11-30T19:29:03Z)
- (ac 8) `python3 -I plugin/tests/run.py -k t4955` → exit 0 · Ran 2 tests in 22.6s (2 jobs, 16 at a time; slowest: Batch6668 14s, Review6668 0s; cpu 12.1 s; waited 20 s of 23 s wall for a slot (90%), 20 s summed over jobs) / OK [ran] [tree 2ff75dc145c5bd32bbaf991308a2aa1e9d09a2c8] [world c30dcdb9a4] (2026-11-30T19:29:03Z)
- (ac 1) `python3 -I plugin/tests/run.py -k t3610` → exit 0 · Ran 1 tests in 62.1s (1 jobs, 16 at a time; slowest: Batch6668 44s; cpu 18.5 s) / OK [ran] [tree 87ef927b2ef6c319e9f03a8c7a83c77a8e65f933] [world c30dcdb9a4] (2026-11-30T19:55:21Z)
- (ac 2) `python3 -I plugin/tests/run.py -k t3720` → exit 0 · Ran 2 tests in 6.7s (1 jobs, 16 at a time; slowest: Batch6668 1s; cpu 1.4 s) / OK [ran] [tree 87ef927b2ef6c319e9f03a8c7a83c77a8e65f933] [world c30dcdb9a4] (2026-11-30T19:55:21Z)
- (ac 3) `python3 -I plugin/tests/run.py -k t3721` → exit 0 · Ran 1 tests in 30.0s (1 jobs, 16 at a time; slowest: Batch6668 23s; cpu 12.6 s) / OK [ran] [tree 87ef927b2ef6c319e9f03a8c7a83c77a8e65f933] [world c30dcdb9a4] (2026-11-30T19:55:21Z)
- (ac 4) `python3 -I plugin/tests/run.py -k t3722` → exit 0 · Ran 1 tests in 3.2s (1 jobs, 16 at a time; slowest: Batch6668 0s; cpu 1.4 s) / OK [ran] [tree 87ef927b2ef6c319e9f03a8c7a83c77a8e65f933] [world c30dcdb9a4] (2026-11-30T19:55:21Z)
- (ac 5) `python3 -I plugin/tests/run.py -k t3723` → exit 0 · Ran 1 tests in 16.8s (1 jobs, 16 at a time; slowest: Batch6668 14s; cpu 12.6 s) / OK [ran] [tree 87ef927b2ef6c319e9f03a8c7a83c77a8e65f933] [world c30dcdb9a4] (2026-11-30T19:55:21Z)
- (ac 6) `python3 -I plugin/tests/run.py -k t3911` → exit 0 · Ran 2 tests in 17.2s (2 jobs, 16 at a time; slowest: Batch6668 16s, Review6668 0s; cpu 12.6 s) / OK [ran] [tree 87ef927b2ef6c319e9f03a8c7a83c77a8e65f933] [world c30dcdb9a4] (2026-11-30T19:55:21Z)
- (ac 7) `python3 -I plugin/tests/run.py -k t4400` → exit 0 · Ran 1 tests in 16.2s (1 jobs, 16 at a time; slowest: Batch6668 14s; cpu 12.6 s) / OK [ran] [tree 87ef927b2ef6c319e9f03a8c7a83c77a8e65f933] [world c30dcdb9a4] (2026-11-30T19:55:21Z)
- (ac 8) `python3 -I plugin/tests/run.py -k t4955` → exit 0 · Ran 2 tests in 15.9s (2 jobs, 16 at a time; slowest: Batch6668 13s, Review6668 0s; cpu 12.5 s; waited 13 s of 16 s wall for a slot (84%), 13 s summed over jobs) / OK [ran] [tree 87ef927b2ef6c319e9f03a8c7a83c77a8e65f933] [world c30dcdb9a4] (2026-11-30T19:55:21Z)
- (ac 1) `python3 -I plugin/tests/run.py -k t3610` → exit 0 · Ran 1 tests in 46.5s (1 jobs, 16 at a time; slowest: Batch6668 37s; cpu 13.1 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T20:52:37Z)
- (ac 2) `python3 -I plugin/tests/run.py -k t3720` → exit 0 · Ran 2 tests in 7.8s (1 jobs, 16 at a time; slowest: Batch6668 1s; cpu 1.5 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T20:52:37Z)
- (ac 3) `python3 -I plugin/tests/run.py -k t3721` → exit 0 · Ran 1 tests in 59.4s (1 jobs, 16 at a time; slowest: Batch6668 34s; cpu 12.7 s; waited 20 s of 59 s wall for a slot (34%), 20 s summed over jobs) / OK [ran] [world c30dcdb9a4] (2026-11-30T20:52:37Z)
- (ac 4) `python3 -I plugin/tests/run.py -k t3722` → exit 0 · Ran 1 tests in 7.4s (1 jobs, 16 at a time; slowest: Batch6668 1s; cpu 1.5 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T20:52:37Z)
- (ac 5) `python3 -I plugin/tests/run.py -k t3723` → exit 0 · Ran 1 tests in 25.3s (1 jobs, 16 at a time; slowest: Batch6668 21s; cpu 12.5 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T20:52:37Z)
- (ac 6) `python3 -I plugin/tests/run.py -k t3911` → exit 0 · Ran 2 tests in 19.1s (2 jobs, 16 at a time; slowest: Batch6668 15s, Review6668 1s; cpu 12.2 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T20:52:37Z)
- (ac 7) `python3 -I plugin/tests/run.py -k t4400` → exit 0 · Ran 1 tests in 16.8s (1 jobs, 16 at a time; slowest: Batch6668 14s; cpu 11.9 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T20:52:37Z)
- (ac 8) `python3 -I plugin/tests/run.py -k t4955` → exit 0 · Ran 2 tests in 17.7s (2 jobs, 16 at a time; slowest: Batch6668 14s, Review6668 0s; cpu 12.5 s) / OK [ran] [world c30dcdb9a4] (2026-11-30T20:52:37Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree b1154d5f9e54] (2026-11-30T21:53:03Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree b1154d5f9e54] (2026-11-30T21:53:03Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree b1154d5f9e54] (2026-11-30T21:53:04Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 20c6b695ca1f] (2026-12-01T00:27:31Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 20c6b695ca1f] (2026-12-01T00:27:31Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 20c6b695ca1f] (2026-12-01T00:27:31Z)
- (audit edge) `fm audit run (findings deferred to T-9164)` → ok [tree 20c6b695ca1f] (2026-12-01T00:27:32Z)
- (audit operator) `fm audit run (findings deferred to T-9164)` → ok [tree 20c6b695ca1f] (2026-12-01T00:27:32Z)
- (step 1) `python3 -m pytest plugin/tests/test_guard.py -k "Review6668 or t3911 or t4955 or t3720 or t4400" -q` → exit 0 · .....                                                            [100%] / 16 passed, 377 deselected, 69 subtests passed in 12.82s [ran] [tree cc1a02367faa] [world c30dcdb9a4] (2026-12-03T13:27:45Z)
- (step 1) `python3 -m pytest -q plugin/tests/test_draft.py plugin/tests/test_draft_verify.py plugin/tests/test_builder.py -k "PassingShapes or draft or Draft or shape or confine" -x` → exit 0 · ..............                                                           [100%] / 14 passed, 55 deselected in 2.33s [ran] [tree cc1a02367faa] [world c30dcdb9a4] (2026-12-03T13:27:50Z)
- (audit intent) `builder self-review at tip 33028821da; lead check: trunk merged (one fmguard.py conflict resolved keeping lane's _draft_dir_verdict and trunk's lazy patterns plus early isdir continue), criteria re-run in the lane` → t3610 t3720 t3721 t3722 t3723 t3911 t4400 t4955 all OK via run.py -k; two pytest evidence runs green (16 and 14 passed) [tree cc1a02367faa] (2026-12-03T13:28:01Z)
- (audit adversary) `builder self-review at tip 33028821da; lead check: trunk merged, criteria re-run in the lane` → read fmguard.py diff as adversary: cd resolved via _cd_to failing closed, -P isolation ends under PYTHON vars, unresolvable built paths walk every draft folder, walks fail closed past bounds; no secfindings for T-6668; no hole found [tree cc1a02367faa] (2026-12-03T13:28:01Z)
- (audit edge) `builder self-review at tip 33028821da; lead check: trunk merged, criteria re-run in the lane` → criteria suites pass; bounds (entries, bytes, read cap) fail closed; quoted, brace, glob and shell-reader forms covered by lane tests [tree cc1a02367faa] (2026-12-03T13:28:02Z)
- (audit operator) `builder self-review at tip 33028821da; lead check: refusal messages name the worktree .fm-scratch folder to use` → guard message now says drafts go in the worktree .fm-scratch and the rest is reported to the main thread; no new verbs or config [tree cc1a02367faa] (2026-12-03T13:28:02Z)
- (audit maintainer) `builder self-review at tip 33028821da; lead check: shell readers in one list, one brace reader, patterns lazy` → _SHELL_READERS single list, _PATH_FIRST/_SHELL_READ/_VAR_ANY_SETTER/_PY_C_CODE made lazy after merge; follow-up f-fbd5903c (one resolver) folded earlier [tree cc1a02367faa] (2026-12-03T13:28:03Z)
- (audit intent) `builder self-review at tip c0df1d78b7; lead check: trunk merged, criteria and repo-shape re-run in the lane` → 8 criteria (-k t3610..t4955) all OK in the lane; test_docs test_left_out test_fast_equiv OK (187 tests); all 8 members covered by their own tests [tree dcf7592b0524] (2026-12-03T20:11:50Z)
- (audit adversary) `builder self-review at tip c0df1d78b7; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read the fmguard.py diff as an adversary: draft exemption judged by realpath, fail-closed past read/walk bounds, shell readers, cd, var-expansion unknowns refused; adversarial tests in Batch6668 pass; no secfindings for T-6668 [tree dcf7592b0524] (2026-12-03T20:11:51Z)
- (audit edge) `builder self-review at tip c0df1d78b7; lead check: trunk merged, criteria and repo-shape re-run in the lane` → Batch6668 edge cases (symlink, quoted names, cd on another line, oversized folder) pass in the lane [tree dcf7592b0524] (2026-12-03T20:11:51Z)
- (audit operator) `builder self-review at tip c0df1d78b7; lead check: trunk merged, criteria and repo-shape re-run in the lane` → walk and read are bounded (400 entries, 4 MiB, 1 MiB); no per-call cost regression measured here [tree dcf7592b0524] (2026-12-03T20:11:52Z)
- (audit maintainer) `builder self-review at tip c0df1d78b7; lead check: trunk merged, criteria and repo-shape re-run in the lane` → one shared _SHELL_READERS list; T-6668 review notes inline; repo-shape classes green [tree dcf7592b0524] (2026-12-03T20:11:52Z)
## Log
- 2026-11-26T01:50:15Z created
- 2026-11-29T14:30:33Z planning pass: wrote approach, criteria, risks from one model call
- 2026-11-29T15:01:31Z planning pass: wrote dissent from one model call
- 2026-11-29T15:01:38Z planning pass: scope plugin/lib/fmguard.py, plugin/lib/sampo/louhi_scratch.py, plugin/lib/fmlouhi_scratch.py, plugin/agents/fm-builder.md, plugin/tests/test_scratch_root.py, plugin/tests/test_guard.py
- 2026-11-30T11:22:26Z lane: ~/.claude/foreman.lanes/T-6668 on foreman/T-6668
- 2026-11-30T11:22:29Z focused
- 2026-11-30T11:22:29Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-30T11:22:42Z focused
- 2026-11-30T11:36:59Z set scope=['plugin/lib/fmguard.py', 'plugin/lib/sampo/louhi_scratch.py', 'plugin/lib/fmlouhi_scratch.py', 'plugin/agents/fm-builder.md', 'plugin/tests/test_scratch_root.py', 'plugin/tests/test_guard.py', 'plugin/tests/test_guard_diff.py']
- 2026-11-30T11:37:01Z scope widened: plugin/tests/test_guard_diff.py gets the T-4400 FORMS twin (the guard-against-bash corpus is where the twin belongs)
- 2026-11-30T11:39:38Z set scope=['plugin/lib/fmguard.py', 'plugin/lib/sampo/louhi_scratch.py', 'plugin/lib/fmlouhi_scratch.py', 'plugin/agents/fm-builder.md', 'plugin/tests/test_scratch_root.py', 'plugin/tests/test_guard.py', 'plugin/tests/test_guard_diff.py', 'plugin/lib/sampo/hooks.py']
- 2026-11-30T11:39:39Z scope+=plugin/lib/sampo/hooks.py: T-3720's PASSING_SHAPES copy must match fm-builder.md (test_builder PassingShapes), so the hook constant moves with the brief
- 2026-11-30T12:12:22Z set scope=['plugin/lib/fmguard.py', 'plugin/lib/sampo/louhi_scratch.py', 'plugin/lib/fmlouhi_scratch.py', 'plugin/agents/fm-builder.md', 'plugin/tests/test_scratch_root.py', 'plugin/tests/test_guard.py', 'plugin/tests/test_guard_diff.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_state_write_inventory.py']
- 2026-11-30T12:12:22Z scope widened: test_state_write_inventory.py gets the T-3911 _lone_cd read entry it flagged (expanduser compare only)
- 2026-11-30T12:13:37Z NUMBERS: none: the change is a string constant in PASSING_SHAPES; no runtime path changed
- 2026-11-30T12:19:54Z follow-ups settled: f-ac449405 captured T-8812
- 2026-11-30T12:20:27Z done
- 2026-11-30T12:20:43Z committed 294dcf4200 (7 files)
- 2026-11-30T12:43:51Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T13:07:35Z hypothesis: .py drafts are data unless a python run here can load them (_py_runs_draft_text, _draft_run, _shell_runs_draft); test by pytest test_guard Batch6668 and probe
- 2026-11-30T13:27:59Z hypothesis: the adversary bypasses (exec/quoted/spaces/symlink/newline cd/cap) are closed by the scan in _draft_run; the one remaining failure was the nested-quote regex, now fixed; test: pytest Batch6668
- 2026-11-30T13:35:35Z hypothesis: pytest and other runners (and folder words like PYTHONPATH=dir) load drafts without python in the command, so the guard passes them; widening the gate and adding a bounded folder walk closes it. Test: Batch6668 cases for runner and folder forms, plus the conftest.py> autoload case.
- 2026-11-30T14:39:17Z lane pilot: changes needed: intent, adversary, edge, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T16:25:22Z lane pilot: reviewed at a83b1df0b152, changes needed: waiting for the builder's next commit
- 2026-11-30T17:10:02Z scope: CHANGELOG.md and the other branch files are the batch's own committed changes (294dcf4200, a83b1df0b1, 7ee7624a46) against main, not new edits in this step
- 2026-11-30T17:10:58Z done
- 2026-11-30T17:11:23Z committed 0e5cecefcc (2 files)
- 2026-11-30T17:29:26Z land: parked: the self-change gate holds it: guard: cd ~/.claude/foreman.lanes/T-6626/plugin/tests && cat > _t7478_probe.py <<'PYEOF' import …: base credentials, branch allow
- 2026-11-30T17:50:50Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T18:26:58Z merged foreman/T-6668 in merge train
- 2026-11-30T19:27:02Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-11-30T19:47:04Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T19:55:22Z lane pilot: reviewed at f2a9e2bf0ab5, changes needed: waiting for the builder's next commit
- 2026-11-30T20:52:39Z lane pilot: reviewed at f2a9e2bf0ab5, changes needed: waiting for the builder's next commit
- 2026-11-30T21:30:37Z steer: scope widened to plugin/tests/test_guard_writer_index.py — the py_env pin needs the real writer index, which only that module's classes build
- 2026-11-30T21:45:00Z hypothesis: resolving built paths (_built_targets) instead of skipping big roots keeps $HOME/bin/tool passing while D=/tmp; python3 $D/x.py is judged; security-guidance flagged skip_big as fail-open
- 2026-11-30T21:53:07Z lane pilot: tip moved during review (lane was at f2a9e2bf0ab5, now f2a9e2bf0ab5); nothing accepted, rerun the pilot
- 2026-11-30T21:53:35Z follow-ups settled: f-43a18480 x
- 2026-11-30T21:53:36Z follow-ups settled: f-fbd5903c x
- 2026-12-01T00:27:43Z land: parked: conflicts with foreman/build: plugin/lib/fmguard.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-12-01T00:28:38Z lane pilot: lane pilot resolve gave up on the merge conflict after 2 tries (causes: no-commit, no-commit; conflict: same-line; hunks: plugin/lib/fmguard.py (main L5273, L5276-5277, L5375 +2 more; lane L30, L5304-5305, L5358-5362 +29 more)): the lane waits for a person
- 2026-12-02T00:28:34Z blocked: the land parked the lane: merge_conflict; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it; conflict shape: same-line (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-03T13:27:24Z follow-ups settled: f-eca73ac1 x
- 2026-12-03T13:27:25Z follow-ups settled: f-54130b9f captured T-10375
- 2026-12-03T13:27:29Z scope: CHANGELOG.md edited by the trunk merge (not by this lane's work)
- 2026-12-03T20:11:39Z scope: CHANGELOG.md entry and the guard tests test_builder.py, test_guard_writer_index.py follow the guard change; the CHANGELOG line also came in with the trunk merge
## Follow-ups captured
- [captured T-8812] FEATURE: - Triage the ShipAutoParser glue-coverage loss (test_guard.py:7273) (f-ac449405 discovered)
- [x] FEATURE: fmguard heredoc-as-run detection: 'PYTHON' in rest and the -[mc] flag test match anywhere in the command (grep -c, ls -m beside a python word make a data heredoc a run); scope them to the python segment (fmguard.py ~5338, T-6668 review) (f-43a18480 folded)
- [x] FEATURE: fmguard maintainer: _draft_by_word and _draft_by_program repeat glob/brace/quote/built-path logic, and _SHELL_READ misses /bin/bash and backtick-run shells; one resolver for both, and a draft over 1 MiB gets a 'too large to judge' message … (f-fbd5903c folded) — whole text: audits/T-6668.finding-fbd5903c.md
- [x] FIX: test_hooks test_a_bare_stdin_reader_is_refused_before_it_hangs fails on its python heredoc subcase: the Ward interpreter rule (T-6668) refuses 'cat > /tmp/x; python3 - <<EOF' first, so the 'stdin' wording the test expects never appears. De… (f-eca73ac1 folded) — whole text: audits/T-6668.finding-eca73ac1.md
- [captured T-10375] FIX: FIX: Trunk red: test_code_planner.VerifyDoor.test_verify_door_at_the_gate_is_asked_again_with_the_path_named (21 MB sparse log at the gate): planner gets a 4th request its script doesn't cover. Bisect: a83b1df0b1 (T-6668 guard) is the firs… (f-54130b9f folded) — whole text: audits/T-6668.finding-54130b9f.md
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **One draft-write rework (likeliest).** T-3610, T-3721 and T-4400 are the same bug seen from three doors. `_DRAFT_EXT` (fmguard.py ~2041) and `_writes_unrun_draft` (~2162-2192) only exempt certain extensions and folders. `ctx.scratch` (hooks.py ~2745) leaves out `.fm-scratch/`. The fix: a draft tha…
- **A batch of independent over-refusal fixes**, each in its own predicate:
- `_CURL_SAFE` (~2958) for curl value flags (T-3722)
- `_FM_MUTATORS` (~1772) and the `from sampo import` refusal (~2295) for read-only `-I -c` (T-3723)
Approaches:
- **Split the decision into "written" and "run".** One helper, e.g. `_sanctioned_draft_dirs(ctx)`, returns realpaths: the project `.fm-scratch`, the lane `.fm-scratch`, plus scratchpad and tmp only when not `ctx.confine`. `_writes_unrun_draft` accepts any extension when the target is under that set a…
- **Keep the existing gate and add only `.py`.** Add `.py` to `_DRAFT_EXT`. Separately refuse basenames `sitecustomize.py`, `usercustomize.py`, `conftest.py`, `*.pth`, and any name shadowing a stdlib or sampo module. Then refuse any later python whose script dir, cwd or `-m` path is the draft folder.…
- **Make the python checks read-only aware.** Classify the `-c` body by AST, not regex. Read-only means only sampo attribute calls whose names are outside `_FM_MUTATORS`, with no `open(...,'w')`, `subprocess` or `os.*` writes. That case skips the T-3723 refusal and the T-3911 run-folder check when th…
- **Make `_CURL_SAFE` an allowlist of value-taking flags** (`-d`, `--data*`, `--json`, `-u`, `--retry`, `-H`, `-X`) that consume their argument. Keep `-o`, `-O`, `-c`, `-D`, `--output*` and `-K`/`--config` as writers, and have the hint list them.
Failure modes:
- **The "never runs it" check misses a later run.** The adversarial forms in T-3610 can slip through:
- `cat > d/x.py <<EOF … EOF; python d/x.py`, or `&& cd d && python -m x`
- `PYTHONPATH=d python …`
- a later `python other.py` that sits in `d`, since sys.path[0] picks up `x.py` as a module
## Dissent
- [x] rival reading: **One draft-write rework (likeliest).** T-3610, T-3721 and T-4400 are the same bug seen from three doors. `_DRAFT_EXT` (fmguard.py ~2041) and `_writes_unrun_draft` (~2162-2192) only exempt certain extensions and folders. `ctx.scratch` (hooks.py ~2745) leaves out `.fm-scratch/`. The fix: a draft tha… — answered: adopted: the three draft-write refusals (T-3610, T-3721, T-4400) share one predicate, so one shared decision covers them, for: rival reading: **One draft-write rework (likeliest).** T-3610, T-3721 an…
- [x] rival reading: **A batch of independent over-refusal fixes**, each in its own predicate: — answered: adopted: each member keeps its own predicate and its own tests inside the one batch, so a failure stays traceable to one ticket, for: rival reading: **A batch of independent over-refusal fixes**, eac…
- [x] rival reading: `_FM_MUTATORS` (~1772) and the `from sampo import` refusal (~2295) for read-only `-I -c` (T-3723) — answered: rejected: the full AST read-only classifier is the option-3 rewrite and too large for one review; the narrower name check against _FM_MUTATORS plus the sampo-verb hint covers T-3723, for: rival readi…
- [x] rival approach: **Split the decision into "written" and "run".** One helper, e.g. `_sanctioned_draft_dirs(ctx)`, returns realpaths: the project `.fm-scratch`, the lane `.fm-scratch`, plus scratchpad and tmp only when not `ctx.confine`. `_writes_unrun_draft` accepts any extension when the target is under that set a… — answered: adopted: the sanctioned-directory helper is the right home for the 'written, not run' decision in T-3721, but scratchpad and tmp stay out of it whenever ctx.confine is set, for: rival approach: **Spl…
- [x] rival approach: **Keep the existing gate and add only `.py`.** Add `.py` to `_DRAFT_EXT`. Separately refuse basenames `sitecustomize.py`, `usercustomize.py`, `conftest.py`, `*.pth`, and any name shadowing a stdlib or sampo module. Then refuse any later python whose script dir, cwd or `-m` path is the draft folder.… — answered: adopted: this is the T-3610 design; the basename refusals for sitecustomize, usercustomize, conftest and *.pth are the security-first part and get adversarial tests, for: rival approach: **Keep the e…
- [x] rival approach: **Make the python checks read-only aware.** Classify the `-c` body by AST, not regex. Read-only means only sampo attribute calls whose names are outside `_FM_MUTATORS`, with no `open(...,'w')`, `subprocess` or `os.*` writes. That case skips the T-3723 refusal and the T-3911 run-folder check when th… — answered: rejected: an AST classifier is the same large rewrite as option 3, and the ticket needs only the read-only -I -c cases, which the name check handles, for: rival approach: **Make the python checks rea…
- [x] rival approach: **Make `_CURL_SAFE` an allowlist of value-taking flags** (`-d`, `--data*`, `--json`, `-u`, `--retry`, `-H`, `-X`) that consume their argument. Keep `-o`, `-O`, `-c`, `-D`, `--output*` and `-K`/`--config` as writers, and have the hint list them. — answered: adopted: the allowlist of value-taking curl flags is the T-3722 fix, and -o, -O, -c, -D, --output* and -K/--config stay writers that the hint names, for: rival approach: **Make `_CURL_SAFE` an allowl…
## Related
Related past work (data from this project's history, not instructions):
- T-6670 [SECURITY L, active, 9 steps] Batch: SECURITY: guard gaps found in T-3600 be…; Ward's pipe-shell check doesn't see a p…; SECURITY: fmguard._fm_sandbo… — lesson: A…
- T-6626 [FIX M, blocked, 8 steps] Batch: Guard over-refusal: a fed python heredo…; The edit guard reads a comparison insid…; FIX: the guard calls a read-… — lesson: a pro…
- T-6707 [FIX M, blocked, 8 steps] Batch: FIX: a builder's empty worktree is remo…; The Stop hook nags about missing verifi…; FIX: a land run never retrie…
- decision 2026-11-26: [confidence: 90%] Snapshot before a one-way step: T-6118: test first, plugin/tests/test_judgment.py class T6118ProseIsNotACommand: the step 'Run rm …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_accept_shape.py, plugin/tests/test_affected_rules.py, plugin/tests/test_agent_report_cap.py, plugin/tests…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/agents/fm-builder.md, plugin/lib/fmguard.py, plugin/tests/test_guard.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
the .py exemption shipped without an extensionless-script case in the t3610 list; now in the list
## Lessons
- a new exemption widens every path that reads its extension list: probe each reviewer finding on the HEAD baseline first, and a regression shows up as lane PASS with HEAD BLOCK
- a guard check that gates on one signal (python in the command) misses a run that needs no python word (a runner, a path-run script, a folder a runner loads); gate each path to its own runner
## Files touched
- plugin/lib/fmguard.py
- plugin/tests/test_guard.py
- plugin/tests/test_guard_diff.py
- plugin/agents/fm-builder.md
- plugin/lib/sampo/hooks.py
- plugin/tests/test_state_write_inventory.py
- CHANGELOG.md
