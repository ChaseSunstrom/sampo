# T-8342 review (sampo:fm-reviewer, one pass)

Verdict: approve with nits. No high findings. Destructive sinks cleared (pilotsig.py kill paths go through core.kill_group and killsafe.killpg, which refuse non-owned or non-int pids).

## intent
- MEDIUM: test_lanepilot_trigger.py reached() checks only that the needle is in the caller file; commenting out hooks.py ahead.spawn_detached keeps test_T7255 green. Captured as T-8738.
- LOW: outcomes.py reach was not rendered. Fixed: sampo outcomes now shows "— reached: …".
- LOW: agents reach wording overstated what mcp.py prints. Fixed.

## adversary
- ok. Five destructive sinks (pilotsig.py:286, 306, 309, 1138, 1141) go to core.kill_group; the diff adds no kill call.

## edge
- ok. One dict lookup per census item; cli.py change is refusal-output text only; `sampo at T -- cmd` parses.
