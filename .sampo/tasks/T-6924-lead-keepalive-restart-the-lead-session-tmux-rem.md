---
id: T-6924
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-26T15:36:53Z
updated: 2026-11-26T16:14:05Z
asked: derived
base: ee46bf982bdb0579f019ba7388aeb5ca728090cb
base_tree: 62684cd470974548c44e824e708a9deddab33653
predict_minutes: 24
predict_attempts: 1
plan0_at: 2026-11-26T15:36:54Z
plan0_scope: []
ptier: small
ptier_why: claimed S
verified: strong
---
# Lead keepalive: restart the lead session (tmux + Remote Control) after a crash, and stop one OOM kill taking the whole pane scope
## Raw request
> Lead keepalive: restart the lead session (tmux + Remote Control) after a crash, and stop one OOM kill taking the whole pane scope
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] keepalive dry run finds the live lead and starts nothing — verify with `bash ~/.cache/claude-ops/scripts/lead_keepalive.sh --dry-run`
- [x] self-test starts a tmux session in its own scope from a user service — verify with `bash ~/.cache/claude-ops/scripts/lead_keepalive.sh --selftest`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] script + timer + DefaultOOMPolicy=continue drop-in
## Resume here
## Docs impact
none: user-level ops scripts outside the repo; the script header documents use, off switch and log
## Verification evidence
- (step 1) `bash ~/.cache/claude-ops/scripts/lead_keepalive.sh --dry-run` → exit 0 · lead alive: pid 695143 (claude --continue --remote-control ); nothing to do [ran] [tree 62684cd47097] [world c30dcdb9a4] (2026-11-26T16:13:43Z)
- (step 1) `bash ~/.cache/claude-ops/scripts/lead_keepalive.sh --selftest` → exit 0 · selftest: pane 714106 in tmux-spawn-655d0e23-4e4a-4d8a-9f71-2802f9fb2af3.scope, OOMPolicy=continue [ran] [tree 62684cd47097] [world c30dcdb9a4] (2026-11-26T16:13:46Z)
- (ac 1) `bash ~/.cache/claude-ops/scripts/lead_keepalive.sh --dry-run` → exit 0 · lead alive: pid 695143 (claude --continue --remote-control ); nothing to do [ran] [tree 62684cd47097] [world c30dcdb9a4] (2026-11-26T16:14:03Z)
- (ac 2) `bash ~/.cache/claude-ops/scripts/lead_keepalive.sh --selftest` → exit 0 · selftest: pane 719160 in tmux-spawn-9cc2ea5e-f3ac-4aaf-9905-e6a1ae1cd3e6.scope, OOMPolicy=continue [ran] [tree 62684cd47097] [world c30dcdb9a4] (2026-11-26T16:14:03Z)
- `bash ~/.cache/claude-ops/scripts/lead_keepalive.sh --dry-run` → exit 0 · reused: the same command passed on this tree and world at 2026-11-26T16:13:43Z [ran] [tree 62684cd47097] [world c30dcdb9a4] (2026-11-26T16:14:03Z)
- (audit edge) `self: read the script and units; ran the restart path against a fake claude on a fake SID/dir/session (miss -> 90 s wait -> start with the continue line intact in argv -> live seen -> rate limit holds -> off switch), a fresh tmux server started from a oneshot service survives in its own scope, the pane scope gets OOMPolicy=continue after the manager re-exec` → a /restart gap of under 90 s starts nothing; a crash loop is capped at one start per 10 min and 6 per 24 h; a deliberate quit is restarted too (off switch file) [tree 62684cd47097] (2026-11-26T16:14:03Z)
- (audit operator) `self: read the script and units; ran the restart path against a fake claude on a fake SID/dir/session (miss -> 90 s wait -> start with the continue line intact in argv -> live seen -> rate limit holds -> off switch), a fresh tmux server started from a oneshot service survives in its own scope, the pane scope gets OOMPolicy=continue after the manager re-exec` → log ~/.cache/claude-ops/lead_keepalive.log, timer lead-keepalive.timer every 60 s and 90 s after boot (linger on); journal kept quiet with LogLevelMax=notice [tree 62684cd47097] (2026-11-26T16:14:03Z)
- (audit self) `self: read the script and units; ran the restart path against a fake claude on a fake SID/dir/session (miss -> 90 s wait -> start with the continue line intact in argv -> live seen -> rate limit holds -> off switch), a fresh tmux server started from a oneshot service survives in its own scope, the pane scope gets OOMPolicy=continue after the manager re-exec` → no findings [tree 62684cd47097] (2026-11-26T16:14:03Z)
## Log
- 2026-11-26T15:36:53Z created
- 2026-11-26T15:36:54Z focused
- 2026-11-26T15:36:54Z predicted from its closes: 24 min, 1 attempt(s)
- 2026-11-26T15:37:01Z guard authorization added: system
- 2026-11-26T16:13:22Z hypothesis: the restart path (miss -> 90 s wait -> start -> rate limit) works and the continue line survives quoting; test: fake claude on a fake SID/dir/session records its argv; rules out quoting and rate-limit bugs
- 2026-11-26T16:13:59Z scope: all edits are outside the repo by design (user-level ops): ~/.cache/claude-ops/scripts/lead_keepalive.sh, ~/.config/systemd/user/lead-keepalive.{service,timer}, ~/.config/systemd/user.conf.d/oom-continue.conf
- 2026-11-26T16:14:04Z done
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6399 [FIX S, done, 2 steps] Sampo run refuses to start while the lead session runs Remote Control ('fm serve is…
- T-6691 [FEATURE L, planned, 12 steps] Batch: Sampo's folders drop the Foreman name: …; Sampo updates itself: automatic (on by …; T-3874 part 2: automatic upd…
- T-5903 [FIX M, done, 7 steps] After an unexplained session loss, sampo recover names the likely cause before anything is relaunched: the kill in the user journal and the…
- decision 2026-11-25: [confidence: 85%] After the 2026-11-25 reset two copies of conversation e43fecc5 run: the reset-started one in tmux sampo (pid 2440935, driving the …
- similar finished tasks took 2–7 steps
## Lessons
- Inside tmux, $TMUX names the server and overrides TMUX_TMPDIR: a test server needs -S PATH with env -u TMUX; a bare tmux kill-server kills the user's real server (it ended this lead at 09:37:55; T-6925 makes Ward block it)
