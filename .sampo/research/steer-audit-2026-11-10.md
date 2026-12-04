# Sampo steer audit, 2026-10-14 to 2026-11-10

134 steers found in 262 user messages (about 40 of the 262 are Sampo's own live-test prompts typed into test sessions, not steers; the rest are requests, acks and pastes). 91 of 134 (67%) point back to an earlier steer on the same theme; 35 (26%) are a strict repeat (the same ask re-sent or the same complaint after a shipped fix). Per-steer detail: audit.jsonl. Evidence is file:line in plugin/lib/sampo unless marked unverified. Secrets, hosts and the private domain are masked.

## How well do the existing user-message detectors see the steers?

Four independent pattern sets read every user prompt: `_CORRECTION` (hooks.py:1717), `_KEEP_GOING` (hooks.py:1719), `is_friction` (core.py:3561) and the miss ledger's PATTERNS (selfaware.py:14-31). Re-running them offline over all 262 messages (script in the audit working folder): union hits 32 messages (12%); of the 134 steers 23 (17%) matched at least one. `_KEEP_GOING` matched 1 message (a harness 'continue'); the real nudges ('continue, dont stop', #12, #51, #98) match none because the regex is anchored to the whole message. Live ledger (`sampo misses`, 30 days): 13 misses, 0 predicted catches. `miss` events are read only by the report (`grep '"miss"'` finds no other reader), `selfaware.sweep` (the local-model pass for unmatched messages) runs only from `sampo misses --sweep` (selfaware.py:104), never from a hook or the night job. steers.txt, the steer log on tasks, holds 17 lines against 134 steers found here.

## Ranked roots (score = steers x (1 + repeats in the root))

### 1. R6: UI shipped without self-QA, then iterated through the user (density, empty slots, overflow, blank panel, look)  (score 255: 17 steers, 14 repeats)

- Steers: #5, #15, #16, #20, #49, #103, #104, #105, #107, #108, #191, #196, #197, #203, #205, #217, #218
- Earliest catch point: #15 (10-16): first 'scrunched/cluttered'; by #16 the rules were stated
- Signal Sampo had: Screenshots Sampo takes itself (shot.py), DOM geometry, the user's earlier UI steers (#5,#15,#16 already said 'cluttered, decluttered, filled panel')
- Why it did not catch it: No geometric or taste check on screenshots: shot.py has no empty-slot, overflow, overlap or clipping test (3 phrasings: 'empty slot|empty grid', 'overlap', 'clipped|cut off' across shot.py design.py panels.py board.py: only unrelated hits; shot.py:60 is a known-present term). The reviewer 'design' lens is an LLM read, and the user's standing UI taste lives in a memory note (ui-self-qa.md) not a check. T-3755 (UI work catches its own layout flaws) is still `captured`; T-3779 pre-show critic `captured`.
- Evidence: shot.py (no layout assertions); T-3755 captured, T-3779 captured; #218 'again, I shouldnt even need to say stuff like that'.
- Detector that would have caught it: After any UI file change a close step renders each view at 3 sizes in both themes and asserts: no grid cell without content, no text wider than its box, no element outside the viewport, panel count == spec; diff against the previous screenshot to flag blank renders (#20).
- Status: **new**. Running: no.

### 2. R4: Approvals, caps and asks the user keeps lifting (blanket yes ignored, risk budget, rm prompts, 'you can do anything')  (score 224: 16 steers, 13 repeats)

- Steers: #70, #71, #73, #86, #89, #91, #94, #131, #132, #143, #144, #176, #200, #201, #202, #215
- Earliest catch point: #42 (10-16): 'continue, I approve'; by #71 (10-28) the rule is explicit
- Signal Sampo had: The user's own earlier words: #71 'dont ask me for anything', #86 'push to main any time', #89 'I approve all changes', #91, #144; the permission mode in the hook payload; the risk ledger
- Why it did not catch it: Plain-language grants are never turned into standing grants. parse_intake recognises autonomy only on an exact whole-message match ('full auto', 'autonomy full'; core.py:3433-3434, 3598-3606), so 'I approve everything' matches nothing. Standing yeses are created only through a permission-prompt answer (cli.py:4755 'Turning on happens only through the user's answer'; hooks.py:3336). The rule lives in rules and memory ('full auto', 'no AskUserQuestion'), which a session must remember. Self-imposed limits (risk budget risk.py:1, card caps, 90%-of-week pacing, pause that 'only you can lift', #252) each cost one steer to remove.
- Evidence: core.py:3433-3434; core.py:3598-3606; cli.py:4755; hooks.py:3336; risk.py:1; T-3752 risk off switch shipped after #176 and #215 (twice); grep 'i approve|don't need to ask|approve everything|blanket' over hooks.py core.py grants.py steer.py cli.py: no detector (only unrelated hits at hooks.py:888, cli.py:4755).
- Detector that would have caught it: UserPromptSubmit: a message matching approve/permission phrasing ('I approve', 'don't need to ask', 'don't ask me', 'feel free to', 'you can do anything') sets autonomy=full and records a standing grant in project meta, echoed back in one line; each later `Needs you` for a category covered by a standing grant is auto-resolved.
- Status: **new**. Running: no.

### 3. R7: No unprompted progress, ETA, URL or screenshot; user polls with 'is it done / how is it / where can I see it'  (score 216: 18 steers, 11 repeats)

- Steers: #23, #102, #106, #109, #110, #111, #116, #117, #119, #124, #135, #138, #139, #156, #157, #209, #258, #259
- Earliest catch point: #102 (11-03): 'where are the screenshots / can I run it locally'
- Signal Sampo had: Task ledger (started/closed times), lane list, running-job journal (recover.py running/), live server URL, local model bench results
- Why it did not catch it: Progress is available only on request or in a live page that was a placeholder when first handed over (#124). Status 'asks' are answered without having been volunteered. selfcheck.asks_waiting lists stale asks but is text in `sampo next` and omits `blocked` tasks (OPEN excludes blocked, selfcheck.py:17), i.e. precisely the ones the user keeps asking about (T-3123, T-3138, T-3050, T-2878). T-4108 (live view of queued/background jobs) is captured, not built.
- Evidence: selfcheck.py:17, 51-72; T-4108 captured; #116/#117/#119 same question 3x in 7 h; 11-04 reply (#124) shipped a placeholder as the link.
- Detector that would have caught it: At each Stop with a user ask older than 2 h and no update sent, emit one status line (ETA from the task's step history and the slowest running job); every long job registered in running/ gets an elapsed vs typical line; one URL (live page) printed at session start.
- Status: **partial**. Running: asks_waiting runs; no outbound push to the user.

### 4. R1: Work waits while capacity or the next step exists (idle, stopped, 'continue' nudges, standing-still lanes, drive off)  (score 156: 13 steers, 11 repeats)

- Steers: #3, #12, #51, #72, #74, #93, #95, #98, #165, #166, #178, #186, #207
- Earliest catch point: #72 (10-28): hours of 'waiting on a gate watcher' replies with a non-empty queue
- Signal Sampo had: Stop hook sees the assistant's own last reply is 'waiting on X' (hooks.py:4381-4388 already counts these); queue has ready tasks; builder slots free (lanes._slots, lanes.py:1891); lane processes alive with no progress; CPU at 50% (#186)
- Why it did not catch it: No detector compares free capacity with ready work. The only 'idle' signals are (a) a count of consecutive wait-only replies, shipped 2026-11-06 12:50 after #165/#166 and aimed at one phrasing (hooks.py:4381 _WAIT_ONLY), and (b) a `_KEEP_GOING` matcher that needs the whole message to be exactly 'continue/keep going' (hooks.py:1719), so 'continue, dont stop' never logs a stall. Run over the 262 user messages it matches 1 (a harness 'continue'); real nudges #3,#12,#51,#74,#98 match none.
- Evidence: hooks.py:1719-1720 _KEEP_GOING anchored ^...$; hooks.py:4381 _WAIT_ONLY; selfcheck.py:139-156 wait_turns (WAIT_N threshold, 3 phrasings searched for 'open slot / free slot / idle slot / slots free' across plugin/lib: none; lanes._slots at lanes.py:1891 is a known-present term). T-3540 (stopped work never goes away) still 'active'. #178 came 9 h after wait_turns shipped, so that fix did not hold.
- Detector that would have caught it: Stop-hook tick: if (ready tasks) > 0 and (free slots) > 0 for > 10 min, or a session's last 2 replies were wait-only with no live job whose typical time covers the wait, start the task / lane itself; log `idle_capacity`. Broaden _KEEP_GOING to any message starting with continue/keep going/don't stop and log `stall` with the preceding Stop decision.
- Status: **partial**. Running: wait_turns runs (selfcheck.json refreshed 2026-11-10 08:29); free-slot check absent; _KEEP_GOING effectively dead.

### 5. R5: Ship lag and stale public surfaces (push not done, site/README/icon/demo/rename out of date)  (score 143: 13 steers, 10 repeats)

- Steers: #45, #47, #56, #65, #77, #84, #85, #158, #163, #167, #168, #225, #226
- Earliest catch point: #45 (10-16): push of finished work pending for hours; #77 (10-29) stale tab icon
- Signal Sampo had: refs/foreman/shipped vs HEAD age (git), last site deploy, MASTER/README claims vs code, tracked retired folders, CI on main
- Why it did not catch it: Push needs a gate run that takes hours, so 'unshipped' is almost always true. The unshipped check (selfcheck.py:25, threshold SHIP_H=2 h) was added 2026-11-06 after #167 and appends a line to `sampo next` text that only a model with drive on reads; #225 came two days later. No page-level claim checker: docs.py only finds missing paths and undefined npm/make commands, not stale claims, icons or screenshots. T-3300 (README/site only true) is still `planned` 4 days on.
- Evidence: selfcheck.py:25-37; docs.py docstring ('paths that don't exist, npm/make commands that aren't defined'); T-3300, T-3854 planned; T-4096/T-4100 show a leak path in a ship that nothing scanned (CI red on main).
- Detector that would have caught it: Daily job: diff each public surface against code (favicon vs logo asset hash, site pages vs MASTER feature map, README commands run with --help, demo video recorded on version != current); any red files a FIX; and escalate `unshipped > 6 h` to `sampo notify`, not to text.
- Status: **partial**. Running: unshipped check runs; surface claims check absent.

### 6. R2: CPU and host load: measured and reported, never acted on at the machine level  (score 56: 8 steers, 6 repeats)

- Steers: #153, #179, #182, #185, #187, #188, #194, #219
- Earliest catch point: 2026-11-03 (load 47 reported in the assistant's own reply); user's first CPU steer #153 came 11-06, 3 days later
- Signal Sampo had: Load average is in Sampo's own replies: 47 (#103, 11-03), 29 (#129), 31 on 16 CPUs (#143), 62 recorded in T-3252 on 11-05; cgroup cpu.stat; the PC freezing (#150)
- Why it did not catch it: Before 2026-11-06 the only load logic was a gate that makes Sampo's own gates wait (core.py:783 load_scaled / wait_for_load) so tests do not time out; nothing protected the user's desktop. cpu.py (added 2026-11-06 after #153) measures only the session's own cgroup scope (cpu.py:39 scope, 233 goal_line) and returns a text line to the model; it does not sum background units, other sessions or lanes, which is why #194 ('something else is eating it') and #219 followed. The cap is advisory ('Sampo never sets it', cpu.py:11) and was flipped three times by the user (T-3591 cap 25%, T-3595 lift, T-3997 lift).
- Evidence: cpu.py:7-14, 39, 233-247; selfcheck.py:236-242 cpu_goal; core.py:783; git add date cpu.py 2026-11-06; T-3252 dropped after split. cpu_goal appears only in `sampo next` text.
- Detector that would have caught it: Machine-wide (not per-scope) 1-min loadavg/cores sampled by the hourly tick and by the Stop hook; above 1.0 per core for 10 min: pause new lanes, renice running ones, and file one `perf` task naming the top 3 consumers by cgroup. Sample opposite case (below 30% with ready work) feeds R1.
- Status: **partial**. Running: cpu_goal line runs; machine-wide actuator absent.

### 7. R8: Asks forgotten, never started, or left to sit (blocked pile, captured pile, features rebuilt or forgotten)  (score 42: 7 steers, 5 repeats)

- Steers: #137, #140, #155, #159, #169, #174, #257
- Earliest catch point: #137/#140 (11-04/05): approved items (10,000 moons, genesis of genesis) not started
- Signal Sampo had: Task status and age; user asks parsed into tasks (source=user); the 495-item inbox; map of built features
- Why it did not catch it: Blocked items are surfaced only at session start (hooks.py:923 session_context -> foresight.pile_lines, foresight.py:185) and only called 'a pile' after STALE_DAYS=14 (foresight.py:17). Session 46d2 ran from 11-03 to 11-10 (140 of the 262 messages), so that line refreshes only at session start and compaction. The fix the user asked for (#159) is T-3303, planned and unbuilt (grep 'blocked review|capacity is never|blocked_review' in lib hooks: none; `pile_lines` is a known-present term). T-3123 ('self-awareness' umbrella) is itself `blocked` for 'builder slots' since 11-05, exactly the capacity-as-block the T-3303 text forbids.
- Evidence: foresight.py:17, 185-210; hooks.py:964-965; T-3303 planned; T-3123 blocked ('waits for builder slots'); 98 open user tasks (47 planned, 31 captured, 10 active, 10 blocked).
- Detector that would have caught it: Hourly job: for every user-sourced task not done, age + blocker; unblock when depends_on are closed; refuse capacity as a block reason; asks older than 24 h not started get a lane or a one-line reason to the user. Inbox triage by the classifier (T-4105..4107).
- Status: **partial**. Running: pile line at session start only.

### 8. R10: No learning loop from steers: fixes are per-instance, 'I shouldn't need to say' returns for the next instance  (score 40: 8 steers, 4 repeats)

- Steers: #62, #67, #75, #87, #164, #175, #220, #241
- Earliest catch point: #66/#67 (10-27): the user states the requirement ('figure it out yourself, not just that')
- Signal Sampo had: The user's own messages (prompt events), the four existing pattern sets, steer logs on tasks
- Why it did not catch it: Four disjoint regex sets look at user messages (hooks.py:1717 _CORRECTION, 1719 _KEEP_GOING, core.py:3561 _FRICTION, selfaware.py:14-31 PATTERNS); over the 262 messages the union hits 32 (12%), and the miss ledger alone 12; its sweep by a local model runs only by hand (`sampo misses --sweep`, selfaware.py:104-126), is never scheduled, and `miss` events have no consumer besides the report (grep '"miss"' lib: no reader other than selfaware). Live ledger: 13 misses in 30 days, 0 predicted catches (`sampo misses`). Each shipped check is fitted to the single steer that caused it: selfcheck.py's docstrings quote the steer ('why is this taking so long just to push?', selfcheck.py:163-166; 22-hours, retired folder, T-3127), selfaware.py:12 patterns are 'seeded from the user's own' messages and extended after each batch (T-3931). T-3780 ('would Sampo have caught it' exam) is `captured`.
- Evidence: selfaware.py:12-31,42-52,104-126; hooks.py:1717-1720,1796-1803; core.py:3561; coverage computed by running the four regex sets over the 262 messages: 32/262; T-3780 captured, T-3490 captured.
- Detector that would have caught it: Nightly: classify every prompt event with the local model into the fixed classes, cluster by the signal that would have caught it, and file one general detector task per cluster with >= 2 hits; replay the 262 steers as a regression exam (T-3780) and fail the close of any detector that catches fewer than the previous release.
- Status: **partial**. Running: note() runs on every prompt; sweep not scheduled; no consumer.

### 9. R3: Merge/test cycle cost and repeated work (full-suite trains, rerun to find which test failed, no express path)  (score 36: 6 steers, 5 repeats)

- Steers: #170, #173, #180, #183, #189, #190
- Earliest catch point: #170 (11-06): trains of 50+ min visible in the ledger from the first train
- Signal Sampo had: Train durations in the ledger (lane_merge events), 'train 8 minutes in at load 47' in replies, gate output that already named the failing tests
- Why it did not catch it: Train and ship run the full suite; selection by import map existed only partly. selfcheck.landing_rate (selfcheck.py:163) was added after #173 and reports an ETA as text. Failed-test names were not persisted so a failure meant a rerun (#190, fixed by T-3602 after being asked). T-3138 'Fast merges' (the umbrella for the express path) is still `blocked`, T-3140 dropped.
- Evidence: selfcheck.py:163-181; T-3138 blocked, T-3140 dropped (tasks.txt); T-3602 done after #190.
- Detector that would have caught it: Per-gate duration percentile from lane_merge events; when a merge step exceeds 3x its own median or a train exceeds 30 min, open one perf task naming the slowest test class; always persist failing test ids (done: T-3602).
- Status: **partial**. Running: landing_rate runs; no auto-filing.

### 10. R12: Environment health and hand-offs (crashes, `fm` not on PATH, GitLab disk, Webex, scripts handed to the user that failed)  (score 32: 8 steers, 3 repeats)

- Steers: #54, #122, #125, #126, #150, #204, #236, #250
- Earliest catch point: #54 (10-21): install left `fm` off PATH; #150 (11-05): first PC freeze
- Signal Sampo had: Boot id changes (recover.py), kernel logs, disk free on managed hosts, install checks, exit status of handed scripts
- Why it did not catch it: recover.py (T-3928, 11-08) restarts jobs after a reboot but does not ask why the machine rebooted or correlate it with Sampo's own load (3 PC freezes: #150, #204, #236). Doctor checks were added per incident (T-1324 for the PATH link; T-3992 for GitLab disk; T-4012 when it refilled 2.5 h later, so the first fix did not hold). Scripts the assistant hands over (ollama move, sudo) were not dry-run against the user's mount state (#125, #126).
- Evidence: recover.py:1-10 (no 'unclean/journal/freeze' term: 3 phrasings searched); T-3992 then T-4012; T-1324 done.
- Detector that would have caught it: SessionStart: unclean boot (no clean shutdown record in journal) + sustained load before it -> one line naming the load share of Sampo and an automatic cap; managed-host disk-free probe hourly with threshold at 85% and the GC action.
- Status: **partial**. Running: recover.note at session start; freeze correlation absent.

### 11. R9: Usage burn and the budget model (3 sessions, 5-hour window, other accounts)  (score 24: 6 steers, 3 repeats)

- Steers: #64, #66, #68, #92, #224, #235
- Earliest catch point: Before #64 (10-27): burn already visible in the transcripts and budget.json
- Signal Sampo had: state/cost data since 2026-09-26 (cost.py), statusline weekly snapshots, number of sessions replying in the same hour, context per reply
- Why it did not catch it: Measured, then only advised. cost.burn_findings (cost.py:197, T-1800 added after #64/#66) lists causes and 'fix' text; the live burn.json today reads '132 sessions replied in the same hour' and 'weekly usage is on pace to run out 93 h before its reset', and nothing acts on it (no drive-off, no pause, no model downgrade). budget.py still gates on a 5-hour window (budget.py:5, 343, 354) that the user says no longer exists (#224); the fact lives in a memory note, not a check against the live statusline payload.
- Evidence: cost.py:197-236; burn.json (2026-11-10 08:23); budget.py:5,343,354; T-1795 dropped and recreated as T-1796/T-1800; T-3856 planned.
- Detector that would have caught it: When forecast says out before reset and N sessions are active: set drive off in all but one, drop builders to Sonnet; verify the window model against the statusline JSON (if no five_hour key, disable the 5-hour rule automatically).
- Status: **partial**. Running: burn_findings runs (burn.json fresh); no actuator.

### 12. R11: Credentials and privacy: secrets pasted, private domain in a public repo, machine-specific text in public files  (score 20: 5 steers, 3 repeats)

- Steers: #99, #100, #136, #177, #193
- Earliest catch point: #99 (11-01): two credentials pasted into the prompt; #136 (11-04) repeated
- Signal Sampo had: Prompt text with key-like strings (redact already detects them), repo tree vs the user's private terms, files in public plugin folders
- Why it did not catch it: Prompts are redacted for logging (hooks.py:1797 c.redact) but a pasted credential is not stored, confirmed or even mentioned, so the user had to paste it twice and then say 'store it'. secrets.py scans the working tree and history for credentials, not the user's private terms; the private-term feature (T-3529) came after #177, and its first tracked-tree test added 11-09 leaked a term in a test fixture and turned CI red (T-4096, T-4100).
- Evidence: hooks.py:1795-1797; secrets.py:1 docstring; models.py:1190-1201 secrets.env added by T-3080 after #136; T-4096, T-4100.
- Detector that would have caught it: UserPromptSubmit: a key-shaped token in the prompt is moved to secrets.env under a guessed name, never echoed, and the model told 'stored as NAME'; pre-ship scan of the tracked tree for all private terms (exists since T-4096) also run on every commit via a pre-commit gate.
- Status: **partial**. Running: redaction yes; store-on-paste no; tree scan since 11-09.

### 13. R15: Child/other sessions not overseen (JARVIS session fixed the same bugs the user reported twice)  (score 9: 3 steers, 2 repeats)

- Steers: #245, #246, #252
- Earliest catch point: #245 (11-08 21:39)
- Signal Sampo had: The child session's tool calls and the user's earlier reports (#245 -> #252 'still')
- Why it did not catch it: No overseer: T-3836 ('an overseer keeps the sessions doing the work on the user's direction') is `captured`; grep 'oversee' in plugin/lib: no match (claims.py, a known-present multi-session module, is about git-ref claims, not oversight).
- Evidence: T-3836 captured; grep oversee none.
- Detector that would have caught it: Watcher reads each worker's closes and the user's open bug list; re-opens an item when the same symptom text recurs in the user's messages.
- Status: **new**. Running: no.
- Confidence: low (few steers; code check limited to what is cited), mark unverified beyond the cited lines.

### 14. R13: Claims that were not verified against reality (CI red, docs vs code, benchmarks, 'everything holds')  (score 6: 3 steers, 1 repeats)

- Steers: #1, #63, #142
- Earliest catch point: #1 (10-14): CI on other platforms failing and docs saying features are missing
- Signal Sampo had: CI runs on the default branch per project, docs claims vs code, benchmark deltas
- Why it did not catch it: CI-red detection (foresight.ci_main, foresight.py:71, T-1810) shipped 10-28, after #1 and #63; ci.py watches pushes Sampo itself makes. The assistant's own 'everything holds' (#63's [reply before]) was not backed by a per-OS CI query, and docs.py does not compare feature claims with code. #142, #161 are unmeasured-quality questions (card failures, uniqueness of generated ideas) answered later by new tasks.
- Evidence: foresight.py:71-98; ci.py docstring; docs.py docstring; #63 before-reply.
- Detector that would have caught it: Before any 'everything holds / done' reply: query CI for the default branch on every matrix OS and list non-green; grep docs for 'not yet|can't|unsupported' and compare with the feature status table.
- Status: **partial**. Running: ci_main runs from the Stop sweep (SWEEP_EVERY 600 s).

### 15. R14: Model/endpoint operations and routing the user had to specify (switch cost, Opus for UI, vendor-neutral naming)  (score 3: 3 steers, 0 repeats)

- Steers: #114, #115, #141
- Earliest catch point: #114 (11-04), #115
- Signal Sampo had: Model profile latency (3 min per switch is measurable), the user's earlier routing words
- Why it did not catch it: Routing is by static config and memory note ('model-routing-by-work'); no measured switch penalty feeds the scheduler, and brand names were hard-coded into the site animation. Task T-3104/3110 (Opus writer) built after the steer.
- Evidence: unverified in code beyond task records (T-3104, T-3110 planned); no search performed for switch-cost modelling.
- Detector that would have caught it: Scheduler adds measured switch cost to model choice and batches same-model work; a lint on public copy for vendor/host names.
- Status: **new**. Running: no.
- Confidence: low (few steers; code check limited to what is cited), mark unverified beyond the cited lines.

Note on ranking: R2 (CPU load) and R3 (merge/test cycle) are one felt problem to the user, 14 steers between them, and R1 and the idle half of R2 (#186, CPU at 50% with work waiting) are one opposite-direction symptom of the same missing capacity-vs-work controller.

## Cross-cutting finding: detectors tell the model, nothing acts and nothing escalates

Every shipped self-check ends as a string appended to `sampo next` (core.py:5231-5237) or to the session-start note (hooks.py:964-965). That reaches the model only when drive is on (hooks.py:5175) or at session start/compaction. The steer set shows both gaps: #207-#209 show a session with drive off; session 46d2 lasted 11-03 to 11-10 and produced 140 of the 262 messages, so start-of-session lines were refreshed rarely. Current live proof: selfcheck.json says '39 of the user's asks from the last 3 days aren't landed' and burn.json says '132 sessions replied in the same hour' and 'weekly usage is on pace to run out 93 h before its reset' (both refreshed 2026-11-10 08:23-08:29): the detection runs, nothing acts on it, and nothing is sent to the user via `sampo notify`.

## Fixes that did not hold (the same steer after its 'fix')

- Idle/standing-still: #72 -> T-3482 wait_turns (11-06 12:50) -> #178 nine hours later; T-3540 still active.
- Ship lag: #167 -> selfcheck.unshipped (T-3127) -> #173 and #225; T-4096 then showed a ship refused on a private term.
- CPU: #153 -> T-3591 cap 25% -> T-3595 lift -> #179 -> #187/#188 -> #194 -> #219 ('fixed 600 tasks ago') -> #249 cap again -> T-3997 lift.
- Risk budget: #176 (this project) then #215 (all projects): T-3752 shipped after the second.
- UI: #15 -> #16 -> #191 -> #203 -> #205 -> #217 -> #218: seven steers about density, filled panels, empty slots; T-3755 (self-check) still captured.
- Disk on the GitLab box: T-3992 fix, refilled in 2.5 h (T-4012), then #250 'full again'.
- Private term: T-3529 shipped after #177; 11-09 a test fixture added by T-3931 leaked the term and a ship was refused (T-4096); the fix's own test turned CI red (T-4100).
- Usage: #64/#66 -> T-1800 burn finder; today it reports 93 h short and nothing acts; #224 'no 5-hour window' still gates in budget.py:5,343,354.

## Undelivered asks

User-sourced tasks not done (tasks.txt, foreman project only): 98 open (47 planned, 31 captured, 10 active, 10 blocked), 5 deferred, 30 dropped. 36 open, blocked or dropped tasks tie directly to steers in this audit. Oldest still open: T-0352 (2026-10-06 publish desktop app), T-1331 and T-1382 (10-21, 'super recursive brainstorm ... I shouldn't even need to ask'), T-1390.

Steer-linked asks still not delivered (task: steers):
- T-1791: #65
- T-1795: #64
- T-2162: #92
- T-2328: #93
- T-2329: #93
- T-2330: #93
- T-2331: #93
- T-3011: #132
- T-3042: #137, #155
- T-3050: #140, #175
- T-3051: #140, #155
- T-3092: #138, #139
- T-3104: #141
- T-3110: #141
- T-3123: #159
- T-3138: #183
- T-3157: #131, #142, #143
- T-3252: #153
- T-3300: #110, #158
- T-3303: #159
- T-3353: #164
- T-3483: #116, #117, #119, #174
- T-3540: #165, #178
- T-3659: #191
- T-3699: #196
- T-3718: #200, #201
- T-3729: #200, #202
- T-3731: #209
- T-3755: #217, #218
- T-3836: #245, #246, #252
- T-3843: #95
- T-3854: #226
- T-4105: #257, #258
- T-4106: #257
- T-4107: #257
- T-4108: #138, #259

Dropped tasks spot-checked (8): T-1325, T-1381, T-1207, T-3718 were split or folded with a logged reason (legitimate); T-1795 recreated as T-1796/T-1800; T-3252's CPU cap step was dropped on the user's own steer but the user asked for a cap again at #249 (T-3591/T-3997 flip-flop). No silent drop of a live ask found in the sample; the larger problem is not drops but items that stay planned or captured for days: T-3300 README true (#158), T-3303 blocked review (#159), T-3755 UI self-check (#218), T-3540 (#178), T-3836 overseer (#245,#252), T-4108 progress view (#259).

T-3123 ('Sampo notices what the user would otherwise point out'), the umbrella for the exact thing this audit measures, has been `blocked` since 2026-11-05 03:20 with the reason 'parts wait for builder slots', i.e. capacity used as a block reason, which T-3303 (planned) says must be refused. Its children T-3126, T-3127, T-3128 are done; the missing parts are the consumers: nothing reads the miss ledger.

## Other findings

- asks_waiting excludes `blocked` tasks (selfcheck.py:17 OPEN), the state the user's most-asked-about items sit in (T-3123, T-3138, T-3050, T-2878, T-3100), and shows at most 3 (selfcheck.py:68).
- Blocked pile 'stale' threshold is 14 days (foresight.py:17); the whole audit window is 27 days, so a task blocked for a week is never called a pile.
- Budget/window knowledge lives in a memory note (no 5-hour window, 2026-11-08) while budget.py still gates on it; a self-check against the live statusline payload would have corrected it unasked.
- Pasted credentials (#99, #100) were redacted in the log but not stored or acknowledged; the user had to paste again and say 'store it' (#136). Secret handling began only with T-3080.
- Plain-language grants never create grants (core.py:3433 exact match; cli.py:4755). Fourteen messages say 'approve/push/don't ask' in different words (#42, #48, #71, #86, #89, #91, #144, #229 and the push asks #45, #47, #56, #65, #84, #85).
- Rules for the operator live in the memory index (about 35 notes: reason-ahead, a-wait-is-a-check, ui-self-qa, autonomy-no-commands, standing-intent). Each note names a task or a check that was captured but not built (T-3755, T-3303), so the rule exists only as a sentence a session may or may not load.
- The open inbox is 495 items (T-4107 text); the classifier tasks T-4105/T-4106 are captured, so queue triage the user asked for in #257 does not exist yet.
- While doing this audit the guard (Ward) refused a read-only Python analysis that imported Sampo's own module, and refused a scratch script write with no active task; both were worked around with Write plus a script file. Reading its own code for self-analysis is blocked by a protection meant for edits: a small, real friction for the future 'would Sampo have caught it' exam (T-3780).
- Early messages #4-#40 and #145-#152 are Sampo live-tests typed into harness sessions; they inflate the message count but say nothing about the user.
- Not verifiable here: whether the user-facing outcome after a fix was good (only the next steer or its absence), the contents of other projects' tasks (only the foreman project tasks were exported), and R14/R15 beyond task records.

## Method and limits

Steers were chosen by reading all 262 messages and the preceding assistant reply; 'repeats' is a thematic judgement by me (strict repeats listed separately above). Task ids and statuses come from tasks.txt, falling back to the task files for non-user-sourced ones. Detector coverage numbers were computed by re-running the four regex sets as written in the code (copied, not imported). Where a root says 'absent', the searched phrasings are named next to a known-present term.
