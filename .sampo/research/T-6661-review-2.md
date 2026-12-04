**Verdict:** changes needed. One HIGH: the lane-tree trust root is wider than lane homes.

## lens: adversary
- HIGH — plugin/lib/fmguard.py:5609-5626 — `_lane_lib` trusts any git worktree of this repo (common-dir equality), not only lane homes. `index(own/sampo)` (:5702-5705) then judges python's run folder by its own writer index, and the shadow check is skipped (:5717). Scenario: `git worktree add /tmp/wt HEAD`, remove a writer name from /tmp/wt/plugin/lib/sampo, then `cd /tmp/wt/plugin/lib && python3 -c 'from sampo.core import <writer>…'` is judged by the edited index and allowed. Before the change this was refused. Exploitability depends on the agent being able to edit that scratch worktree, which I did not verify. Fix: accept only lane homes, as core.cargo_throwaway does. Confidence: medium. Siblings: fmguard.py:5702, :5717; test_guard_writer_index.py:475-476, :482-493 (the test pins the widening).
- LOW — plugin/tests/test_train_scratch.py:373-375 — the test makes a fixed-name folder under gettempdir and rmtrees it at cleanup whatever was already there, so a user's real /tmp/tmpl6661 is deleted. Fix: use a unique mkdtemp parent. Siblings: none found (grepped `addCleanup(shutil.rmtree`).

Cleared: the fallback gate (:3380-3384) only sets the message flag, and `found += sysf` is unchanged, so no bypass. cargo_throwaway feeds only cargo_folder, not a guard input. The test_guard.py cleanups act on temp paths the test owns.

## lens: edge
- LOW — plugin/lib/fmguard.py:5618 — git timeout is 10 s, over the 5 s hook budget. A slow git fails closed, but the hook may be killed first. Fix: timeout under 4 s. Siblings: none found.
- LOW — plugin/lib/fmguard.py:7482-7485 — `"run folder" in why` returns early for every run-folder refusal, so "holds a sampo" and "can't be listed" lose the Edit/Write note. Fix: match "run folder is unknown", as _hint does. Siblings: none found.
- LOW — plugin/lib/sampo/core.py:3159-3201 — the shape check accepts any user folder named prefix plus 8 of [a-z0-9_] (e.g. tmpabcd1234/ship). Nothing checks the lane home, so T-4776 is only partly met. Fix: also require the lane-home location. Siblings: core.py:3194-3201.

**Acceptance criteria:** T-4776 partly met (above). T-5434 is in the code but not run. T-3835 has no hunk in this diff.

**Implicit decisions:** trust is common-dir equality; 10 s git timeout; the 8-character suffix stands for "made by Sampo"; the early return covers every run-folder refusal.

**Not checked:** tests not run; whether the Ward allows edits to a scratch worktree; the T-3553 hint loop; check_bash beyond the hunks.

**Noticed:** T-3835 (re-pointed link) is in the criteria with no code in this diff. cargo_throwaway should be lane-home based. The 10 s git timeout versus the 5 s hook budget.
