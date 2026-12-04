**Verdict: changes needed.** Two MEDIUM findings (a data-loss path in the resume branch and a fail-open return that lets ANDON.md land). Only the code was read, and no tests were run.

## lens: intent
- LOW — ANDON.md (deleted) — The T-5241 note is deleted with the false T-6168 note, which the request did not mention. Fix: keep T-5241 in a separate change or say so in the commit. Confidence: high. Siblings: none.
- LOW — tests/test_lane_train.py (AndonNeverLands) — The AC3 check `git ls-files` reads the index, not trunk. Fix: check `git ls-tree HEAD ANDON.md`. Confidence: high. Siblings: none.
- LOW — big.py:1461, 1476, 1484 — These serve no named step or AC, and no test covers big close. Fix: add a test or drop the hunks. Confidence: high. Siblings: none.

## lens: adversary
Destructive sinks: pilotsig.py:260 and 263 and release.py:2204 are cleared, and the diff does not change them. lanes.py:7401 is cleared, except through big.py:1484 below.
- MEDIUM — big.py:1484 — On the resume path (MERGE_HEAD set, dirty check skipped), `andon_as(_main(p), "HEAD")` runs `git checkout HEAD -- ANDON.md`. If trunk tracks ANDON.md, uncommitted edits in the main checkout are overwritten. Repro: track ANDON.md, leave MERGE_HEAD set, edit ANDON.md, run `sampo big close`. Fix: run it only after a `_dirty` check, or only when ANDON.md is a clash. Confidence: plausible. Siblings: lanes.py:7543, lanes.py:7555, train.py:992-1025 when ref is trunk.

## lens: edge
- MEDIUM — lanes.py:7555; train.py:992, 997, 1025; big.py:1484 — `andon_dropped` returns False on git refusal and no caller checks it, so the lane's ANDON.md lands. Repro: a lane runs `git add -f ANDON.md/` (a tracked directory), then `git rm` without -r exits 128 and the tree lands. Fix: check the return and refuse or abort, and use `git rm -r` for trees. Confidence: plausible. Siblings: the four call sites listed.
- LOW — lanes.py:7534 — `andon_settled(main)` has no `msg`, so the ANDON-only conflict commit gets MERGE_MSG rather than `Merge {b.id}: {b.title}`. Fix: pass `msg=`. Confidence: high. Siblings: none found in the diff (not re-grepped).
- LOW — core.py:7437-7438 — `open(..., "a")` and `os.makedirs` have no try, and they run after `git worktree add` (lanes.py:1010). A read-only exclude leaves a half-made lane, and a retry fails on the existing path. Fix: wrap it, or write the exclude before the worktree add. Confidence: plausible. Siblings: core.py:7412 (write_plan_skeleton).
- LOW — core.py:7416-7437 — The read-then-append has no lock, so concurrent `lane new` calls can write duplicate `/ANDON.md` lines. Fix: take a lock or dedupe on write. Confidence: plausible. Siblings: core.py:7412, lanes.py:1010.
- LOW — lanes.py:7555 — `andon_dropped` amends HEAD after the pm lock is released (held 7531-7534), so a concurrent merge's commit can be rewritten. Fix: amend inside the lock. Confidence: plausible. Siblings: train.py:992, 1025 (check lock scope).

## lens: performance
- No findings. The change adds one `git diff --quiet` per merge and one `git rev-parse` per lane new. The brief's NUMBERS line is empty and no measurement was recorded.

## Acceptance criteria
- AC1 (exclude keeps both, once; lane new writes; `-k Andon`): met by code (core.py:7416-7437, lanes.py:1010). Tests not run.
- AC2 (merges never carry ANDON.md): met for the lane and train paths by code. Not met where `andon_dropped` fails (MEDIUM above). big._merge is untested.
- AC3 (trunk tracks no ANDON.md): not verifiable from the diff. The deletion is present, but the command checks the index. Run `git ls-tree HEAD ANDON.md` on trunk.

## Implicit decisions
- `/ANDON.md` is excluded in every repo that gets a lane, including a user's own untracked ANDON.md.
- Amends use `--no-verify`.
- The deletion ships in the same change as the fix.
- The ANDON-only conflict commit uses git's default message.

## Not checked
- Tests were not run. The full test diff was not read in detail.
- `_union_map`, `_unionable`, `_kill_group` and release.py were not read beyond the snippets.
- The builder's own lens pass is missing, so it is a gap.
- No screenshots (no design lens).
- Concurrency and resume behaviour were reasoned from code, not run.

**Noticed:** the deleted ANDON.md note (T-5241) may need its own task to keep the real check.
