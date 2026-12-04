---
id: T-3693
type: SECURITY
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T18:45:15Z
updated: 2026-11-08T07:19:44Z
base: cf502ccf83f955af9239a092d563cbdf15f9d967
base_tree: 41ca6f3232427b45628078ecd11651dbf33ec9d6
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-07T18:49:53Z
plan0_scope: []
builder_returned: 2026-11-07T19:02:21Z
inferred_deps: [T-3689]
inferred_why: T-3689: named in its request
lane_stop: merged 2026-11-08T03:18:22Z
lane_verified: 3d198acb624fc1e6a38489eab38031dc484b77ac
verified: strong
unproven: [docs, ui-unshot]
---
# Ward trusts a program by its file name when given as a path (./python3, /tmp/x/python3):…
## Raw request
> Ward trusts a program by its file name when given as a path (./python3, /tmp/x/python3): a symlink named python3 that points at bash or python2 passes the data exception; resolve a path-given interpreter to its real file (realpath, then the name and an ELF/shebang check) before trusting its name (T-3689 builder's note)
## Interpretation
The data exception for curl piped into python3 -c (_proved_py, T-3689) trusts a python given as a path (./python3, /tmp/x/python3) by the name it is called. A symlink named python3 left by an earlier turn that points at bash or python2, or a copy of bash named python3, passes the exception and runs the download as code. Judge a path-given program by the real file it runs instead: realpath, the same python3/python3.N rule on that file name, and only a file only root can change. A missing or unresolvable path is refused. A bare python3 stays judged by name (the guard never searches PATH). Same check for the data tools beside python (_writes_nothing: ./cat linked to curl -o plants a module), and the pipe-shell rule also reads a pathed receiver by the file it resolves to (./cat linked to bash is a shell).
## Assumptions (confidence)
## Acceptance criteria
- [x] a symlink python3 to /bin/bash, a copy of bash named python3 and a missing ./python3 are refused for the curl-into-python data exception; a symlink python3 to the real python3 passes; bare python3 unchanged — verify with `nice -n 19 python3 plugin/tests/run.py test_guard -k pathed`
- [x] a pathed data tool beside python must be the root-owned file it is named for; a pathed pipe receiver linked to a shell is pipe-shell — verify with `nice -n 19 python3 plugin/tests/run.py test_guard -k pathed`
- [x] the guard suites stay green — verify with `nice -n 19 python3 plugin/tests/run.py test_guard test_guard_evasions test_guard_hardening test_guard_pipes test_pass4`
## Non-goals
PATH lookup for bare names (the hook PATH is not the Bash tool PATH). The general name-judged rules (rm, cd, interpreter operands, wrappers): a link or copy under another name dodges any of them; that needs its own design (reported as discovered).
## Approach (options → choice → why)
A. realpath plus the name rule only (the brief): fails if an earlier turn copies bash to ./python3 (a regular file with the right name). B. A plus an ELF or shebang check: fails the same way (bash is ELF). C. A plus the real file must be a regular file owned by root, not group or other writable, and the guard not running as root: closes links and copies; likely outcome: path-given user-installed pythons (uv, pyenv, Homebrew) are refused, bare python3 still passes. D. Run the program to ask its version: fails the rule that the guard never runs programs. Choice: C (85%): the only option that closes copies too; its false blocks fall on a rare path-given form with a bare-name workaround. Helpers _real_files (realpath per folder, None if missing) and _root_only, used by _proved_py, _writes_nothing (now given cwds) and the pipe-shell and system receiver checks.
## Risks and rollback
False blocks for path-given non-root pythons in the curl exception; revert the commit.
## Execution prompt
## Steps
1. [x] Tests first: pathed python3 (symlink to bash, copy of bash, missing, symlink to real python3), pathed data tool, pathed pipe receiver linked to a shell; see them fail
2. [x] Add _real_files and _root_only; use them in _proved_py, _writes_nothing and the pipe receiver checks; pathed tests pass
3. [x] Run the guard suites niced: test_guard, test_guard_evasions, test_guard_hardening, test_guard_pipes, test_pass4
## Resume here
## Docs impact
none: a guard rule
## Verification evidence
- (ac 1) `nice -n 19 python3 -m unittest plugin/tests/test_guard.py -k pathed 2>&1 | tail -30` → ✗ exit 1 (never ran: the test module test_guard couldn't import) · Ran 1 test in 0.000s / FAILED (errors=1) [ran] [tree 963927afa280] [world 2f1906870a] (2026-11-07T18:50:40Z)
- (ac 2) `nice -n 19 python3 -m unittest plugin/tests/test_guard.py -k pathed 2>&1 | tail -30` → ✗ exit 1 (never ran: the test module test_guard couldn't import) · Ran 1 test in 0.000s / FAILED (errors=1) [ran] [tree 963927afa280] [world 2f1906870a] (2026-11-07T18:50:40Z)
- (step 1) `nice -n 19 python3 -m unittest discover -s plugin/tests -p test_guard.py -k pathed` → ✗ exit 1 · Ran 1 test in 0.199s / FAILED (failures=7) [ran] [tree 963927afa280] [world 2f1906870a] (2026-11-07T18:50:52Z)
- (step 2) `nice -n 19 python3 -m unittest discover -s plugin/tests -p test_guard.py -k pathed -k only_a_python` → exit 0 · Ran 2 tests in 0.111s / OK [ran] [tree a478fc5886f7] [world 2f1906870a] (2026-11-07T18:51:41Z)
- (step 3) `env PYTHONPATH=plugin/tests nice -n 19 python3 -m unittest test_guard test_guard_evasions test_guard_hardening test_guard_pipes test_pass4` → ✗ exit 1 · Ran 245 tests in 186.636s / FAILED (failures=50) [ran] [tree a478fc5886f7] [world 2f1906870a] (2026-11-07T18:58:05Z)
- (step 3) `nice -n 19 python3 -m unittest discover -s plugin/tests -p test_guard.py` → exit 0 · Ran 177 tests in 76.605s / OK [ran] [tree a478fc5886f7] [world 2f1906870a] (2026-11-07T19:00:04Z)
- (step 3) `nice -n 19 python3 -m unittest discover -s plugin/tests -p test_guard_evasions.py` → exit 0 · Ran 7 tests in 20.198s / OK [ran] [tree a478fc5886f7] [world 2f1906870a] (2026-11-07T19:00:26Z)
- (step 3) `nice -n 19 python3 -m unittest discover -s plugin/tests -p test_guard_hardening.py` → exit 0 · Ran 40 tests in 38.480s / OK [ran] [tree a478fc5886f7] [world 2f1906870a] (2026-11-07T19:01:05Z)
- (step 3) `nice -n 19 python3 -m unittest discover -s plugin/tests -p test_guard_pipes.py` → exit 0 · Ran 11 tests in 0.536s / OK [ran] [tree a478fc5886f7] [world 2f1906870a] (2026-11-07T19:01:06Z)
- (step 3) `nice -n 19 python3 -m unittest discover -s plugin/tests -p test_pass4.py` → exit 0 · Ran 10 tests in 1.711s / OK [ran] [tree a478fc5886f7] [world 2f1906870a] (2026-11-07T19:01:08Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_doctor test_guard test_guard_diff test_left_out test_models test_redefinitions test_rename_aliases test_rename_scan test_settings_scopes test_suite_hygiene && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 181 tests across 6 files. [19.65s] [ran] [tree a478fc5886f7] [world 2f1906870a] (2026-11-07T19:01:58Z)
- (audit adversary) `merge with T-3714 resolved toward the stricter rule: a path is trusted only by root-owned python3.N real files; checked the written path must exist (nope/.. folded by realpath was a gap the merge exposed, now refused, test kept); a user-owned uv python is refused again for the data exception (logged as the known cost)` → no issues [tree 3e966a992e05] (2026-11-08T02:51:11Z)
- (audit intent) `./python3 linked to bash is not trusted; a venv's bin/python to the system python3.N is` → no issues [tree 3e966a992e05] (2026-11-08T02:51:11Z)
- (ac 1) `nice -n 19 python3 plugin/tests/run.py test_guard -k pathed` → exit 0 · Ran 1 tests in 22.9s (1 jobs, 16 at a time; slowest: FrictionFalseBlocks 1s) / OK [ran] [tree 05c85111dbd5] [world 3c28630d6b] (2026-11-08T03:55:39Z)
- (ac 2) `nice -n 19 python3 plugin/tests/run.py test_guard -k pathed` → exit 0 · Ran 1 tests in 22.9s (1 jobs, 16 at a time; slowest: FrictionFalseBlocks 1s) / OK [ran] [tree 05c85111dbd5] [world 3c28630d6b] (2026-11-08T03:55:39Z)
- (ac 3) `nice -n 19 python3 plugin/tests/run.py test_guard test_guard_evasions test_guard_hardening test_guard_pipes test_pass4` → exit 0 · Ran 58 tests in 106.0s (11 jobs, 16 at a time; slowest: Mutation 37s, Oracle 23s, Hook 3s); 400 more green in the cache / OK [ran] [tree 05c85111dbd5] [world 3c28630d6b] (2026-11-08T03:55:39Z)
- (step 1) `nice -n 19 python3 -m unittest discover -s plugin/tests -p test_guard.py -k pathed` → exit 0 · Ran 1 test in 0.482s / OK [ran] [tree 05c85111dbd5] [world 3c28630d6b] (2026-11-08T03:55:39Z)
- `fm prove --infra` → ✗ exit 1 · pass     setup-plugins.sh [shellcheck] / infra: 4 passed, 1 failed, 0 unproven [ran] [tree 05c85111dbd5] [world 3c28630d6b] (2026-11-08T03:55:39Z)
- (audit self) `read the landed diff (fmguard.py, test_guard.py): _real_files resolves a pathed word per folder with realpath and requires the path as written to be a file too, _system_files requires root ownership and no group/other write (and refuses everything when the guard runs as root), _writes_nothing and _proved_py use it so a copy of bash or a link to bash/curl named python3/cat is no longer trusted, and a pipe into a pathed shell-by-link is read as a shell; edge cases checked: bare names stay judged by name, computed or missing paths are refused, a venv bin/python linked to the system python3.N still passes; test_guard adds table rows for each (bash link, copy of bash, missing, cat linked to curl and sh)` → no issues; follow-up T-3835: a link re-pointed earlier on the same line is judged at check time only, untested [tree 281b9f00f686] (2026-11-08T04:25:23Z)
- (audit adversary) `tried to defeat the new rule: copy or link of bash named python3 refused (user-owned or links to bash), cat linked to curl refused, nope/.. folded by realpath refused by the as-written isfile check, glob/tilde/variable words refused, a user-owned python3.N refused by the uid/write-bit test, running as root refuses all paths (fails closed); the one thing I could not rule out by reading is a link re-pointed earlier in the same command line, captured as T-3835` → no issues; follow-up T-3835 [tree 281b9f00f686] (2026-11-08T04:25:23Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 0 unproven [ran] [tree abc23ced5167] [world 3c28630d6b] (2026-11-08T07:16:50Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip af00c46de)` → as recorded before the merge, after lane tip af00c46de [tree abc23ced5167] (2026-11-08T07:16:50Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip af00c46de)` → as recorded before the merge, after lane tip af00c46de [tree abc23ced5167] (2026-11-08T07:16:50Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip af00c46de)` → as recorded before the merge, after lane tip af00c46de [tree abc23ced5167] (2026-11-08T07:16:50Z)
## Log
- 2026-11-07T18:45:15Z created
- 2026-11-07T18:49:46Z set approved=True
- 2026-11-07T18:49:51Z planned: it has criteria and steps
- 2026-11-07T18:49:53Z focused
- 2026-11-07T18:49:53Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-07T23:26:51Z criterion 1 verify: `nice -n 19 python3 -m unittest plugin/tests/test_guard.py -k pathed` → `nice -n 19 python3 plugin/tests/run.py test_guard -k pathed`
- 2026-11-07T23:26:52Z criterion 2 verify: `nice -n 19 python3 -m unittest plugin/tests/test_guard.py -k pathed` → `nice -n 19 python3 plugin/tests/run.py test_guard -k pathed`
- 2026-11-07T23:26:52Z criterion 3 verify: `nice -n 19 python3 -m unittest plugin/tests/test_guard.py plugin/tests/test_guard_evasions.py plugin/tests/test_guard_hardening.py plugin/tests/test_guard_pipes.py plugin/tests/test_pass4.py` → `nice -n 19 python3 plugin/tests/run.py test_guard test_guard_evasions test_guard_hardening test_guard_pipes test_pass4`
- 2026-11-08T02:51:11Z merge note: with T-3714 on main, the combined rule refuses a user-owned python3.N (a uv-managed python) for the pipe-shell data exception; a venv over the system python passes. T-3714's test now links its venv to this machine's root-owned python (skips without one)
- 2026-11-08T03:18:22Z merged worktree-agent-a53a1e05738a8d1aa in merge train
- 2026-11-08T03:19:33Z verified: the full suite is green on 3d198acb6, which contains 3d198acb6
- 2026-11-08T07:19:35Z done
- 2026-11-08T07:19:44Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a53a1e05738a8d1aa
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-0369 [FIX M, done, 2 steps] Guard: pin the pipe proof's strictness (premise of a self-improvement finding was false) — lesson: Before widening a guard from a friction …
- T-3689 [SECURITY S, active, 3 steps] Ward: the pipe-shell data exception's python[0-9.]* pattern matches python2, where…
- T-3683 [FIX S, active, 3 steps] Ward: curl … | python3 -I -c CODE is refused as pipe-shell though -I (isolated: no…
- decision 2026-10-04: Friction pass 2026-10-04: drop recon findings 1-3 (guard)
- similar past tasks were M: consider --tier M
- the similar finished task took 2 steps
- start here (files T-0369 touched): plugin/tests/test_guard.py, plugin/lib/fmguard.py
## Close fields
CHANGELOG: The Ward no longer trusts a program given as a path by its name alone: ./python3 or /tmp/x/python3 counts as Python 3 (or a data tool) only when the file it really runs, links followed, is one only root can change, so a copy of bash named python3 no longer passes the downloaded-data exception; a venv's bin/python over the system python still does (T-3693)
TITLE: Ward: a program given as a path is trusted by the root-owned file it runs (T-3693)
LESSON: A file's name proves nothing about a file the user can write: trust a path only by the real file it runs, and only when root alone can change it.
NUMBERS: none: no metric moves
DOCS: none: a guard rule
## Measurements
none: no metric moves
## Lessons
- A file's name proves nothing about a file the user can write: trust a path only by the real file it runs, and only when root alone can change it.
## Plan gaps
- failed first: step 1 Tests first: pathed python3 (symlink to bash, copy of bash, missing, symlink to real python3), path…
- failed first: step 3 Run the guard suites niced: test_guard, test_guard_evasions, test_guard_hardening, test_guard_pipes…
## Files touched
- plugin/tests/test_guard.py
- plugin/lib/fmguard.py
- MASTER.md
- README.md
- docs/board.md
- docs/map/files-1.md
- docs/map/files-lib-1.md
- docs/map/files-lib-3.md
- docs/map/ops-1.md
- mods/foreman-ui/hooks/register.tsx
- mods/foreman-ui/tests/foreman-ui.test.tsx
- mods/foreman-ui/types/index.d.ts
- plugin/bin/sampo
- plugin/hooks/hook
- plugin/lib/fmboard.py
- plugin/lib/fmreadme.py
- plugin/lib/sampo/board.py
- plugin/lib/sampo/claude.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/cpu.py
- plugin/lib/sampo/doctor.py
- plugin/lib/sampo/doors.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/live.py
- plugin/lib/sampo/louhi.py
- plugin/lib/sampo/map.py
- plugin/lib/sampo/models.py
- plugin/lib/sampo/moonscale.py
- plugin/lib/sampo/outcomes.py
