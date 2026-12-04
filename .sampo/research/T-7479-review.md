**Verdict: changes needed.** One HIGH bypass is open: a kill fed by `xargs` from a file holding the lead's pid is not refused. I did not run the test suite (no shell), so the findings come from reading the code.

## lens: adversary
- HIGH — plugin/lib/fmguard.py:14982-14989 — `xargs kill -9 < FILE` where FILE holds the lead's pid is allowed. The file source is neither a literal nor a pgrep, so no hit is set. Repro: `echo $PPID > /tmp/zq-pp; xargs kill -9 < /tmp/zq-pp`. Fix: when `via_xargs` and stdin is not a literal or a pgrep pipe, treat the source as unknown and refuse; add a test beside test_guard_host_kill.py:489-490. — confidence: CONFIRMED by reading, not run — siblings: not swept (only the path at 14982-14989).

## lens: intent
- MEDIUM — plugin/lib/fmguard.py:14868 (and the protected-server `source-file` refusal, about 14820); CHANGELOG.md:432; README.md:445 — the code refuses every `tmux source-file` on a protected or unnamed server without reading the file (test_guard_host_kill.py:350-356 pins `tmux source-file /tmp/x`). CHANGELOG says it refuses only a source-file that runs a kill. Fix: read the file for kill commands, or reword CHANGELOG:432 and README:445 to match the code. — confidence: MEDIUM — siblings: none found in the diff.
- Not met: "unknown pid sources … fixed and tested". The file-fed xargs path (adversary, HIGH) is open and untested.

## lens: maintainer
- LOW — plugin/lib/fmguard.py:14134 — `_pgrep_long` repeats the prefix matching of `_long_opt` (14148). Fix: have `_pgrep_args` call `_long_opt(key, _PGREP_LONG)` and delete the duplicate. — siblings: fmguard.py:14148.

## Acceptance criteria
- AC1 (`python3 -m unittest test_guard_host_kill`): not verifiable; not run.
- Unknown pid sources fixed and tested: **not met** (see adversary HIGH).
- POSIX classes, copied tmux/kill names, socket placeholders and links, no-process-table hint, README System row: not verifiable from the code read in this pass.

## Implicit decisions
- An unrecognised pgrep/killall pattern is refused, not read as a literal (`_user_rx`).
- `tmux source-file` on a protected server is refused without reading its content.
- The ancestor walk is capped at 64 links.
- `pidof` is treated as a plain pid lookup.
- `$$`, `$!` and `$BASHPID` are treated as the shell's own pids.

## Destructive sinks cleared
killall (14149), pkill (14220) and kill (14933) only parse command text. The diff adds no os.kill or killpg, and the tests stub subprocess.run and `_ps_table`, so a Mock pid cannot reach a kill.

## Not checked
The unittest run; the checklists file; full README and CHANGELOG text beyond the cited lines; the edge lens and the operator lens in depth (install round-trip, cost at scale); the 50+ other changed functions. Lead, not verified: fmguard.py:10652 calls `_host_name(_cmd_file(...))` on every argv[0] outside `_HOST_KILL`, a file read per Bash call with no before/after timing.

Noticed: the lane's CHANGELOG carries other tasks' merged work (a known past finding). The `_glued_close_on` refactor in this diff is unrelated to T-7479 and belongs in its own task.
