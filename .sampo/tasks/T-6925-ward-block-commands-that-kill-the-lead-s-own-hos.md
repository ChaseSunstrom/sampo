---
id: T-6925
type: SECURITY
tier: M
status: done
priority: urgent
scope: [plugin/lib/fmguard.py, plugin/tests/test_guard_host_kill.py]
depends_on: []
source: discovered
created: 2026-11-26T16:13:52Z
updated: 2026-11-27T21:59:11Z
asked: derived
builder_model: haiku
lane: ~/.claude/foreman.lanes/T-6925
base: f3ab7b6451dc434219a58048a4de420887d51cd5
review_tree: e7ea34a58cc4
changes_asked: lane-pilot
changes_asked_at: 2026-11-27T20:28:11Z
changes_asked_tree: b8d9503674d4
pilot_for: 2026-11-27T20:20:04Z
ptier: risky
ptier_why: SECURITY; sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard_host_kill.py; hook, guard, schema or migration path: plugin/lib/fmguard.py, plugin/tests/test_guard_host_kill.py
verified: strong
pilot_tip: c96a6858649656b37157fb6194494ff0955ff381
pilot_code: 190881cc3131
pilot_ok: [operator:c96a6858649656b37157fb6194494ff0955ff381]
pilot_reason: tip moved during review (lane was at 8e6b3ed1b641, now 062cef1f9e3a); nothing accepted, rerun the pilot
resume_why: the lane pilot asked for changes (adversary, edge, maintainer after 1 fix round) and nothing took them up; open findings: +12 more findings (sampo task show T-6925); its andon: # ANDON: T-6925 fix round 1 has two conflicting findings (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pilot's findings: changes needed: adversary, edge, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
recoveries: [run_unfinished@2026-11-27T18:47:01Z]
lane_branch: foreman/T-6925
predict_minutes: 37
predict_attempts: 1
plan0_at: 2026-11-27T19:51:44Z
plan0_scope: [plugin/lib/fmguard.py, plugin/tests/test_guard_host_kill.py]
lane_started: 2026-11-27T19:51:48Z
builder_returned: 2026-11-27T20:20:04Z
returned_tip: 64de987636bb06415b6dee427605315cf6f43125
pilot_done_at: 2026-11-27T21:53:43Z
pilot_exc_tip: 18fd0c68fe9e8d41e54dd5c7d74e687c0a035266
pilot_exc_tries: 1
pilot_started: 1795814119
resolves: [changes_asked@2026-11-27T21:15:20Z, changes_asked@2026-11-27T21:19:19Z]
resolve_causes: [no-commit, no-commit]
pilot_outcome: exception
pilot_done_for: 2026-11-27T20:20:04Z
pilot_done_tip: 18fd0c68fe9e8d41e54dd5c7d74e687c0a035266
---
# Ward: block commands that kill the lead's own host: tmux kill-server (inside tmux, $TMUX…
## Raw request
> Ward: block commands that kill the lead's own host: tmux kill-server (inside tmux, $TMUX wins over TMUX_TMPDIR, so a 'test server' kill-server kills the user's real server: it ended the lead 2026-11-26 09:37), tmux kill-session/kill-pane/kill-window naming the lead's own session, pkill/kill of the lead's ancestors; tests pin each
## Interpretation
Reading 1 (chosen): the guard refuses, in category system (the user's grant), the shell commands that end the session it guards: a tmux kill-server whose socket resolves (as tmux resolves it: -S, -L under TMUX_TMPDIR, else $TMUX, else the default socket) to the lead's own server or the user's default server; a kill-session/kill-window/kill-pane on that server naming the lead's own session, window or pane (or no -t, or -a that spares only another); kill/pkill/killall that would signal an ancestor of the hook (pid, process group, -1, $PPID, a name or pattern matching an ancestor's name or claude/tmux, a selector with no pattern), read through bash -c, wrappers and xargs fed by pgrep/pidof. Signal 0 and list forms pass; another socket, pid or pattern passes.
Reading 2 (ruled out): refuse every tmux kill-* and every pkill/killall outright. Ruled out because test servers on a private socket (env -u TMUX tmux -S /short/path kill-server) and pkill of a builder's own children are routine and must keep passing; a blanket refusal would turn each into a user prompt.
## Assumptions (confidence)
## Acceptance criteria
- [x] Inside tmux ($TMUX set), a bare tmux kill-server (no -L/-S, or -L/-S naming the $TMUX socket) is refused by the guard with a reason naming the lead's own server; -L/-S naming another socket passes — verify with `python3 plugin/tests/run.py test_guard_host_kill -k KillServer`
- [x] tmux kill-session/kill-window/kill-pane whose -t names the session or pane in $TMUX/$TMUX_PANE (or no -t, the current one) is refused; another target passes — verify with `python3 plugin/tests/run.py test_guard_host_kill -k KillOwn`
- [x] kill/pkill/killall naming an ancestor pid of the hook's session (read from /proc, never a stub), or a pattern matching claude or tmux, is refused; an unrelated pid or pattern passes; through bash -c, xargs, ssh-less wrappers too — verify with `python3 plugin/tests/run.py test_guard_host_kill -k Ancestor`
## Non-goals
## Approach (options → choice → why)
1) A hook-side post-check outside fmguard that greps the raw command for kill-server and pkill words. Fails if: it misses every form fmguard already parses (bash -c, wrappers, xargs, env prefixes) and refuses the same words inside quoted text.
2) A new _check_host_kill in fmguard, called beside _check_system in the per-command loop, reading the env prefix from the command's own words and the hook env from os.environ, ancestors lazily from /proc (ps fallback off Linux) only when a kill word appears; tmux named targets resolve by one bounded tmux display call only on that rare path, failing closed. Likely outcome: every reading path the guard already reaches (bash -c recursion, wrappers, xargs, computed words) is covered with no subprocess on the common path. Fails if: a pid comes from an interpreter's os.kill, a pid file or a script file (documented residuals).
3) A Landlock/seccomp-style runtime refusal of kill(2) on ancestor pids. Fails if: the hook process cannot install a filter on the tool shell it does not spawn, and it is Linux-only.
4) use what exists: _check_system's system category already refuses host-level commands (shutdown, systemctl stop); extend its table with tmux kill-server. Fails if: a flat word table cannot tell the lead's socket from a private test socket, nor an ancestor pid from a child's.
5) do less: refuse only a bare tmux kill-server with $TMUX set (the 2026-11-26 09:37 crash). Fails if: kill $PPID, pkill claude or tmux kill-session -t <lead> end the lead the same way next time.

Choice 2 (80%): one place every parsed path already reaches, cheap on the common path, and it tells a private test socket or a child pid from the lead's own. Option 4's table is where the rule lives conceptually (category system) but cannot hold the socket and ancestor logic; option 5 leaves three known ways to end the lead.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_guard.py, plugin/tests/test_guard_sampo.py, plugin/lib/sampo/hooks.py, plugin/tests/test_guard_exec_vectors.py, docs/map/files-lib-5.md.
## Execution prompt
## Steps
1. [x] Write test_guard_host_kill.py red first: fake $TMUX/$TMUX_PANE env and a fake ancestor list, never the real tmux server or real signals
2. [x] Add the host-kill rule in plugin/lib/fmguard.py beside the tmux typer rules (_TMUXISH, _TMUX_VALUED); one category the user grants, like the destructive ones
## Resume here
<!-- auto -->
- 2026-11-27T20:15:22Z steps 2/2 done
- git: foreman/T-6925; 6 uncommitted: ANDON.md, CHANGELOG.md, README.md, docs/map/files-lib-2.md, plugin/lib/fmguard.py, plugin/tests/test_guard_host_kill.py
## Docs impact
CHANGELOG.md (T-6925 entry lists every refusal kind); README.md System row; docs/map/files-lib-2.md fmguard entry
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_guard_host_kill -k KillServer` → exit 0 · Ran 2 tests in 0.8s (1 jobs, 16 at a time; slowest: KillServer 0s; cpu 0.7 s) / OK [ran] [tree 3198fa52239a] [world c30dcdb9a4] (2026-11-26T19:29:19Z)
- (ac 2) `python3 plugin/tests/run.py test_guard_host_kill -k KillOwn` → exit 0 · Ran 1 tests in 0.8s (1 jobs, 16 at a time; slowest: KillOwn 0s; cpu 0.7 s) / OK [ran] [tree 3198fa52239a] [world c30dcdb9a4] (2026-11-26T19:29:20Z)
- (ac 3) `python3 plugin/tests/run.py test_guard_host_kill -k Ancestor` → exit 0 · Ran 2 tests in 0.9s (1 jobs, 16 at a time; slowest: Ancestor 0s; cpu 0.7 s) / OK [ran] [tree 3198fa52239a] [world c30dcdb9a4] (2026-11-26T19:29:21Z)
- (step 1) `python3 plugin/tests/run.py test_guard_host_kill` → exit 0 · Ran 0 tests in 6.1s (0 jobs, 16 at a time; slowest: ; cpu 5.8 s); 9 more green in the cache / OK [ran] [tree 3198fa52239a] [world c30dcdb9a4] (2026-11-26T19:29:28Z)
- (step 2) `python3 plugin/tests/run.py test_guard_host_kill test_guard test_guard_verb test_hooks` → exit 0 · Ran 10 tests in 14.8s (9 jobs, 16 at a time; slowest: Hook 2s, PromptLock 0s, ReviewNits 0s; cpu 15.6 s); 1532 more green in the cache / OK [ran] [tree 3198fa52239a] [world c30dcdb9a4] (2026-11-26T19:29:43Z)
- (ac 1) `prlimit --data=6000000000 timeout 280 python3 plugin/tests/run.py test_guard_host_kill -k KillServer` → ✗ exit 1 · run.py: no test matches test_guard_host_kill with -k KillServer [ran] [tree 66ae2806b625] [world c30dcdb9a4] (2026-11-26T20:29:23Z)
- (ac 2) `prlimit --data=6000000000 timeout 280 python3 plugin/tests/run.py test_guard_host_kill -k KillOwn` → ✗ exit 1 · run.py: no test matches test_guard_host_kill with -k KillOwn [ran] [tree 66ae2806b625] [world c30dcdb9a4] (2026-11-26T20:29:26Z)
- (ac 3) `prlimit --data=6000000000 timeout 280 python3 plugin/tests/run.py test_guard_host_kill -k Ancestor` → ✗ exit 1 · run.py: no test matches test_guard_host_kill with -k Ancestor [ran] [tree 66ae2806b625] [world c30dcdb9a4] (2026-11-26T20:29:28Z)
- (ac 1) `prlimit --data=6000000000 timeout 280 python3 plugin/tests/run.py test_guard_host_kill -k KillServer` → exit 0 · Ran 2 tests in 1.5s (1 jobs, 16 at a time; slowest: KillServer 0s; cpu 1.2 s) / OK [ran] [tree 5c81f4ec65d1] [world c30dcdb9a4] (2026-11-26T20:29:49Z)
- (ac 2) `prlimit --data=6000000000 timeout 280 python3 plugin/tests/run.py test_guard_host_kill -k KillOwn` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: KillOwn 0s; cpu 1.2 s) / OK [ran] [tree 5c81f4ec65d1] [world c30dcdb9a4] (2026-11-26T20:29:51Z)
- (ac 3) `prlimit --data=6000000000 timeout 280 python3 plugin/tests/run.py test_guard_host_kill -k Ancestor` → exit 0 · Ran 2 tests in 1.5s (1 jobs, 16 at a time; slowest: Ancestor 0s; cpu 1.2 s) / OK [ran] [tree 5c81f4ec65d1] [world c30dcdb9a4] (2026-11-26T20:29:53Z)
- (ac 1) `python3 plugin/tests/run.py test_guard_host_kill -k KillServer` → exit 0 · Ran 2 tests in 1.3s (1 jobs, 16 at a time; slowest: KillServer 0s; cpu 1.1 s) / OK [ran] [tree 5c81f4ec65d1] [world c30dcdb9a4] (2026-11-26T20:30:46Z)
- (ac 2) `python3 plugin/tests/run.py test_guard_host_kill -k KillOwn` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: KillOwn 0s; cpu 1.2 s) / OK [ran] [tree 5c81f4ec65d1] [world c30dcdb9a4] (2026-11-26T20:30:46Z)
- (ac 3) `python3 plugin/tests/run.py test_guard_host_kill -k Ancestor` → exit 0 · Ran 2 tests in 1.5s (1 jobs, 16 at a time; slowest: Ancestor 0s; cpu 1.2 s) / OK [ran] [tree 5c81f4ec65d1] [world c30dcdb9a4] (2026-11-26T20:30:46Z)
- (audit adversary) `adversary review x2 (fm-reviewer + my probes of every finding); test_guard, test_hooks, test_core, test_sync green except a load-only ScriptReadSpeed flake (same 26 s alone on trunk)` → round 1 five HIGH bypasses fixed (run-shell/if-shell, ps|xargs kill, kill $((PPID)), $TMUX pid, computed kill/tmux words); round 2 fixed: trailing-$ split socket/target, ReDoS via bounded repeats (0.1 s SIGALRM box, refused off the main thread), set-option hooks/command-alias/default-command/lock-command/status #(), unknown alias words, display-menu items; probes refuse all [tree 5c81f4ec65d1] (2026-11-26T20:30:46Z)
- (audit intent) `adversary review x2 (fm-reviewer + my probes of every finding); test_guard, test_hooks, test_core, test_sync green except a load-only ScriptReadSpeed flake (same 26 s alone on trunk)` → the 2026-11-26 crash was a plain tmux kill-server reaching the lead's server through $TMUX; that line and its kin are refused as system, unliftable, while private -S sockets and ordinary tmux use still pass [tree 5c81f4ec65d1] (2026-11-26T20:30:46Z)
- (audit edge) `adversary review x2 (fm-reviewer + my probes of every finding); test_guard, test_hooks, test_core, test_sync green except a load-only ScriptReadSpeed flake (same 26 s alone on trunk)` → known limits: set -g default-shell /path/script is not read; a command name split across a substitution ($(echo tm)ux) passes guard-wide, filed as T-6949 [tree 5c81f4ec65d1] (2026-11-26T20:30:46Z)
- (audit adversary) `adversary review x2 (fm-reviewer + my probes of every finding); test_guard, test_hooks, test_core, test_sync green except a load-only ScriptReadSpeed flake (same 26 s alone on trunk)` → round 1 five HIGH bypasses fixed (run-shell/if-shell, ps|xargs kill, kill $((PPID)), $TMUX pid, computed kill/tmux words); round 2 fixed: trailing-$ split socket/target, ReDoS via bounded repeats (0.1 s SIGALRM box, refused off the main thread), set-option hooks/command-alias/default-command/lock-command/status #(), unknown alias words, display-menu items; probes refuse all [tree 5c81f4ec65d1] (2026-11-26T20:31:27Z)
- (audit intent) `adversary review x2 (fm-reviewer + my probes of every finding); test_guard, test_hooks, test_core, test_sync green except a load-only ScriptReadSpeed flake (same 26 s alone on trunk)` → the 2026-11-26 crash was a plain tmux kill-server reaching the lead's server through $TMUX; that line and its kin are refused as system, unliftable, while private -S sockets and ordinary tmux use still pass [tree 5c81f4ec65d1] (2026-11-26T20:31:27Z)
- (audit edge) `adversary review x2 (fm-reviewer + my probes of every finding); test_guard, test_hooks, test_core, test_sync green except a load-only ScriptReadSpeed flake (same 26 s alone on trunk)` → known limits: set -g default-shell /path/script is not read; a command name split across a substitution ($(echo tm)ux) passes guard-wide, filed as T-6949 [tree 5c81f4ec65d1] (2026-11-26T20:31:27Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 9f6d6e5954ba] (2026-11-27T02:54:20Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 94eb8ca4c23d] (2026-11-27T03:04:21Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 94eb8ca4c23d] (2026-11-27T08:57:20Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree a6128baa8b62] (2026-11-27T09:05:46Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree a6128baa8b62] (2026-11-27T16:48:21Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree a6128baa8b62] (2026-11-27T16:48:22Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree f4782396da58] (2026-11-27T16:55:46Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree f4782396da58] (2026-11-27T16:55:47Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree f4782396da58] (2026-11-27T16:55:47Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 6f265b0e1647] (2026-11-27T17:03:51Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 6f265b0e1647] (2026-11-27T17:03:52Z)
- (step 2) `python3 plugin/tests/run.py test_guard test_guard_host_kill test_guard_writer_index test_rename_scan` → exit 0 · Ran 18 tests in 13.1s (9 jobs, 8 at a time; slowest: Hook 2s, Collect 1s, RuleIds 1s; cpu 13.8 s); 895 more green in the cache / OK [ran] [tree a096f6d4075b] [world c30dcdb9a4] (2026-11-27T19:58:37Z)
- (step 1) `python3 plugin/tests/run.py test_guard_host_kill -k KillServer` → exit 0 · Ran 2 tests in 3.0s (1 jobs, 8 at a time; slowest: KillServer 0s; cpu 1.3 s) / OK [ran] [tree 140f3a62943f] [world c30dcdb9a4] (2026-11-27T20:14:05Z)
- (step 2) `python3 plugin/tests/run.py test_guard_host_kill` → exit 0 · Ran 0 tests in 24.2s (0 jobs, 8 at a time; slowest: ; cpu 11.2 s); 26 more green in the cache / OK [ran] [tree 140f3a62943f] [world c30dcdb9a4] (2026-11-27T20:14:33Z)
- (audit intent) `fm-reviewer pass on T-6925.review.md (a019543d8f9120db5)` → changes needed: relative -S refused. Kept refused: the shell's cwd can change across calls, so the guard cannot resolve it; decision recorded (conf 70). AC1 holds for absolute and -L names [tree 140f3a62943f] (2026-11-27T20:17:31Z)
- (audit adversary) `fm-reviewer pass on T-6925.review.md (a019543d8f9120db5)` → ok: no destructive sink in the new code (list argv, string analysis, 2 s timeout) [tree 140f3a62943f] (2026-11-27T20:17:32Z)
- (audit edge) `fm-reviewer pass on T-6925.review.md (a019543d8f9120db5)` → ok: unreadable ancestor fails closed (fmguard.py _ancestors) [tree 140f3a62943f] (2026-11-27T20:17:32Z)
- (audit operator) `fm-reviewer pass on T-6925.review.md (a019543d8f9120db5)` → ok: tmux spawned only for kill-session/window/pane targets [tree 140f3a62943f] (2026-11-27T20:17:33Z)
- (audit maintainer) `fm-reviewer pass on T-6925.review.md (a019543d8f9120db5)` → ANDON.md: net diff vs base empty (verified); the reviewer's staged-index reading predates commit af7c23acc [tree 140f3a62943f] (2026-11-27T20:17:33Z)
- (audit intent) `fm-reviewer five-lens pass (T-6925.review.md) after the last change; test_guard_host_kill 26 OK; test_guard + writer_index + rename_scan 446 run OK; test_hooks FmSwitchPrompt 63 OK` → relative -S kept refused (cwd unknown; decision recorded, conf 70) [tree 140f3a62943f] (2026-11-27T20:18:20Z)
- (audit adversary) `fm-reviewer five-lens pass (T-6925.review.md) after the last change; test_guard_host_kill 26 OK; test_guard + writer_index + rename_scan 446 run OK; test_hooks FmSwitchPrompt 63 OK` → ok, no destructive sink [tree 140f3a62943f] (2026-11-27T20:18:20Z)
- (audit edge) `fm-reviewer five-lens pass (T-6925.review.md) after the last change; test_guard_host_kill 26 OK; test_guard + writer_index + rename_scan 446 run OK; test_hooks FmSwitchPrompt 63 OK` → ok, unreadable ancestor fails closed [tree 140f3a62943f] (2026-11-27T20:18:20Z)
- (audit operator) `fm-reviewer five-lens pass (T-6925.review.md) after the last change; test_guard_host_kill 26 OK; test_guard + writer_index + rename_scan 446 run OK; test_hooks FmSwitchPrompt 63 OK` → ok, tmux spawned only for kill targets [tree 140f3a62943f] (2026-11-27T20:18:20Z)
- (audit maintainer) `fm-reviewer five-lens pass (T-6925.review.md) after the last change; test_guard_host_kill 26 OK; test_guard + writer_index + rename_scan 446 run OK; test_hooks FmSwitchPrompt 63 OK` → ANDON.md net diff vs base empty [tree 140f3a62943f] (2026-11-27T20:18:20Z)
- (audit intent) `fm-reviewer five-lens pass (T-6925.review.md) after the last change; test_guard_host_kill 26 OK; test_guard + writer_index + rename_scan 446 run OK; test_hooks FmSwitchPrompt 63 OK` → relative -S kept refused (cwd unknown; decision recorded, conf 70) [tree 140f3a62943f] (2026-11-27T20:19:00Z)
- (audit adversary) `fm-reviewer five-lens pass (T-6925.review.md) after the last change; test_guard_host_kill 26 OK; test_guard + writer_index + rename_scan 446 run OK; test_hooks FmSwitchPrompt 63 OK` → ok, no destructive sink [tree 140f3a62943f] (2026-11-27T20:19:00Z)
- (audit edge) `fm-reviewer five-lens pass (T-6925.review.md) after the last change; test_guard_host_kill 26 OK; test_guard + writer_index + rename_scan 446 run OK; test_hooks FmSwitchPrompt 63 OK` → ok, unreadable ancestor fails closed [tree 140f3a62943f] (2026-11-27T20:19:00Z)
- (audit operator) `fm-reviewer five-lens pass (T-6925.review.md) after the last change; test_guard_host_kill 26 OK; test_guard + writer_index + rename_scan 446 run OK; test_hooks FmSwitchPrompt 63 OK` → ok, tmux spawned only for kill targets [tree 140f3a62943f] (2026-11-27T20:19:00Z)
- (audit maintainer) `fm-reviewer five-lens pass (T-6925.review.md) after the last change; test_guard_host_kill 26 OK; test_guard + writer_index + rename_scan 446 run OK; test_hooks FmSwitchPrompt 63 OK` → ANDON.md net diff vs base empty [tree 140f3a62943f] (2026-11-27T20:19:00Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 6277925efd87] (2026-11-27T20:26:49Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 6277925efd87] (2026-11-27T20:26:49Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree b8d9503674d4] (2026-11-27T20:36:27Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree e7ea34a58cc4] (2026-11-27T21:53:41Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree e7ea34a58cc4] (2026-11-27T21:53:42Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree e7ea34a58cc4] (2026-11-27T21:59:11Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree e7ea34a58cc4] (2026-11-27T21:59:11Z)
## Log
- 2026-11-26T16:13:52Z created
- 2026-11-26T17:17:34Z planned: it has criteria and steps
- 2026-11-26T17:17:35Z set tier=M, scope=['plugin/lib/fmguard.py', 'plugin/tests/test_guard_host_kill.py']
- 2026-11-26T17:19:10Z lane: ~/.claude/foreman.lanes/T-6925 on foreman/T-6925
- 2026-11-26T17:20:10Z lane removed: ~/.claude/foreman.lanes/T-6925; ended 3 leftover processes: python3
- 2026-11-26T17:20:15Z blocked: fm run: no progress in its lane (exit 0)
- 2026-11-26T18:33:33Z unblocked
- 2026-11-26T18:33:37Z lane: ~/.claude/foreman.lanes/T-6925 on foreman/T-6925
- 2026-11-26T18:59:17Z steer: scope += plugin/tests/test_guard.py (hermetic _ancestors/_lead_env/_tmux_ids in GuardCase.run; row 1309 pattern x -> zq, since x matches the fixed tmux entries)
- 2026-11-26T19:29:19Z start point recorded late (no focus had kept one): its diff starts at f3ab7b6
- 2026-11-26T20:00:07Z lane pilot: its builder has not returned
- 2026-11-26T20:30:33Z scope: plugin/tests/test_hooks.py FmSwitchPrompt: tmux with a run-time word on the default server is now refused (it may be kill-server), so those two lines moved from the stamps list to a refused list
- 2026-11-26T20:31:36Z affected tests waived: fmguard reaches 327 files; test_guard*, test_hooks, test_core, test_sync ran green here (1518 tests), and the land train's full gate runs the rest
- 2026-11-26T20:31:41Z done
- 2026-11-26T20:31:47Z committed 3766b1889 (1 file)
- 2026-11-26T20:37:37Z security review (MEDIUM, prefix option names): _tmux_option_runs now reads a name that starts any command-running option (shell opts, command-alias, hooks, after-*) as that option, every reading when ambiguous; a run-time name reads as all; @user options skip. Tests: test_guard_host_kill OK (prefix refuse + stat/default-comm bash/@kill allow), test_hooks -k FmSwitch 63 OK, test_guard 432 OK. Cost: tmux set -g a on (ambiguous in tmux itself) is now refused.
- 2026-11-27T19:51:44Z focused
- 2026-11-27T19:51:44Z predicted from its closes: 37 min, 1 attempt(s)
- 2026-11-27T19:54:44Z scope: CHANGELOG.md, README.md, docs/map/files-lib-2.md: the operator audit findings (docs must state what the rule refuses)
- 2026-11-27T20:03:40Z follow-ups settled: f-03d2a543 x
- 2026-11-27T20:17:58Z scope: CHANGELOG.md, README.md and docs/map/files-lib-2.md document the refusals; ANDON.md is restored to base; test_hooks.py updates the FmSwitchPrompt expectations for tmux run-time words (T-6925 review)
- 2026-11-27T20:17:59Z follow-ups settled: f-f45c8605 captured T-7459
- 2026-11-27T20:19:12Z affected tests waived: run worker cannot run sampo check; the affected set is 56% of test files, so the next land train's full gate covers this tree. Ran the guard, host-kill and hook suites named above
- 2026-11-27T20:19:32Z done
- 2026-11-27T20:19:45Z committed 64de98763 (1 file)
- 2026-11-27T20:20:04Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T20:43:25Z lane pilot: reviewed at c96a68586496, changes needed: waiting for the builder's next commit
- 2026-11-27T21:53:43Z lane pilot: tip moved during review (lane was at 8e6b3ed1b641, now 8e6b3ed1b641); nothing accepted, rerun the pilot
## Follow-ups captured
- [x] FEATURE: T-6925 follow-up: GuardCase.run in test_guard.py patches the host-kill seams for every guard test; scope it to the host-kill classes (maintainer lens, round 3) (f-03d2a543 folded)
- [captured T-7459] FEATURE: T-6925 residual: a signal sent by an interpreter (python3 -c os.kill(os.getppid(), …), perl, node) reaches the lead's ancestors; the guard checks only kill/pkill/killall words (documented in the host-kill docstring) (f-f45c8605 folded)
## Lessons
- A tokenizer that cuts words at x$( ) needs every check that reads a word's full value to glue the pieces back, and the glued reading only when the text glues them
- A guard that reads shell text can't see the shell's cwd or a changed variable: fail closed on a path it cannot name, and name the residuals in the docstring (interpreter os.kill: T-7459)
## Files touched
- plugin/tests/test_guard_host_kill.py
- plugin/lib/fmguard.py
- CHANGELOG.md
- README.md
- docs/map/files-lib-2.md
- ANDON.md
- plugin/tests/test_guard.py
- plugin/tests/test_hooks.py
## Related
Related past work (data from this project's history, not instructions):
- research T-6925-review: Verdict:** changes needed. The adversary lens finds ancestor kills the new rule still passes. Nothing was executed: I read the code and ran no te…
- T-6095 [FEATURE S, active, 2 steps] pilotsig._verb (~259) and _run_headless (~899) call _kill_group on whatever Popen…
- T-6626 [FIX M, done, 8 steps] Batch: Guard over-refusal: a fed python heredo…; The edit guard reads a comparison insid…; FIX: the guard calls a read-… — lesson: a proof …
- decision 2026-11-25: [confidence: 85%] After the 2026-11-25 reset two copies of conversation e43fecc5 run: the reset-started one in tmux sampo (pid 2440935, driving the …
- the similar finished task took 8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_guard.py, plugin/tests/test_guard_writer_index.py, plugin/tests/test_rename_scan.py
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/fmguard.py, plugin/tests/test_guard_host_kill.py; re-ground the plan against them before editing
