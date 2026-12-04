# T-6584: Jeff (sampo-jeff, port 8766), wire it into decide and triage or stop the service (2026-12-03)

Verdict: STOP

Stop and disable the service (the unit file, adapters and bench arms stay). Revive it only through the user's rule (T-2486): a held-out run over 3 or more projects where a Jeff adapter beats the path it replaces and none is worse.

## 1. Real traffic in 7 days

Window: `journalctl --user -u sampo-jeff --since "7 days ago"` (2026-11-26 evening to 2026-12-03 evening).

- Model-list polls: 28,702 `GET /v1/models` (about 4,100 a day; 405 on Dec 2, 385 on Dec 3 so far). Other GETs: 3 `/cards.html` 404s, one `/health`, one `/`.
- **non-GET requests: 17**, all `POST /v1/systemone`, all inside one burst on 2026-11-27 02:18 to 02:19 (13 answered 200, 4 refused 422). Zero non-GET requests on the other 6 days.
- Decide rows in the project's predictions.jsonl for the same window: 899 rows, **1 through a Jeff backend** (`jeff`, intake-type, 51 ms, 2026-11-27, the same burst). The rest: jarvis-nothink 789, jarvis 74, jarvis35-nothink 31, gpu-qwen4-nothink 4.
- All time: 4,338 decide rows, 179 through Jeff backends (jeff-triage 94, jeff 71, jeff-sampo-decide 14), 4.1 percent, all on 2026-11-04 and 11-05 except the one above.
- Why no traffic now: `sampo models local` reports "local models here: off" (the user's switch: Ollama, LM Studio and every loopback profile; remote own boxes such as jarvis stay). Jeff is a loopback profile, so decide() and shadow_pass skip it while the switch is set. When the switch was set was not measured. The service is up for nothing.

## 2. Per-use table: Jeff backends against the others

Rows are booked decide rows (all time) joined by ref to the shadow row of the same use. "Agree" is agreement with the rule path's own call at intake (shadow.jsonl `path`): parity with the rule, not truth. block-holds and block-stale have no shadow rows, so no agreement can be computed.

| use | Jeff rows | Jeff agree with rule path | jarvis rows | jarvis agree | gpu and other rows | gpu agree |
|---|---|---|---|---|---|---|
| intake-type | 81 | 0.630 (51 of 81) | 706 | 0.626 | 1,093 | 0.625 |
| intake-tier | 98 | 0.276 (27 of 98) | 749 | 0.433 | 1,077 | 0.198 |
| dedupe | 0 | none | 3 | 1.00 (3 of 3) | 8 | 0.75 (6 of 8) |
| lead-triage | 0 | none | 119 | 0.807 | 20 | 0.60 |
| block-holds | 0 | none | 275 | no shadow rows | 0 | none |
| block-stale | 0 | none | 109 | no shadow rows | 0 | none |

Held-out accuracy against the outcome (research/models/bench.jsonl, run m20261104-130414488, T-2970; truth is the user's tag or the realized size):

| use | sampo-decide (Jeff adapter) | jeff-triage | jeff base | majority | BM25 |
|---|---|---|---|---|---|
| intake-tier | 0.64 (25 rows, one project) | 0.40 | 0.28 | 0.12 | 0.32 |
| intake-type | 0.76 (25 rows, one project) | 0.56 | 0.52 | 0.72 | 0.63 |

- intake-tier: the one real lead, +0.52 over the majority, on one project and 25 rows. T-2970 itself says that is not evidence: the floor needs 3 or more held-out projects with none worse.
- intake-type: +0.04 over the majority, level.
- Later runs never scored Jeff again. m20261110-081044128 (leave-one-out): every Jeff backend, jeff-sampo-decide included, answered 0 rows (coverage 0.0, errors on every row). m20261111-055012500: 600 errors per Jeff backend, n 0. m20261130-023415725 (the latest, 6 rows): no Jeff arm at all, only majority, BM25 and the orchestrator (type 0.287 and 0.622, tier 0.488 and 0.573 for majority and BM25).
- `sampo cost --local-parity`: the parity list is empty (`"parity": []`, floor 0.8); local builders show 3 tasks in S/FIX and S/PERFORMANCE, none landed first pass.
- Live intake-tier rule-path agreement: 0.28 for Jeff against 0.43 for jarvis. Jeff is not better there on the only live evidence there is.
- For dedupe, lead-triage, block-holds and block-stale Jeff has no held-out result and no live answer.

By the user's rule (T-2486) a use goes live only when the bench shows it beats the path it replaces; below the bar the rule answers. No use clears it for Jeff: one project is under the 3-project floor, and the later runs got no answers. Under the standing order (no local model on a lane's critical path) wiring decide or triage to Jeff would also put a local model behind callers that run in lanes (blocked.py, place.py capture-place, mcp.py).

## 3. Cost of keeping the service

- 2,178 MiB of the card's 16,303 MiB resident (13 percent), two processes (uv and python), 826 MB of RAM now with a 3.3 GB peak at load; first call after a start 16 s, warm 40 to 50 ms.
- 6 starts in the window (Nov 28 18:10, Nov 29 18:17, 18:21, 18:27, 19:50, Dec 3 06:36). On Nov 29 three starts were stopped 15 to 20 s after they began, each logged `status=143/n/a` and `Failed with result 'exit-code'` (SIGTERM during model load: a restart loop, not a crash). Nothing crashed.
- The 28,702 polls are about 2 min 5 s of CPU since Dec 3 06:36: cheap, but they fill the journal.
- Benefit collected in the window: 1 booked decide row.

## 4. Why STOP and not WIRE

- WIRE needs a use that beats its replacement on 3 or more held-out projects; the best number is one project and 25 rows.
- The user's local-models-off switch is set, so a wire-up would have to override a user switch.
- The adapter files stay, so a later `sampo exam models --loo --adopt` can re-score sampo-decide with the server started for that run alone.

## 5. Follow-ups

- Stop-the-service task, filed with this verdict: `systemctl --user disable --now sampo-jeff`; keep the unit file, the adapters and the Jeff home; confirm nothing still polls port 8766.
- Held-out re-score of sampo-decide on 3 or more projects (T-2970's captured next step) is the only road back to WIRE.
