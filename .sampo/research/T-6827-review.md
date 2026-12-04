**Verdict: changes needed.** One MEDIUM bypass of the verb exclusion (criterion 3 not met for path-prefixed or nested verbs). Two MEDIUM adversary findings on the /tmp probe cache. Everything else is LOW or a lead. I did not run any tests (read-only).

## lens: adversary
- MEDIUM — plugin/lib/sampo/killsafe.py:157-158 — `_SAMPO_STATE`'s lookbehind `(?<![\w./-])` misses `/usr/local/bin/fm lane status`, `./fm …` and `bin/sampo …`. Nested calls (`make check` → `fm`) are not seen at all, so a live-state verb runs inside the namespace and judges outside leases dead. Repro: `pidns_argv(["bash","-c","/usr/local/bin/fm lane status"], "/usr/local/bin/fm lane status")` returns the unshare-wrapped argv. Fix: match the basename of argv[0] and of each token, not a text regex. Confidence: high (read, not run). Siblings: core.py:3247, run.py:3348 (same exclusion callers).
- MEDIUM — plugin/lib/sampo/killsafe.py:179-192 — the probe cache is a predictable /tmp name (boot_id is world-readable), opened "w" with no O_NOFOLLOW or O_EXCL. Another local user can plant a "0" file so the victim's verbs run with isolation off, or plant a symlink so the probe truncates the victim's file. Repro: as user B, `echo 0 > /tmp/sampo-pidns-$(cat /proc/sys/kernel/random/boot_id)`; as user A, `pidns_ok()` returns False. Fix: O_NOFOLLOW|O_EXCL, or a per-uid 0700 directory. Confidence: medium. Siblings: core.py:2508 and louhi.py:4268 use the same temp-dir pattern (not checked for the same write).
- LOW — plugin/lib/sampo/ideas.py:193, 199 — inside a userns every unmapped uid reads as 65534, so a 0755 ancestor owned by another local user passes as root's. Fix: do not accept overflow owners; resolve safe_root before entering the namespace. Confidence: medium. Siblings: none found (grepped `_overflow_uid`).
- Lead, not a finding (no reproducer): plugin/tests/run.py:2807 with the "0" argument at run.py:3346 skips BOOT's parent check. A SIGKILL of run.py between unshare's fork and the prctl at run.py:2804 orphans the class. Fix: pass a pipe that run.py holds and exit on EOF.

## lens: maintainer
- LOW — plugin/tests/test_ship_waits_for_ship.py:476-497 — the scan matches only raw `os.kill(x, 0)`. `core._alive` (core.py:2685) and `killsafe.alive` are invisible, so a new ship or verify wait calling `c._alive(pid)` passes. No current site does. Repro: add `def ship_wait(p): return c._alive(p)` to a lib module; the test still passes. Fix: flag calls to `_alive` and `killsafe.alive` outside the allowlist. Siblings: lanes.py:12124, hooks.py:2021.
- LOW — plugin/tests/test_run_isolation.py:655-657 — the "lease holder outside" test is a bare `python -c` with `os.kill` on the sentinel, not a lanes call. It proves the regex, not that `lanes._pid_alive` (lanes.py:12124) sees the holder. Fix: run `lanes._pid_alive(PID)` inside the unwrapped argv.

## lens: performance (run.py touched, T-6168)
- LOW — plugin/tests/run.py:3352-3353 — namespaced workers set FOREMAN_FORK_CLI=0, so each fm call in the suite cold-starts an interpreter. The logged decision says "runs slower" with no numbers. Fix: record suite wall time with and without it before merge.

## lens: intent
- ok. alive(1) is False because criterion 31 asks for it.

## Acceptance criteria
1. Test workers in the namespace: met in code (run.py:3345-3348); not run.
2. Verify commands get the namespace and a one-line note: met in code (core.py:3247-3261); other callers (check gates, evidence --run, train gate) not traced past `_run_bash`.
3. Verbs that read live state never run inside: **not met** for path-prefixed and nested verbs (adversary MEDIUM).
4. `alive()` False for non-int, 0, 1, negatives; True only for a live plain pid: met (killsafe.py:32-46); TheAlive present; not run.

## Implicit decisions
- Verify commands' background processes die when bash exits (namespace teardown).
- Namespaced workers skip the warm fork server.
- Probe cache lives in the temp dir, per boot, with a 20 s timeout.
- Overflow-uid ancestors are trusted inside a namespace.

## Not checked
- Tests not run. Sinks cleared by reading: ideas.py:279/434/443, pilotsig.py:286/1121/1124, sandbox.py:285/287, cli.py:14204, run.py:2973 (a /proc child of unshare), and the test cleanups at test_run_isolation.py:151/187 (mkdtemp roots). Callers of `kill_other`/`killpg_other` (killsafe.py:134-148) were not traced. Docs, CHANGELOG and macOS not checked.

Noticed:
- core.py:2732: `same_process` falls back to pid-only `_alive` when a marker has no ticks.
- killsafe.py:134-148: `kill_other` and `killpg_other` have no ownership check.
- Namespace teardown kills verify background servers: a CHANGELOG line.
