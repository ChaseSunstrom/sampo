**Verdict: changes needed.** The stamp is the right design, but its time windows and its spend-on-refusal rule let typed text through. Two hooks.json gaps leave MCP typing and MCP schedulers unwired. I read the code at the worktree's current tree and did not run the tests or the hooks.

## Is the stamp rule sound?
No. Your intent was to refuse whenever any typing call happened after the previous prompt. The code does something weaker, and each of these paths lets a typed switch pass:

- **HIGH — `core.py:843-850` (spend on refusal plus the 5 s retry).**
  - One stamp is spent by the first refused switch line, and the same line is accepted again once the retry window has passed.
  - A detached call, for example `nohup sh -c 'sleep 3; tmux send-keys "/fm-trust off" Enter; sleep 8; tmux send-keys "/fm-risk off" Enter' &`, leaves a stamp that the decoy line spends. The real line, 8 s later, passes.
  - Your intent rule as worded fails the same way, because the decoy counts as the previous prompt.
  - No window length fixes this, because the forger can wait longer. Sound options:
    - A switch typed in a session with an unspent or recent stamp stays refused until a quiet period of 15 minutes or more, and the person uses the CLI or the mod. This costs the phone path after any typing-named call.
    - Spend only on a retry that carries a one-time confirmation, shown in the refusal and not readable by the model without a new stamping call.
- **HIGH — `core.py:837` (other sessions, 120 s).** A record older than 120 s from another session is skipped even when it is still running. `sleep 130; tmux send-keys -t <B's pane> '/fm-risk off' Enter` in session A passes in B. Fix: check `running` before the age skip, bounded by `TYPED_RUNNING`.
- **HIGH — `core.py:839-841` (running, 300 s).**
  - Once a running record is older than 300 s, `continue` skips it entirely and does not treat it as an unspent mark. `sleep 310; tmux send-keys …` passes in the same session.
  - This also applies to a call the guard denied: no PostToolUse fires, so the record stays running and then expires silently.
  - Fix: after the TTL, fall through to the unspent path.
- **MEDIUM — `core.py:798-807` (parallel calls).**
  - `stamp_typed` overwrites the whole record, so one call's PostToolUse clears another call's `running` flag. A decoy spend followed by the long call's typing then passes with one stamp.
  - Fix: keep a set of `tool_use_id` values as `running` instead of a boolean.

## Other findings
- **HIGH — `plugin/hooks/hooks.json:34,62` (MCP tools never reach the hook).**
  - No PreToolUse matcher covers arbitrary `mcp__*` tools, so `_TYPING_MCP` (`hooks.py:2084`) never stamps before the call. The name-pattern scheduler deny at `hooks.py:2879` never sees an MCP scheduler tool.
  - Only PostToolUse reaches MCP tools, and it is `async: true`, so the stamp can land after the prompt hook has run.
  - Fix: add `mcp__.*(computer|keyboard|terminal|tmux|type|key|press|schedul|cron|trigger|wake|remind|later|delay|timer).*` to the matcher at line 62. Rust `sampo-fast` falls through to Python for unknown tools (`main.rs:128`), so it needs no change.
- **MEDIUM — `hooks.py:2124-2130`.**
  - The `CLAUDECODE=1` requirement weakens the ancestry check. `env -u CLAUDECODE` or `env -i` clears the marker, and a forger controls that. The ancestry is the fact-based test.
  - Your own builder's note says the marker alone is a false positive in a pane. The ancestor alone is not. A tmux server is daemonised and reparented to init, so it has no claude above it.
  - Fix: drop the marker requirement.
  - Ancestry is also lost once the outer Bash exits and the nested claude is orphaned.
  - Add to `_sent_by_program` that a positional prompt in the hosting claude's argv (anything starting with `/fm-`) means a program. It works whatever the ancestry or environment.

## Which listed open bypasses are cheap to close
- **Cheap now:**
  - Add typer names to `_TYPING_NAME`: `dtach|abduco|byobu|kitten|reptyr|ttyecho|uinput|openpty|forkpty|pty\.fork|0x5412|21522`.
  - Count only the first refusal.
  - Drop the marker.
  - Add the argv positional check.
  - Track parallel calls by `tool_use_id`.
  - Fix the matcher.
- **xdotool keysym:** `xdotool` is named in the call, so it is already stamped. This is closed unless the name is hidden.
- **Not cheap, accepted residual:**
  - A renamed claude.
  - Typing split across calls or built from a computed name.
  - A script that names no typer.
  - No `/proc`: `hooks.py:2127` fails open, and the refusal line plus the log event give detection.

## Round-1 findings
- Unquoted `ssh`/`pct` runner (HIGH): closed. The stamp scans the name anywhere in the call.
- Indirect forms: pipe, heredoc, `send-keys -H`, `xargs` (HIGH): closed for named typers.
- `_sent_by_program` nested claude (HIGH): partly closed. The marker is clearable, an orphaned claude escapes, and a renamed claude escapes.
- MCP schedulers and subagent prompt (MEDIUM): the native three are closed and the `agent_id` refusal is in place (`hooks.py:2142`). MCP is not reached (see above). I did not verify that a subagent prompt reaches the hook.
- `set_switch` race (LOW): closed at `risk.py:806`.
- Over-refusal (edge): closed. The sending-verb requirement at `fmguard.py:4681` and the runner-only `_after` leave `git commit -m 'tmux …'` and `capture-pane | grep` alone.

## Lenses
- **intent:** ok. The switch path, machine text, `/fm-trust on` and the scheduler denial match the criteria.
- **adversary:** changes needed. The four stamp windows, the MCP matcher gap and the marker requirement stand.
- **edge:** ok. The stamp scan also triggers on any Write or Edit whose content mentions `tmux`, `screen -x` or `script -x`, for example edits to `bus.py`. That costs one refused switch per stamp, which is friction and not a hole.
- **operator:** minor. With around 100 agents, the 120 s cross-session window and the 300 s running flag on denied calls refuse the person's switch often. The window length trades against the bypass above.
- **maintainer:** minor. Add tests for each window path above, for orphaned and `env -u` nested claudes, and for MCP routing. The stamp rule and its constants are now spread over `core.py`, `hooks.py` and `fmguard.py`.

## Not checked
Running the tests, whether the Rust hash is current, and a subagent's hook payload.

**Noticed:**
- `core.py:830` removes stamp files older than 7 days only when a switch prompt is handled. A lone stamp directory can grow if no switch is ever typed. Prune in `stamp_typed`.
