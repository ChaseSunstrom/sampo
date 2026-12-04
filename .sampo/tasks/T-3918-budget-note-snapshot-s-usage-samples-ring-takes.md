---
id: T-3918
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/budget.py, plugin/lib/sampo/core.py, plugin/tests/test_budget.py, plugin/tests/test_core.py]
depends_on: []
source: discovered
created: 2026-11-08T13:49:01Z
updated: 2026-12-03T16:58:14Z
---
# budget.note_snapshot's usage-samples ring takes a thread lock only; two processes…
## Raw request
Widened tonight (night pass): budget.note_snapshot's usage-samples ring (budget.py:356-366) trims under an in-process lock only, so a line another process appends between the read and the atomic rename is lost; core.append_line (core.py:4226) has no flock; Brief.set_section/_append_line (core.py:5984) read then write the section. Take one flock across each read-modify-write. First confirm no caller already holds a lock outside (save_brief is a bare write_atomic; many CLI paths hold c.lock(p.dir), the statusline and hooks may not). Two-process and two-writer tests red first.
## Interpretation
Reading 1 (chosen): every read-modify-write on a shared append file takes one cross-process flock: the usage-samples ring in budget.note_snapshot (append, read all, trim, atomic rename), core.append_line (tail check then write), and the task brief Log section (Brief._append_line reads the section then save_brief rewrites the file), so two processes lose no row and two Log writers both survive. Reading 2 (ruled out): only widen the ring's in-process threading lock, because the loss is between processes (statusline renders, sessions, runner), which a thread lock cannot see.
## Assumptions (confidence)
## Acceptance criteria
- [ ] Two processes appending to the usage-samples ring while it trims lose no row — verify with `python3 plugin/tests/run.py test_budget -k RingTwoProcess`
- [ ] Two writers appending Log lines to one task both survive, and append_line from two processes keeps every line — verify with `python3 plugin/tests/run.py test_core -k AppendLocked`
## Non-goals
## Approach (options → choice → why)
Option 1: one small core helper (a flock on a sibling .lock file via lock_hold, blocking with a bounded wait) wrapped around the ring's read-trim-rename and around the brief's load-modify-save for appends; likely outcome: both losses closed, a few lines each. Option 2: use-what-exists: c.lock(directory) and lock_hold already exist (T-3350 wait, T-4735); take lock_hold on '<path>.lock' for the ring and reuse c.lock(p.dir) where a caller already holds it (re-entry must not deadlock: check first); likely outcome: no new primitive, but must confirm no caller holds p.dir already or the same process self-blocks. Option 3: do-less: only fix the ring; fails if: two writers still lose a Log line, which the spec names as a done condition. Option 4: O_APPEND-only ring with no trim rewrite (trim by a rare locked compaction); fails if: it changes the file contract that tail_jsonl and samples() readers rely on. Choice 2 (70%): reuse lock_hold on a sibling lock file for the ring and for the append helpers, after confirming which callers already hold c.lock(p.dir); smallest change, same primitive the repo already trusts.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Confirm which callers of append_line, note_snapshot and Brief.append_log already hold a lock (c.lock(p.dir)) and write the two-process ring test and the two-writer Log and append_line tests, each red on the current tree  <- CURRENT
2. [ ] Take a blocking flock (lock_hold on a sibling .lock file, bounded wait) across the ring's append-read-trim-rename in budget.note_snapshot and across append_line's read-then-write, without self-deadlocking under a caller's existing lock
3. [ ] Make the Log append (Brief._append_line / append_log) reload the section under the lock before writing so a second writer's line survives; run test_budget and test_core green and sampo check --affected
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_budget -k RingTwoProcess` → ✗ exit 1 · run.py: no test matches test_budget with -k RingTwoProcess [ran] [world c30dcdb9a4] (2026-12-03T16:58:14Z)
- (ac 2) `python3 plugin/tests/run.py test_core -k AppendLocked` → ✗ exit 1 · run.py: no test matches test_core with -k AppendLocked [ran] [world c30dcdb9a4] (2026-12-03T16:58:14Z)
## Log
- 2026-11-08T13:49:01Z created
- 2026-12-03T16:57:38Z set tier=M, scope=['plugin/lib/sampo/budget.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_budget.py', 'plugin/tests/test_core.py']
## Follow-ups captured
