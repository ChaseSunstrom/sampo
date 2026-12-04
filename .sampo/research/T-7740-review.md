**Verdict:** changes needed. Two MEDIUM edge findings: a busy lock can leave the stamp in place, and a dropped exception count can re-pay the same tip every sweep.

## lens: intent
- LOW — plugin/lib/sampo/train.py:4441 — `_review_ask` calls `pilotsig.exception_tries(m, sha)` without `code`, so a land's bound still counts exceptions from old pilot code, while the sweep and `_settle` reset per code. — pass `code=lanepilot._code_digest()` — medium — siblings: none found (grepped `exception_tries`; only train.py:4441 is outside lanepilot/pilotsig)

## lens: adversary
- No findings. Destructive sinks cleared:
  - lanepilot.py:2169 (`_retry`): the tid must match `T-\d+`, the path must not be a symlink, and its dirname must realpath to the stamp folder.
  - lanepilot.py:2191 (`_unstamp`): the same guards, plus `held == [tip]`.
  - lanepilot.py:2772, 2777, 2794 (`_kill_group`): killsafe.py:83 returns False before `os.killpg` unless the pid is a plain int above 1 that this process started, so Mock, None, 0, 1 and -1 send nothing.
  - The test-path sinks (louhi, migrate, models, movemod) are pre-existing and outside the diff.

## lens: edge
- MEDIUM — plugin/lib/sampo/lanepilot.py:2191 (`_unstamp`; brief mutate follows) — the aside file is removed before a `_busy` mutate that is suppressed on LockTimeout. Under contention the brief keeps `pilot_tip` and `changes_asked: lane-pilot`, while the stamp is gone, so the lane is stranded. The comment "a busy lock leaves the brief as it was" is false. — mutate first, or remove the file only after the mutate succeeds — medium — siblings: lanepilot.py:2485, 2505 (the `_unstamp` callers share the order)
- MEDIUM — plugin/lib/sampo/lanepilot.py:~2128-2138 (`_note_exception`) with the caller at `_sweep` ~2826-2830 — `cli.mutate` runs without `_busy`, and the caller suppresses Exception. Under a busy lock the count is lost and the same tip is re-paid every sweep. — wrap in `_busy` or log the failure into a row — medium — siblings: `_record_outcome` (lanepilot.py ~2820-2830, same suppress pattern, pre-existing)
- LOW — plugin/lib/sampo/lanepilot.py:~2808-2830 (`_sweep`) — `at` is keyed by tid only, so a tid re-queued at a new tip within one sweep has both rows counted at the last tip. — key `at` by (tid, tip) — medium — siblings: none found

**Acceptance criteria**
- No-verdict or moved-tip re-review leaves no stamp, and a red one still stamps: not verifiable from the code. The code paths read correctly (`_hand_back` for red, `_unstamp` otherwise), but `test_lanepilot_fix` was not run.
- Sweep counts exceptions per tip, with cooldown and try-limit skips in `_awaiting`: not verifiable. The code reads correctly, but `-k SweepExceptionBound` was not run.

**Implicit decisions**
- `pilot_changes` and the reason name only the red lenses (lanepilot.py:2291, 2501-2503).
- Cooldown 45 min and 3 tries (train.py:4410-4411).
- A stamp ahead of the clock counts as no wait.
- `--retry` clears the count.
- Legacy exceptions count as zero.

**Pre-audit:** NUMBERS: none: no subprocess or scan added; the per-awaiting-lane cost is a dict lookup and a cached digest.

**Not checked:** the two test runs; the sweep-child settle claim (pilotsig verb path); whether test_lanepilot_trigger's Mock pids reach killpg through an unpatched path; the 183 cut lines of `pilot()`; the checklists file.

**Noticed:**
- The false "a busy lock leaves the brief as it was" comment.
- `_awaiting`'s skip hides lanes from `lanes._unswept` (lanes.py:2873-2878).
- The lazy `lanepilot` import inside `pilotsig._settle` runs under `c.lock`.
