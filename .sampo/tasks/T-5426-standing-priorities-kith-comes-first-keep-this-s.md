---
id: T-5426
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-21T15:04:13Z
updated: 2026-11-26T01:50:08Z
steer_method_rate: 0.218
inferred_deps: [T-5387, T-5410]
inferred_why: T-5387: named in its request; T-5410: named in its request
batched_in: T-6655
---
# **Standing priorities:** Kith comes first. Keep this session light and don't start…
## Raw request
> It is 9 AM CST on 2026-11-21: the usage limit has reset. KITH TAKES PRIORITY (the user, 2026-11-20: "I will want kiths session to get everything done, and take priority, and not take forever to do a bunch of small tasks"): keep this session light, no Claude subagents while kith has work, my long jobs at nice 15. NO MODELS ON THIS MACHINE (the user, 2026-11-20: "can you stop running the local models here for now"): no ollama/gpu-* runs and no moon loop here until the user lifts it; the JARVIS box's models (jarvis*) are still allowed. FIRST, kith (tmux session kith): read its pane and 7d meter; restart the kith stuck watch; if it is idle or stopped with work queued, type one short line (under 80 chars) telling it to work its queue now, batching small tasks; check the bus steer sent 2026-11-20 was shown (sampo bus receipt). SECOND, JARVIS (box and tmux pane per memory jarvis-session-delivery): paused since 2026-11-20 13:20 CST (drive off; it sat at a Ward dialog asking the user for a core grant on its T-1582). Read its 7d meter. Turn its drive back on (sampo drive on, in /opt/jarvis). If the core-grant dialog is still open, press Escape (that cancels the ask, never grants), then type one short line (under 80 chars; Enter as a second command; confirm the box is empty): "NOW: T-1584, the car HUD light mode and time-of-day colours. Re-ask T-1582's core grant at the end." THEN, my own work at a moderate pace: read ~/.cache/claude-ops/land2-2026-11-20.log and land3-2026-11-20.log (record T-5410's evidence from the ship result), ~/.cache/claude-ops/remeasure2.log and remeasure2/*.grade.log (s8-060, s8-061 small, s21-062). In order: (1) finish T-5386 (sampo focus T-5386; diff backup in ~/.cache/claude-ops/t5386/; sampo check --affected; intent + edge + operator audits; sampo task finish --commit) unless a train is gating; (2) T-5411: where kith's small tasks spend their hours, cut the top two; (3) T-5387: read the re-measure against s8-054 (31/48
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- **Standing priorities:** Kith comes first. Keep this session light and don't start Claude subagents while kith has work queued. Run every long job of mine at `nice 15`. Kith should batch its small tasks rather than spend hours on them.
- **No local models:** Don't run ollama, `gpu-*` jobs or the moon loop on this machine until the user lifts the ban. The JARVIS box's models (`jarvis*`) stay allowed.
- **First, kith (tmux session `kith`):**
- Read its pane and its 7d meter, and restart the kith stuck watch.
- If kith is idle or stopped with work queued, type one short line (under 80 characters) telling it to work its queue now and batch small tasks.
- Check that the 2026-11-20 bus steer was shown (`sampo bus receipt`).
- **Second, JARVIS (box and pane per memory `jarvis-session-delivery`, work in `/opt/jarvis`):**
- It has been paused since 2026-11-20 13:20 CST. Read its 7d meter, then run `sampo drive on`.
- If the Ward core-grant dialog for T-1582 is still open, press Escape. That cancels the ask and never grants it. Never approve or grant it on the user's behalf.
- Then type one line (under 80 characters; send Enter as a separate command; confirm the input box is empty first): "NOW: T-1584, the car HUD light mode and time-of-day colours. Re-ask T-1582's core grant at the end."
- **Evidence first:** Read `~/.cache/claude-ops/land2-2026-11-20.log` and `land3-2026-11-20.log`, and record T-5410's evidence from the ship result. Also read `remeasure2.log` and `remeasure2/*.grade.log` (s8-060, s8-061 small, s21-062).
- **Then my own work, at a moderate pace and in this order:**
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-21T15:04:13Z created
- 2026-11-26T01:50:08Z batched into T-6655
## Follow-ups captured
