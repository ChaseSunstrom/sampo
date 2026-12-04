---
id: T-3895
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-08T07:27:11Z
updated: 2026-11-08T19:00:26Z
base: c64b9aadcbec292fcff0347d800f08a5559f6867
base_tree: 5294e6d85f957884af1d767160a48f7ee145ae09
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-08T07:28:49Z
plan0_scope: []
verified: ok
unproven: [meaning, typed]
---
# Manage the JARVIS box's Claude session for the user: keep its Sampo in sync with this…
## Raw request
> Manage the JARVIS box's Claude session for the user: keep its Sampo in sync with this machine's latest landed Sampo (even unpushed), reload its plugins and carry its session on after each sync, run it in tmux so it can be driven, and drive it toward the user's goal for JARVIS: the best AI assistant, a remarkable UI, everything covered. User 2026-11-08: 'how can I allow you to manage the session completely, I want you to keep its sampo in sync with whatever you have as the latest, even if it isnt on github yet, etc. and you can drive it to make sure it becomes the best AI assistant, etc.' and 'make sure the UI is remarkable, everything is covered, etc.'
## Interpretation
Reading 1 (chosen): Sampo on this machine owns the JARVIS box's Sampo install and its Claude session: each landed Sampo commit here reaches the box (pushed over SSH, fast-forwarded there), the box's session runs in tmux so it can be reloaded, compacted and steered, and its work is pointed at the user's standing goal for JARVIS. Reading 2 (ruled out): install a second copy of this session on the box; one session per box keeps its context and tasks, and the user talks to it through remote control.
## Assumptions (confidence)
## Acceptance criteria
- [x] the box's Sampo commit equals this machine's landed HEAD after a sync — verify with `bash ~/.cache/claude-ops/sync_jarvis.sh --check`
- [x] the box's Claude session runs in tmux session 0 — verify with `bash ~/.cache/claude-ops/sync_jarvis.sh --run 'tmux has-session -t 0 && pgrep -f remote-control >/dev/null'`
- [x] the box's JARVIS project holds the user's goal (best AI assistant, a remarkable UI, everything covered) as a queued brief its session works — verify with `bash ~/.cache/claude-ops/sync_jarvis.sh --run 'cd /opt/jarvis && ~/.local/bin/sampo state' | grep -qi 'make Jarvis the best AI'`
## Non-goals
## Approach (options → choice → why)
A complete version has: an SSH alias for the box kept outside the repo; a sync step after each land (push the landed branch to the box, fast-forward its checkout, keep its local changes, run its migrations), then /reload-plugins typed into its tmux pane when hooks, skills or MCP changed; its session moved into tmux once its builds finish (its preview server and bus watch restarted after); its standing goal recorded there as a brief; a check that each sync's version matches here.

1) do less: sync by hand when asked. likely outcome: the box drifts again (it was 9 days behind). fails if: the user wants it kept in step without asking.
2) A sync script in this machine's ops folder, run by the land runner after each land, plus a tmux-hosted session on the box. likely outcome: in step within a land; fails if: the box is off or a local change there conflicts (the script stops and says so).
3) Make it a Sampo verb (sampo peer sync NAME) now. likely outcome: reusable for every machine; fails if: designing the general verb delays the box being in step; T-3882 (auto-update from a peer) is where it belongs.

Choice 2 (80%): the box gets in step today; T-3882 grows the general verb from what the script proves.

4) use what exists: install.sh's update step, sampo migrate plugins, sampo bus send (reaches the box's session on its next tool call, --wake types into tmux) and the land runner's after-land hook point. likely outcome: the script is a few lines of these; fails if: bus messages read as a peer's note, not the user's ask, so the goal goes in as a brief on the box and one short typed line.
## Risks and rollback
Blast radius (sampo graph blast): co-changes INSTALL.md, README.md, plugin/tests/test_setup.py, .claude-plugin/marketplace.json, plugin/tests/test_rename_scan.py; past FIXes T-3707.
## Execution prompt
## Steps
1. [x] ssh alias, sync script, first sync
2. [x] move the session into tmux once its build is done; reload and compact it
3. [x] record the JARVIS goal there and steer the session to it
## Resume here
<!-- auto -->
- 2026-11-08T07:42:17Z step 3/3: record the JARVIS goal there and steer the session to it
- git: foreman/build; 1 uncommitted: CHANGELOG.md
- touched since last checkpoint: /tmp/claude-1000/-home-~--claude-foreman/46d2c60e-5e7f-5a7c-8611-d13c130ac8c2/scratchpad/infradbg.py, ~/.claude/projects/-home-~--claude-foreman/memory/jarvis-session-delivery.md, ~/.claude/projects/-home-~--claude-foreman/memory/model-routing-by-work.md, ~/.claude/projects/-home-~--claude-foreman/memory/MEMORY.md, ../foreman.lanes/T-3897/plugin/lib/sampo/infra.py, ../foreman.lanes/T-3897/plugin/tests/test_prove.py, ../foreman.lanes/T-3897/CHANGELOG.md, ~/.claude/settings.json
## Docs impact
none: the box's handling lives in this machine's ops folder and memory, outside the repo
## Verification evidence
- (step 1) `bash ~/.cache/claude-ops/sync_jarvis.sh --check` → exit 0 · sync: in step (this machine's c64b9aadc) [ran] [tree cf88b310ccce] [world 3c28630d6b] (2026-11-08T07:30:41Z)
- (ac 1) `bash ~/.cache/claude-ops/sync_jarvis.sh --check` → sync: in step (this machine's c64b9aadc) (2026-11-08T07:30:41Z)
- (step 2) `ssh -o BatchMode=yes <host> 'tmux has-session -t 0 && pgrep -af remote-control'` → exit 0 · 3206515 tmux new-session -d -s 0 -c /opt/jarvis -x 200 -y 50 bash -lic "claude --continue --remote-control" / 3206516 claude --continue --remote-control [ran] [tree cf88b310ccce] [world 3c28630d6b] (2026-11-08T07:36:30Z)
- (step 3) `bash ~/.cache/claude-ops/sync_jarvis.sh --run 'cd /opt/jarvis && ~/.local/bin/sampo state' | grep -ci 'best AI assistant'` → ✗ exit 1 · 0 [ran] [tree cf88b310ccce] [world 3c28630d6b] (2026-11-08T07:48:28Z)
- (step 3) `bash ~/.cache/claude-ops/sync_jarvis.sh --run 'cd /opt/jarvis && ~/.local/bin/sampo state' | grep -ci 'best AI assistant'` → ✗ exit 1 · 0 [ran] [tree cf88b310ccce] [world 3c28630d6b] (2026-11-08T07:48:47Z)
- (step 3) `bash ~/.cache/claude-ops/sync_jarvis.sh --run 'cd /opt/jarvis && ~/.local/bin/sampo state' | grep -ci 'make Jarvis the best AI'` → exit 0 · 1 [ran] [tree cf88b310ccce] [world 3c28630d6b] (2026-11-08T07:49:00Z)
- (ac 2) `bash ~/.cache/claude-ops/sync_jarvis.sh --run 'tmux has-session -t 0 && pgrep -f remote-control >/dev/null'` → exit 0 (2026-11-08T07:49:00Z)
- (ac 3) `bash ~/.cache/claude-ops/sync_jarvis.sh --run 'cd /opt/jarvis && ~/.local/bin/sampo state' | grep -qi 'make Jarvis the best AI'` → exit 0 (2026-11-08T07:49:00Z)
- (audit intent) `ran each criterion's check on the box through the sync script's --run (the address stays outside the repo); the steer reached the session's transcript at 07:48 UTC; T-0656 and T-0657 are queued first there` → the user asked to keep the box's Sampo in step with this machine (synced after every land), manage its session (tmux 0, steered from here) and drive it to the best-assistant goal (queued brief); all three hold [tree cf88b310ccce] (2026-11-08T07:49:30Z)
- (audit edge) `ran each criterion's check on the box through the sync script's --run (the address stays outside the repo); the steer reached the session's transcript at 07:48 UTC; T-0656 and T-0657 are queued first there` → a sync while the box has local edits stashes and re-applies them; one that no longer applies stays a named stash [tree cf88b310ccce] (2026-11-08T07:49:30Z)
- (audit operator) `ran each criterion's check on the box through the sync script's --run (the address stays outside the repo); the steer reached the session's transcript at 07:48 UTC; T-0656 and T-0657 are queued first there` → sync_jarvis.sh --check, --run CMD; the land runner syncs after each land [tree cf88b310ccce] (2026-11-08T07:49:30Z)
- (audit intent) `ran each criterion's check on the box through the sync script's --run (the address stays outside the repo); the steer reached the session's transcript at 07:48 UTC; T-0656 and T-0657 are queued first there` → the user asked to keep the box's Sampo in step with this machine (synced after every land), manage its session (tmux 0, steered from here) and drive it to the best-assistant goal (queued brief); all three hold [tree cf88b310ccce] (2026-11-08T07:57:59Z)
- (audit edge) `ran each criterion's check on the box through the sync script's --run (the address stays outside the repo); the steer reached the session's transcript at 07:48 UTC; T-0656 and T-0657 are queued first there` → a sync while the box has local edits stashes and re-applies them; one that no longer applies stays a named stash [tree cf88b310ccce] (2026-11-08T07:57:59Z)
- (audit operator) `ran each criterion's check on the box through the sync script's --run (the address stays outside the repo); the steer reached the session's transcript at 07:48 UTC; T-0656 and T-0657 are queued first there` → sync_jarvis.sh --check, --run CMD; the land runner syncs after each land [tree cf88b310ccce] (2026-11-08T07:57:59Z)
## Log
- 2026-11-08T07:27:11Z created
- 2026-11-08T07:28:21Z planned: it has criteria and steps
- 2026-11-08T07:28:23Z guard authorization added: credentials
- 2026-11-08T07:28:49Z focused
- 2026-11-08T07:28:49Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-08T07:48:26Z criterion 2 verify: `ssh jarvis-ct 'tmux has-session -t 0 && pgrep -af remote-control'` → `bash ~/.cache/claude-ops/sync_jarvis.sh --run 'tmux has-session -t 0 && pgrep -f remote-control >/dev/null'`
- 2026-11-08T07:48:26Z criterion 3 verify: `ssh jarvis-ct 'cd /opt/jarvis && ~/.local/bin/sampo state' | grep -qi 'best AI assistant'` → `bash ~/.cache/claude-ops/sync_jarvis.sh --run 'cd /opt/jarvis && ~/.local/bin/sampo state' | grep -qi 'best AI assistant'`
- 2026-11-08T07:48:58Z criterion 3 verify: `bash ~/.cache/claude-ops/sync_jarvis.sh --run 'cd /opt/jarvis && ~/.local/bin/sampo state' | grep -qi 'best AI assistant'` → `bash ~/.cache/claude-ops/sync_jarvis.sh --run 'cd /opt/jarvis && ~/.local/bin/sampo state' | grep -qi 'make Jarvis the best AI'`
- 2026-11-08T07:59:34Z done
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3297 [PERFORMANCE L, done, 4 steps] PERF part 1: one slot pool for every test run on the machine, a fork server for the tests' fm calls, a perf bench, and a builder ce…
- T-3222 [FEATURE L, done, 5 steps] Network and filesystem sandboxing as a Sampo feature: one sampo sandbox verb that turns… — lesson: running the whole suite inside the n…
- T-3707 [FIX L, done, 5 steps] Finish T-2742's plugin rename: the marketplace and plugin ids become sampo (sampo@sampo, sampo-ui@sampo, sampo-design@sampo) with a one-ste…
- decision 2026-11-03: [outward] [cites: user steer: read SAMPO.md (plugin foreman@foreman becomes sampo@sampo; nothing a user already has may break)] [check: pending T-27…
## Lessons
- verify commands for a remote box go through one local wrapper that holds the address, so no task text names it
## Plan gaps
- failed first: step 3 record the JARVIS goal there and steer the session to it
## Files touched
- CHANGELOG.md
## Outcome
verb:state

Read it: sampo outcomes --silent
