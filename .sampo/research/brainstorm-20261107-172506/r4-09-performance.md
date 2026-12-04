# Brainstorm — lens: performance

- **Put all Sampo background work in a low-priority cgroup slice** — PERFORMANCE — value 4 — effort S — risk low — category: CPU
  Why: the user's goal is 10% CPU at ~100 agents. Test runs hit load 66 (T-3711), and a forked `fm` is 48% of test CPU (T-3677). Per-call fixes can't stop one lane starving the interactive session. Assumption: user-level cgroup v2 delegation is available. Otherwise fall back to `nice`/`ionice`.
  Done when: with 20 synthetic lanes running, a foreground hook's p95 latency stays within 10% of its idle p95, and the same run without the slice shows the regression.

- **Gate lane admission on kernel pressure (PSI)** — PERFORMANCE — value 4 — effort M — risk med — category: scheduling
  Why: the drive and lanes start work by count, not by how loaded the box is. `/proc/pressure/cpu` and `/proc/pressure/io` say when to hold back. This is distinct from the GPU lease and the per-merge CPU gate already listed.
  Done when: with `cpu some avg10` above a set threshold, `sampo lane start` queues and logs "held: cpu pressure", and starts when it clears.

- **Sample real sessions for CPU by verb and by task id** — PERFORMANCE — value 5 — effort M — risk low — category: observability
  Why: benches and merge gates only see what they exercise. The user's "600 tasks ago it was fixed" complaint is about regressions found in the field. Assumption: `/proc/<pid>/stat` deltas per forked `fm`/hook call are cheap enough to record.
  Done when: `sampo doctor` prints the top 5 verbs/hooks by CPU-seconds over the last 24 h, each attributed to a task id, and the top entries match a deliberately injected slow verb.

- **Audit polling loops and replace them with inotify wake-ups** — PERFORMANCE — value 4 — effort M — risk med — category: idle CPU
  Why: the live Board, monitors, the drive and mail watchers probably poll. At 100 agents, idle polling dominates a 10% budget. Assumption: several loops poll on a timer today.
  Done when: a census lists every `sleep`/timer loop with its wakeups per minute, the converted ones show ~0 wakeups when idle, and idle CPU of 10 mock sessions drops measurably.

- **Group-commit ledger writes through one coalescer** — PERFORMANCE — value 3 — effort M — risk med — category: I/O
  Why: with a 2.4 GB state tree of jsonl and many agents appending, each append is an open/lock/fsync. Batching writes per tick cuts syscalls and lock waits. Assumption: appends are not already batched.
  Done when: 100 simulated agents appending 1,000 lines each does ≥5× fewer fsyncs, with no lost or reordered lines after a kill -9 test.

- **Add a static native fast-path binary for the hottest hooks** — PERFORMANCE — value 4 — effort L — risk med — category: hook latency
  Why: the repo already has a Rust card. Python start-up was measured at 4.5% of test CPU, but a hook that exits early still pays an interpreter start every call. A native binary that answers "nothing to do" from a mmap'd flag file would not. Assumption: a large share of hook calls are no-ops. This differs from the deferred shell prefilter (T-0832) because it is a compiled binary that reads the same cache and falls through to Python on a miss.
  Done when: no-op hook p50 drops below 3 ms and Python is spawned only on non-trivial calls, with the behaviour-parity suite green.

- **Persist the recall index as an mmap'd inverted index updated on write** — PERFORMANCE — value 3 — effort M — risk low — category: retrieval
  Why: recall.py's BM25 stems and tokenizes corpora, and nothing shows the postings persisting across calls. Rebuilding per process wastes CPU on every `which`, `recall` and "Solved before" hint. Assumption: the index is rebuilt or re-read per call.
  Done when: a recall call over the full corpus loads in under 10 ms with no tokenizing, and results are identical to the current path on the replay set.

- **Re-embed only the chunks that changed** — PERFORMANCE — value 3 — effort M — risk low — category: GPU cost
  Why: today's vector cache is keyed per item. Briefs and notes get edited in place, and each edit re-embeds the whole text on a GPU shared with the generators. Hashing chunks makes the cost proportional to the diff.
  Done when: editing one paragraph of a 10 KB note triggers exactly one chunk embed call, and a full reindex of unchanged content makes zero.

- **Plan which models stay resident from measured call frequency** — PERFORMANCE — value 3 — effort M — risk med — category: VRAM
  Why: 16 GB must hold an embedder, a small classifier, and sometimes a 9B or 20B generator. Reloading costs seconds. Assumption: `keep_alive` is a default today. The 80B should never stay resident.
  Done when: a nightly report shows model load events per day, and the plan cuts reloads for the embedder and classifier to ~0 while the large models unload within a set idle time.

- **Profile lock contention across concurrent agents** — PERFORMANCE — value 3 — effort M — risk low — category: concurrency
  Why: at 100 agents a shared lock (state, ledger, run cache) turns CPU savings into wait time. Waiting doesn't show up in CPU, so the current CPU gates miss it. Assumption: some hot files are guarded by a single flock.
  Done when: a 100-process load test reports lock wait time per lock path, and the worst lock is sharded or made lock-free so its p95 wait falls under 5 ms.

- **Schedule tests longest-job-first from a CPU-time model** — PERFORMANCE — value 3 — effort S — risk low — category: tests
  Why: ~416 test modules, load 66 for one lane, and a run cache that already records per-class data. Ordering by recorded CPU-seconds and capping workers by cores avoids oversubscription and straggler tails.
  Done when: the full suite's wall time drops with CPU-seconds unchanged, and the same run shows peak load under 1.5× core count.

- **Run maintenance as cooperative time slices** — PERFORMANCE — value 3 — effort M — risk med — category: scheduling — wild
  Why: dedupe, indexing, dream replay and cache scrubs are all deferrable. Cut each into ≤50 ms slices that yield the moment a foreground hook or user keystroke is waiting, like a browser's idle callbacks. Assumption: these jobs can be made resumable.
  Done when: with maintenance running, foreground hook p99 is unchanged from baseline, and the jobs still finish overnight.

- **Speculatively pre-merge the next lane in a shadow worktree** — PERFORMANCE — value 3 — effort L — risk med — category: ship latency — wild
  Why: `fm ship` is gated by the full suite and runs after the work ends. Idle CPU while the agent waits on the frontier can run the selected tests and merge on a throwaway worktree, so close just confirms the result. Assumption: test selection is deterministic for a given tree hash.
  Done when: for a lane whose tree hasn't changed since the speculation, ship finishes in under 5 s of added wall time, and any later edit invalidates the speculation.

- **Blame every CPU regression to a commit automatically** — PERFORMANCE — value 4 — effort M — risk low — category: regression — wild
  Why: the user said CPU was "fixed 600 tasks ago" and then regressed. When the field sampler or merge gate trips, a lane bisects the merge history on a fixed workload and files a task naming the commit and the verb.
  Done when: an injected 50 ms sleep in a hot verb produces a filed task naming the right commit within one nightly run.

Next question: Which of Sampo's 100-agent costs are waiting rather than computing (lock waits, GPU queueing, fsync), so CPU % alone hides them?
Next question: What is the real distribution of hook calls that find nothing to do, and could a native no-op path serve them without moving any behaviour?
