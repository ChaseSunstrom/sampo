# Standing directions (T-6611's eight, the wording each check reads)

Each line is one standing direction recorded in the ledger with its user steer. plugin/tests/test_standing_directions.py
reads each line and fails when its wording changes, so a direction cannot drop out of the repo unnoticed. A check
proves the wording, not that the code honours the direction; the code side has its own tests.

Standing (T-3136): treat the GIL as a design constraint. CPU-bound work uses processes; I/O-bound work uses asyncio or threads; no GIL-bound hot path lands without 1-vs-N worker benchmark evidence.

Standing (T-3838): build the direction from everything the user sends: fast, efficient, cheap, high quality, complete; act rather than advise; report faithfully; correctness over completeness over speed and cost; the newest message wins on conflict.

Standing (T-3848): Claude and Claude Code have no 5-hour usage window. Sampo must not model, display, enforce or plan around it for Claude Code. Other limits (weekly, token, USD) stay.

Standing (T-3863): for every task, map every surface the change touches (code, callers, tests, docs, config, migrations, types, edge cases) and handle them unasked; prove completion with evidence.

Standing (T-3894): UI quality is an acceptance criterion on every user-facing change: polished, every state (loading, empty, error, disabled, focus, overflow), responsive, accessible, verified by running it.

Standing (T-5510): prevent conflicts and later rework as part of the task: inspect the target state first, keep changes scoped, sync with base, update every surface, run build, type, lint and tests, fix root causes and their siblings.

Standing (T-5773): Sampo is the product and Claude Code is one surface of it. Every feature, rule, setting and prompt works across all of Sampo; Claude Code logic is a thin adapter; tests cover the shared path plus one non-Claude-Code path.

Standing (T-6059): cost is a first-class goal: about one tenth of native Claude Code cost for the same work, for every consumer (subagents, planners, reviewers, retries), measured per task against that baseline; a cost regression is a defect.
