**Verdict: changes needed.** I found no regression in the three allowed shapes as written, but I found two should-fix gaps. I read the code only and ran nothing. The `plugin/tests/run.py` tests, the T-4713 bench and the bun/deno runtimes are unrun.

## lens: adversarial (guard bypass)
- MEDIUM — fmguard.py:2606-2640 (`_spawned_commands`), `_PY_READ_CALLS` at ~4228-4308 — A python command that starts a computed command was refused before and is allowed now. The command is `python3 - <<'EOF'` with the body `import os, shutil; shutil.which('x'); n=input(); os.system(f'rm {n}')`. With no task active, the `shutil.which` call opens the write scan. Before, `_write_path_args` read `os.system`'s argument as a computed-path write and refused it ("brief" category). After, os.system, popen, exec* and spawn* are excluded from the write-path args, and the spawn scan turns the f-string into the bare command `"$_"`, which `check_bash` allows. `os.execv(f'{d}/payload', …)` goes the same way. Without the `shutil.which` line this was already allowed, so there is no new capability, only a lost incidental refusal. Before: refused. After: allowed. Fix: make `_spawned_commands` return an unknown marker for a fully computed command, as node does, or keep computed os.system/exec* arguments in the write scan. Confidence: medium.
- MEDIUM — fmguard.py ~3825-3830 (`_text_spawned`, `_node_argv`) — The words of the single `node -e` command are applied to every "js" unit. "js" also covers bun and deno, and `_node_argv` counts only node and nodejs. Command: `node -e 0 'git status'; bun -e "require('child_process').execSync(process.argv[1])" 'rm -rf /etc/x'`. The guard reads bun's `process.argv[1]` as `git status`, but the real value is the `rm` word. Before: refused as unreadable. After: allowed if bun's or deno's argv layout matches, which I did not verify. Fix: apply the words only to the unit of the `node -e` command, and give any other js interpreter's `process.argv` the unreadable verdict. Confidence: medium. This is a blocker if the runtime layout matches.
- LOW — fmguard.py:4236, `_opens_for_reading` — This is stricter than before for builtin `open`. A name, a conditional, a built string, `*a`, `**k`, an opener or an 8th argument as the mode is now refused. Ok.

Checked and sound:
- Node `--` handling returns None, and slices or negative argv indexes give the unreadable verdict.
- Argv words containing `$`, a backtick, a glob character, braces or a leading `~` are refused.
- Heredoc pairing binds words only for exactly one body, one stdin reader and a sole `<<` feed with no pipe, `< file` or here-string. Anything else gets `None`, which is the unreadable verdict.
- `feed_map` binds only to literal iterables and refuses starred arguments and `*a`/`**k` parameters. A literal in-project path through map is judged as the same literal write.
- Credential reads (`_interpreter_reads`) are unchanged.

## Acceptance criteria
- T-4724: met by the code. Write modes and non-literal modes stay refused, and credential reads are untouched. I did not run `test_guard_read_modes`.
- T-4716: met in code. map and pool.map bind over literal lists, `_UNBOUND` has its own reason, and node and python share the argv-spawn logic. Findings 1 and 2 show the verdicts do not always match.
- T-4713: not verifiable. The diff has no bench change or before/after row.

## Implicit decisions
- Heredoc words bind only in the single unambiguous layout.
- `"$_"` stands for any unreadable word.
- `_ARGV_BAD` is a regex over shell-expansion characters.
- `_node_argv` needs exactly one node command.
- Name hops are capped at 4 (`named`, `elems`); `bound` is capped at 200 and `reach` at 2000 nodes.
- `_UNBOUND` is a double `\x01` marker.
- Reading `/proc/<pid>/environ` through a computed path is explicitly allowed by the pinned test.

## Not checked
- `/proc/<pid>/mem` reads and the `classify_read` coverage for them.
- `<<-` heredocs, and `$(…)` and function wrappers around heredocs.
- A read whose content is sent on through socket or urllib.
- Per-Bash-call cost: `_py_runs` re-splits the command several times per check, and I did not measure it.
- False refusals on ordinary commands.

**Noticed:**
- `~/.claude/foreman/plugin/tests/test_guard.py:2197`: `subprocess.run(sys.argv[2].split())` with `--run "claude plugin install x@y"` probably now refuses as unreadable. Check it.
- Argv-spawn detection misses `from sys import argv as a` and `getattr(sys, 'argv')`. These were already allowed before, so nothing regressed.
- `builtins.open`, `dbm.open(p, 'c')` and `io.FileIO` are not seen as writers, before or after the change.
