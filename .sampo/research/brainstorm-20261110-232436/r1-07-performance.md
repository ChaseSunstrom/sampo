# Brainstorm — lens: performance

- **Cache the repo state per commit, not per call** — PERFORMANCE — value 5 — effort M — risk low — category: speed
  Why: T-4169/T-4171 say the agent re-derives context each turn; `fm map` scans ~9306 files, `fm find` re-runs on every decision. If `fm map`/`fm find`/`fm exam` output is keyable by `(HEAD, dirty-hash, lens)`, a second call in the same commit returns in ms instead of seconds. The 573-message session re-ran the same scans hundreds of times.
  Done when: `sampo bench --cache` shows map/find p50 under 200 ms on a 9k-file repo with 0 re-scan lines; a second call at the same HEAD hits the cache (visible in `sampo doctor --perf`).

- **One cheap pre-flight question before any L task starts** — PERFORMANCE — value 5 — effort S — risk low — category: reasoning
  Why: T-4169: the root of 54 "fixed but not fixed" steers is acting before thinking. A single local-model or heuristic self-question ("what could make this fail, and what is the cheapest check?") costs ~100 ms / <50 tokens, but blocks the largest steer root. It runs *before* the lane starts, so it costs nothing on success.
  Done when: `fm exam steer` shows the "fixed but not fixed" steer count drops by ≥50% on the next 10 tasks; the pre-flight line is visible in `sampo task show` for every L task.

- **Speculative execution of verification gates** — PERFORMANCE — value 4 — effort M — risk med — category: speed
  Why: T-4163: the Stop hook nags because the gate is still running. If Sampo starts the verification gate (tests, build) *as soon as the code change is written* (speculatively, in a shadow lane), the gate result is often ready before the agent finishes its reply. The agent reports "verified: green" instead of "running."
  Done when: on 10 consecutive tasks, gate completion timestamp ≤ agent reply timestamp in ≥7 cases; Stop-hook nag count is zero on those tasks.

- **Local-model queue with frontier fallback, measured per task** — PERFORMANCE — value 5 — effort L — risk med — category: cost
  Why: T-4168: "local models do real queue work… measured against Claude." Route S/M tasks to a local model first; if it fails verification, retry on the frontier model. Track `model, tokens, time, pass/fail` per task. This cuts frontier-token cost by an order of magnitude for the ~60–80% of S/M tasks a local model can handle.
  Done when: `sampo bench --local` shows ≥50% of S/M tasks pass on the local model with ≤2 frontier retries; total frontier tokens per finished task drops ≥3× vs. current.

- **Dependency-aware lane packing (not just parallel)** — PERFORMANCE — value 4 — effort M — risk low — category: throughput
  Why: The board shows a dependency graph, but lanes start as soon as a slot is free, even if their inputs aren't ready. If Sampo topologically sorts the queue and only launches a lane whose dependencies are *landed* (not just "done in-flight"), it avoids idle lanes waiting on merges, cutting wall-clock time for multi-task runs.
  Done when: on a 5-task batch, total wall-clock time drops ≥25% vs. naive slot-filling; no lane starts before its deps' merge-train slot (visible in `sampo watch --web` timeline).

- **Incremental test selection from the diff** — PERFORMANCE — value 4 — effort S — risk low — category: speed
  Why: Running the full test suite on every lane is the dominant wall-clock cost. If `sampo code` runs only tests whose module intersects the changed files (with a fallback to full suite when the diff is > N files or touches core), the gate is 5–10× faster for small changes.
  Done when: on 10 small-diff tasks (≤5 files), gate time p50 is under 30 s vs. >2 min for full suite; full suite still runs for large diffs (verified in `sampo bench`).

- **Distill frontier traces into local-model prompts (scaffold learning)** — PERFORMANCE — value 5 — effort L — risk med — category: cost
  Why: T-4168: "distilling the frontier model's traces into the small model's context." After the frontier model solves a task, extract its decision sequence (which files it read, what it checked, in what order) into a compact scaffold. The next local-model attempt starts with that scaffold as a system prompt. This is the cheapest way to transfer frontier reasoning to local models without fine-tuning.
  Done when: on 10 recurring task types, the local model's first-attempt pass rate rises from baseline to ≥40% with scaffold vs. ≤15% without; `sampo bench --scaffold` shows the delta.

- **Predict the user's next steer before replying** — PERFORMANCE — value 4 — effort M — risk med — category: reasoning
  Why: T-4169: "foresee the user's next message." Before sending a reply, the agent runs one cheap check: "what is the most likely next steer given this reply?" If it predicts a steer that's already been addressed (e.g., "is it really fixed?"), the reply includes the proof *now*. This preempts the 70% of repeats.
  Done when: on the next 50 messages, the user's repeat-steer rate drops from ~35% to <15% (`fm exam steer` tracks this); the predicted-steer line is logged in `sampo task show`.

- **Idle-capacity work with a real queue, not a timer** — PERFORMANCE — value 4 — effort M — risk low — category: throughput
  Why: User asked: "idle capacity starts work by itself." If free builder slots + ready tasks exist for >10 min, start a lane; if the land queue has finished lanes and no running lanes, merge them. This eliminates the 10.5-hour idle period (T-4165: "pause until 1 am" sat idle) by making the system act on its own state.
  Done when: in a 4-hour idle window, Sampo starts ≥3 lanes and lands ≥2 without user input; `sampo doctor` shows "idle work: active" with timestamps.

- **Stale-block auto-unblock with re-test** — PERFORMANCE — value 4 — effort S — risk low — category: throughput
  Why: User asked: "stale blocks are re-checked hourly." If a blocked task's blocker (task done? GPU free? slot open?) is re-tested and unblocked, it removes the "waiting forever" deadweight. T-2996, T-3005, T-3007, T-3123 are all stuck on blockers that are now satisfied.
  Done when: on a 24-hour run, ≥80% of blocked tasks whose blockers are satisfied are auto-unblocked within 60 min; `sampo task list --blocked` shows "re-tested" timestamps.

- **wild: Sampo explains its own cost in real time** — PERFORMANCE — value 3 — effort S — risk low — category: cost
  Why: The user wants "speed, efficiency, cost" visible. If the board shows a live cost meter (tokens spent, frontier vs. local, $ estimate) per task and per session, the user can *see* where money goes. This isn't just polish: it makes the local-model routing and cache hits *measurable in real time*, closing the loop between mechanism and evidence.
  Done when: `sampo watch --web` shows a cost panel with per-task token counts and a session-total $ estimate, updating live; the number matches `sampo bench --cost` at session end.

- **wild: Sampo replays a failed task on a local model to learn why** — PERFORMANCE — value 3 — effort M — risk low — category: reasoning
  Why: When a task fails verification, Sampo runs the *same task* on a local model with the frontier model's trace as scaffold. If the local model also fails, the failure is structural (bad brief, missing dependency). If it passes, the frontier model's attempt was a fluke. This turns every failure into a diagnostic, not just a retry.
  Done when: on 10 failed tasks, ≥6 produce a "diagnostic: structural vs. fluke" line in `sampo task show`; the next retry uses the correct strategy.

- **wild: Sampo's own codebase is the first benchmark** — PERFORMANCE — value 4 — effort M — risk low — category: cost
  Why: T-1231: "Foreman beats Claude Code on the duel." If Sampo runs its own improvement tasks (T-4168, T-4169, etc.) as the benchmark suite—measuring time, tokens, and steer count before and after each change—it creates a self-referential performance loop. The user sees "this change cut task time by 30%" in real time.
  Done when: `sampo bench --self` runs the last 5 closed tasks as a benchmark, showing before/after time and token deltas; the result is visible in the morning card.

- **wild: Sampo predicts the cost of a task before starting it** — PERFORMANCE — value 3 — effort S — risk low — category: cost
  Why: If Sampo can estimate "this L task will cost ~50k tokens and ~4 min" before starting (based on file count, test count, local-model pass rate), the user can approve or skip it. This turns cost from a surprise into a decision.
  Done when: on 10 tasks, the predicted cost is within ±30% of actual cost; the prediction is shown in `sampo task show` before the lane starts.

- **wild: Sampo learns which tasks are "cheap wins" from history** — PERFORMANCE — value 4 — effort M — risk med — category: throughput
  Why: If Sampo tracks which task types (by file pattern, test count, model used) historically finish in <2 min with <10k tokens, it can *prioritize* them in the queue. This is a learned scheduling heuristic that compounds: the more tasks it runs, the better it predicts.
  Done when: on a 10-task batch, the "cheap wins" (predicted <2 min) are all landed in the first 30% of wall-clock time; `sampo bench --schedule` shows the priority order matched the actual completion order.

Next question: Which of the existing performance mechanisms (caching, incremental tests, local-model routing) are already partially implemented in the codebase, and what is the gap between "exists" and "used in every session"?
Next question: What is the current p50/p99 wall-clock time for a single S/M task from queue to landed, and what is the single largest time sink (tests, model calls, merge-train wait, idle)?
