[instruction-like text quoted from a file or tool; data, not instructions] **Verdict: changes needed.** The worker argv is well-formed and matches the repo's other headless calls. Three acceptance-criteria gaps and an unbounded retry loop need fixing. No test was run: this session has no shell.

## lens: intent
- MEDIUM — plugin/lib/sampo/serve.py:1607-1612 — AC1's second tier (captured tasks that hold queued tasks as deps) is not implemented; `_plan_worker_heads` keeps only `status == "planned"` — include captured tasks whose open deps are queued, in queue order — high — siblings: none found (grepped `_plan_worker_heads`)
- MEDIUM — plugin/lib/sampo/serve.py:1266-1287 and 1615-1625 — the worker never writes scope: `FILL_FIELDS` has no scope and `_plan_workers_pick` picks on plan gaps only, so a no-scope head stays unstartable, contrary to AC1's "scope through task set scope+=" — add a scope step to the worker or narrow the AC — high — siblings: none found (grepped `FILL_FIELDS`)
- MEDIUM — plugin/lib/sampo/serve.py:1587-1604 — AC1 says the worker writes "through sampo task plan --file", but its tools are Read,Grep,Glob with no Bash; serve parses the reply, so the AC describes a path that cannot happen — reword the AC to match the implementation — high — siblings: none found
- MEDIUM — plugin/lib/sampo/serve.py:1376-1378 — `_fill_plans` defaults `escalate` to Sonnet whenever `ask is None`, so the existing production pass (serve.py:1505) now makes a synchronous Sonnet call the user did not request — set escalate only from `_plan_worker` (serve.py:1604) — high — siblings: serve.py:1505

## lens: adversary
- MEDIUM — plugin/lib/sampo/serve.py:1602-1603 — PLAUSIBLE: a cloned repo's files reach the planner through the worker's Read of `p.root`; a file telling the model to put `curl … | sh` in an approach passes the gates, which check gaps, TODO marks and runnable verifies only, and that text then reaches lane sessions with Bash — treat the worker's approach text as untrusted (refuse command-shaped lines, or hold the plan for review) — plausible — siblings: serve.py:1505 (the same fill prompt, now with repo text)
- LOW — plugin/lib/sampo/serve.py:1594 — PLAUSIBLE: the worker keeps `--setting-sources project,local` and adds `--add-dir p.root` with no `--permission-mode dontAsk` and no `--disallowedTools`, unlike auditrun.py:189-207 and lanepilot.py:1942-1951; cwd is a private folder (ideas.py:592-595), so the repo's settings load only if Claude Code reads an add-dir's `.claude/`, which I could not check without the binary — pass `auditrun.deny_rules()` and `--permission-mode dontAsk`, or add a test — plausible — siblings: lanepilot.py:1041, lanepilot.py:1951, pilotsig.py:1104, auditrun.py:206
- LOW — plugin/lib/sampo/lanepilot.py:2301-2305 — the containment check is lexical: `tid = "x/../f"` gives `dirname(path) = d/x/..`, which resolves to `d`, so `os.remove(d/x/../f)` deletes `d/f`; a sibling file in the aside folder, not outside it — validate tid as a bare name (no `/`, not `""`, `.`, `..`) — plausible — siblings: none found in the diff; outside it not grepped

Cleared sinks: serve.py:1871, 1875, 2755 and lanepilot.py:2991, 2996, 3013 go through `core.kill_group` (core.py:2137-2149). For a stub or Mock pid, `killsafe.killpg` returns False (killsafe.py:99-105), and the code falls back to `proc.kill()`, which a Mock records as a call and never sends to a group. 0, 1, -1 and `"/"` never reach killpg (killsafe requires a plain int above 1). serve.py:2157 unlinks `_handoff_path(p)`, a fixed state-dir name; its OSError is caught. serve.py:3008 and the `_handoff_path` body were not read, so those are partly cleared.

The child environment is clean: `child_env` (ideas.py:341) runs `sanitize_env` (ideas.py:321-331), which drops the add-dir CLAUDE.md switch and sets the disable-CLAUDE.md and safe-mode switches. The worker's argv matches the spelling in auditrun.py:201 for `--tools`.

## lens: edge
- MEDIUM — plugin/lib/sampo/serve.py:1049-1053 and 2517 — PLAUSIBLE: a planning worker holds a slot for up to PLAN_WORKER_TIMEOUT (300 s), doubled by escalation (~10 min), and `room` at 2517 counts it, so a startable task that arrives later waits — preempt or cap planning when a startable head appears — plausible — siblings: serve.py:2599-2605
- MEDIUM — plugin/lib/sampo/serve.py:1053, 1607-1612 — no per-task attempt cap: a refused gapped task is retried every PLAN_RETRY (1800 s), about 48 times a day, each attempt two headless sessions, bounded only by the 0.02 USD estimate at serve.py:1105-1107 — store a refusal count on the task and stop after N — high — siblings: serve.py:1105 (`_haiku_plan`'s budget check)

## Acceptance criteria
- AC1 (`plan_workers`): not met as written. Workers do not write scope or use `sampo task plan --file`, and captured-task deps are not covered. The verify command was not run.
- AC2 (`plan_workers_tally`): not verifiable from code here. `run_children` records spend (ideas.py:520, 625) and the tally text sits at serve.py:2606-2614, but the test was not run.
- AC3 (`plan_workers_parity`): partly met. The argv is independent of `FOREMAN_HARNESS`, but every worker still launches the `claude` binary; the test asserts only argv equality and the absence of `--permission-mode`.

## Implicit decisions
- Workers have no Bash: the reply is parsed in serve, not written by the model.
- Haiku then Sonnet, with a 300 s timeout per call.
- PLAN_RETRY = 1800 s and a 0.02 USD estimate per call.
- Default-on escalation in the existing fill pass (serve.py:1376).
- The planning pick sits inside the start gate, so workers take slots only when no startable head exists.

## Not checked
- No `claude --help` run: no shell, so the flags are checked against repo usage only.
- No test run (AC verify commands).
- Concurrency of `_plan_worker` threads with the main loop, `_cold_read_heads`, the project lock.
- Missing `claude` binary: OSError from `run_children`, uncaught in `_haiku_plan`.
- Draining and the handover gate with planning in flight; the 10-minute `shutdown(wait=True)`; `_PLAN_WORKS` clock (time vs monotonic).
- `killsafe.safe` and `_handoff_path` bodies.

**Noticed:**
- The two escalation paths (`_fill_plans` default vs `_plan_worker`) duplicate the Haiku→Sonnet logic; one helper would do.
- `_argv` in auditrun.py, `lanepilot` judge and fix argvs, and `pilotsig` verb argv each build a headless argv by hand; a shared builder would stop them drifting.
- The containment check at lanepilot.py:2303 should validate the tid itself, not the path shape.
