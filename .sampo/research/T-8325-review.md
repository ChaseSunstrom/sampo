# T-8325 review (sampo:fm-reviewer, intent + adversary + edge; no Bash, tests not run by reviewer)

Verdict: approve with nits. Two LOW findings, both real but narrow. No criterion verified by execution in the review pass.

## adversary
- LOW plugin/lib/sampo/core.py:8316 — write_scratch returns a path rebuilt by name after the fd write. If .fm-scratch is swapped for a link after the write, the returned path (passed to `sampo task plan --file`, core.py:8356) resolves outside the repo. Same-user race. Fix: lstat .fm-scratch and compare inode with the fd, or return a path from the fd. Siblings: core.py:8331, pilotsig.py:536, lanes.py:1177.
- Destructive sinks cleared: lanepilot.py:2310/2347 (tid regex, realpath and islink checks), lanepilot.py:2996/3001/3018 and pilotsig.py:289/309/312 (killsafe only signals a positive int pid > 1), readme.py:881 (slug charset, fixed views), core.py:4196 (O_EXCL under dirfd).

## intent
- LOW plugin/tests/test_task_reads.py CoveredSwitch — criterion "restores FOREMAN_NO_COVERED on exit" has no new test; restore happens via helpers.py:404-418. Fix: add a restore assertion or narrow the wording.

## edge
- nit plugin/tests/test_cli.py:2511-2513 — ScratchSwap accepts ScratchLinked or silent success; it asserts nothing written outside, not which safe outcome happened.
- No dir_fd fallback is verified; the path check keeps the TOCTOU there (logged decision).

## Acceptance criteria
- AC1 SensitiveFix: not checked against lanepilot._defer_rest in the review pass.
- AC2 Round6 + test_playbook_machinery: met (test_playbook_machinery.py:313-314).
- AC3 CoveredSwitch: tip binding met by cli._others_merged_in; restore half not separately tested.
- AC4 ShotsHome: met by readme.py:816-839; ScratchSwap does not enforce "refused".

## Not checked
- test_private_sink_inventory REVIEWED_UNROUTED (+4 −2); edge matrix (no TTY, macOS, non-ASCII, two sessions); performance NUMBERS for lanes.py.
