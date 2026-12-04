---
id: T-8492
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T01:24:14Z
updated: 2026-12-03T18:43:27Z
asked: derived
---
# hooks/fast exits 1 (allow) on a Rust-side failure: a fail-open path on the PreToolUse…
## Raw request
> hooks/fast exits 1 (allow) on a Rust-side failure: a fail-open path on the PreToolUse guard, found while fixing T-6758
## Interpretation
Reading 1 (chosen): the PreToolUse shim plugin/hooks/fast passes the native binary's exit code straight through (`exit "$c"` for anything but 126/127), and when it falls back it execs hooks/hook. Claude Code reads exit 1 (and any code other than 2) as a non-blocking error, i.e. allow. So a Rust-side crash (a panic outside catch_unwind exits 101, a signal kill exits 128+n, a stray exit 1), or a Python-side crash that exits 1, lets the guarded call through. Fix: the shim answers only 0 (allow) or 2 (block); every other code, from either side, becomes 2 with one stderr line. Reading 2 (ruled out): change main.rs so every Rust path exits 2. main.rs already exits 2 on its own error paths and execs hooks/hook for everything else, and after exec the Rust process is gone, so the shim is the only place that sees the final code and the only place that also covers signal kills (OOM, SIGSEGV) that no Rust code can intercept.
## Assumptions (confidence)
## Acceptance criteria
- [ ] plugin/hooks/fast exits 2 (blocks) with a stderr line when the verified native binary exits 1, 101 or dies by signal, and when the fall-back hooks/hook exits 1 or crashes; exits 0/2 unchanged otherwise — verify with `python3 -m pytest plugin/tests/test_fast_equiv.py -q -k fail_closed`
- [ ] the stdin bytes, argv and env still reach hooks/hook unchanged and the 126/127 fall-back still runs hooks/hook when the binary cannot start — verify with `python3 -m pytest plugin/tests/test_fast_equiv.py -q -k shim`
- [ ] the hooks.json routing and doc claims about the shim still hold — verify with `python3 -m pytest plugin/tests/test_guard.py plugin/tests/test_docs.py -q -k 'fast or onFailure or hooks_json'`
## Non-goals
## Approach (options → choice → why)
Option 1: in plugin/hooks/fast, map any exit code outside {0,2} to 2 (keeping the 126/127 fall-back to hooks/hook when the binary cannot start) and run the fall-back hooks/hook as a child (not exec) so its stray codes map too; likely outcome: closes both the Rust and the Python crash paths in about 10 lines of sh, costs one extra fork on the already-slow Python path. Option 2: use-what-exists: rely on the existing onFailure=block in hooks.json; likely outcome: that setting covers timeouts and spawn failures, not a hook that ran and exited 1 (the guard's own comments say Claude Code reads exit 1 as allow), and sampo code/headless runs may not read it at all. Option 3: do-less: only make main.rs wrap the whole body in catch_unwind and exit 2; fails if: a signal kill or an exec'd Python crash still exits non-2, and the shim still passes it through. Option 4: make hooks/hook always exit 0 or 2 and leave the shim; fails if: the Rust binary's own panic (101) or kill (137) still reaches Claude Code unchanged. Choice 1 (80%): one place that sees the final code on every path, test-first with a stub binary that exits 101, 1 and kills itself, and a stub hook that exits 1.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write the failing tests first in plugin/tests/test_fast_equiv.py (names contain fail_closed): a verified stub binary that exits 1, one that exits 101, one that kills itself with SIGKILL, and no binary with a stub hooks/hook that exits 1; each must exit 2 with a stderr line; also pin that exit 0 and 2 pass through and that the 126/127 fall-back still runs the hook. Run them red.  <- CURRENT
2. [ ] Change plugin/hooks/fast: after the binary returns, exit 0 or 2 as is, fall back on 126/127 as before, and turn every other code into 2 with one stderr line; run the fall-back hooks/hook as a child and apply the same mapping. Update the existing passthrough test that expects a stub hook's exit 3 so it uses 0 or 2. Keep stdin, argv and env untouched.
3. [ ] Run plugin/tests/test_fast_equiv.py, test_guard.py, test_hooks.py and test_docs.py in full; update the header comment of plugin/hooks/fast and any doc line that says the shim passes the exit code through; check the bench shows no timing change on the fast path (the fast path adds no fork).
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 -m pytest plugin/tests/test_fast_equiv.py -q -k fail_closed` → ✗ exit 5 · 70 deselected in 0.44s [ran] [world c30dcdb9a4] (2026-12-03T18:43:27Z)
## Log
- 2026-11-30T01:24:14Z created
## Follow-ups captured
