Review of T-8304 (fm-reviewer, one pass). Verdict: changes needed before the fixes below; after them:
- intent MEDIUM: a fix round at the cap hid its findings behind "not a changes request" (fixed: relay keeps findings at the cap, test-first).
- intent MEDIUM: T-6204 says a clean verdict accepts; the code stops at the user's core yes (by design, recorded as decision; undone, needs the user's grant).
- intent LOW / latent: evolve.GUARD omits sampo/ward.py, which fmguard names; no such file exists (captured to T-6602 follow-ups).
- edge LOW: the unreadable-tip settle stamped "4 of 3" (fixed: the settle does not add a fourth try, test-first).
- adversary: no findings (kill_group, SPOOL unlink, lstat/nlink checks, realpath checks all gated).
Not verified by the reviewer: test runs (read-only).
