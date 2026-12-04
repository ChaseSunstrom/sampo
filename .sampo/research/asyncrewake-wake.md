# Live check: does Claude Code wake an idle session on an asyncRewake Stop hook exit 2? (T-4532)

**Answer: yes.** In a live interactive session, a Stop hook marked `asyncRewake` that exits 2 woke the idle session. The session read the hook's stderr line as a task notification and replied to it without any user input.

## What was run
- Claude Code 2.1.333, model claude-haiku-5-5, interactive, in its own tmux server (private socket), in a throwaway folder `~/.cache/sampo-probe-T4532/proj`.
- Project `.claude/settings.json` with one Stop hook: `command` = a probe script, `asyncRewake: true`, `timeout: 120`.
- The probe script read the Stop payload, slept 20 s, wrote one line to stderr, and exited 2.
- The session ran `sleep 100000` with `run_in_background`, replied "armed", and ended the turn. The background shell stayed alive ("waiting on 1 background shell").

## Timeline (UTC, from the probe's hook log and the session transcript)
- 04:43:56 Stop fired; the probe started its 20 s sleep.
- 04:44:16 the probe exited 2. The transcript then recorded a queued `task-notification` "Stop hook feedback" containing the stderr line `WAKE-PROBE-LINE: the Stop hook's asyncRewake exit 2 woke this session`.
- The session woke on its own (`origin: task-notification`). The reply said the wake was a probe, not a request, and that the background `sleep 100000` was still running.
- ~04:44:53 the next Stop fired and the probe woke the session a second time. See the caveat below.

## Findings
1. asyncRewake exit 2 wakes an idle session in Claude Code 2.1.333. The stderr text reaches the model as "Stop hook blocking error from command "Stop": <line>".
2. The wake lands while a background shell is still running. The job is not killed by the wake.
3. A wake happens once per Stop. Every turn that ends re-runs the Stop hooks, so a hook that always exits 2 wakes the session again after each turn. The probe hook exits 2 unconditionally, so it woke twice. This is a property of the probe, not of the real script: `plugin/hooks/wait-timer` (T-4525) exits 2 only when the job still runs, no turn has happened since the Stop that armed it, and the job was not named before. The repeat guard is therefore already part of the design, and this check does not exercise it.

## Not covered by this check (deviations from the request)
- The request asked for `FOREMAN_WAIT_LIMIT_S` short with the real wait-timer. This check used a standalone probe hook with a 20 s sleep, not the real `plugin/hooks/wait-timer`. It shows that the mechanism works. It does not show that the real script wakes correctly.
- The probe session also loaded the user's global hooks, including `${CLAUDE_PLUGIN_ROOT}/hooks/wait-timer`. No wait-timer wake appeared in the transcript. That is consistent with no drive state being armed, but the check does not prove the timer's own logic.

## Fallback decision
Not needed. The Stop event honours asyncRewake exit 2, so the fallback (the wait's last line arms its own deadline) was not added. Option A (live probe) is confirmed. Option B is not taken.

## Cleanup
The tmux server, the Claude session, the probe hook, and the `sleep 100000` background job were all gone after the session was killed. Nothing was left running.
