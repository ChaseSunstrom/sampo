**Verdict** — approve with nits. I found no confirmed bypass. I had no way to run commands, so every finding comes from reading the code and none was executed.

## lens: adversary

- MEDIUM — ~/.claude/foreman/.claude/worktrees/agent-a87750980d8d3acc1/plugin/lib/fmguard.py:6227-6234 (with `_frame_free`, `_moves_text(frames=True)`) — PLAUSIBLE, not run. `_frame_free` turns `${…}` into the literal `V` and drops lone `{` and `}`. In the base, a `{` made the command-word test in `clean` fail. After the change, `A=c; B=d; { ${A}${B} /tmp/x; }; echo $(cd /; rm -rf tmp)` may read as clean and drop the `$(` tail. `_COMPUTED` and `_MOVERS` still run on the unstripped code, but `_COMPUTED` does not match after `{` or a case-arm `)`. Fix: run `clean`'s command-word test on the unstripped text, or add `{` and a case-arm `)` as a preceding context in `_COMPUTED`. Then add a regression test that runs the command above on base and head and expects the same refusal. Confidence: low to medium.
- LOW — fmguard.py:7370 — `_ANY_NAME` is narrower than the existing `_NAME_COMPUTED` (fmguard.py:1111-1128). It lacks `read`, `mapfile`, `readarray`, `getopts`, `let` and `((…))` name-building forms. So `_carried` could drop a literal that a computed name later reads. Fix: reuse `_name_computed(text)` in `_carried`. Confidence: low.
- LOW — fmguard.py:7370 `_SPECIAL` omits GIT_DIR, GIT_WORK_TREE, GIT_INDEX_FILE, GLOBIGNORE, FIGNORE, SHELLOPTS, BASHOPTS and POSIXLY_CORRECT. `_assignments` (6849-6858) reads only the command's own words plus export and declare arguments. That reading suggests the base never used these from carried lines either, so probably no regression. Fix: add them to `_SPECIAL` anyway, or state why they are safe. Confidence: low.

Paths where I found no bypass:
- `_trap_inert` rejects `$(`, backtick, `<(`, `>(`, `((`, `${…=` and `$[`. Every command's basename must be in `_TRAP_SAFE`. `alias` and functions are not inert, so alias and function routes are closed.
- `_carried` keeps any assignment whose name appears in a piece. That covers `${!x}`, eval, `declare/local/export -n/-p` and `printf -v`.
- A trap carry with a stale value is not a bypass, because the script reader accepts unknown names anyway.

## Acceptance criteria
1. 3566-line script inside 2 s: not verifiable from the code. The test is in plugin/tests/test_guard_script_scale.py, and I could not run it.
2. Lines 1-300 plus 301-450 under 2x the two slices: not verifiable from the code, same reason.

## Implicit decisions
- `_TRAP_SAFE` command list.
- 40-line carry window in `_state_lines`.
- The `_SPECIAL` name set.
- `$`-free literals only for trap carry.
- mktemp literalisation applied per chunk.
- The `clean` frames pass runs only when tails remain and the text has `$(` or a backtick.

## Not checked
- I ran no tests or reproducers.
- Quoted-heredoc `$(` paths (`_strip_heredocs`, `_live_heredocs`, `_drop_data_heredocs`) were not read.
- `_command_words` bypasses were not analysed.
- The intent, edge, operator and maintainer lenses were not reviewed beyond a line each.

**Noticed:**
- The saved diff (~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4811.diff:366) adds plugin/tests/test_zz_probe.py, a probe whose test always calls `self.fail`. The file is absent from the worktree, so check that the commit doesn't carry it, since it would break the suite.
- docs/map/files-lib-5.md gained a line that no step names.
