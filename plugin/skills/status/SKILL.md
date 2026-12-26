---
name: status
description: Use whenever you report where work stands or what's left: a summary, 25 lines at most.
---

# Sampo: status

Run `sampo state` and `sampo queue --limit 8`, then report in ≤ 25 lines:
- Active task: id, type, tier, title, step n/m and the step text; last evidence line.
- Queue in canonical order (≤ 8 lines), marking urgent (!) and unapproved L/`?` items.
- Inbox count and the oldest items; blocked items with reasons.
- Pending approvals (`sampo ask`) and autonomy (standard/full).
- Report last tidy, cycles or dangling dependencies, the Gating line, sensitive flag and drive state. The line lists every blocked or stale root holding up more than 20 open tasks. The terminal statusline shows the highest count and the number of remaining roots when space permits. Use `sampo status --json` for the full `gating` list.
No edits, no state changes.

To inspect the next candidate, use `sampo lane new --gating --dry --json` from the main checkout.
The main checkout must already be on the local default branch or, when `run.integration-branch` is set, on that
branch containing the local default. Never switch branches to report status.
The preview shows the highest eligible root, its proposed base and any higher-ranked skips. Admission checks run at creation.
The separate operator command `sampo lane new --gating` creates at most one fresh checkout per call. It records
the landing branch and commit in the lane receipt and leaves the task planned. It never starts a builder. Use only the dry form when reporting status.

Elsewhere: a shell prompt or status bar polls `sampo glance` (one JSON line); `sampo timeline ID > run.json` exports a task's
run for ui.perfetto.dev (`--otlp` for OpenTelemetry); an editor runs `sampo lsp` (stdio) to see a brief's proof gaps.
