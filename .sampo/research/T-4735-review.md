**Verdict: changes needed.** Two MEDIUM findings and three LOW. I could not run anything (read-only), so each finding is traced by reading the code.

## lens: adversary

- MEDIUM — `core.py:1913-1930` (`scratch_leftovers`), `core.py:1946-1960` (`scratch_sweep`) — The coordinator's claim is real. `scratch_root(create=False)` returns the path alone (`core.py:1844`), so the ownership and symlink checks in `_own_dir` run only when a tree is created. `scratch_leftovers` calls `os.listdir(base)`, which follows a symlinked base. `scratch_sweep` only compares the path string `dirname(dirname(tree)) != base`, so it never notices a link. The proj-folder `islink` check happens at listing time only. A sweep given an earlier `found` list does no re-check before `rmtree`. Failing input: user B creates `ln -s ~ /tmp/sampo-scratch-<A's uid>` while that name is free. User A then runs `sampo tidy --apply`. Every directory two levels below `~` (`.claude/foreman`, `projects/x`) that is older than 10 min, has no `.lock` and no pid is listed and `rmtree`d. `lock_hold` also creates `.lock` files in those folders. Fix: write `_trusted(path)` (lstat, `S_ISDIR`, `st_uid == getuid`, no group or other bits). Use it on base and on each project folder inside `scratch_leftovers` and `scratch_sweep`. Before `rmtree`, check `realpath(tree).startswith(realpath(base) + os.sep)`. Add a test: a symlinked base holding an old dir must yield `[]` from both calls. `test_a_root_that_is_a_link_is_never_followed` covers creation only. Confidence: high.
  - **Does `create=False` skip the checks?** Yes, as above.
  - **Does `/tmp`'s sticky bit stop the swap?** No. Sticky stops one user renaming or deleting another's existing entry. It does not stop creating a free name, and `sampo-scratch-<uid>` is predictable. `/tmp` is wiped on reboot (tmpfs) and aged out by cleaners, which frees the name again.

- MEDIUM — `train.py:843` — `{"at": head[0][:9], **c.scratch_loss(wt)}`. `scratch_loss` also returns `"at": int(time.time())`, which overwrites the commit prefix. The `lane_train_wt_gone` event loses the sha it carried before. The test never checks `at`. Fix: rename the loss key to `lost_at`, or put the `**` spread first. Confidence: high.

- LOW — `core.py:1869-1877` — If `lock_hold` returns None (for example ENOSPC creating the lock file), the tree has no lock and no pid. After 600 s `scratch_leftovers` lists it, and `tidy --apply` can delete a live train's tree. This is the disk-pressure case tidy exists for. Fix: if the lock is None, write a pid-bearing marker, or raise instead of continuing unlocked. This is the builder's "10-minute grace" weak link. Confidence: medium.

- LOW — `train.py:778-781` — If `worktree add` fails, `PolicyError` is raised before `olds` and the `finally` exist. The tree and its lock stay until the process exits, after which doctor lists it. Release it in that branch. Confidence: high.

- LOW — `core.py:1846-1851` — When the private fallback root is used, its trees are never swept, because `tidy` in a new process looks at the intended base. When even the fallback fails, `scratch_tree` silently falls back to an unlocked `mkdtemp` in the shared temp root. That is the original hazard, with no event or log. Neither case is tested (the builder's "untested fallback" link). Confidence: high.

## lens: edge

- **Old-layout trees:** A train or ship started before the upgrade keeps its old `/tmp` paths in its already-loaded code. Its gate subprocesses call the new `cargo_throwaway`, which still accepts `parent == tmp` and `tmp*/ship` (`core.py:2051-2058`). Old trees are neither listed nor swept. Met.
- **Live locks:** The lock is an flock held in `_SCRATCH`, and the sweep re-takes it non-blocking, so a live train, verify or ship is never swept. This also holds across pid namespaces. The only gap is the lock-less case in the LOW finding above.
- **The `sed -i` rename:** The diff shows only three one-line `lanes.py` call-site swaps plus one `release.py` and one `HARNESS_ENV` edit. No stray env-var rename remains. Nothing unintended.

## Acceptance criteria

1. **One owned 0700 root with locks:** met for creation. The sweep side is not met (see the symlink finding).
2. **Doctor and tidy touch only free-lock, dead-owner trees; the loss event names folder, age and root survival:** met for those fields, but the `at` collision is a defect.

## Implicit decisions

- The root name is `sampo-scratch-<uid>` under the temp root, with one folder per project (`name-sha1[:6]`).
- Grace is 600 s for a tree with no lock.
- An unusable root falls back to a private `mkdtemp`, or to an unlocked tree in the temp root.
- A tree whose lock is free but whose pid is alive is never swept.

## Not checked

- Execution, since I had no shell: I did not run the tests or build the symlink reproducer.
- The `docs/map` text.
- Every call site of `scratch_release`.

**Fixes needed:** the symlink and ownership re-check, the `at` key collision, the lock-less tree path, and the early-raise leak.

Noticed: the fallback private root is never swept (`core.py:1848`); worth a task if kept.
