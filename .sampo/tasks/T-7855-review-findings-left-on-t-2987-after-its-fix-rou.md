---
id: T-7855
type: FIX
tier: M
status: captured
priority: normal
scope: [.gitattributes]
depends_on: []
source: discovered
created: 2026-11-29T04:19:50Z
updated: 2026-11-29T23:27:04Z
asked: derived
deferred_from: T-2987
batched_in: T-8378
---
# Review findings left on T-2987 after its fix rounds
## Raw request
> The lane pilot accepted T-2987 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - adversary: MEDIUM plugin/lib/sampo/mint.py:153 A repo that tracks a symlink into its own .venv (src/shim.py -> ../.venv/lib/helperlib.py, which tar's data filter accepts because it stays inside the copy) gets _apply run on it in the unconfined parent, so the mutant write follows the link through the
> - adversary: MEDIUM plugin/lib/sampo/landlock.py:898 confine() only restricts writes through the file-access rights in _writes (landlock.py:86-90), which don't cover chmod, utime or xattr, so a confined test can chmod a file in the source's linked .venv to 0 and leave the user's venv unreadable while 
> - adversary: LOW plugin/lib/sampo/mint.py:264 Confinement applies only when a dependency dir is linked, so a repo with no .venv or node_modules runs its test command unconfined, and a test that writes to an absolute path such as ~/fm_probe writes outside the copy; this predates the diff, but the diff'
> - edge: MEDIUM plugin/lib/sampo/mint.py:265 When the source has an untracked .venv or node_modules, the confined write set is only [copy, /dev/null, cargo dir], so a suite that writes to the default temp dir (tempfile.mkdtemp, or pytest tmp_path under /tmp) gets EACCES, the unmutated copy goes red, an
> - edge: LOW plugin/lib/sampo/mint.py:174 When both .venv/bin and venv/bin exist, the loop runs over DEP_DIRS in order, so venv/bin overwrites PATH and VIRTUAL_ENV, and the project's real .venv interpreter is dropped in favour of a stale venv.
> - edge: LOW plugin/lib/sampo/mint.py:271 On a host with Landlock ABI below 3 or no Landlock (kernel below 6.2, macOS), gen raises ValueError for any repo with a dep dir present, even when its tests never touch that dir, where HEAD mints such repos today.
> - edge: LOW plugin/lib/sampo/mint.py:177 PYTHONPATH is the relative 'src:.', so a test that spawns python with cwd elsewhere resolves src against that cwd, imports the editable install (the source's own src), and runs unmutated code, so the mutant is counted as missed instead of caught.
> - edge: LOW plugin/lib/sampo/mint.py:160 _unwrap strips only the leading 'uv run ' and leaves flags, so 'uv run --no-sync python3 tests/run.py' becomes argv starting with '--no-sync', the launch fails with OSError, _verdict returns None, and the mint reports 'red or flaky at HEAD'. This is pre-existin
> - intent: MEDIUM plugin/lib/sampo/mint.py:262 The request says never run uv run, but _unwrap (mint.py:160) only strips a leading `uv run ` from the command string, so a gate that reaches uv indirectly still runs it: a Makefile test target or test script containing `uv run python3 -B tests/run.py`, or 
> - intent: LOW plugin/lib/sampo/landlock.py:898 The request names no sandbox, but a repo that links its deps now refuses to mint on any host below Landlock ABI 3 (kernels older than 6.2, or no Landlock), where the mint raises ValueError instead of running.
> - intent: LOW plugin/lib/sampo/mint.py:177 PYTHONPATH is set to the literal "src:." and replaces any inherited value, while PATH (mint.py:174) is prepended to the inherited one, so a user's own PYTHONPATH entries vanish from both mint and grading even though the request asked only to put src and root 
> - intent: LOW plugin/lib/sampo/mint.py:178 The cargo target is set only when the exact path "Cargo.toml" is in files (repo-root only), so a Rust crate in a subdirectory gets no CARGO_TARGET_DIR and each mutant rebuilds from scratch, which is the cap failure the logged steer asked to prevent.
> - intent: LOW plugin/lib/sampo/mint.py:263 The shared cargo target lives under the exam run directory and only the tmp dir is removed in the finally block, so every Rust mint leaves its full target (the steer cites 6.6 GB for volt) on disk under the exam root.
> - intent: LOW plugin/tests/test_mint.py:170 AC1 asks for one fixture with both the untracked .venv (helperlib) and an editable .pth, but the two live in separate classes, and both classes skip without Landlock, so the run can report green with those tests skipped.
> - intent: LOW plugin/lib/sampo/landlock.py:909 The _READS line is reformatted to `_READS =_A[` with the space removed, a hunk that serves no step and touches a protected-path file.
> - intent: LOW plugin/lib/sampo/mint.py:165 The _deps docstring says "_confine refuses a write through the link", but no _confine exists; the function is landlock.confine (landlock.py:898).
> - operator: MEDIUM plugin/lib/sampo/mint.py:263 For a Cargo repo, every successful mint leaves its CARGO_TARGET_DIR at <exam root>/<run>/target and never removes it, because gen's success path (lines 317-321) returns the run and only the exception path (lines 322-323) deletes the run dir, so each run 
> - operator: LOW plugin/lib/sampo/mint.py:272 On a kernel below Landlock ABI 3, minting a project whose .venv or node_modules is present now raises ValueError from gen ("links its deps from the source, which the mint runs only confined") where HEAD returned a red-at-HEAD result with no error, so a prev
> - operator: LOW CHANGELOG.md The diff changes user-visible mint behaviour (projects with installed deps now mint, a new Landlock requirement, and a persisted per-run cargo target) but touches no README, MASTER.md or CHANGELOG line, so the change is undocumented.
> - maintainer: MEDIUM plugin/tests/test_mint.py:194 The minted key.json's `confined` flag is never asserted: the mint-side tests check only env PYTHONPATH (line 195) and PATH (line 203), and the grading-side test (line 251) sets `"confined": True` by hand, so if `_scenario` drops `"confined": confined`
> - maintainer: LOW plugin/lib/sampo/mint.py:174 _deps overwrites env["PATH"] and env["VIRTUAL_ENV"] on each DEP_DIRS entry that has a bin/, so a repo with both .venv/bin and venv/bin loses .venv/bin from PATH, because the second iteration rebuilds PATH from os.environ; no test covers two dep dirs.
> - maintainer: LOW plugin/lib/sampo/mint.py:165 The _deps docstring says "_confine refuses a write through the link", but no `_confine` exists: the refusal is landlock.confine, called from gen (mint.py ~265-272) and louhi._run.
> - maintainer: LOW plugin/lib/sampo/mint.py:179 The new code hardcodes the literal "CARGO_TARGET_DIR" in mint.py 179, 265, 266, 267 and louhi.py 2916 although core.py:2246 already defines CARGO_VAR, and the confinement write-list (target, out, /dev/null, plus the cargo dir) is built twice (louhi.py 291
> - maintainer: LOW plugin/lib/sampo/landlock.py:909 The `_READS` line changed only in whitespace (`_READS =_A[...]`), an unrelated style break carried by the diff.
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
- 2026-11-29T04:19:50Z created
- 2026-11-29T23:27:04Z batched into T-8378
## Follow-ups captured
