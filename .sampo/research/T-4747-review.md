**Verdict: changes needed.** The tests I read cover all three acceptance criteria. I could not run them, so the claims below come from reading the code and tracing the regexes by hand.

## lens: adversary
- HIGH — `plugin/lib/fmguard.py:4649` — `_types_switch` misses the unquoted remote-runner form. `_TYPER_WORD` is start-anchored and needs whitespace after the typer name. `ssh localhost tmux send-keys -t 0 '/fm-risk off' Enter`, `pct exec … -- tmux …`, `docker exec …`, `systemd-run … tmux …` and `ssh box "cd ~ && tmux …"` are therefore not refused. The typed text then reaches UserPromptSubmit as the user's own typing. — Scan every word, or the joined argv, for a typer name plus switch text. — confirmed
- HIGH — `plugin/lib/fmguard.py:4647-4650` — The check needs the switch text inside the typer's own argv, so indirect forms pass:
  - `printf '/fm-risk off' | tmux load-buffer - && tmux paste-buffer`
  - a heredoc, or a Write-tool file, followed by `tmux load-buffer`
  - `echo '/fm-risk off' | xargs -I{} tmux send-keys {} Enter`
  - `tmux send-keys -H 2f 66 …` (hex keys)

  The `xargs` entry in `_REMOTE_RUNNERS` is dead code. — In PreToolUse, stamp the session when the raw Bash text contains a typer name, `/dev/pts`, `TIOCSTI` or `expect`. `_fm_switch` then refuses ("did not run here") while a stamp is newer than the last consumed prompt. — confirmed
- HIGH — `plugin/lib/sampo/hooks.py:1906-1912` (used at `_fm_switch`, line 2075) — `_sent_by_program` trusts argv flags only. A nested interactive Claude given a positional prompt under a pty has no `-p`, so `unbuffer claude '/fm-risk off'`, `script -qec "claude '/fm-risk off'" /dev/null`, `expect` and Python `pty.spawn` all count as a person. The guard has no rule against launching a nested `claude` with a prompt. — Refuse in the guard any Bash that launches `claude` with a positional prompt starting `/fm-`. As defence in depth, have `_fm_switch` require that the hosting Claude's parent chain is not a Bash tool descendant. — confirmed
- MEDIUM — `plugin/lib/sampo/hooks.py:2804-2811` — Scheduler denial covers only CronCreate, ScheduleWakeup and RemoteTrigger. An MCP scheduled-tasks tool or MCP computer-use typing is not covered. `_fm_switch` also does not refuse when `pl.get("agent_id")` is set (a subagent prompt). — Deny by name pattern (`schedule|cron|trigger`), and refuse the switch when `agent_id` is present. — plausible. I did not verify that the hook fires for subagents.
- LOW — `plugin/lib/sampo/risk.py` (`set_switch`) — The check-then-remove sequence races. If another actor removes the record first, `os.remove` raises FileNotFoundError and the hook reports "did not run" although the record is already gone. — Catch FileNotFoundError and treat it as success. — confirmed

Channels that pass:
- Task notifications, cross-session messages and `<`-prefixed wrappers are rejected by the exact `\Z` match plus `machine_text`.
- The `_PASTED` strip is the same in the hook and in the deny.
- `claude -p` and `--resume -p` return None through `_sent_by_program` and `_oneoff`.
- Remote Control into the hosting `--remote-control` process is accepted by design, as the user's own account.
- Sampo's own tmux send-keys calls (`bus.py:134-136`, `modelup.py:318-319`) use fixed text and are not an injection channel.

## lens: edge
- LOW — `plugin/lib/fmguard.py:4637` — Over-refusal. These are refused though ordinary:
  - `watch -n1 "tmux capture-pane -p | grep /fm-risk"`
  - `ssh box "tmux capture-pane | grep /fm-trust"`
  - `tmux display-message '/fm-risk docs'`

  `git commit -m 'tmux …'` and `grep -n fm-risk README.md` are correctly not refused. — Require a sending verb (`send-keys`, `paste-buffer`, `load-buffer`, `type`, `key`) rather than only the typer name. — confirmed

## lens: intent
Ok. The criterion 1 and 2 behaviour matches the diff.

## lens: operator
Ok. There is no hot-path cost: one regex on the prompt and one string test per Bash command.

## lens: maintainer
- LOW — `plugin/lib/fmguard.py` and tests — No tests cover unquoted `ssh`, pipe or heredoc input, nested `claude` or `agent_id`. The `/dev/pts` clause does little on a hardened kernel. I could not check the Rust `MIRRORS` hash bump. — Add the failing cases above first, test-first.

## Acceptance criteria
1. Met on the code path and tests as written, not run. The exact `/fm-risk off`, `off here`, `on` and `/fm-trust off` write the same record with `via: "prompt"`, log the event and block with one line.
2. Met. Machine text, sentences that only mention the command, and `/fm-trust on` fall through.
3. Partly met. The three schedulers are denied. The Bash typing refusal exists but is bypassed by the findings above.

## Implicit decisions
- Exact-match `\Z` regex on the whole prompt.
- Record `via` is `"prompt"`.
- Trust in the hosting Claude's argv flags.
- Three hardcoded scheduler tool names.
- Remote Control counts as the user.

## Not checked
- I did not run the tests.
- I could not verify the Rust hash bump.
- I did not check whether the hook fires for subagents.
- I did not check double handling when the foreman-ui mod is loaded.
- I did not review MCP schedulers or computer-use tools.

**Noticed:**
- `plugin/lib/fmguard.py:8067` — `_WRAPPERS` (installer scan) and `_strip_wrappers` (line 1845) are two wrapper lists that can drift. Merge them into one.
- `xargs` in `_REMOTE_RUNNERS` is dead because the switch text never appears in its argv.
