---
id: T-4736
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-15T17:37:22Z
updated: 2026-11-16T08:37:57Z
batch: [T-4724, T-4716, T-4713]
builder_model: haiku
base: c9f8c6e4a13a0f06c90e784164f0d718315a2270
base_tree: 80972fb1a2fb8b3d59c0abcf7d8642a7e877d034
predict_minutes: 76
predict_attempts: 1
plan0_at: 2026-11-15T17:38:31Z
plan0_scope: []
builder_returned: 2026-11-15T18:50:16Z
lane_stop: merged 2026-11-15T19:19:35Z
lane_verified: cec00e01b8d9ad04dedec41e54795716d73b9db5
verified: strong
unproven: [docs, meaning]
---
# Guard after T-4686: read-mode opens are reads, map over literals is bound, one rule for argv spawns, the script scan in…
## Raw request
> T-4724: The guard read an inline python that only reads files (open(f'/proc/{p}/cwd') style reads, os.readlink, open(...).read() on computed paths) as 'a file the script writes at a computed path' and refused it with no active task; open() with no mode or mode r is a read. Wanted: a computed-path open counts as a write only with a write mode (w, a, x, +) or an unknown mode expression. Pin with the refused command of 2026-11-15.
> T-4716: guard (after T-4686): an inline python one-liner that passes a function to map with literal project paths is blocked with the reason 'interpreter code too large to read whole', which does not describe it: bind map and pool.map over literal iterables, and give the unbound-parameter verdict its own reason; also decide one rule for a spawn of a command taken from argv (node refuses, python subprocess.run(sys.argv[1:]) allows)
> T-4713: the guard's :script bench case runs about 250 ms CPU against its 150 ms budget on the trunk (T-4686 builder's bench, before its change): either the budget row is not judged for that case or it has been over since T-4673; find which, and bring the script scan back inside the budget or set the budget from a measurement
## Interpretation
Three follow-ups to the command guard (plugin/lib/fmguard.py and its helpers) after T-4686 landed on 2026-11-15, one batch because all three are the same scan. (a) T-4724: an inline python that only reads files (open() of a computed path with no mode or mode r, os.readlink, open(...).read()) was refused as 'a file the script writes at a computed path' when no task was active. open() with no mode, or a literal mode holding none of w, a, x, +, is a read; a write is a literal write mode or a mode that is not a literal. Pin with a command of that shape (a loop over pids opening an f-string path under the proc folder's cwd entry and reading it). (b) T-4716: an inline python one-liner that passes a function to map (or a pool's map) over a literal list of project paths is refused as 'interpreter code too large to read whole', a reason that does not describe it: bind the function's parameter to each literal of the iterable as T-4686 does for loops, and give 'a parameter the guard could not bind' its own reason text. Also decide ONE rule for a spawn whose command comes from argv: node's spawn(process.argv[2]) is refused today and python's subprocess.run(sys.argv[1:]) is allowed; the rule: the guard judges the outer command line's own words, which already hold those argv values, so both are judged by reading the argv words as the command (allowed when those words are allowed, refused when they are not, refused when they cannot be read); say it in the map note. (c) T-4713: the bench's script-scan case (PreToolUse:Bash:script) read 281 ms p95 against a 350 ms budget on a busy box on 2026-11-15 and about 250 ms CPU on trunk before T-4686; an earlier note said 150 ms was its budget. Find which budget row judges that case, measure the scan's CPU with the bench before and after this change, and if it is over or within 20 percent of its budget, profile the scan (where the time goes: parse, bind, per-path checks) and cut the largest cost without dropping a check; if it is comfortably inside, say so with the figures and change nothing. Wanted in all three: nothing the guard refuses today for a real write, delete, publish or secret read becomes allowed. Reading two (ruled out): loosen the computed-path rule generally; reads only. Reading three (ruled out): raise the script budget; measure first.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-4724: a computed-path open with no mode or a literal read mode is a read; write modes and non-literal modes stay refused; credential reads stay refused — verify with `python3 plugin/tests/run.py test_guard_read_modes`
- [x] T-4716: map and pool.map over literal project paths is bound and allowed, an unbound parameter has its own reason, and an argv spawn gets the same verdict in node and python — verify with `python3 plugin/tests/run.py test_guard_read_modes`
- [x] T-4713: the script-scan bench case is reported before and after against its budget row, and cut if within 20 percent of it — verify with `python3 plugin/tests/run.py test_speed_promises`
## Non-goals
No new allowance for writes, deletes, network sends or reads of credential paths; no change to the classify_read rules for secrets (a read of a credential path stays refused whatever the mode); no budget raised without a measurement.
## Approach (options → choice → why)
Option A: use what exists: fmguard's interpreter scan from T-4673 and T-4686 (the binding of loop targets and parameters, the computed-path write check, the reason strings), its tests (grep the reason strings under plugin/tests), bench_hooks.py and the budget table in speed_promises. Failing tests first: the read-only shapes are allowed with no active task while the same shapes with mode w, a, x, r+ or a non-literal mode are still refused; map and pool.map over a literal list of project paths is allowed, over a list holding an outside path or a non-literal is refused with the new reason; the argv-spawn pair gives the same verdict in node and python for an allowed and a refused argv; then a replay: run the guard's existing refusal corpus (the tests' refused commands, and sampo ward mine output if it lists recent refusals) before and after and list every verdict that changes, each read. Then the bench figures. Likely outcome: 80 to 120 lines in fmguard and its tests. fails if: the mode of an open cannot be read where the scan sees the call (then treat only the no-mode and literal-r forms as reads). Option B: only (a), the one that cost a refusal today. Likely outcome: reads pass. fails if: the misleading reason and the node/python split keep costing turns. Option C: do less: reword reasons only. fails if: correct read-only commands are still refused. Choice A (80%).
## Risks and rollback
Risk: a write disguised as a read (open with a mode built at run time, os.open flags, pathlib write_text, a read that feeds a network send). Each is a test that must stay refused. Rollback: revert the commits.
Blast radius (sampo graph blast): co-changes plugin/tests/test_guard.py, plugin/tests/test_guard_overrefusal.py, plugin/tests/test_guard_exec_vectors.py, plugin/tests/test_guard_verb.py, CHANGELOG.md; past FIXes T-2629, T-2634, T-2665, T-2859, T-3223.
## Execution prompt
## Steps
1. [x] T-4724: The guard read an inline python that only reads files (open(f'/proc/{p}/cwd') style…
2. [x] T-4716: Guard (after T-4686): an inline python one-liner that passes a function to map with…
3. [x] T-4713: The guard's :script bench case runs about 250 ms CPU against its 150 ms budget on the…
4. [x] failing tests for the three members; the fixes; the refusal replay with each changed verdict listed; bench before and after; guard modules green; map note
## Resume here
<!-- auto -->
- 2026-11-15T18:43:18Z steps 4/4 done
- git: worktree-agent-a4ae41973d25dd133; 2 uncommitted: plugin/lib/fmguard.py, plugin/tests/test_guard_read_modes.py
- touched since last checkpoint: plugin/lib/fmguard.py, plugin/tests/test_guard_read_modes.py
## Docs impact
docs/map/ops-3.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_guard_read_modes` → exit 0 · Ran 8 tests in 5.3s (1 jobs, 8 at a time; slowest: ReadModes 1s; cpu 4.5 s) / OK [ran] [tree c383cf1e7a76] [world c30dcdb9a4] (2026-11-15T17:45:24Z)
- (step 2) `python3 plugin/tests/run.py test_guard_read_modes` → exit 0 · Ran 14 tests in 4.4s (1 jobs, 8 at a time; slowest: ReadModes 1s; cpu 3.9 s) / OK [ran] [tree b59277979e08] [world c30dcdb9a4] (2026-11-15T18:06:46Z)
- (step 3) `python3 plugin/tests/run.py test_speed_promises` → exit 0 · Ran 19 tests in 11.2s (5 jobs, 8 at a time; slowest: Live 8s, Cpu 1s, Check 0s; cpu 11.6 s) / OK [ran] [tree b59277979e08] [world c30dcdb9a4] (2026-11-15T18:06:57Z)
- (step 4) `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv` → exit 0 · Ran 274 tests in 49.9s (123 jobs, 8 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 12s, RenameAliases 11s, PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 9s; cpu 161.1 s; waited 35 s of 50 s wall for a slot (70%), 35 s summed over jobs); 340 more green in the cache; flaky 1 (red before on these inputs, green now) / OK [ran] [tree 39bd98a59d21] [world c30dcdb9a4] (2026-11-15T18:09:37Z)
- (step 4) `python3 plugin/tests/run.py test_guard_read_modes` → exit 0 · Ran 18 tests in 5.1s (1 jobs, 8 at a time; slowest: ReadModes 1s; cpu 4.6 s) / OK [ran] [tree d54002e0ce94] [world c30dcdb9a4] (2026-11-15T18:24:45Z)
- (step 1) `python3 plugin/tests/run.py test_guard_read_modes` → exit 0 · Ran 21 tests in 3.9s (1 jobs, 8 at a time; slowest: ReadModes 2s; cpu 3.3 s) / OK [ran] [tree 34135591ef25] [world c30dcdb9a4] (2026-11-15T18:49:48Z)
- (audit intent) `an automated security flag, one adversarial reviewer pass, and two builder rounds on them` → read-mode opens of computed paths are reads, map over literal project paths is bound, argv spawns get one verdict in node and python by the outer words; the script-scan budget row is 350 ms and the scan reads about 250 ms CPU, unchanged [tree 80972fb1a2fb] (2026-11-15T18:51:26Z)
- (audit adversary) `reviewer hunted for a refused command now allowed` → three found and fixed with tests: heredoc bodies paired to argv words by position (now only the one unambiguous layout), a computed os.system/exec spawn that lost its refusal (now unreadable), node's words applied to bun and deno (now node alone); per-process environ, mem, maps and fd reads under the proc folder are credential reads [tree 80972fb1a2fb] (2026-11-15T18:51:26Z)
- (audit edge) `asked what stays open` → computed-path writes are judged only with no task active; the opener gate is a regex that misses nested parentheses; a proc path assembled from several variables slips the literal-text gate; listed as follow-ups [tree 80972fb1a2fb] (2026-11-15T18:51:26Z)
- `python3 plugin/tests/run.py test_guard_read_modes` → ✗ exit 1 · Ran 21 tests in 5.3s (1 jobs, 8 at a time; slowest: ReadModes 1s; cpu 4.6 s) / FAILED (1 classes: test_guard_read_modes.ReadModes) (start tree + this task's tests) [ran] [tree 4f9461c133a8] [world c30dcdb9a4] (2026-11-15T19:59:32Z)
- `python3 plugin/tests/run.py test_guard_read_modes` → exit 0 · Ran 21 tests in 4.5s (1 jobs, 8 at a time; slowest: ReadModes 1s; cpu 3.7 s) / OK [ran] [tree 4f9461c133a8] [world c30dcdb9a4] (2026-11-15T19:59:32Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_read_modes` → exit 0 · reused: the same command passed on this tree and world at 2026-11-15T19:59:32Z [ran] [tree 4f9461c133a8] [world c30dcdb9a4] (2026-11-15T19:59:52Z)
- (ac 2) `python3 plugin/tests/run.py test_guard_read_modes` → exit 0 · reused: the same command passed on this tree and world at 2026-11-15T19:59:32Z [ran] [tree 4f9461c133a8] [world c30dcdb9a4] (2026-11-15T19:59:52Z)
- (ac 3) `python3 plugin/tests/run.py test_speed_promises` → exit 0 · Ran 2 tests in 2.6s (1 jobs, 8 at a time; slowest: SharedRunner 0s; cpu 2.4 s); 19 more green in the cache / OK [ran] [tree 4f9461c133a8] [world c30dcdb9a4] (2026-11-15T19:59:52Z)
- (audit intent) `self: an automated security flag, one adversarial reviewer pass and two builder rounds on them; the train's gate passed with it merged` → read-mode opens of computed paths are reads, map over literal project paths is bound, an argv spawn gets one verdict in node and python by the outer words; the script scan reads about 250 ms CPU against its 350 ms row, unchanged [tree 4f9461c133a8] (2026-11-15T19:59:52Z)
- (audit adversary) `self: an automated security flag, one adversarial reviewer pass and two builder rounds on them; the train's gate passed with it merged` → three refused-before, allowed-after shapes were found and closed with tests: heredoc bodies paired to argv words by position, a computed os.system or exec spawn that lost its refusal, node's words applied to bun and deno; per-process environ, mem, maps and fd reads are credential reads [tree 4f9461c133a8] (2026-11-15T19:59:52Z)
- (audit edge) `self: an automated security flag, one adversarial reviewer pass and two builder rounds on them; the train's gate passed with it merged` → computed-path writes are judged only with no task active; the opener gate is a regex; a proc path built from several variables passes the literal gate; tracked as T-4740 [tree 4f9461c133a8] (2026-11-15T19:59:52Z)
## Log
- 2026-11-15T17:37:22Z created
- 2026-11-15T17:38:10Z criterion 6 removed: the script-scan bench case is reported before and after against its budget row, and cut if within 20 percent of it — verify with `python3 plugin/tests/run.py test_speed_promises`
- 2026-11-15T17:38:10Z criterion 5 removed: map and pool.map over literal project paths is bound and allowed, an unbound parameter has its own reason, and an argv spawn gets the same verdict in node and python — verify with `python3 plugin/tests/run.py test_guard_read_modes`
- 2026-11-15T17:38:11Z criterion 4 removed: a computed-path open with no mode or a literal read mode is a read; write modes and non-literal modes stay refused; credential reads stay refused — verify with `python3 plugin/tests/run.py test_guard_read_modes`
- 2026-11-15T17:38:11Z criterion 1 verify: `` → `python3 plugin/tests/run.py test_guard_read_modes`
- 2026-11-15T17:38:11Z criterion 1 text: T-4724: The guard read an inline python that only reads files (open(f'/proc/{p}/cwd') style… works → T-4724: a computed-path open with no mode or a literal read mode is a read; write modes and non-literal modes stay refused; credential reads stay refused
- 2026-11-15T17:38:12Z criterion 2 verify: `` → `python3 plugin/tests/run.py test_guard_read_modes`
- 2026-11-15T17:38:12Z criterion 2 text: T-4716: Guard (after T-4686): an inline python one-liner that passes a function to map with… works → T-4716: map and pool.map over literal project paths is bound and allowed, an unbound parameter has its own reason, and an argv spawn gets the same verdict in node and python
- 2026-11-15T17:38:13Z criterion 3 verify: `` → `python3 plugin/tests/run.py test_speed_promises`
- 2026-11-15T17:38:13Z criterion 3 text: T-4713: The guard's :script bench case runs about 250 ms CPU against its 150 ms budget on the… works → T-4713: the script-scan bench case is reported before and after against its budget row, and cut if within 20 percent of it
- 2026-11-15T17:38:14Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4736.builder.md
- 2026-11-15T17:38:31Z focused
- 2026-11-15T17:38:31Z predicted from its closes: 76 min, 1 attempt(s)
- 2026-11-15T18:09:58Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-15T18:25:03Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-15T18:49:42Z focused
- 2026-11-15T18:50:17Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-15T19:19:35Z merged worktree-agent-a4ae41973d25dd133 in merge train
- 2026-11-15T19:19:55Z land: close refused: T-4736 not finished, nothing ran:; no red→green proof: sampo task prove T-4736 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4736 --run "<test cmd>", both times), or say why there is none (sampo task set T-4736 --section "Regression test" --text "none: <why>"); its lane is kept @ 30131abbbc36 94f9a40b5 74506c1533ce
- 2026-11-15T20:02:39Z verified: the full suite is green on cec00e01b, which contains cec00e01b
- 2026-11-15T20:08:11Z done
- 2026-11-16T08:37:57Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a4ae41973d25dd133
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4686 [SECURITY M, done, 1 steps] SECURITY: guard interpreter scan leftovers after T-4673 (found by its reviews,… — lesson: When a guard reads one language's spawn shap…
- T-4357 [FIX M, done, 4 steps] Sampo code on local models: loops are still the top failure class after the… — lesson: Before a count drives a plan, open the raw records b…
- T-4152 [FIX M, deferred, 3 steps] FIX: the budget gate denied subagents 'while usage is ahead of pace' 9 times against the…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
- similar finished tasks took 1–4 steps
## Close fields
CHANGELOG: The guard reads a computed-path open with no mode or a read mode as a read, binds `map`/`Pool.map` over literal paths, and judges an argv spawn the same way in node and python by the outer command line's own words (T-4736).
TITLE: Guard: reads are reads, map binds literals, one verdict for argv spawns (T-4736)
LESSON: When two interpreters disagree about the same shape (node refuses, python allows), choose one rule stated at the shared boundary (the outer words) and test both sides. Test every newly allowed shape against its nearest disguised-write variants.
NUMBERS: script-scan bench (`PreToolUse:Bash:script`, 350 ms budget): CPU p50 250 → 252–257 ms, no change (`bench_hooks.run_bench`, 25 runs, HEAD copy vs worktree, under load 13–19)
DOCS: `docs/map/ops-3.md` (Reads, map and argv bullet)
WHY-NOT-CAUGHT: none: these were over-refusals and an inconsistency that the T-4686 tests didn't cover; no earlier test pinned python's read modes or argv parity.
## Measurements
script-scan bench CPU p50: about 250 → 252-257 ms against a 350 ms row (bench_hooks, 25 runs, load 13-19)
## Why not caught
none: these were over-refusals and an inconsistency that the T-4686 tests didn't cover; no earlier test pinned python's read modes or argv parity.
## Lessons
- when a guard change routes a shape through a new path, re-check every refusal the old path gave it and test the nearest disguised twin
## Files touched
- plugin/tests/test_guard_read_modes.py
- plugin/tests/test_zz_probe.py
- .fm-scratch/probe_in.json
- plugin/lib/fmguard.py
- docs/map/ops-3.md
- .fm-scratch/before/plugin/tests/test_zz_probe.py
- .fm-scratch/probe_holes.json
- .fm-scratch/probe_pair.json
- plugin/tests/test_guard.py
