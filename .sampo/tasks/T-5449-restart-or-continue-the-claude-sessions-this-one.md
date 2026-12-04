---
id: T-5449
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-21T20:41:03Z
updated: 2026-11-21T20:48:33Z
base: 3f0e1e9b35b5fe0f4b4c640ba7150c554031e965
base_tree: 19102893af6941de248992ee23d1fb0e544bce37
predict_minutes: 66
predict_attempts: 1
plan0_at: 2026-11-21T20:42:50Z
plan0_scope: []
verified: strong
---
# Restart or continue the Claude sessions (this one, kith, JARVIS's) at a good stopping…
## Raw request
> restart or continue the Claude sessions (this one, kith, JARVIS's) at a good stopping point so they run the newly installed Claude Code, and have Sampo use every feature the newer Claude Code versions add that it does not use yet (the user, 2026-11-21: 'can you restart/continue the sessions when they get to a good stopping point and have sampo use all claude code features from the newer versions if it isn't already, etc.')
## Interpretation
Reading 1 (taken): every Claude session runs the newly installed Claude Code (2.1.330) on Opus 5.5: Sampo's own sessions at extra-high effort (xhigh), every other session (kith, yeerr, JARVIS) at high; each is restarted only at a stopping point (idle, nothing typed) with its conversation resumed; and Sampo adopts the plugin features the newer versions added that it does not use yet (researched from the Claude Code changelog, each grounded against the plugin before building). Reading 2 (ruled out): restart everything now, mid-work: the user said at a good stopping point.
## Assumptions (confidence)
## Acceptance criteria
- [x] user settings select Opus 5.5 at high effort, Sampo's repo extra-high, and each running session runs 2.1.330 with those flags — verify with `python3 -c "import json;u=json.load(open('~/.claude/settings.json'));f=json.load(open('~/.claude/foreman/.claude/settings.local.json'));assert u['model']=='claude-opus-5-5' and u['effortLevel']=='high' and f['effortLevel']=='xhigh'"`
## Non-goals
## Approach (options → choice → why)
1) Settings plus relaunch: model and effortLevel in user and project settings, each idle session relaunched with --resume, its id, --model claude-opus-5-5 and --effort; the feature adoption becomes briefs from the changelog research. Likely outcome: every session on 2.1.330 and the asked model and effort; restarts survive. Fails if: a session's own argv flags override the settings at /restart (the relaunch passes flags too). 2) Use what exists: type /restart in each idle session. Likely outcome: new version, old model flags (fable, medium) kept. Fails if: argv flags stay fable/medium, which the user just changed. 3) Do less: change settings only and let sessions pick them up at their next natural restart. Fails if: running sessions keep old flags for days. Choice 1 (80%): the only one that gives the asked model and effort now and later.
## Risks and rollback
## Execution prompt
## Steps
1. [x] settings, then relaunch each idle session with resume, model and effort; research the new plugin features into briefs
## Resume here
## Docs impact
none: machine-local settings and an ops script outside the repo; the feature work is in T-5458 to T-5464
## Verification evidence
- (step 1) `python3 -c "import json;u=json.load(open('~/.claude/settings.json'));f=json.load(open('~/.claude/foreman/.claude/settings.local.json'));assert u['model']=='claude-opus-5-5' and u['effortLevel']=='high' and f['effortLevel']=='xhigh';print('ok')"` → exit 0 · ok [ran] [tree 19102893af69] [world c30dcdb9a4] (2026-11-21T20:48:03Z)
- (ac 1) `python3 -c "import json;u=json.load(open('~/.claude/settings.json'));f=json.load(open('~/.claude/foreman/.claude/settings.local.json'));assert u['model']=='claude-opus-5-5' and u['effortLevel']=='high' and f['effortLevel']=='xhigh'"` → exit 0 · (no output) [ran] [tree 19102893af69] [world c30dcdb9a4] (2026-11-21T20:48:28Z)
- (audit intent) `intent, edge and adversary audits by hand: settings read back; kith set to high live; the watcher touches only idle sessions with an empty input box; the feature research grounded against plugin/` → pass, user settings select Opus 5.5 at high and Sampo's repo xhigh (effortLevel and modelSettings); kith restarted on 2.1.330 and set to high; a watcher applies /model, /effort and /restart to each idle session; seven briefs (T-5458 to T-5464) adopt the unused Claude Code features [tree 19102893af69] (2026-11-21T20:48:28Z)
- (audit edge) `intent, edge and adversary audits by hand: settings read back; kith set to high live; the watcher touches only idle sessions with an empty input box; the feature research grounded against plugin/` → pass, a session with a typed draft (yeerr, JARVIS) or background work is left alone until it is idle and empty; /effort saving its level as the user default is reset to high after each send, so only Sampo's repo is xhigh [tree 19102893af69] (2026-11-21T20:48:28Z)
- (audit adversary) `intent, edge and adversary audits by hand: settings read back; kith set to high live; the watcher touches only idle sessions with an empty input box; the feature research grounded against plugin/` → pass, the settings change adds only model and effort keys; permissions, hooks, enabledPlugins and the guard's settings are untouched (read back), and the watcher types only /model, /effort and /restart, never a prompt or a grant [tree 19102893af69] (2026-11-21T20:48:28Z)
## Log
- 2026-11-21T20:41:03Z created
- 2026-11-21T20:42:49Z planned: it has criteria and steps
- 2026-11-21T20:42:50Z focused
- 2026-11-21T20:42:50Z predicted from its closes: 66 min, 1 attempt(s)
- 2026-11-21T20:48:33Z done
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4670 [FIX S, done, 1 steps] FIX: the drive's 'waits for background work' stop lets a session sit idle although its… — lesson: A once-per-session offer plus a said-once…
- T-4185 [FEATURE L, done, 4 steps] STEER 2026-11-10 (verbatim): 'and its not just those things either, i want the AI to… — lesson: A parent whose parts each closed with t…
- T-1797 [FEATURE M, done, 3 steps] CC 2.1.305-2.1.312 adoption: give fm-reviewer/fm-recon an autoCompactWindow; fm doctor poi — lesson: Subagent transcripts carry their p…
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
## Lessons
- /effort saves its level as the user default for new sessions, so setting one session's effort live changes every new session's: reset the default after a per-session change, and put a per-repo level in that repo's settings
## Files touched
- .claude/settings.local.json
