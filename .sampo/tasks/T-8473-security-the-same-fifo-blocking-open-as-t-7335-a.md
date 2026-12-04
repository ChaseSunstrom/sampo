---
id: T-8473
type: SECURITY
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-29T23:57:46Z
updated: 2026-12-03T18:38:09Z
asked: derived
---
# SECURITY: the same FIFO-blocking open as T-7335 at lib.py:1285 (O_NOFOLLOW only),…
## Raw request
> SECURITY: the same FIFO-blocking open as T-7335 at lib.py:1285 (O_NOFOLLOW only), selfgate.py:216 (keyfile, fstat after a blocking open), smith.py:7233 (O_NOFOLLOW without O_NONBLOCK) and smith.py:10881 (plain open of a jobs .jsonl): add O_NONBLOCK and an fstat S_ISREG check, each with a FIFO test (T-7335 siblings)
## Interpretation
Reading 1 (chosen): four opens that can hang forever on a FIFO get the T-6328 / train.py pattern (O_NONBLOCK plus O_NOCTTY where it reads, then fstat S_ISREG before any read, a non-regular file refused): lib.py lib-admit staged card read (os.open with O_NOFOLLOW only, about line 1285), selfgate.py _secret key file read (about line 336, fstat is after a blocking open), smith.py _hold_file (about line 7254, O_NOFOLLOW without O_NONBLOCK) and smith.py unfinished() journal read (about line 11088, plain open of code/<task>.jsonl), each with a FIFO test that fails by timeout today. Line numbers have drifted from the capture; grep the call, not the number. Reading 2 (ruled out): sweep every open() in smith.py (events.jsonl readers at about 6356, 11009, 11984 and others) in one go, because the capture names four sites and one-sibling-class review rounds are cheaper when the scope is the named four plus a list of the rest captured as a follow-up; a builder may extend only to an identical hazard on the same function. Duplicate note: T-8481 is a second capture of the same four sites (same scope, priority urgent); landing this closes both, close T-8481 as covered by it.
## Assumptions (confidence)
## Acceptance criteria
- [ ] lib admit of a staged card path that is a FIFO exits non-zero with a refusal and never blocks — verify with `python3 plugin/tests/run.py test_fifo_siblings -k LibAdmit`
- [ ] selfgate._secret() returns None for a keyfile that is a FIFO and never blocks — verify with `python3 plugin/tests/run.py test_fifo_siblings -k SelfgateKey`
- [ ] smith._hold_file raises its changed error for a FIFO and smith.unfinished() skips a journal that is a FIFO, neither blocks — verify with `python3 plugin/tests/run.py test_fifo_siblings -k Smith`
- [ ] the existing suites around the four sites stay green — verify with `python3 plugin/tests/run.py test_selfgate test_library test_smith_adversary`
## Non-goals
## Approach (options → choice → why)
Option 1: edit each of the four sites inline with the train.py _phase tail pattern (O_NONBLOCK | O_NOCTTY | O_NOFOLLOW, fstat S_ISREG, close and refuse otherwise) and add one test per site; likely outcome: smallest diff, four copies of three lines. Option 2: use-what-exists: a shared helper in core.py (or reuse an existing safe-open helper if grep finds one) called from the four sites, e.g. open_regular(path, flags, mode) returning an fd or raising OSError(EINVAL) for a non-regular file; likely outcome: one tested place for the rule, a small refactor of four call sites, and later siblings are one line. Option 3: do-less: only add O_NONBLOCK to the opens and rely on the later fstat checks that already exist at selfgate and _hold_file; fails if: lib.py and the jobs journal read have no S_ISREG check, so a character device or /dev/zero would still be read endlessly, and the issue asks for S_ISREG explicitly. Option 4: wrap each open in a timeout thread or alarm; fails if: a blocked open in a thread leaks the thread and a signal alarm is unsafe in the hooks that call selfgate. Choice 2 (60%): a helper keeps the rule in one place with one test of its own, and each site keeps its own FIFO test; fall back to Option 1 if grep shows core.py is unsuited as the home (import cycle with selfgate, which hooks load).
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write plugin/tests/test_fifo_siblings.py first: one class per site (LibAdmit, SelfgateKey, SmithHoldFile, SmithUnfinished), each makes a mkfifo at the path, runs the call in a child process with a 20 s timeout (as test_claude FifoRefused does) and fails on timeout; run it red  <- CURRENT
2. [ ] Add the shared regular-file open helper (O_RDONLY, O_NOFOLLOW, O_NONBLOCK, O_NOCTTY, fstat S_ISREG, refuse otherwise) where selfgate and smith can both import it without a cycle, with its own test; apply it at lib.py (lib admit), selfgate.py _secret, smith.py _hold_file and smith.py unfinished() (journal read keeps its first-line and last-64KB reads from the descriptor)
3. [ ] Run the new tests green, then test_selfgate, test_library, test_smith_adversary and the other suites naming _hold_file; grep smith.py for the remaining plain opens of state files and capture each class as one follow-up task (sampo capture --source discovered); close T-8481 as covered
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_fifo_siblings -k LibAdmit` → ✗ exit 1 · run.py: no test matches test_fifo_siblings with -k LibAdmit [ran] [world c30dcdb9a4] (2026-12-03T18:38:09Z)
- (ac 2) `python3 plugin/tests/run.py test_fifo_siblings -k SelfgateKey` → ✗ exit 1 · run.py: no test matches test_fifo_siblings with -k SelfgateKey [ran] [world c30dcdb9a4] (2026-12-03T18:38:09Z)
- (ac 3) `python3 plugin/tests/run.py test_fifo_siblings -k Smith` → ✗ exit 1 · run.py: no test matches test_fifo_siblings with -k Smith [ran] [world c30dcdb9a4] (2026-12-03T18:38:09Z)
- (ac 4) `python3 plugin/tests/run.py test_selfgate test_library test_smith_adversary` → ✗ exit 1 · Ran 124 tests in 207.9s (32 jobs, 16 at a time; slowest: LibrarySuggest 4s, ShaderLooks 3s, LibSources.test_source_swap_is_locked_and_rm_clears_strays 3s; cpu 46.5 s; waited 159 s of 208 s wall for a slot (77%), 1399 s summed over jobs; left free slots to others: a priority run 15 s of 208 s wall); 18 more green in the cache / FAILED (1 classes: test_selfgate.BaseCache) [ran] [world c30dcdb9a4] (2026-12-03T18:38:09Z)
## Log
- 2026-11-29T23:57:46Z created
## Follow-ups captured
