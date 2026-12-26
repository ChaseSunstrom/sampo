# T-14324 · Smaller guard changes with behavioral checks

## Decision on December 17

Keep Python responsible for all four guarded tools. Before adopting a native branch, measure the whole hook and prove its effects on the same inputs. The first deliverable is four runnable comparisons in `plugin/tests/test_fastpath.py` on 5a089e9fda. None of these tests executes a tool command or applies a proposed file edit.

The recorded Bash medians in [DECISIONS.json](../plugin/native/DECISIONS.json) are 38.521 ms of CPU for Python and 42.465 ms with the native launcher falling back to Python. That is a 10.2% penalty for this particular case. The proposed 3 ms tokenizer is an estimate. [The older ranking](../research/rust-port.md) profiled session startup and compaction. It does not establish the capture's projected 230 minutes of daily savings. The measured 161,121-call sample in `BashEdit` makes Bash the first useful comparison.

## Reproducible starting point

The sample is limited to the newest 150 Sampo transcript files, matching the exact Sampo checkout, with file edits further restricted to its plugin directory. The tests retain the common field combinations below. All values are replaced with harmless fixture values. Counts refer to occurrences of each projected field combination and can include repeats. A separate synthetic control exercises a refusal. Keep raw history, real paths and commands out of the fixture.

With Cargo and the locked dependencies available, run `CARGO_NET_OFFLINE=true SAMPO_NO_TEST_CACHE=1 SAMPO_NO_JOIN=1 python3 plugin/tests/run.py test_fastpath.GuardReplay test_fastpath.BashEdit test_fast_equiv.WarmIndex test_fast_equiv.Outward.test_schedulers_and_guarded_tools_defer`. Require 14 passes and zero skips. A missing executable is a coverage gap. For one row, run `python3 plugin/tests/run.py test_fastpath.GuardReplay.test_bash` with the indicated method in place of `test_bash`.

| Work | Owner and input | Isolated change to evaluate | Test and stopping condition |
|---|---|---|---|
| G1 | Hook maintainer, Bash, 57,718 description and command pairs | Profile the parse and lookup stages of `hooks._pre_tool_use`. Prototype read-only classification in a private test harness. Keep rules, writer checks, attribution, last-command and pause records in Python. | `test_bash` checks status and missing command text. Retain the marker and shell tests. Stop on the first changed refusal or state file. |
| G2 | Hook maintainer, Monitor, 1,002 description and command pairs | Profile the existing Monitor normalization before shell judgment. Preserve the distinction between a missing key and a non-string command, the Monitor origin and background handling. Depends on G1. | `test_monitor` plus `python3 plugin/tests/run.py test_hooks -k test_a_monitor_command_is_guarded_like_bash`. Include websocket and foreground wait controls. Stop if origins or diagnostics differ. |
| G3 | File guard maintainer, Edit, 570 path, old text, replacement and replace-all records | Time path resolution separately in a disposable repository. Exercise a normal edit, a protected configuration and a symlink. Keep authorization, leases and notes in Python. May be evaluated independently of G1. | `test_edit` pairs an existing source file with a protected configuration. Add a symlink fixture before implementing any optimization. Reject stale path results after a target change. |
| G4 | File guard maintainer, Write, 28 path and content pairs | Compare new and existing destinations. Repeat after replacing the parent directory with a symlink. Depends on G3. Avoid caching decisions across calls. | `test_write` compares a new source file with protected configuration. Reject any unexpected file effect, permission, diagnostic or ledger difference. |

## Integration and rollback

Astra owns comparison and integration. Each slice starts with `fmguard.check` as an independent reference. `test_fast_equiv.Base.pair` also compares process status, stdout, stderr and normalized state on fresh copies of the same scratch home. It validates ledger links before normalizing them. Both sides can share a bug, so the test independently pins both the guard decision and the hook exit code. Eight cases cover four shapes and four adverse inputs. They do not establish parity on arbitrary payloads.

Budget one CPU pair, no GPU or paid calls, 1–2 engineer hours per profiling slice and a separate review for any candidate implementation. Use 30 alternating warmed pairs per shape after a cold control. Record full-process CPU and wall p50/p95, refused and deferred fractions and mismatches. Require zero behavioral differences, at least 15% median total CPU reduction on the measured mix and at most 5% p95 wall regression. These are proposed admission thresholds. No speed gain has yet been measured. Keep the existing fallback in `plugin/native/crates/sampo-fast/src/main.rs` on ambiguous input or insufficient proof. A change to the guard, payload schema, hook or native binary invalidates the comparison.

Integrate one tested change at a time on the current build. Preserve all permission checks and obtain the ordinary review of any protected change. Stop a slice on the first parity failure and save its sanitized reproduction. After three identical failures keep it blocked for the integration owner. Revert a failed change with `git revert <slice-commit>` on a fresh repair branch. Re-run the parity group before another attempt. Undo this test expansion alone with `git revert 5a089e9fda`. The operational hook is unchanged.
