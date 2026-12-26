# Rewrite decision (T-10997)

Question: should Sampo be rebuilt from scratch in Rust in one shot, with every feature planned up front? Decision: **no**. Port the hot paths to `plugin/native` one slice at a time, each behind a Python parity oracle and each a single revertible commit. Confidence in this choice: about 75% (a judgment, not a measurement).

Options:
1. **Full greenfield Rust rewrite in one shot.** Rejected. Feature parity cannot be specified in one brief: the map above lists hundreds of verbs and modules. The guard, hooks and ledger format are protected core that must keep working through any cutover. Likely outcome: a large unverified rewrite with no clean rollback.
2. **Python hardening only, no Rust.** Rejected as the whole plan. It keeps the hot spots: `cpu._scan` costs 0.045 s per scan, measured by cProfile (`research/rust-port.md`). The PreToolUse Bash fast-allow costs 91 ms in Python against 3 ms native, but that figure is an estimate, not a measurement (`plugin/native/DECISIONS.json`, basis "estimate").
3. **Incremental Rust slices behind Python parity oracles.** Chosen. Each slice is measured, testable against the Python original, and reverted by one commit.

Measured limits that rule out a Rust guard rewrite: compiling the guard's 346 rules as Rust regexes takes 28 ms (regex-lite, best case) against 10.3 ms in Python's sre, so the guard's rules stay in Python (`plugin/native/DECISIONS.json`, "rejected").

First slice: the existing guard fast path, `plugin/native/crates/sampo-fast` (T-3571). It answers only the PreToolUse calls that `hooks/hook` allows silently, and execs `hooks/hook` for every other call. It mirrors 36 Python functions (`MIRRORS`). Parity oracles: `plugin/tests/test_fast_equiv.py` (the mirror hashes) and `plugin/tests/test_fastpath.py`. This slice is already shipped, so the next new slice is the `cpu._scan` port (the /proc walk, ranked first in `research/rust-port.md`). Its parity oracle is the Python `_scan` on a fixture /proc tree. That test is not written yet.

Rollback for any slice: revert its commit. For the fast path, `plugin/hooks/fast` falls back to `hooks/hook` alone when `sampo-fast` or its `.sha256` is missing or fails the checks, so deleting the binary disables it without a code change.

The full-product rebuild brief is left for a follow-up task, after the first new slice lands and its numbers are measured on an idle box.
