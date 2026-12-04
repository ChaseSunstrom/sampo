Review of T-7134 (branch worktree-agent-a1546889fdc4ba809, commit 7414bdec90) against foreman/build. Verdict: changes needed.

## lens: intent
What I tried: mapped each clause of the request (clean stays, conflict defers, def defers, git error defers, batch order kept) to the diff; the behaviour matches, the measurement does not.
- MEDIUM — train.py:4449-4537 — the requested measurement (lanes per train, 123 of 233 before) is absent and the builder's NUMBERS line says "none", so the benefit is unproven. Fix: a read-only probe over the current unlanded lanes that share a file: how many the old split defers and the new one keeps (pairwise merge-tree), recorded as NUMBERS before/after.

## lens: performance
What I tried: counted git subprocesses per lane per land pass in _overlap_split, _fold, _merge_status.
- MEDIUM — train.py:4488 — a clean fold runs merge-tree twice: once in _merge_status for the status, again in _fold for the tree. Fix: one merge-tree call returns both the status and the tree (reuse it in _fold), plus a NUMBERS line with the split's seconds on a ten-lane batch before and after.

## lens: tests
What I tried: read the OverlapSplit helper and each test body.
- MEDIUM — test_train.py:3009 — the split helper stubs _fold, _merge_status and _lane_head, so no test runs _overlap_split on a real repo; criterion 1 is checked only against stubs. Fix: one real-git test, two lanes editing different hunks of one shared file that merge clean, expecting both kept; and one with a real conflict, expecting the second deferred.
- NIT — test_train.py:3090 — the docstring names _lane_tip; the function is _lane_head.

## lens: adversary
What I tried: the subprocess threat model (argument injection through lane paths and shas, shell use, timeouts) and every destructive sink the diff reaches.
- LOW — train.py:4495 — commit-tree lacks --no-gpg-sign; with commit.gpgsign set it may wait on a key until the 60 s timeout, return None, and defer every file overlap after it. Fix: pass --no-gpg-sign as cli.py:3871, cli.py:3901 and cli.py:4140 do.

## lens: edge
What I tried: detached lane folders, union-only conflicts, an unreadable lane.
- LOW — train.py:4528 — the split tests the lane folder's HEAD (_lane_head), but the train merges the branch ref (tip(b), train.py:5216 and 5648); on a moved or detached folder the clean verdict covers a commit the train does not merge. Fix: pass the branch tip the train merges into _overlap_split.
- LOW — train.py:4485 — _fold returns run unchanged for a union fold, so a kept union lane is missing from the running tip. Fix: fold union lanes too (merge with the train's union resolution), or say in the docstring why the pairwise check covers it.
