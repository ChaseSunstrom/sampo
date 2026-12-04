**Verdict:** changes needed. A vacuous repair can pass the gate, and the "once per criterion per run" bound resets on resume. I read the worktree source only. The diff file was empty and I did not run the suites.

## lens: adversary — changes needed
- MEDIUM — plugin/lib/sampo/smith.py:5242-5264 (REPAIR_PROMPT at 5185) — "fails at base, passes on work" does not stop a vacuous repair. Input: criterion "clamp works", verify `python3 test_clamp.py` fails identically twice because the work is wrong. The planner, typically the same local model, answers `{"verify":"grep -q 'def clamp' calc.py"}`. That fails at base, passes on the work, and `check_plan` accepts it. The task then closes done on a wrong implementation. core.py:3189-3190 says "never weakened to a no-op", which overstates this, and no test covers it. — Fix: only ask for repair when the failure is of the not-runnable class (126/127, usage error), or require the base failure to match the original failure's class. Otherwise state the residual risk in the docstring and add a vacuous-repair test. — confidence 80%.
- LOW — smith.py:5201-5209, 5248 — the base is HEAD in a clean checkout, so untracked or ignored files (`.venv`, `node_modules`, built output) are missing. `./node_modules/.bin/jest x` therefore fails at base for environment reasons and counts as a valid red. — Fix: reject a base run that exits 126/127 or prints "No such file". — confidence 65%.
- LOW — smith.py:5335-5340 — "suspected wrong" is also reported when the repair was refused only because the guard refused it or it failed on the work tree. That can blame a correct check for wrong work. — Fix: set `doubt` only on a proven-unfit verify. — confidence 70%.

Nothing found: `edit_ac(proven=)` has one caller (smith.py:5267), and cli.py:4111 does not pass it. The guard and `run_bounded` confinement apply before both the base and work-tree runs. A user's own plan is never judged and never repaired (`own_plan` guard). The worktree is removed in `finally`, and a test covers a raise inside it.

## lens: edge — changes needed
- MEDIUM — smith.py:5324 with 5540 (`_load`) — `asked`, `seen` and `doubt` are `_drive` locals and are not journaled. `--resume` asks once per criterion again and drops `doubt`, so the block reason omits "suspected wrong". — Fix: journal an `asked` record and the refusal, and replay both in `_load`. — confidence 85%.
- LOW — smith.py:5266-5277 — a crash between `cli.mutate` and `run.log(kind="repaired")` leaves the brief with the new verify and the journal plan with the old one. — Fix: log before mutating, or re-read verifies from the brief on resume. — confidence 60%.
- LOW — smith.py:5523 — a journal written before `own_plan` existed resumes with `own_plan` False, so a user plan could be repaired. This is unverified against any real journal. — Fix: default to True when the key is absent. — confidence 40%.

## lens: operator — changes needed
- MEDIUM — smith.py:4600-4610, test_code.py:1305 — the judge call is made for every guided plan with any non-127 red, which is the normal legitimate red. That is the 3 to 4 priced calls change, and it also applies to a paid `own` endpoint. — Fix: skip the judge when the output shows a traceback or assertion, or judge only exit codes 2 and 64. — confidence 80%.
- LOW — smith.py:4397, 4561 — the gate uses the worker's `run.guided`, but the call goes to `run.planner or profile`. `--planner <cloud> --model <local>` sends the judge call to a paid cloud model. — Fix: gate on the planner profile's own locality. — confidence 70%.
- LOW — smith.py:5206 — one full worktree checkout per repair ask, up to 8 criteria. A SIGKILL leaves a registered worktree. — Fix: run `git worktree prune` at run start. — confidence 50%.

## lens: intent — ok
Both mechanisms match the task. Plan send-back happens once, because the re-plan at 4435 passes no profile. Judge errors, no-JSON and bool entries all let the plan proceed.

## lens: maintainer — ok with nits
- LOW — smith.py:5269 — the base run is recorded `ran=True`, but fm did not run it through the evidence path. — Fix: label it as a synthetic line. — confidence 60%.
- Test gaps: no vacuous-repair test, no resume test (neither the `repaired` replay nor the asked-set reset), and no `_at_base` timeout test.

## Acceptance criteria
- AC1 (`-k own_failure`): met by the code as read.
- AC2 (`-k repair_proven`): met by the code as read.
- AC3 (`-k repair_refused`): met by the code as read, but the block text can mislead (see above).
- AC4 (suites green): not verifiable, because I did not run them.

## Implicit decisions
- The base is HEAD at first focus.
- The repair is limited to single-line verifies of at most 1000 characters.
- Judge max_tokens is 120 and repair max_tokens is 400, both with think off.
- Repairs and judging go to `run.planner or profile`.
- The base run reuses the run's confinement, whose writable set includes the real tree and `/tmp`.

## Not checked
The suites, an actual resume run, and the review brief's remaining detail beyond the six looks.

**Noticed:** `_wants_work` at smith.py:4358 gates on the worker's `run.guided` while the call goes to the planner, the same inconsistency as the judge.
