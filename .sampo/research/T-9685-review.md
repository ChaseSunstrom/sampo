T-9685 fm-reviewer pass on the current tree (changes needed; findings and dispositions)

intent HIGH serve.py:2387: a usage-limit or refused exit with commits is stamped returned (resume is False for hit/refused, so
  `if worked and not resume` stamps it). Disposition: decided, kept (decisions 23:52 and 00:00: AC1 says any worker exit with
  commits; a queued resume alone is no return). Reviewer's HIGH cited HEAD ed7779's message, which the 23:52 decision supersedes.
intent LOW test assert_returned did not assert lanepilot.gate: FIXED (test asserts gate == "").
adversary MEDIUM _stamp_kept_returns checks only worker_proc: a live builder_proc with no worker_proc is stamped.
  Disposition: decided (decision 23:45): a live lead session holds no lane; AC3 test "live lead with no worker stamped".
adversary destructive sinks (pilotsig, serve kill/unlink paths): all cleared by the safe() int>1 gate or a fixed path.
edge MEDIUM _stamp_worker wait=0 on LockTimeout leaves worker_proc unset: the same defect as T-9738 (open, its own task).
noted: _clear_return's non-resume path waits LOCK_WAIT (pre-existing); the run start runs one git per kept lane with work
  (about 59 calls with 59 held lanes), not measured: captured as a PERF task.
