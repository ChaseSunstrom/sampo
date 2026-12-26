# Review stale Sampo lanes

Run this from a trusted Sampo checkout. It reads Sampo's own task files and local
`foreman/build` ref. It never refreshes the task caches or opens lane working files.

```sh
python3 -B scripts/sampo_lanes.py --stale --days 2 --behind 250
```

The age threshold uses elapsed days since the branch tip commit. Drift counts
commits reachable from the build but absent from the tip. Meeting either
threshold qualifies. Use `--task T-1234` to compare just one lane while retaining
checks for other tasks claiming the same tip or checkout. The report includes
parked and branch-only bindings on open tasks. Missing branches or failed
comparisons without a known age appear under `unresolved`.

| Recommendation | What to review next |
| --- | --- |
| MODERNIZE | The disposable merge trial has a clean delta. Refresh against the build and rerun checks. |
| REWORK | Compare the original intent with the current build and retain existing edits. If a hold is present, resolve it before considering a fresh build. |
| CLOSE | Committed paths match the build. Verify the task's acceptance, current implementation and any outstanding work before using the normal close gates. |

Inspect the triggers, reason, worker ownership and any saved restart work.
The report cannot establish the contents of the checkout. A hold or a moving
Git inventory suppresses recording. A fresh targeted review can be faster than
repeating the full inventory after a landing.

## Record one recommendation

Use the returned `record_key` for the chosen task with the same thresholds.
This explicit command writes one advice line to the task log. It recomputes
the comparison, checks the brief and binding, and rechecks the local Git refs
and worktree registrations while holding the project and task log locks.

```sh
python3 -B scripts/sampo_lanes.py --record-stale T-1234 "$record_key" --days 2 --behind 250
```

The task stays open with its lane binding intact. Recording neither runs code
from the lane nor changes refs, ownership, status, evidence, checkouts or the
Git index. It cannot create an orphan by clearing ownership. Existing orphaned
worktrees need separate reconciliation. A repeated review of the same recorded
recommendation returns `recorded` and omits the key. Supersede obsolete advice
with a new reviewed entry and preserve the log history.
