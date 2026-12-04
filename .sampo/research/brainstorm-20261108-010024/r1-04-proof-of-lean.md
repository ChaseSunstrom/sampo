# Brainstorm — lens: proof of lean

- **Commit a lean ratchet file that only moves down** — FEATURE — value 5 — effort M — risk low — category: reliability
  Why: `bench_hooks.py --runs 20` is a gate, but the pack names no committed numbers, and the open question is "what is the hook p95 budget in ms". A `lean.json` (per-hook p50/p95, injected bytes per event, Ward fixture count) is checked by `sampo ship`. A budget can rise only through `fm decide --kind costly` with a reason.
  Done when: a test that adds a 30 ms sleep to one hook makes ship refuse, naming that hook and its budget.

- **Prove the fast path and the full Ward agree on every command** — SECURITY — value 5 — effort M — risk low — category: guard
  Why: T-0832 (shell prefilter in front of size-gated hooks) is deferred, and speed work is the usual way a guard gets quietly weakened. Run a differential test of prefilter versus full Ward over the refusal ledger plus a generated mutation corpus. Any verdict difference fails, and only "prefilter stricter" is allowed.
  Done when: the test runs in `run.py`, and a deliberately loosened prefilter fails with the diverging command printed.

- **Add a token-turns meter: injected bytes × remaining turns** — FEATURE — value 5 — effort M — risk low — category: context cost
  Why: cache reads are about 70% of all tokens, with a median context of 278k at the first reply. A byte injected at turn 1 is re-read every turn after it, so a "10 KB budget" per event understates the cost of early injections. Compute the cost per hook from real transcripts and rank hooks by it.
  Done when: `sampo lean --tokens` prints the top 5 hooks by token-turns over the last 7 days, and it matches a hand count on one transcript.

- **Detect cache-busting injections** — FIX — value 4 — effort S — risk low — category: context cost
  Why: any per-turn text that changes early in the prompt (timestamps, counters, reordered lists) invalidates the cache for everything after it. A test replays two consecutive turns of each hook and fails if the injected text isn't byte-stable or placed at the tail.
  Done when: a hook that emits `time.time()` in its context fails the test, and all current hooks pass or are listed as known offenders.

- **Measure hooks under load and with 10× state** — PERFORMANCE — value 4 — effort M — risk low — category: hook speed
  Why: the bench runs 20 times, probably on a quiet box, while real use means many lanes plus a 2.4 GB state and 325 inbox items. Add a bench mode that pins background CPU burners and synthesises a ledger 10× its current size. The p95 is reported with the scaling exponent.
  Done when: the bench prints p95 for quiet, loaded and 10×-state runs, and fails if the loaded p95 exceeds twice the quiet one.

- **Budget each hook's imports and file reads** — CLEAN — value 4 — effort S — risk low — category: hook speed
  Why: import time and whole-file reads are the usual hidden latency. Run `-X importtime` and an strace read count per hook, with a committed ceiling for each. Heavy modules must load lazily behind the branch that needs them.
  Done when: importing a heavy module at the top of a hook fails the test, naming the module and its milliseconds.

- **Put a lean line in `sampo doctor` and the scorecard, with the two-tick rule** — FEATURE — value 4 — effort S — risk low — category: observability
  Why: the user asked for `sampo scorecard` with measures computed model-free, where a measure past its bar for two ticks becomes a task. Add the lean measures: hook p95, injected KB, Ward fixtures passing, and median first-reply context.
  Done when: `sampo doctor` prints one line such as `lean: hooks p95 38/50ms · inject 6.1/10KB · ward 212/212`, and a forced breach for two ticks files a task.

- **Fail closed for the Ward and open for everything else when a hook is slow** — SECURITY — value 4 — effort M — risk med — category: guard
  Why: a hook timeout today is probably just an error. Make the asymmetry explicit: a slow context hook is skipped for the session and logged, but a slow or crashed Ward blocks the command, with a visible one-line reason.
  Done when: a test that stalls the Ward leaves the command refused, and a test that stalls a context hook lets it run with a logged skip.

- **Replay real refusals as a guard-intact fixture that grows itself** — SECURITY — value 4 — effort M — risk low — category: guard
  Why: the Ward's tests are hand-written. Every real refusal in the ledger (redacted) becomes a fixture automatically, so the "guard intact" count rises with use and any rename or refactor, such as the Foreman→Sampo one, is judged against live history.
  Done when: the fixture count is derived from the ledger, and removing a Ward rule fails at least one replayed fixture.

- **wild — Delta-debug the injected context down to the minimum that still passes** — PERFORMANCE — value 4 — effort L — risk med — category: context cost
  Why: assumption: a nightly lane takes the per-turn injection, removes lines in ddmin style, and replays closed-task scenarios on a cheap model. It keeps the smallest set whose outcomes don't regress, then proposes the cut as a task.
  Done when: one run yields a smaller injection set with equal pass rate on 10 replayed tasks, shown as a diff.

- **wild — Draw a lean line: per-commit hook latency and injected bytes as a sparkline** — FEATURE — value 3 — effort M — risk low — category: observability
  Why: bisect-style replay of the bench across recent commits, drawn in the README or site header next to the existing live data. Regressions are visible as a visible cliff, and the story is "Sampo stays light".
  Done when: the site shows a chart for the last 100 commits, and a known slow commit appears as a spike.

- **wild — Run a "gremlin" ship: cold page cache, slow disk and low memory** — RELIABILITY (FIX) — value 3 — effort M — risk low — category: hook speed
  Why: assumption: a laptop user without fast NVMe feels hooks very differently from the dev box. Run the bench in a cgroup with an I/O throttle and `drop_caches`, and record cold-start p95 separately.
  Done when: the bench reports a cold p95 and fails over its budget.

- **wild — Show a session-end lean receipt: tokens Sampo added versus the work it blocked** — FEATURE — value 3 — effort M — risk med — category: user value
  Why: assumption: the user is paying 12 billion cache-read tokens a week and wants to see that Sampo earned its share. One line at close gives injected tokens-turns against Ward blocks and false-dones caught.
  Done when: the close prints the receipt, computed from the ledger, with a figure that matches `sampo lean --tokens`.

Next question: Which hooks run on every tool call versus once per session, and does the budget need splitting by frequency rather than one p95?
Next question: Is any Ward verdict served from a cache or daemon, so that "guard intact" must also cover a stale-cache path?
