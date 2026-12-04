## Verdict
**Approve with nits.** Fixes (1) to (5) are present and correct in `core.py` and `train.py`. No HIGH or MEDIUM findings remain.

I could not read the `f06aa7012..e5affae78` diff, so I did not inspect the second `sed -i` hunk. I had no shell in this pass, so I did not run the tests. The `scratch_*` names are consistent across `train.py`, `lanes.py`, `release.py`, `tidy.py` and `doctor.py`. `SCRATCH_ROOT` is intact in `test_run.py:799`'s `HARNESS_ENV`. Nothing unintended turned up in those files, but a `git diff` check of that hunk is still worth doing.

**Registry poisoning (`state/scratch-roots`):** I judge it not exploitable.
- `scratch_bases()` keeps a registered root only if its basename starts with `sampo-scratch-<uid>-`, `_trusted()` holds and it is not already listed.
- `_trusted()` checks lstat, a real directory, own uid and no group/other bits.
- The sweep's `inside()` then requires `base in bases`, `_trusted` on base and project folder, `not islink(tree)`, and realpath containment before and after the lock.
- The registry sits in the user's own state dir.
- Test `test_a_look_alike_of_the_fallback_name_in_the_temp_root_is_never_read` (`test_scratch_root.py:331`) covers a planted look-alike root and a forged listing.

**Your weak link (TMPDIR and `tempfile.tempdir` agreeing):** it is mitigated. `spawn()` at `test_scratch_root.py:51` passes `TMPDIR=self.base` to the child explicitly, and `setUp` patches `tempfile.tempdir` to the same path (line 40).

## Findings
## lens: adversary
- No findings. `_trusted` checks only the last path component, but the parent is the sticky temp root or the user's own dir, so I raise nothing.

## lens: edge
- LOW — `core.py` `scratch_bases()` — it rewrites the registry with "w" while `_scratch_register` appends, so a root registered in that window can be lost. That only leaks an empty private root. — Write a temp file and `os.replace`, or skip pruning. — medium

## lens: operator
- LOW — `core.py` `scratch_tree` fallback path — a persistently untrusted base makes one new fallback root, one registry line and one `scratch_fallback` event per process that creates trees. Doctor and tidy clean it up (empty roots over 600 s are rmdir'd), so it is bounded. — Reuse the cached `_SCRATCH_ELSEWHERE` across processes by reading the registry first, if the event noise matters. — low

## lens: intent, maintainer
- No findings.

## Acceptance criteria
- (a) Trees under one owned 0700 root, each holding a lock while its owner lives, unreachable by a cleanup of names directly under the temp root: **met**. Tests at `:67`, `:99`, `:128` and `:151` cover it. Not run here.
- (b) Doctor lists and `tidy --apply` removes only trees with a free lock and a dead owner, and a lost tree's event names folder, age and whether the root survived: **met in code**. `scratch_loss` returns `lost_at`, folder, `age_s` and `root_exists`, and `train.py:843-845` logs it. Tests at `:197` and `:342` cover it. Not run.

## Implicit decisions
- 600 s grace for lock-less folders.
- Fallback root is `tempfile.mkdtemp("sampo-scratch-<uid>-")`, recorded in `state/scratch-roots`.
- On a failed lock the tree moves to an unlocked temp-root dir that is never swept.
- Event kind is `scratch_fallback`, with reasons `untrusted`, `root` and `lock`.

## Not checked
- The `e5affae78` diff text, including the second `sed -i` hunk.
- The test results: I did not run `python3 plugin/tests/run.py test_scratch_root`.
- Old-layout `/tmp` trees from a pre-upgrade ship or train: only the `cargo_throwaway` code, which I read in the first pass.

Noticed: none
