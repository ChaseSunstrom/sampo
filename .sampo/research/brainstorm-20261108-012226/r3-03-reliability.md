# Brainstorm — lens: reliability

- **Classify a miss by probing the filesystem, not reading stderr** — FIX — value 5 — effort M — risk low — category: classifier
  Why: 15 of 18 ledger misses are Sampo's own moved modules, yet `_MISSING` (hooks.py:4029) matches three stderr strings. The classifier should ask whether the named module or file exists under another path (a glob, then `git log --follow` for a rename) and return `path-moved` or `truly-absent`.
  Done when: a `miss-classifier` arm, run against the 18 ledger misses plus 10 planted renames, labels every Sampo-internal rename `path-moved` with the new path and every absent tool (`bc`, `pytest`) `absent`, with no stderr-text match required.

- **Give every arm a tri-state verdict with a reason code** — FEATURE — value 4 — effort S — risk low — category: exam harness
  Why: the arms are zero-token code, so a crash can look like a fail or an empty result like a pass. A crashed arm needs its own state, shown separately in `sampo exam scorecard`, so Mission 1 never grades #5 on noise.
  Done when: an arm forced to raise yields `arm-error:<code>` in `exam.jsonl`; scorecard counts it as neither pass nor fail and prints the number of errored cells.

- **Checkpoint the exam per scenario so a capped session resumes** — FEATURE — value 4 — effort M — risk low — category: exam harness
  Why: Kalevala books timeouts at the cap, and a killed run currently loses everything. Each scenario's result should be written atomically, keyed by scenario id and code hash, so a re-run does only the missing ones.
  Done when: killing `sampo exam` at a random scenario and re-running finishes the rest, and the final file is byte-identical to an uninterrupted run.

- **Author scenarios one kind per child, with a runnability gate** — FEATURE — value 4 — effort M — risk med — category: exam authoring
  Why: assumption: one child writes all four #5 kinds. A truncated or malformed output then loses every kind, and "a session that files nothing failed". One child per kind, validated against the scenario schema, accepts what is valid and retries only what is missing.
  Done when: with one of four authoring children killed mid-output, the run files the other three kinds' valid scenarios and re-asks only for the fourth.

- **Preflight the trial folder for exec ability, space and a reaper lease** — FIX — value 4 — effort S — risk low — category: tool-build
  Why: the working directory here is `/run/user/1000`, a tmpfs that may be `noexec` and small. A staged trial or built tool run there fails with "Permission denied", which looks like a missing tool. The throwaway folder also needs a lease so a crash doesn't leave it behind.
  Done when: the trial step picks a mount where a probe script runs, names the mount in its output, and a killed trial's folder is removed by the next run.

- **Count a miss once per session before the "second session" capture rule** — FIX — value 3 — effort S — risk low — category: miss capture
  Why: `bc` appears twice in 18 misses. If a retry loop in one session counts as two misses, a FEATURE task is filed that the one-session rule was meant to prevent.
  Done when: five repeats of the same miss in one session book one miss and file no task; a second distinct session files exactly one.

- **Separate transient failures from permanent ones for fetches and installs** — FEATURE — value 4 — effort M — risk med — category: classifier
  Why: network down, a 5xx from a registry or a rate limit all end up as "tool unavailable". They need bounded retry with backoff and a `transient` label, and the fallback must run meanwhile. Only a permanent failure should reach the build rung.
  Done when: a fake registry returning 503 twice and then 200 results in a successful grant with no build; a 404 goes straight to the build/find branch.

- **Test that the capability-miss hook fails open on any input** — SECURITY — value 4 — effort S — risk low — category: hook safety
  Why: the hook runs on every stderr. A bug in `_capability_miss` must never block or crash a session, so a fuzz corpus (binary, huge, invalid UTF-8, empty) should exit 0 within the hook budget.
  Done when: 500 fuzzed payloads yield exit 0, no traceback on stderr and p95 under the existing hook budget.

- **File tower documents atomically with a durable pending slot** — FIX — value 4 — effort M — risk med — category: filing
  Why: this tower has no `gap-map.md` or `coverage.md` yet, and a cold-read failure must leave nothing filed. Write to a pending file, cold-read it, then rename. A resumed session then reads the pending slot instead of re-authoring.
  Done when: killing the filer between write and cold-read leaves no half-file at the target, and the resumed step picks up the pending slot.

- **Make `which` repair its own index on a stale hit** — FIX — value 3 — effort S — risk low — category: lookup
  Why: assumption: calling cards and tool entries can outlive their files, and 127 of 130 searches hit. A hit that points at a missing or non-executable file should be evicted, reported as `stale`, and the search rerun.
  Done when: deleting a card's target makes the next `sampo which` skip it, drop it from the index and still answer from the next candidate.

- **Run tool-find scenarios on a GNU, BSD and busybox flag matrix** — FEATURE — value 3 — effort M — risk med — category: portability
  Why: assumption: built tools and cards tend to assume GNU flags (`sed -i`, `date -d`). A tool-build or tool-find scenario should pass under all three flavours, with shims standing in for the missing ones.
  Done when: one built tool is exercised under all three flavours and the report names which assumptions broke.

- **Measure the false-resolve rate: does the same miss come back within 14 days?** — FEATURE — value 4 — effort M — risk low — category: outcome metric — wild
  Why: `miss_resolved` is 0 today, and a resolve that doesn't last is worse than none. Key each resolved miss by tool and project, and file a FIX if it recurs.
  Done when: the scorecard prints a false-resolve rate with its denominator, and a replayed recurrence flips the earlier resolve to `false`.

- **Cross-check `which` with a second, independent indexer and mark disagreements as ambiguous** — FEATURE — value 3 — effort M — risk low — category: exam validity — wild
  Why: if a lexical index and a PATH/manifest scan disagree on a tool-find scenario, the scenario's key is probably underspecified. Disagreements go to a review list instead of being graded.
  Done when: a planted scenario with two valid tools is flagged `ambiguous` and left out of the held-out score.

- **Promote the fallback when a grant goes unanswered** — FEATURE — value 3 — effort M — risk med — category: grant lifecycle — wild
  Why: a queued grant that nobody answers leaves work half-done. After N days at a stated threshold, make the running fallback the supported path, drop the grant and note it once on the morning card. A later yes re-queues it.
  Done when: a scenario with a grant ignored past the threshold ends with the fallback recorded as the chosen path and no grant left pending.

Next question: what do the exam and the miss pipeline do when the machine itself is degraded (a full disk, a read-only mount, a missing `python3 -I` path), and is any of that graded?
Next question: how often does a resolved miss recur, and does anything link the two ledger rows today?
