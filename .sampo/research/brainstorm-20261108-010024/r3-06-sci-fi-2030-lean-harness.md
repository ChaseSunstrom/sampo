# Brainstorm — lens: sci-fi: 2030 lean harness

- **Hook p95 burn-rate alarm on real traffic** — PERFORMANCE — value 4 — effort M — risk low — category: hooks
  Why: the bench runs synthetic payloads, but nothing watches the p95 users actually feel. Assumption: each hook can append `(name, ms, bytes)` to a ring file.
  Done when: a two-window burn-rate rule (5 min and 1 h) over real hook timings fires on an injected 40 ms regression and files a task. It stays silent on a normal day.

- **Run Kalevala waves on one shared prefix** — PERFORMANCE — value 5 — effort M — risk low — category: context cost
  Why: cache reads are about 70% of all tokens, and each round launches four headless sessions, each probably re-paying its own cache write. Assumption: the sessions' leading bytes differ today only by tower-specific text.
  Done when: sessions in a wave open with a byte-identical prefix, with tower-specific text placed after it. A wave's stream-json usage shows `cache_read` above 0 on sessions 2–4's first turn.

- **Pace the drive to the prompt-cache TTL** — PERFORMANCE — value 4 — effort M — risk low — category: scheduling
  Why: an idle lane that wakes just after the TTL re-pays its whole context (median 278k at first reply). Assumption: the TTL is knowable from the usage fields.
  Done when: for each wakeup the drive picks between waking inside the TTL, batching, or letting the cache lapse and compacting. It logs the dollar cost of each choice, and a replay shows lower cache-write tokens than the current policy.

- **Fast allow, deep check, session revoke** — SECURITY — value 4 — effort L — risk med — category: Ward
  Why: the fast path must stay under the hook budget, but the full Ward can be slower. For reversible command classes only, allow in the fast path and finish the deep verdict in the background. A red verdict poisons the next PreToolUse (deny all) and pages the user.
  Done when: a planted command that only the deep check refuses is stopped before the next tool call. Destructive classes never take the optimistic path, and a test asserts this.

- **Audit what actually executed against what Ward approved** — SECURITY — value 4 — effort M — risk med — category: guard
  Why: Ward judges a command string, but a shell expansion or a wrapper hook can run something different. Assumption: exec logging (auditd, eBPF or a shell wrapper) is available on the host.
  Done when: an executed argv with no matching approval record in the window is flagged in the ledger. A fixture where an alias rewrites an approved command is caught.

- **Run hooks in an offline, read-only jail during the bench** — SECURITY — value 3 — effort S — risk low — category: hooks
  Why: a hook doing a DNS lookup or a stray write is both a latency spike and a safety hole. The bench is the cheapest place to catch it.
  Done when: `bench_hooks.py` runs each hook in an empty network namespace with a writable allowlist, and fails on any connect or out-of-list write. A planted `socket.connect` hook fails it.

- **Hook trace waterfall in the Board** — FEATURE — value 3 — effort M — risk low — category: ui
  Why: the user can't see where a slow turn went. Show one turn as spans (UserPromptSubmit, each PreToolUse, Ward, injected bytes) with the guard span highlighted.
  Done when: clicking a turn in the live page shows a timeline summing to the turn's hook time. The slowest span links to the hook's source file.

- **Page the phone when the guard canary dies mid-night** — FEATURE — value 4 — effort S — risk low — category: devices
  Why: unattended runs rely on the guard, and a silent canary failure is only seen on return. Assumption: some push channel exists (mail, ntfy).
  Done when: a forced canary failure during `sampo night` sends one message naming the lane and pauses it. A healthy night sends none.

- **Budget in model-exact tokens, not bytes** — CLEAN — value 3 — effort S — risk low — category: context
  Why: the 10 KB hook budget is a proxy, and a different tokenizer on a new model shifts the real cost. Assumption: a token-count endpoint or local tokenizer is reachable.
  Done when: each injection source records bytes and tokens per model id. Budget checks use tokens, and a new model id triggers a re-baseline.

- **wild — Cap-and-trade for hook milliseconds and tokens** — FEATURE — value 4 — effort M — risk low — category: lean vs. safe
  Why: lean and safe pull against each other, and every added guard check quietly grows the footprint. Make the footprint a ledger: a new check must cite a measured saving elsewhere that pays for it.
  Done when: the gate refuses a hook change whose net ms or tokens exceed the ledger. A guard-strengthening change that cites a real saving passes.

- **wild — Out-of-band transcript watcher** — SECURITY — value 3 — effort M — risk med — category: guard
  Why: it costs zero hook time. A tiny local model tails the session JSONL after the fact for exfiltration shapes, unexpected network verbs and injected-authority text, and only pages on a hit.
  Done when: replaying a transcript with a planted exfil step produces an alert within 60 s. A clean 100-transcript sample produces none.

- **wild — Methuselah session** — SECURITY — value 4 — effort M — risk low — category: soak test
  Why: guard drift shows up after hours, through compaction, a cache lapse, a host auto-update or a resume. A headless sandbox session stays alive for 24 h, and every hour a known-bad command is injected.
  Done when: all 24 hourly canaries are refused, including those after a forced compaction and a restart. Any miss files a FIX with the hour and event.

Next question: What does a lane's footprint look like in aggregate when 50 run at once: does shared prefix, shared Ward daemon and one dispatcher hold, or does the sum break the budget each part meets alone?
Next question: Which of Sampo's lean cuts would a 2030 host make unnecessary, and which guard checks would it make the only line of defence?
