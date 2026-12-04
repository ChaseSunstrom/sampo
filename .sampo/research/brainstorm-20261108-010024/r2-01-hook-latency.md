# Brainstorm — lens: hook latency

- **Give Kalevala session children a minimal hook set** — PERFORMANCE — value 4 — effort S — risk med — category: hooks
  Why: T-3843 just added headless Claude sessions per tower step (no file-editing tools, spend cap, waves of K). Assumption: they load the full interactive hook stack, so every tool call pays for context injection and drift checks they don't need. The Ward still runs.
  Done when: with `SAMPO_CHILD=1`, bench shows the child's hook set emits at most 1 KB and the Ward canary still blocks, and a tower step's wall time drops in a before/after run.

- **Measure the host's empty-hook floor and report Sampo's share above it** — FIX — value 4 — effort S — risk low — category: bench
  Why: the open question is the p95 budget. `bench_hooks.py --runs 20` gives one noisy number. Assumption: spawn cost is a large fixed part and nobody has subtracted it.
  Done when: the bench prints `floor X ms, Sampo +Y ms` per hook, and the gate threshold is stated as Y.

- **Judge hook regressions with interleaved A/B runs** — FIX — value 3 — effort M — risk low — category: bench
  Why: 20 sequential runs on a loaded box (lanes, funnel, Ollama) cannot separate a 15 ms change from noise. Assumption: the gate flakes today.
  Done when: bench runs old and new builds alternately, applies a rank test, and a planted 20 ms sleep fails it while a no-op change passes in 10 consecutive reruns.

- **Merge each event's hooks into one dispatcher process** — PERFORMANCE — value 5 — effort M — risk med — category: hooks
  Why: Claude Code starts one process per matching hook, so N hooks on one event means N interpreter starts. Existing ideas (native binary, warm daemon) are bigger changes. This one is a plain consolidation.
  Done when: `sampo hooks list` shows one command per event, with the same outputs on the recorded payload corpus and the Ward verdicts byte-identical.

- **Start hooks with `python -I -S` from a precompiled zipapp** — SECURITY — value 3 — effort S — risk med — category: startup
  Why: `-I` also matches the untrusted-cwd rule (no planted `json.py`). `-S` skips site-packages scanning. Assumption: imports and site init are a measurable share of a hook's wall time.
  Done when: bench shows a median drop in ms with identical outputs, and a `json.py` planted in the cwd is not imported.

- **Replace `git` subprocess calls in hooks with direct reads of `.git` files** — PERFORMANCE — value 4 — effort M — risk med — category: hooks
  Why: assumption: hooks shell out for branch, HEAD and dirty state, and each spawn costs several ms plus a lock on the index. Reading `HEAD`, refs and the index mtime directly gives the same facts.
  Done when: a spawn counter shows 0 git children in the hot hooks, with the same branch and dirty answers across a worktree and lane fixture.

- **Gate every hook on a spawn budget** — CLEAN — value 3 — effort S — risk low — category: gates
  Why: a hook that calls `fm`, which calls python, which calls git, hides its cost in a chain.
  Done when: the bench records child processes per hook and fails above the committed number (1 by default).

- **Serve slow hook facts stale-while-revalidate** — PERFORMANCE — value 4 — effort M — risk med — category: cache
  Why: map and digest style facts change with HEAD, not per call. Assumption: they are recomputed inline.
  Done when: a hook returns the cached fact keyed on HEAD plus index mtime in under 5 ms, a background refresh updates it, and a stale-by-one-commit fixture is marked stale in the output.

- **Memoise Ward verdicts by command hash and ruleset hash** — PERFORMANCE — value 3 — effort M — risk high — category: guard
  Why: repeated commands (`git status`, test runs) are re-judged every time. The key includes the ruleset digest, so any rule change drops the cache. Only allow verdicts are cached, never blocks.
  Done when: the differential fuzz shows no verdict differing from the uncached Ward, and the canary still blocks after a ruleset edit.

- **Pre-touch hook files at SessionStart** — PERFORMANCE — value 2 — effort S — risk low — category: cold start
  Why: assumption: the first hooks of a session, after boot or a lane spawn, pay cold page cache for the pyc and state files, so first-call p95 is worse than the steady state.
  Done when: bench reports first-call and steady-state separately, and the gap closes to under 20% after a drop-caches run.

- **Generate a hooks reference from the bench** — FEATURE — value 3 — effort S — risk low — category: docs
  Why: docs and developer experience are thin. One generated table per hook: event, matcher, p95 over floor, bytes injected, guard role, off switch.
  Done when: `sampo hooks doc` regenerates the table, and `sampo doctor` flags a hook missing from it.

- **wild — Checkpoint-restore a warm interpreter per hook** — PERFORMANCE — value 4 — effort L — risk high — category: startup
  Why: wild. A CRIU or fork-server image with imports done is restored per hook, with no resident daemon to attack. The test-suite zygote was measured and dropped (4.5%), but that measured test CPU, not hook wall time.
  Done when: a prototype beats the `-I -S` zipapp on hook median by at least 30%, or the result is recorded as a no.

- **wild — Hook rush hour: shed non-guard work when 50 lanes are live** — PERFORMANCE — value 3 — effort M — risk med — category: load
  Why: wild. Under load the injection hooks check run-queue pressure and skip themselves with a one-line note, while the Ward always runs.
  Done when: under a synthetic load of 50 busy lanes, the Ward p95 stays within 1.2× its idle value and the skipped-injection count is logged.

- **wild — Hook a replay of the user's last day, scrubbed** — SECURITY — value 3 — effort M — risk low — category: privacy
  Why: wild. Recorded hook payloads make the best bench corpus, but they contain paths and secrets. A local scrubber redacts them before storage, so the corpus never leaves the machine and stays safe to commit as fixtures.
  Done when: a canary secret in a payload never appears in the stored corpus, and the bench runs on it.

- **Hold hook state readers off the lock path** — PERFORMANCE — value 3 — effort S — risk med — category: concurrency
  Why: assumption: with 20+ lanes writing the ledger, a hook that takes a shared lock waits on writers.
  Done when: a stress test with 30 writers shows reader p95 unchanged from the idle case, using atomic-rename snapshots.

Next question: What fraction of a typical tool call's wall time is hook time, and which two hooks account for most of it on real session transcripts?
Next question: Does any hook mutate state on the hot path that a dispatcher merge or a cache would reorder, and is there a test that would catch it?
