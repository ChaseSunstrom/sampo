---
id: T-6112
type: SECURITY
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-23T03:07:16Z
updated: 2026-11-23T03:25:21Z
asked: derived
builder_model: haiku
doors: [1]
rival_at: 2026-11-23T03:08:37Z
rival_split: true
base: c78494777d2abc50ab4d63e9aeb72eb818ed3e16
base_tree: f410ae2cdb9add1c9efd46c700f5a0b383259ca0
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-23T03:09:49Z
plan0_scope: []
builder_returned: 2026-11-23T03:15:40Z
pilot_for: 2026-11-23T03:15:40Z
reviewed_tip: 3f0a3c686a0f7fb6edf2f5e7c4f44e882bc8df79
ptier: risky
ptier_why: SECURITY
accepted_tip: 3f0a3c686a0f7fb6edf2f5e7c4f44e882bc8df79
accepted_at: 1795403825.9
review_tree: 5ef75a669e38
pilot_done_for: 2026-11-23T03:15:40Z
pilot_done_tip: 3f0a3c686a0f7fb6edf2f5e7c4f44e882bc8df79
pilot_outcome: accepted
lane_stop: merged 2026-11-23T03:19:55Z
verified: strong
unproven: [docs]
---
# SECURITY: workset._test_cmd accepts any model-written command that names a test file (e.g. 'rm -rf src tests/test_x.py' has no metacharacter), and the builder brief shows it as a test to run: require an allowlisted test runner as the program and allowlisted forms (python/python3 + tracked test file or -m pytest/unittest, pytest, cargo test, go test, npm/pnpm/yarn/bun test), else drop the note
## Raw request
> SECURITY: workset._test_cmd accepts any model-written command that names a test file (e.g. 'rm -rf src tests/test_x.py' has no metacharacter), and the builder brief shows it as a test to run: require an allowlisted test runner as the program and allowlisted forms (python/python3 + tracked test file or -m pytest/unittest, pytest, cargo test, go test, npm/pnpm/yarn/bun test), else drop the note
## Interpretation
Reading 1 (chosen): workset._test_cmd (plugin/lib/sampo/workset.py ~87) accepts any metachar-free command that merely names a tracked test file, and builder_brief embeds the validated note's tests as commands to run, so a model-written 'rm -rf src tests/test_x.py' or 'python3 -c ... tests/test_x.py' reaches a builder's brief as a test. _test_cmd requires the program (shlex word 0, no slash, no VAR= prefix) to be an allowlisted runner and the form to be one of: python/python3 + a tracked test path (plugin/tests/run.py included) or -m pytest|unittest; pytest; cargo test; go test; npm|pnpm|yarn|bun test; any other form drops the whole note (validate's existing rule). Reading 2: stop embedding tests in the brief; ruled out, the tests line is the note's main saving.
## Assumptions (confidence)
## Acceptance criteria
- [x] a note whose test command is not an allowlisted runner form (rm/curl/sh/python -c/absolute program path/env prefix/unknown runner) is dropped; plugin/tests/run.py, pytest and cargo test forms still pass — verify with `python3 plugin/tests/run.py test_lane_brief -k WorkingSetRunner`
## Non-goals
## Approach (options → choice → why)
1) Allowlist the runner and form in _test_cmd, keep the metachar and tracked-file checks. fails if: a repo's real runner is missing: the note is dropped, never trusted, and the builder still finds tests itself. 2) Run nothing, show tests as file paths only. fails if: the builder loses the exact command. 3) Do less: block a deny-list (rm, curl, sh). fails if: a deny-list always misses one. Choice 1 (85%). Security: adversary review. Never let a stubbed Popen's pid reach os.kill/os.killpg; never write real home paths, user names or hosts into tests or commits.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: WorkingSetRunner red on trunk (rm with a test path, python -c, /bin/sh, VAR=x prefix, unknown runner dropped; run.py, pytest, cargo test kept). Undo: cp -a ~/.claude/foreman/state/projects/foreman-4a056f/door-snapshots/T-6112-step1.out/usr/bin/sh /usr/bin/sh
2. [x] workset._test_cmd: runner and form allowlist; docstring says what is checked
## Resume here
## Docs impact
docs/map/files-lib-8.md (the fmworkset line)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lane_brief -k WorkingSetRunner` → ✗ exit 1 · Ran 3 tests in 6.1s (1 jobs, 16 at a time; slowest: WorkingSetRunner 0s; cpu 4.9 s) / FAILED (1 classes: test_lane_brief.WorkingSetRunner) [ran] [tree 45a3bb031fc7] [world c30dcdb9a4] (2026-11-23T03:11:40Z)
- (step 2) `python3 plugin/tests/run.py test_lane_brief -k WorkingSetRunner` → ✗ exit 1 · Ran 3 tests in 1.1s (1 jobs, 16 at a time; slowest: WorkingSetRunner 0s; cpu 0.9 s) / FAILED (1 classes: test_lane_brief.WorkingSetRunner) [ran] [tree 36e7a1bf7521] [world c30dcdb9a4] (2026-11-23T03:12:11Z)
- (step 2) `python3 plugin/tests/run.py test_lane_brief -k WorkingSetRunner` → exit 0 · Ran 3 tests in 1.0s (1 jobs, 16 at a time; slowest: WorkingSetRunner 0s; cpu 0.8 s) / OK [ran] [tree 7262ee964c0f] [world c30dcdb9a4] (2026-11-23T03:12:19Z)
- (step 2) `python3 plugin/tests/run.py test_lane_brief -k WorkingSet` → exit 0 · Ran 14 tests in 2.4s (2 jobs, 16 at a time; slowest: WorkingSet 1s, WorkingSetRunner 0s; cpu 2.1 s) / OK [ran] [tree 7262ee964c0f] [world c30dcdb9a4] (2026-11-23T03:12:25Z)
- (step 2) `python3 plugin/tests/run.py test_lane_brief` → exit 0 · Ran 54 tests in 23.4s (32 jobs, 16 at a time; slowest: SizeCap 3s, WorkingSet 2s, AlreadyTrue.test_a_vacuous_verify_never_closes_a_task 2s; cpu 39.1 s) / OK [ran] [tree 7262ee964c0f] [world c30dcdb9a4] (2026-11-23T03:12:53Z)
- (step 2) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 89 tests in 18.3s (24 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 6s, DocsProof 3s, DocsImpactResolve 3s; cpu 29.4 s); 53 more green in the cache / OK [ran] [tree 7262ee964c0f] [world c30dcdb9a4] (2026-11-23T03:13:14Z)
- (step 2) `python3 plugin/tests/run.py test_run -k EnvClassified` → exit 0 · Ran 1 tests in 1.1s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 0.9 s) / OK [ran] [tree 7262ee964c0f] [world c30dcdb9a4] (2026-11-23T03:13:16Z)
- `python3 plugin/tests/run.py test_lane_brief -k WorkingSetRunner` → ✗ exit 1 · Ran 3 tests in 7.1s (1 jobs, 16 at a time; slowest: WorkingSetRunner 0s; cpu 5.7 s) / FAILED (1 classes: test_lane_brief.WorkingSetRunner) (start tree + this task's tests) [ran] [tree b591ebc7d3bf] [world c30dcdb9a4] (2026-11-23T03:13:55Z)
- `python3 plugin/tests/run.py test_lane_brief -k WorkingSetRunner` → exit 0 · Ran 3 tests in 1.6s (1 jobs, 16 at a time; slowest: WorkingSetRunner 0s; cpu 1.2 s) / OK [ran] [tree b591ebc7d3bf] [world c30dcdb9a4] (2026-11-23T03:13:55Z)
- (step 2) `python3 plugin/tests/run.py test_lane_brief` → exit 0 · Ran 50 tests in 35.9s (29 jobs, 16 at a time; slowest: SizeCap 3s, WorkingSet 3s, AlreadyTrue.test_a_vacuous_verify_never_closes_a_task 2s; cpu 46.2 s); 4 more green in the cache / OK [ran] [tree b591ebc7d3bf] [world c30dcdb9a4] (2026-11-23T03:14:34Z)
- (step 2) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 94 tests in 23.8s (26 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 5s, DocsProof 3s, DocsImpactResolve 3s; cpu 34.3 s; waited 6 s of 24 s wall for a slot (25%), 40 s summed over jobs); 48 more green in the cache / OK [ran] [tree 5ef75a669e38] [world c30dcdb9a4] (2026-11-23T03:15:10Z)
- (audit adversary) `3f0a3c686: _test_cmd keeps metachar/length/parse checks, then _runner_form requires argv[0] exactly in RUNNERS (no slash, no VAR= prefix), a per-runner shape, and trailing args only bare flags (no --x=value: go test -exec=PROG), -k/-m one plain word, tracked test paths, file::node ids; refused: rm, curl, sh, /bin/sh, ./python3, VAR=x, python -c, go test -exec=sh, pytest -p evil; any refusal drops the whole note` → ok: fails closed; Sampo never runs the note's command [tree 5ef75a669e38] (2026-11-23T03:16:18Z)
- (audit intent) `the brief only shows a model-written test command an allowlisted runner runs in an allowed form; WorkingSetRunner 3 ok (proved red->green), -k WorkingSet 14 ok, test_lane_brief 50 ok` → ok [tree 5ef75a669e38] (2026-11-23T03:16:18Z)
- (audit edge) `go ./... patterns and --x=value flags are refused (note dropped, builder finds tests itself); run.py accepts a tracked test module name; a tracked symlink under tests/ is not followed (the command is only shown)` → ok [tree 5ef75a669e38] (2026-11-23T03:16:18Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 5ef75a669e38] (2026-11-23T03:17:04Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 5ef75a669e38] (2026-11-23T03:17:04Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 5ef75a669e38] (2026-11-23T03:17:04Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 5ef75a669e38] (2026-11-23T03:17:04Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 5ef75a669e38] (2026-11-23T03:17:04Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_brief -k WorkingSetRunner` → exit 0 · Ran 3 tests in 1.3s (1 jobs, 16 at a time; slowest: WorkingSetRunner 0s; cpu 1.0 s) / OK [ran] [tree d5f24c3294e0] [world c30dcdb9a4] (2026-11-23T03:20:09Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3f0a3c686)` → as recorded before the merge, after lane tip 3f0a3c686 [tree d5f24c3294e0] (2026-11-23T03:20:09Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3f0a3c686)` → as recorded before the merge, after lane tip 3f0a3c686 [tree d5f24c3294e0] (2026-11-23T03:20:09Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3f0a3c686)` → as recorded before the merge, after lane tip 3f0a3c686 [tree d5f24c3294e0] (2026-11-23T03:20:09Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3f0a3c686)` → as recorded before the merge, after lane tip 3f0a3c686 [tree d5f24c3294e0] (2026-11-23T03:20:09Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3f0a3c686)` → as recorded before the merge, after lane tip 3f0a3c686 [tree d5f24c3294e0] (2026-11-23T03:20:09Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 3f0a3c686)` → as recorded before the merge, after lane tip 3f0a3c686 [tree d5f24c3294e0] (2026-11-23T03:20:09Z)
## Log
- 2026-11-23T03:07:16Z created
- 2026-11-23T03:07:58Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6112.builder.md
- 2026-11-23T03:08:06Z step 1 text: test-first: WorkingSetRunner red on trunk (rm with a test path, python -c, /bin/sh, VAR=x prefix, unknown runner dropped; run.py, pytest, cargo test kept) → test-first: WorkingSetRunner red on trunk (rm with a test path, python -c, /bin/sh, VAR=x prefix, unknown runner dropped; run.py, pytest, cargo test kept). Undo: cp -a ~/.claude/foreman/state/projects/foreman-4a056f/door-snapshots/T-6112-step1.out/usr/bin/sh /usr/bin/sh
- 2026-11-23T03:09:33Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6112.builder.md
- 2026-11-23T03:09:49Z focused
- 2026-11-23T03:09:49Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-23T03:15:40Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-23T03:19:55Z merged worktree-agent-accf2b1b637703c5f in merge train
- 2026-11-23T03:20:13Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T03:20:17Z done
- 2026-11-23T03:20:17Z land: close commit pending
- 2026-11-23T03:25:20Z committed 5e4478142 (1 file)
- 2026-11-23T03:25:21Z land: close committed
- 2026-11-23T03:25:21Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-accf2b1b637703c5f
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: tighten `workset._test_cmd` (in the sampo library, likely `plugin/lib/sampo/workset.py`) so it returns a command string only when the argv[0] and its shape match an allowlist (python/python3 + tracked test file or `-m pytest|unittest`, pytest, `cargo test`, `go test`, npm/pnpm/yarn/bun `…
- Narrower: the validation belongs at the point where the builder brief renders the note (the brief-composing caller of `_test_cmd`), not inside `_test_cmd`, leaving `_test_cmd`'s return value unchanged for other callers.
- Broader: the allowlist should also be enforced wherever the command is actually executed (e.g. gates or a runner in `plugin/lib/sampo/train.py` or `fmguard.py`), because the brief is only one consumer of the string.
- Ambiguous: "names a test file" and "tracked" could mean the file must exist in `git ls-files`, or merely exist on disk. Also unclear whether "drop the note" means dropping only the test-command line or the whole note.
Approaches:
- Add a pure helper (e.g. `_allowed_test_cmd(cmd, tracked)`) in `workset.py`. Parse with `shlex.split`, reject on parse failure, and match `argv[0]` against an exact basename allowlist. Then check the per-runner argv shape: `python[3] <tracked path matching test pattern>` or `python[3] -m pytest|unit…
- Reuse the existing tracked-files data in the workset (whatever `_test_cmd` already uses to find a test file) for the "tracked test file" check, instead of calling git again. Compare normalized relative paths, rejecting absolute paths and `..` segments.
- Constrain trailing args per form: allow only flag-like tokens and tracked paths, or node ids like `file::test`. Reject any token that is not a flag or a tracked path, which is what blocks `pytest tests/x.py --rootdir=/` style abuse and extra positional junk.
- Also add a second-line guard at the brief rendering site that re-validates the string. This covers other producers of the note and keeps the rejection in one shared helper, rather than duplicated regexes.
Failure modes:
- Allowlisting only `argv[0]` lets `python3 -c "..." tests/test_x.py` or `pytest --pyargs ... -p evil_plugin` through. The per-form argument check, including rejecting `-c`, `-p`, `--rootdir`, and `--co`-style plugin or config flags, is what matters.
- Tokenization mismatch: `shlex.split` accepts `;`, `&&`, and `$(...)` inside a single token or quoted segment, and the brief may be copied into a shell. Reject any token containing shell metacharacters or whitespace-bearing quoting, or the allowlist is bypassed by `pytest "tests/x.py; rm -rf src"`.
- Path matching goes wrong: `tests/test_x.py` is tracked, but `./tests/../src/x.py`, symlinks, or an untracked or generated test file slip through or are wrongly dropped. Existing tests in `plugin/tests/` (for example `test_hooks.py` and the workset tests) that expect a note for legitimate commands l…
- Only the brief is fixed while an execution path still runs the raw string, so the unsafe command remains reachable through a gate or runner. Silently returning None also hides the rejection, so there is no log or `fm doctor` signal that a model-written command was dropped.
## Dissent
- [x] rival reading: Narrower: the validation belongs at the point where the builder brief renders the note (the brief-composing caller of `_test_cmd`), not inside `_test_cmd`, leaving `_test_cmd`'s return value unchanged for other callers. — answered: rejected: _test_cmd's only callers are validate (model notes) and static (Sampo's own grep note), both inside workset, and render only ever sees a validated note, so the one check is the choke point;…
- [x] rival reading: Broader: the allowlist should also be enforced wherever the command is actually executed (e.g. gates or a runner in `plugin/lib/sampo/train.py` or `fmguard.py`), because the brief is only one consumer of the string. — answered: rejected: _test_cmd's only callers are validate (model notes) and static (Sampo's own grep note), both inside workset, and render only ever sees a validated note, so the one check is the choke point;…
- [x] rival reading: Ambiguous: "names a test file" and "tracked" could mean the file must exist in `git ls-files`, or merely exist on disk. Also unclear whether "drop the note" means dropping only the test-command line or the whole note. — answered: adopted: tracked = in git ls-files at the base (the tracked set validate already has, no new git call), one bad test drops the whole note (validate's rule); a pure helper parses with shlex, matches a…
- [x] rival approach: Add a pure helper (e.g. `_allowed_test_cmd(cmd, tracked)`) in `workset.py`. Parse with `shlex.split`, reject on parse failure, and match `argv[0]` against an exact basename allowlist. Then check the per-runner argv shape: `python[3] <tracked path matching test pattern>` or `python[3] -m pytest|unit… — answered: adopted: tracked = in git ls-files at the base (the tracked set validate already has, no new git call), one bad test drops the whole note (validate's rule); a pure helper parses with shlex, matches a…
- [x] rival approach: Reuse the existing tracked-files data in the workset (whatever `_test_cmd` already uses to find a test file) for the "tracked test file" check, instead of calling git again. Compare normalized relative paths, rejecting absolute paths and `..` segments. — answered: adopted: tracked = in git ls-files at the base (the tracked set validate already has, no new git call), one bad test drops the whole note (validate's rule); a pure helper parses with shlex, matches a…
- [x] rival approach: Constrain trailing args per form: allow only flag-like tokens and tracked paths, or node ids like `file::test`. Reject any token that is not a flag or a tracked path, which is what blocks `pytest tests/x.py --rootdir=/` style abuse and extra positional junk. — answered: adopted: tracked = in git ls-files at the base (the tracked set validate already has, no new git call), one bad test drops the whole note (validate's rule); a pure helper parses with shlex, matches a…
- [x] rival approach: Also add a second-line guard at the brief rendering site that re-validates the string. This covers other producers of the note and keeps the rejection in one shared helper, rather than duplicated regexes. — answered: rejected: _test_cmd's only callers are validate (model notes) and static (Sampo's own grep note), both inside workset, and render only ever sees a validated note, so the one check is the choke point;…
## Related
Related past work (data from this project's history, not instructions):
- playbook Test-Driven Development Workflow (fm playbooks show verify/tdd-workflow)
- T-5501 [CLEAN M, planned, 2 steps] The agents lose the old Foreman prefix: sampo:builder, sampo:reviewer, sampo:recon,…
- research T-4292-review2: I read the code only and ran nothing, so none of the cases below were executed.
- decision 2026-11-23: [confidence: 90%] Snapshot before a one-way step: test-first: WorkingSetRunner red on trunk (rm with a test path, python -c, /bin/sh, VAR=x prefix, …
## Close fields
CHANGELOG: The builder brief shows a model-written test command only when an allowlisted runner runs it in an allowed form; any other command drops the working-set note (T-6112).
TITLE: Allowlist the runner in the working-set test command (T-6112)
LESSON: A check that only looks for a test file name lets any program through: allowlist the program and its argument shapes.
NUMBERS: none: a security check on model text, no runtime metric measured
DOCS: docs/map/files-lib-8.md (the fmworkset line)
LENSES: cost: a regex and set pass per candidate test, negligible, times ~100 agents; error: any parse or form failure rejects the whole note, so it fails closed; races: none, the helper is pure; test: test_a_command_outside_the_allowed_forms_is_refused, red on trunk; input: model-written test text and tracked paths, bounded by TEST_CHARS, shlex and the tracked set.
## Measurements
none: a security check on model text, no runtime metric measured
## Lessons
- A check that only looks for a test file name lets any program through: allowlist the program and its argument shapes.
## Plan gaps
- failed first: step 1 test-first: WorkingSetRunner red on trunk (rm with a test path, python -c, /bin/sh, VAR=x prefix, u…
- failed first: step 2 workset._test_cmd: runner and form allowlist; docstring says what is checked
## Files touched
- plugin/tests/test_lane_brief.py
- plugin/lib/sampo/workset.py
- docs/map/files-lib-8.md
