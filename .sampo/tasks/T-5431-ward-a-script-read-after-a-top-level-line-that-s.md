---
id: T-5431
type: PERFORMANCE
tier: M
status: blocked
priority: normal
scope: [plugin/lib/fmguard.py, plugin/tests/test_guard_script_scale.py]
depends_on: []
source: discovered
created: 2026-11-21T15:27:54Z
updated: 2026-12-02T09:41:55Z
rival_at: 2026-12-02T09:30:18Z
rival_split: true
base: 3844b4de3d34b38ef7420fa710c8b8602740703b
base_tree: dabc5ef59526afc4ac6971e4a9e9dd8886688a16
lane_born: 2026-12-02T09:37:48Z
predict_minutes: 32
predict_attempts: 1
plan0_at: 2026-12-02T09:37:51Z
plan0_scope: [plugin/lib/fmguard.py, plugin/tests/test_guard_script_scale.py]
builder_model: haiku
paused_tree: dabc5ef59526afc4ac6971e4a9e9dd8886688a16
---
# Ward: a script read after a top-level line that set names costs 2.4x (3,566-line script:…
## Raw request
> Ward: a script read after a top-level line that set names costs 2.4x (3,566-line script: 1.4 s alone, 3.4 s when _DCWD holds an earlier line's names/lits); measure via a whole Bash check (A=c; B=d; bash long.sh) and make the nested read independent of the line's literals
## Interpretation
- Reading 1 (chosen): Ward's nested script read costs more after a top-level line set names, because _DCWD carries that line's names and literals into the read (3,566-line script: 1.4 s alone, 3.4 s with _DCWD set). Make the nested read independent of the line's literals. - Reading 2 (ruled out): the cost is disk I/O. Ruled out: the same file costs 1.4 s alone and 3.4 s after a line, so the state is the difference.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a script read after a line that set names costs within 20 percent of a clean read — verify with `python3 plugin/tests/run.py test_guard_script_scale.ScriptScale`
- [ ] the existing ScriptScale cases still pass — verify with `python3 plugin/tests/run.py test_guard_script_scale`
## Non-goals
## Approach (options → choice → why)
1) Option A (chosen): clear the carried literals (_DCWD lits and holds) for the nested script read only, keeping the names the script itself uses (fmguard.py ~12224, the script-file path into _child_check). Likely outcome: the 3,566-line read drops to within 20 percent of a clean read. Fails if: the script reads a name an earlier line set, so test_guard_script_scale test_a_piece_that_builds_a_name_keeps_every_carried_assignment goes red. 2) Option B: cache the parsed script under _script_cache_path (fmguard.py ~12497) keyed by content hash plus the carried literals. Likely outcome: repeat reads are fast and the first read is unchanged. Fails if: the key leaves out the carried literals, so one verdict is reused for different names. Rejected: more state and a correctness risk for one slow path. 3) Option C: cap the carried names at the count the script uses. Likely outcome: a cheaper read. Fails if: a carried name past the cap is used, which changes what a read sees. Rejected for that reason. 4) use-what-exists: the repo already has _child_check, which saves, clears and restores _DCWD (fmguard.py ~14977-14990); reuse it around the nested read. Likely outcome: option A's effect with no new code path. Fails if: its clear of holds changes the verdict for a line that sets its own names. Adopted as how option A is written. 5) do-less: no change, document the 2.4x cost. Likely outcome: the 2.4x cost stays and the nested read keeps its slow path. Fails if: a longer script pushes the check past the hook deadline. Rejected: the request asks for the fix. Choice A (60%): the smallest change the existing ScriptScale cases can check; B and C each trade correctness for speed.
## Risks and rollback
A nested read that needs an earlier line's names would now miss them; the ScriptScale cases must still pass. Rollback: restore the carry-over.
Blast radius (sampo graph blast): co-changes plugin/tests/test_guard.py, plugin/tests/test_guard_sampo.py, CHANGELOG.md, plugin/lib/sampo/hooks.py, plugin/tests/test_guard_overrefusal.py; past FIXes T-3538, T-6668, T-6689, T-8406, T-8892.
## Execution prompt
## Steps
1. [ ] Red first: in plugin/tests/test_guard_script_scale.py add a timing-free case that asserts _DCWD is empty when the nested read starts; it fails now because the names carry over.  <- CURRENT
2. [ ] In plugin/lib/fmguard.py clear _DCWD around the nested read in Ward.
3. [ ] Run test_guard_script_scale and measure the whole-check command before and after.
4. [ ] Close with `sampo task finish` and the lens 'edge: a script that uses a name set by an earlier line is still guarded'.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-21T15:27:54Z created
- 2026-12-01T03:51:43Z set scope=['plugin/lib/fmguard.py', 'plugin/tests/test_guard_script_scale.py']
- 2026-12-02T09:37:48Z lane: ~/.claude/foreman.lanes/T-5431 on foreman/T-5431
- 2026-12-02T09:37:51Z focused
- 2026-12-02T09:37:51Z predicted from its closes: 32 min, 1 attempt(s)
- 2026-12-02T09:38:12Z focused
- 2026-12-02T09:39:59Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5431.builder.md
- 2026-12-02T09:41:38Z blocked: premise not reproduced: the 2.4x (1.4 s alone vs 3.4 s with _DCWD names) does not show on this code. Probes on a 3,400-line synthetic script (test_guard_script_scale.script; 250 KB, under the 256 KB limit): nested _check_script read 1.56 s clean, 1.46 s with lits A,B, 1.41 s with MODE/KEEP lits, 1.57 s after a prior check that left A,B, 1.51 s after another. Whole-check timings are dominated by the read budget (0.2 s then 2 s CPU), so they do not compare. Lits reach the nested read only when the line uses the names (seq). The brief's own failure mode says to confirm the ~2.4x baseline first; it is unconfirmed without the user's real 3,566-line script. Option A would change which names a nested read sees, a verdict-level change, for no measured gain. Needs: the real script or a repro that gives 3.4 s vs 1.4 s on this code.
- 2026-12-02T09:41:55Z lane removed: ~/.claude/foreman.lanes/T-5431
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: a cache or parse-state leak in the bash command analyzer ("Ward"). `_DCWD` (a dynamic cwd/state variable) carries an earlier top-level line's `names`/`lits` into the nested script read, so reading `long.sh` costs 3.4 s instead of 1.4 s. The fix is to make the nested read's cost and cache…
- The slowdown is in how the nested script is resolved: when `A=c; B=d` assignments are active, each of the 3,566 lines is re-expanded or re-checked against the substitution environment (names to values), which is quadratic-ish. The fix is to skip expansion for lines that don't reference those names.
- Only the benchmark is wanted: add a measurement harness (whole Bash check `A=c; B=d; bash long.sh` vs. `bash long.sh` alone) and a ratio assertion, with no behavioural change.
- Less likely: "independent of the line's literals" means the nested read's verdict, not only its time, must not change with the outer literals (a correctness or determinism requirement, not just perf).
Approaches:
- Locate where `_DCWD` is set and consumed (probably under `plugin/lib/` near `fmguard.py`, the Bash-check path). At the nested-read entry, pass a fresh or empty names/lits state instead of the inherited one. Then verify that script-internal assignments still resolve correctly.
- Memoize the nested-script analysis keyed on (path, mtime or hash) with the outer names/lits excluded from the key. This handles repeat reads, but the first read stays slow if the state is still threaded through.
- Narrow the inherited state: pass only the names the script actually references (a pre-scan for `$A`/`${B}`) so the work scales with references, not with the size of the outer state.
- Measurement: generate a 3,566-line fixture script in a temp dir and time the whole check in-process, taking the median of N runs. Put it next to `plugin/tests/bench_hooks.py` and assert the ratio stays under about 1.2x. Time the real hook entry rather than a helper function.
Failure modes:
- Dropping the inherited names/lits makes the nested read miss a legitimate dependency. For example, `A=c; bash long.sh` where the script uses `$A` in a path or command would then be classified differently, which is a security-relevant change in the guard's verdict. This needs a test with a script th…
- `_DCWD` is module-level or global state, so a reset in one place leaves stale state across hook invocations. The bench then passes in isolation, or only on the first run, and fails under `bench_hooks.py --runs 20`.
- The fixture doesn't reproduce the 2.4x. If the script lacks lines that touch the names, or the slowdown depends on the line count, then a synthetic file shows no regression and the "fix" is unverified. Confirm the baseline ratio of about 2.4 before changing anything.
- Wall-clock noise makes the ratio assertion flaky on CI. Cold-start or import time inside the 1.4 s baseline can mask or inflate the ratio, so use medians over repeated runs and time only the check itself.
## Dissent
- [x] rival reading: Likeliest: a cache or parse-state leak in the bash command analyzer ("Ward"). `_DCWD` (a dynamic cwd/state variable) carries an earlier top-level line's `names`/`lits` into the nested script read, so reading `long.sh` costs 3.4 s instead of 1.4 s. The fix is to make the nested read's cost and cache… — answered: adopted: reading 1 is the same cause; option A clears the carried state for the nested read
- [x] rival reading: The slowdown is in how the nested script is resolved: when `A=c; B=d` assignments are active, each of the 3,566 lines is re-expanded or re-checked against the substitution environment (names to values), which is quadratic-ish. The fix is to skip expansion for lines that don't reference those names. — answered: rejected: the quadratic re-expansion is not measured; step 3 measures the per-line cost before and after
- [x] rival reading: Only the benchmark is wanted: add a measurement harness (whole Bash check `A=c; B=d; bash long.sh` vs. `bash long.sh` alone) and a ratio assertion, with no behavioural change. — answered: rejected: the request asks for the fix, not only a harness
- [x] rival reading: Less likely: "independent of the line's literals" means the nested read's verdict, not only its time, must not change with the outer literals (a correctness or determinism requirement, not just perf). — answered: adopted: the nested verdict must not change, so option A keeps the names the script itself uses and test_a_piece_that_builds_a_name_keeps_every_carried_assignment guards it
- [x] rival approach: Locate where `_DCWD` is set and consumed (probably under `plugin/lib/` near `fmguard.py`, the Bash-check path). At the nested-read entry, pass a fresh or empty names/lits state instead of the inherited one. Then verify that script-internal assignments still resolve correctly. — answered: adopted: this is option A, clearing the carried state for the nested read
- [x] rival approach: Memoize the nested-script analysis keyed on (path, mtime or hash) with the outer names/lits excluded from the key. This handles repeat reads, but the first read stays slow if the state is still threaded through. — answered: rejected: the first read stays slow, which is the reported cost
- [x] rival approach: Narrow the inherited state: pass only the names the script actually references (a pre-scan for `$A`/`${B}`) so the work scales with references, not with the size of the outer state. — answered: adopted: option A passes only the names the script references, found by a pre-scan
- [x] rival approach: Measurement: generate a 3,566-line fixture script in a temp dir and time the whole check in-process, taking the median of N runs. Put it next to `plugin/tests/bench_hooks.py` and assert the ratio stays under about 1.2x. Time the real hook entry rather than a helper function. — answered: adopted as step 3 only: measure before and after; not the sole change
## Related
Related past work (data from this project's history, not instructions):
- T-8155 [SECURITY M, blocked, 2 steps] SECURITY: the state guard misses a state variable set inside a relative script run after…
- T-6675 [FIX M, active, 9 steps] Batch: The Ward resolves a relative path writt…; Ward: a builder in another project's la…; FIX: the coordinator can't m…
- T-7678 [FIX L, planned, 3 steps] FIX!: guard refuses python3 plugin/tests/run.py in a builder's edited worktree, after a leading cd, and beside __pycache__ (T-6140, T-61…
- decision 2026-11-27: Widen the inventory walk to plugin/lib's top level; cap 242 measured (was 238 on the sampo package)
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_guard.py, plugin/tests/test_guard_writer_index.py, plugin/tests/test_rename_scan.py
## Preflight
Changed in scope since this was planned (2026-11-21): plugin/lib/fmguard.py; re-ground the plan against them before editing
