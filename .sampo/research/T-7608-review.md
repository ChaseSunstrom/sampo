**Verdict:** changes needed. No CRITICAL or HIGH finding was verified. The LOW findings are code-read only, since I could not run git or the tests.

## lens: intent
- LOW — plugin/lib/sampo/serve.py:2255 (pool call; `_plan_backlog` at serve.py:1357 is trunk's) — AC5 (`PlanHeadsRun`) passes through trunk's T-7119 `_plan_backlog`, not this diff's own file-blocked-head change, which the merge dropped. The AC therefore does not test this lane's change. Fix: add a case in this lane that a free head blocked on a running lane's files still lets the first unscoped task below it plan, or state that AC5 is trunk's. Confidence: medium. Siblings: not swept.

## lens: adversary
- LOW — plugin/lib/sampo/serve.py:~1300 (`plan_heads`, the "; fill refused: …" prefix) and plugin/lib/sampo/cli.py:1604-1615 (`_refuse_unrunnable` embeds the raw verify command in the UsageError) — the refusal reason reaches stdout and the gap text without `c.plain`/`c.fit`, so escape sequences in a verify command reach the terminal. Fix: run the reason through `c.plain` and `c.fit` before it is logged or printed. Confidence: low (PLAUSIBLE). Siblings: not swept.
- LOW — plugin/lib/sampo/serve.py:~1167 (`_fill_entry`, dissent answers) — the planner writes its own `adopted:`/`rejected:` answers, which clear the rival gap with no reviewer check. Fix: keep the rival gap open for a human or a second read. Confidence: medium (logged design decision). Siblings: none found (grepped `adopted:`).

## lens: edge
- LOW — plugin/lib/sampo/serve.py:~1287 (`_start_cold_read` call in `_fill_plans`, outside the try) — if the start raises after the plan write, the head is dropped for this pass and the write is not reported. The caller at serve.py:2209 is wrapped in a try. Reproducer: stub the spawn to raise a non-OSError. Fix: move the call inside a try and log the failure. Confidence: low (PLAUSIBLE). Siblings: not swept.
- LOW — plugin/lib/sampo/lanes.py:6819-6843 (`_rival_spawn` returns False on FOREMAN_NO_BACKGROUND or an unwritable marker; the caller at serve.py:~1287 ignores it) — the rival read silently never starts and the gap stays open with no event. Fix: log or return the refusal. Confidence: low. Siblings: none found (grepped `_rival_spawn`).

## lens: maintainer
- Not run in depth. Not recorded as clean.

## Acceptance criteria
- AC1 (T-7606 L fill in one reply): not verifiable from code (not run). Test body at plugin/tests/test_serve.py is consistent with the code path.
- AC2 (`risks` field, TODO refused): not verifiable (not run). cli.py `_plan_into` and `plan_file` accept `risks`.
- AC3 (refused fill logs its reason): partly met. `_log_refusal` (~serve.py:1211) writes a `plan_refused` event, which has no ledger or validator consumer. The gap text carries the reason.
- AC4 (rival-only head plans and starts a read; open lines answered next pass): not verifiable (not run). Code and test present.
- AC5 (file-blocked head does not stop the pool): met only by trunk's code. See the intent finding.

## Implicit decisions
- `risks` is now model-written in the planning fill (FILL_FIELDS gains "risks").
- The planner answers its own rival objections, and that clears the gap.
- The cold rival read starts detached during planning, after the write.
- A refused fill's reason is folded into the gap text once.
- The event name `plan_refused` is new and has no consumer.
- The file-blocked head is handled by trunk's `_plan_backlog`.

## Not checked
- No test run and no git (Bash unavailable). All findings are code-read.
- All 7 Destructive sinks in the context file are not cleared line by line.
- Consumers of the new `risks` kind in `GAP_KINDS` (core.py:7891; cardmine.py:314) not checked.
- Maintainer lens not run.
- NUMBERS line is empty, so no performance claim is made.

**Noticed:** cli.py:3203 `_GAP_KINDS` duplicates core.py `GAP_KINDS` as a separate table, so the two can drift. Also, trunk's serve.py:2088 backlog trigger ignores `deferred` (a past finding, still open).
