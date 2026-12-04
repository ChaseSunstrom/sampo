**Verdict:** changes needed. The relative `-S` refusal contradicts the stated criterion, the interpreter `os.kill` residual is open, and `ANDON.md` carries a stray change. I could not run the acceptance tests or git, so these findings come from reading the code.

## lens: intent
- MEDIUM — plugin/lib/fmguard.py:14665-14668 (`_tmux_check`, `sock = None` on a path maker) and plugin/tests/test_guard_host_kill.py:77 — `tmux -S default kill-server` is refused, but the criterion says `-L/-S` naming another socket passes. A relative name is not the `$TMUX` socket, so this over-refuses. Fix: refuse only a bare kill-server or a socket whose realpath or inode matches `$TMUX`, and pass the rest. Confidence: MEDIUM-HIGH. Siblings: none found (the only relative-socket case is line 77).

## lens: adversary
- MEDIUM — plugin/lib/fmguard.py:13874 (disclosed residual) with _PY_TEXT at 6097-6102 — `python3 -c "import os,signal; os.kill(os.getppid(), signal.SIGTERM)"` reaches the lead's parent and no check covers it. _PY_TEXT has no kill entry, and no getppid or signal.SIG handling exists outside the host-kill block. The residual is documented, so this is a gap against "kill of the lead's ancestors," not a regression. Fix: scan python `-c` text for os.kill/os.killpg/signal calls and refuse a non-literal or ancestor pid. Confidence: MEDIUM (read, not run). Siblings: none found (grepped getppid and signal.SIG in fmguard.py; perl or node kill spellings not grepped).

Destructive sinks: all 9 lines cleared, since the guard itself never signals.

## lens: maintainer
- MEDIUM — ~/.claude/foreman.lanes/T-6925/ANDON.md — the diff changes ANDON.md, which serves no step. On disk it reads the base T-6168 text, but git status shows it staged (`M `), and the branch commits flip it to "T-6925 fix round 1" and back. Fix: restore it to HEAD's content, confirm with `git diff f3ab7b6451dc -- ANDON.md`, and drop the hunk. Confidence: MEDIUM (git not run). Siblings: none found.

## Acceptance criteria
- KillServer: not verifiable here (not run). Code reads correctly for bare kill-server. The relative `-S` case is not met (finding above).
- KillOwn: not verifiable here (not run; not read).
- Ancestor: not verifiable here (not run). `_proc_read` (fmguard.py:13944) and fail-closed `_ancestors` (13983-14001) are read. Non-interpreter kill/pkill/killall paths are as specified; the interpreter spelling is outside the criterion's wording.

## Implicit decisions
- A relative `-S`/`-L` value is treated as the lead's socket and refused.
- An unreadable ancestor link refuses the kill (fail-closed).
- `kill 0` is refused when the shell's group holds an ancestor; `-1` is always refused.
- A hard-linked socket is detected by inode via os.stat.
- These refusals are unliftable by grant, per CHANGELOG line 13.

## Not checked
- The three acceptance commands were not run (no Bash).
- test_guard.py and test_hooks.py changes were not read.
- Install/uninstall round-trip and the operator cost at scale were not measured.
- Git index state was not confirmed.

Noticed:
- `_ancestors` lru_cache may go stale in a long-lived fmmcp process after reparenting (LOW lead, no reproducer).
