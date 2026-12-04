**Verdict: changes needed.** The speed gate's module-level test is a column-0 proxy, so a spawn at module level inside an indented block in a hook-reached module gets only a note. The rest of the change matches the brief. I had no shell, so none of the three `run.py` test commands were executed.

## lens: intent
- MEDIUM — plugin/lib/sampo/lanes.py:3951 — rule (1) should block a spawn at module level of a hook-reach module, but the test is `body[:1] not in " \t"`. Input: a reached module gets `if os.name == "posix":` then `    subprocess.run([...])`. The indented line falls through to the note at 3957, not a block. Fix: decide top level with `ast` (a Call with no enclosing FunctionDef, AsyncFunctionDef or Lambda) instead of the first column. Confidence high. Siblings: none found (read speed_blocks 3891–3979; 3951 is the only column-0 test).
- LOW — plugin/lib/sampo/lanes.py:3951 — the same proxy blocks a column-0 one-liner such as `def probe(): return subprocess.run([...])`, which no hook calls. Fix: the same AST check. Confidence high. Siblings: none found.

## lens: adversary
- MEDIUM (PLAUSIBLE) — plugin/lib/sampo/lanes.py:3864 — hook reach is seeded only from lib modules that match SPEED_HOOK, plus fmguard. `_reach_from` reads imports only from lib text, so the hook scripts in plugin/hooks/ are never parsed. Input: a lane adds a column-0 `subprocess.run` to lib/sampo/budget.py, which only plugin/hooks/statusline:157 imports, and gets a note although the statusline runs it per render. I did not confirm that no other seed imports budget. Fix: parse the import lines of plugin/hooks/* as seeds. Confidence medium. Siblings: plugin/hooks/hook:149, plugin/hooks/statusline:18, plugin/hooks/statusline:148, plugin/hooks/wait-timer:14.

## lens: edge
- LOW — plugin/lib/sampo/lanepilot.py:2062 — `r.stdout + r.stderr` joins with no newline. If stdout's last line has no trailing newline and stderr starts with the refusal, the two merge into one line that matches the footer and is dropped. Fix: join with `"\n"` or filter each stream separately. Confidence medium. Siblings: none found.

## lens: performance
- LOW — plugin/lib/sampo/serve.py:1884 — `return_tip` (lanes.py:1836) runs `git rev-parse` (10 s timeout) inside the `cli.mutate` callback, which holds the project lock (cli.py:141). Hooks queue on that lock (cli.py:165). Fix: compute the tip from `path` before the mutate and pass it in. Confidence high. Siblings: plugin/lib/sampo/lanes.py:7485, plugin/lib/sampo/pilotsig.py:1111 (same stamp in a mutate, pre-existing).
- LOW — plugin/lib/sampo/serve.py:1452 — `_clear_return` takes an extra mutate on every restart of a brief that has a return stamp. Returned_tip is now stamped on every run return, so each fix round or restart pays one more lock, save and `regen_views`. Fix: fold the pop into the start's existing mutate. Siblings: none found.
- LOW — NUMBERS empty on a hot-path diff. The hook path is untouched; the new work (`_lane_reach` re-reads about 190 modules per accept, lanes.py:3868) runs only at accept. Unmeasured. Close with `NUMBERS: none: accept-time only, hook path untouched`. Siblings: none.

## Acceptance criteria
- Rule (1): not met as written, because of the column-0 gap above. The test run is not verifiable from code.
- AcceptLine: met in code (lanepilot.py:2059–2077). Test not run.
- ViaPilotReturn and UnlandedBlocked: met in code. `meta["lane"]` is set at lanes.py:1053 before any session, so `return_tip` is non-empty (serve.py:1884). Blocked lanes are excluded at serve.py:719–722. Tests not run.

## Implicit decisions
- A blocked lane stops holding its files (serve.py:722), so a queued task can take them and the conflict appears at unblock.
- A spawn in a function of a reached module, or of a start file, is a note, not a block (lanes.py:3957).
- `_clear_return` drops `returned_tip` at every start, so a resumed changes_asked lane reads as unreturned until its new session returns (lanes.py:1849).
- `_disk_text` also searches plugin/lib (lanes.py:3833).

## Not checked
- Test execution (no shell), and the red-test commit 42b7b5cea.
- The hook-bench backstop claim, and whether budget.py is reached by another seed.
- The refusal text's escape-sequence path through the pilot log (c.plain not traced).
- Cut regions of touched.md (the speed_blocks and _run_pool bodies).
- The close's actual NUMBERS value.

**Noticed:** test_serve.py UnlandedBlocked's docstring says it "merges trunk first when it is recovered"; I did not check that the code does this. Also, SPEED_HOOK's `guard[a-z_]*\.py` matches guardrails.py, so an unrelated module is treated as a hook file (pre-existing).
