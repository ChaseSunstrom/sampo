**Verdict:** approve with nits. No HIGH or CRITICAL findings. The change does what the brief asks for the same-sha case. The one-side-unreadable stop is a question for the author.

## lens: intent
- LOW — plugin/lib/sampo/lanepilot.py:443-445 — one-side unreadable still stops the review (`_moved` returns True). Matches the brief's rule, but the stated intent reads wider. Fix: confirm with the author; no code change if intended. Confidence medium. siblings: none found (not grepped).
- LOW — plugin/tests/test_lanepilot.py:85 — the `_PROBE_FAILED` reset is unrelated to T-6186/T-6326 and absent from CHANGELOG.md:9. Fix: split it out or name it. Confidence high. siblings: none.

## lens: adversary
- No findings. Destructive sinks: the kill path (`pilotsig._kill_group` 282-287, 307/310) is cleared. `killsafe.safe` requires `type(pid) is int and pid > 1` (killsafe.py:23-25), and `killpg` also needs `_ours` (80-86). A Mock pid of 0, 1 or -1 never reaches killpg. louhi.py:3120/3357, migrate.py:411 and movemod.py:252 are outside this diff. lanepilot.py:2159, 2723, 2728, 2745 were not re-read this pass. The new `diff-tree` takes hex ids from `write-tree`, so no argument injection.

## lens: edge
- LOW — lanepilot.py:432 — the comment says "git busy on the lane's index", but `worktree_id` hashes a temp index (core.py:903-932), so `index.lock` cannot block it. The retry is immediate, and a hung git doubles the wait (core.py:919-931). Fix: correct the comment and add a delay or drop the retry. Confidence medium. siblings: none.
- LOW — lanepilot.py:35-36 — an empty tip (`_lane_tip` returning "" on a transient git failure) counts as a move and stops the review, the same class the brief says must not stop it. Fix: treat "" as unreadable and retry it. Confidence medium. siblings: none.
- LOW — lanepilot.py:460-462 — without `-z`, diff-tree C-quotes non-ASCII names, so the "changed:" list shows octal escapes. Fix: add `-z` and split on NUL. Confidence high. siblings: none.

## lens: operator
- No findings. The retry's doubled hashing per `_state` call is noted under edge.

## lens: maintainer
- LOW — lanepilot.py:460 — raw `subprocess.run` bypasses `_g` (lanepilot.py:1028), which applies the lane driver emptying to every pilot git call. Fix: `_g(lane, "diff-tree", "-r", "--name-only", before[1], now[1], proc=True)`. Confidence high. siblings: not grepped.
- LOW — plugin/tests/test_lanepilot.py:3441 — `-k SameSha` does not select `MovedCompare`, so no pilot-level test shows a same-tip, both-unreadable read continuing the review. Fix: rename the class to SameSha or add a pilot-level case. Confidence high. siblings: none.

## Acceptance criteria
- T-6186 wording: met by code (lanepilot.py:50-52). Not run.
- Moved tip names both shas: met (lanepilot.py:47-48).
- T-6326 same-tip both-unreadable continues: met (lanepilot.py:37-38). Not observable through `-k SameSha` alone.
- One-side unreadable does not stop: not met as written (lanepilot.py:443-445), deliberately.

## Implicit decisions
- One-side unreadable is a move; one immediate retry with no delay; at most 5 names listed; a 10 s `diff-tree` timeout; 12-char shas; the "nothing accepted, rerun the pilot" suffix.

## Not checked
- Tests not run (per brief). lanepilot.py:2159, 2723, 2728, 2745 not re-read this pass.

**Noticed:**
- Pre-existing: a same-tip both-unreadable pass records an ok audit with tree "" (lanepilot.py:2446; core.py:5761, 5800), so an edit hidden by a persistently unreadable id goes unseen.
- The "11 of 25 refusals" figure in lanepilot.py:43-45 cannot be verified and will go stale.
