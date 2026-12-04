**Verdict:** changes needed. The two test edits are sound and fix the T-3815 inherited-method cause, but the batch's other named failures are untouched and unverified.

## intent: changes needed
- MEDIUM — plugin/tests/test_child_launch.py:406 (LaunchSites), plugin/tests/test_suite_hygiene.py:173 (DeadFunctions), plugin/tests/test_gate_ledger.py:213, and the T-7569 test_site_sampo/test_site_sections tests — the diff (two files, 43 lines) changes none of them, so the batch is only partly done — fix: run the five verify commands on this branch and record the output, or split the untouched items into their own tasks — confidence: high — siblings: none found beyond the named tests.

## adversary: ok
No findings. Destructive sinks, all cleared. None is in the diff, which adds only a docstring and a class split.
- fastbuild.py:681, 706, 756: rmtree on mkdtemp or build dirs with ignore_errors; rmtree refuses symlinks.
- fastbuild.py:781, 919: unlink of the mkstemp temp file; 919 is guarded by `if tmp:`.
- fastbuild.py:791: unlink of `.sampo-fast-*` regular files; it removes the entry, not a link target.
- pilotsig.py:286, 306, 309: core.kill_group reaches killsafe.killpg (killsafe.py:98-104), which sends nothing for non-int, pid<=1 or unstarted pids, so a Mock, None, 0, 1 or -1 is refused.
- recover.py:187: removes only the path journal() wrote, behind the _OWN guard.

## Acceptance criteria
- T-7210: not verifiable from the code; the diff does not touch test_gate_ledger.py:213. cli.py:10747 now logs accept:audit gate_refused, so the test may already pass.
- T-7555: partly met. The RecoverJournal split (test_recover.py:48) and the "reruns:" docstring (test_fast_equiv.py:741) clear the inherited_tests rule (test_suite_hygiene.py:54-80, traced by hand). LaunchSites and DeadFunctions are untouched and not verifiable.
- T-7569: not met by the diff; not verifiable.

## Implicit decisions
- test_recover fixed by moving tests to a new class; test_fast_equiv fixed by a docstring exemption.
- The "reruns:" exemption is taken on the docstring alone, with no check that the rerun is intended.
- Tests that inherited from the fixture now run once, not three times; not measured.

**Not checked:** no shell, so no test runs or git. Not checked: other test files for inherited-method violations, test_site_* files, and the past nit at test_recover.py:784 (now about 873).

**Noticed:** T-7210's "no code logs it" premise is stale (cli.py:10747). The StuckRevert.stuck nit cites line 784, which has moved.
