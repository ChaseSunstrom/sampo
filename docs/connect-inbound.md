# Local inbound webhooks

The receiver is off by default. `sampo connect listen` runs in the foreground, binds only to `127.0.0.1` and stops with Ctrl-C. It needs an existing project and a registered connector with exactly one secret reference. Use a dedicated signing key for each project. Keep the key out of arguments, routes and payloads.

For an existing connector named `hooks`, this command selects an ephemeral port and maps two JSON fields to a captured task.

```sh
sampo connect listen hooks --route /hooks/ops --port 0 --title summary --body details --type FIX
```

The command prints and flushes the port before waiting. A fixed port is optional. Repeat `--route` to accept more paths with the same mapping. Use a separate listener for a different mapping. The command reads the key at startup. Stop and restart the listener after rotating the key.

## Request format

Send a POST to the exact configured path, without a query string. Supply one Content-Length and a UTF-8 JSON object up to 65,536 bytes. The default mapping requires a nonempty `title` string and accepts an optional `body` string. Other fields stay out of the brief. The default task type is FEATURE.

- `X-Sampo-Timestamp` holds Unix seconds in decimal, within 300 seconds of the receiver's clock.
- `X-Sampo-Signature` holds `sha256=` followed by the lowercase hexadecimal HMAC-SHA256 digest. Sign the timestamp bytes, a dot, the exact route bytes, a dot and the unchanged body bytes, in that order.

A successful POST returns HTTP 200 with the task ID in `task`. It records a captured task with source `webhook` and quotes the mapped text as untrusted data. The receiver makes no outbound connector call. The inbound ledger entry records the route number in argument order, result and reason. Unknown paths have no route number.

## Limits and retries

Each listener admits up to eight connections at once and limits request reads to ten seconds. Excess connections close before the handler starts. The first 60 POSTs per minute count even if authentication fails or the body stalls. Further POSTs get HTTP 429 and share at most one rate-limit ledger entry per minute.

Expect HTTP 401 for a bad signature or stale timestamp, 413 for an oversized body and 409 for a consumed request. A 503 means the project is busy or a matching capture is in progress. Retry the same signed bytes while fresh. Signing the event again with a new timestamp creates a distinct request.

Under the project lock, the receiver allocates a task ID, records it with the signature hash and timestamp in the project's private `inbound-replay.json`, then writes the brief. The brief carries a keyed `webhook_receipt` marker specific to that request and ID. The receipt stores no route, payload, signature or key. Listeners share the file across restarts. It holds up to 4,096 receipts and a cutoff that prevents a clock rollback from reopening pruned requests. IDs expire with their receipts. Unreadable or full replay state blocks capture. The receiver syncs the receipt directory before publishing the task and the tasks directory before reporting success. A directory sync error returns HTTP 500.

## Recovery after an interruption or HTTP 500

Retry the identical signed request while it is fresh. A failure before receipt publication can leave a gap in task numbering. If no receipt was written, the retry can capture normally. Every consumed request still returns HTTP 409 with `ok` false. The receiver will never create a replacement on replay.

- `replayed request` with a task ID means the receiver found exactly one matching brief in the tasks folder and verified its ID, source and marker. Inspect that task. The retry records a refusal and does not repeat the original capture event or refresh views.
- `capture unresolved` with `task` null means the receiver cannot confirm the write. This includes older receipts without IDs and missing, archived, ambiguous or changed briefs. A reserved ID alone cannot prove capture.

If the outcome is unresolved or the signature has expired, inspect the inbox, archive and ledger before deciding whether a new submission is needed. A saved brief can outlive a failed ledger write. Keep the receipt file in place.
