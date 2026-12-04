T-8319 review (sampo:fm-reviewer, cold read of the diff before the compact fix)

Verdict: changes needed.

intent
- MEDIUM hooks: T-6526 partly met: six named reads go through _drive_task; outside a lane the bare env name still counts (kept as before; test_guard pins it). Residual captured.
- MEDIUM fmguard: T-6929 Ward naming not met (guard does not name a plain ship from a lane). Decided: kept reverted; verb refusal names it. Captured.

adversary
- MEDIUM lanepilot/serve: fix-window session id in claude argv readable from /proc. Same exposure as the old env marker; not closed. Captured.
- LOW core.caller_is_lane keys on os.getcwd: cd <main> && sampo ship is not refused. Captured.
- MEDIUM hooks/compact: names split into short pieces by separators passed the rule. FIXED (3+ short letter+digit pieces redacted; test added).

edge
- ok: ship() reached only through cmd_ship and its own retry; land's in-line ship inherits caller cwd, safe while lanes.py keeps land off lanes.

operator
- ok: new work runs only when FOREMAN_DRIVE_TASK is set (one find_project per call). Not measured.

maintainer
- LOW hooks/compact: second secret pattern beside core.redact; a comment says why (T-6944 hot path, stdlib-only hook). Accepted.

Not run: no full gates; test_serve PlanGate failure is pre-existing on base cf3fd0a180.
