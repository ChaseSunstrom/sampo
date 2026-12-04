## Verdict
Changes needed. `--ac N` is sound. `--run-file` runs a file that can differ from the text the guard judged. PASSING_SHAPES is sent too broadly. I could not run anything, so every finding is from reading the code.

## Findings

- MED — `plugin/lib/sampo/cli.py:904-909,946` — `--run-file` runs different bytes than the guard judged (CONFIRMED by code path).
  - The CLI reads the bytes once (904) and judges them (908). Then `_repeat_runs` → `bash -c "bash <real>"` opens the file again, and with `--repeat N` it opens it N times.
  - Scenario: `check.sh` holds only `cp .fm-scratch/next.sh .fm-scratch/check.sh`, which is a benign in-lane copy. `next.sh` holds anything refused. Run `sampo task evidence T --step 1 --run-file .fm-scratch/check.sh --repeat 2`. Run 2 executes `next.sh`, which no guard read. A background `cp` swap during the guard's parse time does the same thing.
  - `fmguard.py:7040` already states the rule "the text is those bytes, never a second open that a swap could answer differently".
  - The existing typed `bash x.sh` has the same weakness, but only the CLI can close it here.
  - Fix: run the judged text itself (`args.run = text`, as for a typed `--run`). Otherwise run a 0400 snapshot of those bytes. Record the path only as a label.
- MED — `plugin/lib/fmguard.py:36` — `_run_file_text` calls `check_bash` on the whole 64 KB text. It has no CPU budget, no `_script_chunks` split and no hash cache. `_script_verdict` has all three (7642-7716), and the comment at 7074 says reading whole is quadratic (21 KB took 12 s). The hook pays this cost, then `guard_stored` pays it again. It also applies the strict typed rules to scripts, where `_check_script` deliberately tolerates `$VAR` targets, so ordinary scripts get refused. PLAUSIBLE; I did not time it. Fix: judge via `check_bash("bash " + quote(real))`, so `_script_verdict` is used.
- MED — `plugin/lib/sampo/hooks.py:6510` — PASSING_SHAPES goes to every non-builder subagent in every project, which is the wrong scope.
  - Scouts and reviewers never run evidence.
  - A subagent in the main checkout is told `cd X &&`, `export` and `sed` are refused, which is false there.
  - A project Sampo doesn't manage is told to use `sampo task evidence ID` and to write `.fm-scratch/`. Only this repo's `.gitignore` ignores it (line 17).
  - Before, a subagent with no profile got no context; the `test_profile` edits record that change.
  - Cost is about 140 tokens per start, small but unconditional.
  - Fix: emit it only when `c.find_project(cwd)` exists and the cwd is a linked worktree (`.git` is a file). Whether the actor is a worktree agent is a different question from T-3802's "who is the actor".
- LOW — `cli.py:909,949` — the evidence `cmd` is `bash <abs lane path>`. This puts the home path in the brief. The script dies with the lane, so `sampo resume` (4943) re-runs a missing file and reports false "drift". Record the repo-relative path.
- LOW — `fmguard.py:6492,6521` — `_run_file_text` resolves against `ctx.cwd`, not the cwd tracked after a `cd`. It fails closed with a false denial and the CLI re-judges, so no bypass.
- LOW — `cli.py:4512` — the note regex `\bgit\b` fires on any verify that mentions git. PASSING_SHAPES says plain `git` passes, so the two contradict.
- LOW — `lanes.py:650-660` — `refusals` assumes the harness's refusal reaches PostToolUseFailure with the error text starting "This agent is isolated". The only evidence is the test's own fabricated event. `global_events("")` parses up to about 800k lines per `lane stats`.
- LOW — `test_builder.py` — nothing tests the CLI-side refusal of a `--run-file` script, `--repeat`, or a file swap.

## Lenses
- **intent:** The `--run-file` and `--ac` forms and the under-600-byte block are met. Delivery to all subagents is broader than "starting in a worktree". `--run "bash .fm-scratch/check.sh"` may already pass the harness, so I could not tell whether `--run-file` is needed.
- **adversary:** `--ac N` bypasses nothing. `guard_stored` calls `fmguard.check` with the task's grants, trust and confine, which is stricter than the hook's `check_bash` on `--run`. It skips only the harness's own refusals, which is the point. `--run-file` has the second-open hole above. Abbreviations are off (`allow_abbrev=False`). Symlinks and `..` are refused by `realpath` plus `commonpath` before the run. A missing, empty, `$VAR` or oversized path fails closed in the hook.
- **edge:** The empty path, a FIFO and a missing file all fail cleanly. The cwd mismatch is covered by the LOW finding.
- **operator:** The absolute path in evidence, the per-start block and the `lane stats` scan. I did not check CHANGELOG or docs.
- **maintainer:** The 64 KB cap duplicates `_SCRIPT_LIMIT` (256 KB). The hook and CLI each read the file separately. `test_profile` edits keep the block-equality check.

## Acceptance criteria
- Evidence forms: met, except for the second-open flaw.
- Shapes under 600 bytes: met (test asserts it).
- Suites green: not verifiable (I did not run them).

## Not checked
- Test runs.
- Real harness refusal wording.
- CHANGELOG and docs.

Noticed: `fmguard.py:7059` and `_script_verdict` are the single place the guard reads a script. The new `_run_file_text` should reuse it rather than add a second reader.
