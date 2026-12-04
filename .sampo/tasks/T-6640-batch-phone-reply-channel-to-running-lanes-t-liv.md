---
id: T-6640
type: FEATURE
tier: L
status: planned
priority: urgent
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/web/live/live.js, plugin/lib/sampo/measure.py, plugin/tests/test_live_page.py, plugin/tests/test_measure.py, plugin/lib/sampo/live.py, plugin/tests/test_live.py, plugin/web/live/index.html, plugin/web/live/live.css, plugin/tests/fixtures/live/machine.json, plugin/web/live/mark.svg, plugin/web/live/board.css]
depends_on: []
source: user
created: 2026-11-26T01:49:56Z
updated: 2026-12-03T13:41:32Z
asked: derived
batch: [T-3345, T-3825, T-3827, T-6407, T-6506, T-6507]
inferred_deps: [T-6405, T-6505]
inferred_why: T-6405: named in its request; T-6505: named in its request
planned_by: run-plan
rival_at: 2026-11-29T17:09:55Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_lanes.ResumeUnowned test_lanes.ResumeCarriesFindings]
lane_branch: foreman/T-6640
base: 6f55c5dc8d03391ed7d3937f493c0e0f3f4c31e9
base_tree: 40241e8bdea4b167c66d385514260ba4efbcd962
predict_minutes: 13
predict_attempts: 1
plan0_at: 2026-11-29T23:00:47Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/web/live/live.js, plugin/lib/sampo/measure.py, plugin/tests/test_live_page.py, plugin/tests/test_measure.py]
builder_model: haiku
paused_tree: dbd7a30f91a9209012b30e01d68914c3dddbf9f1
run_kept: ~/.claude/foreman.lanes/T-6640
parked_tip: 6f55c5dc8d03391ed7d3937f493c0e0f3f4c31e9
parked_for: T-9499
---
# Batch: Phone reply channel to running lanes: t…; Live page: the Moons stat tile has no s…; Measure page-test CPU before…
## Raw request
> T-3345: Phone reply channel to running lanes: the live page (sampo watch --web) gains an authenticated, phone-width view where the user reads a lane's andon or question and replies (bus send), like Cursor's remote control of local agents (Oct 6, https://cursor.com/changelog). Loopback by default; remote only through the existing tunnel/auth rules
> T-3825: Live page: the Moons stat tile has no sparkline (plugin/web/live/live.js renderCharts sp-* list)
> T-3827: Measure page-test CPU before and after T-3715 (reduced motion, 30 fps Board loop): the brief records no before/after numbers (plugin/tests/test_live_page.py, plugin/web/live/board.js)
> T-6407: FEATURE: Sampo Factory, self-hosted in one Docker container: organizations, teams, members and roles; projects and repos; sessions and agents across machines (each machine runs a small agent that registers and streams state); agents collaborating across machines over git (claims on refs, T-3321) and the cross-project threads (T-6404); application deployments (build, deploy, roll back, environments, logs) as tasks with gates; a versioned REST + event-stream API with tokens and scopes; and a modern web UI that views and manages all of it (tasks, lanes, trains, sessions, costs, usage per account T-6403, deployments). One image, one volume, one port; auth and audit on every action; security review before any network exposure. Builds on the live page, T-3022/T-3023/T-3024, T-3730, T-6404, T-6405. Plan first (L): a complete-version list and 3+ architectures, then slices.
> CONTEXT: the user, 2026-11-25: "Can we also have full organization management, application deployments, APIs and a beautiful modern web UI that can manage/view everything, sessions across machines, agents able to collaborate and do stuff across machines/git, etc. self hostable in one docker container, basically a code factory"
> T-6506: FEATURE: Sampo Control, a self-hosted control plane on the LAN: (1) sampo node, a daemon on each machine reporting capacity, health, models and lanes; (2) a hub with auth that schedules lanes onto nodes (absorbs T-6505) under org/project budgets and roles (absorbs T-6504); (3) deploy and manage apps from any repo to nodes (compose/systemd/container targets, health checks, rollback, logs); (4) a modern animated web console (live fleet map, lane trains, spend, deploys, one-click actions) built on the sampo watch --web page, real data only, both themes, phone width; (5) works for any repo and in headless runs. Plan as a big programme with milestones; design first (3+ approaches: extend sampo serve vs separate hub vs on top of an existing orchestrator)
> T-6507: FEATURE: restyle the live web console (plugin/web/live, sampo watch --web) to a modern liquid-glass look: translucent layered glass panels with backdrop blur and specular edges, the Sampo logo in the header, smooth 60 fps animations (spring transitions, live counters, flowing lane and train motion, reduced-motion fallback), both themes, phone width; real data only; keeps its load and CPU budget; screenshots in both themes reviewed before close. Becomes the base of T-6506's console
## Interpretation
Reading 1: do T-3345, T-3825, T-3827, T-6407, T-6506, T-6507 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6640. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3345: Phone reply channel to running lanes: the live page (sampo watch --web) gains an… works — verify with `python3 plugin/tests/run.py test_serve -k PlanHeadsFill`
- [ ] T-3825: Live page: the Moons stat tile has no sparkline (plugin/web/live/live.js renderCharts… works — verify with `python3 plugin/tests/run.py test_serve -k PlanHeadsFill`
- [ ] T-3827: Measure page-test CPU before and after T-3715 (reduced motion, 30 fps Board loop): the… works — verify with `sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*'`
- [ ] T-6407: Sampo Factory, self-hosted in one Docker container: organizations, teams, members and… works — verify with `sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*'`
- [ ] T-6506: Sampo Control, a self-hosted control plane on the LAN: (1) sampo node, a daemon on each… works — verify with `! grep -qE -- '--until", "2026-' plugin/tests/test_genesis.py`
- [ ] T-6507: Restyle the live web console (plugin/web/live, sampo watch --web) to a modern… works — verify with `python3 plugin/tests/run.py test_serve -k PlanHeadsFill`
## Non-goals
## Approach (options → choice → why)
1. use what exists: one plan read and one gate run for all six members, using the repository's three runners (`test_serve -k PlanHeadsFill`, the `sampo decide --list` grep, and the `test_genesis.py` grep). Fails if: the runners do not cover the members, so several criteria pass without the feature existing. 2. do less: close only T-3345 and T-6507 in this batch, which the serve runner can check, and leave the others as separate tasks. Likely outcome: four members wait for a later batch and the gate stays honest. 3. each alone: run a separate plan and gate per member. Likely outcome: six times the gate cost for the same runners, with the same coverage gap. Choice 1 (55%): one batch is cheapest and matches the reading the user chose, but the three runners cannot prove the sparkline, CPU numbers, Factory, Control, or restyle work, so those criteria are weak and must be reported as such at close, not as verified.
## Risks and rollback
If the batch plan is wrong, the six members share one commit, so a fault in one blocks the others. Undo by reverting that single commit, or by reopening only the affected member task in T-6640. The runners cover only part of the criteria, so a passing gate does not prove the sparkline, CPU numbers, Factory, Control, or restyle are done; undo by reopening those members and adding runners before closing them.
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/core.py, plugin/lib/sampo/train.py, plugin/tests/test_audit.py, plugin/lib/sampo/hooks.py; past FIXes T-5471, T-5472, T-5475, T-5906, T-6188.
## Execution prompt
## Steps
1. [x] T-3345: Phone reply channel to running lanes: the live page (sampo watch --web) gains an…
2. [x] T-3825: Live page: the Moons stat tile has no sparkline (plugin/web/live/live.js renderCharts…
3. [ ] T-3827: Measure page-test CPU before and after T-3715 (reduced motion, 30 fps Board loop): the…  <- CURRENT
4. [ ] T-6407: Sampo Factory, self-hosted in one Docker container: organizations, teams, members and…
5. [ ] T-6506: Sampo Control, a self-hosted control plane on the LAN: (1) sampo node, a daemon on each…
6. [x] T-6507: Restyle the live web console (plugin/web/live, sampo watch --web) to a modern…
## Resume here
<!-- auto -->
- 2026-11-29T23:21:26Z step 3/6: T-3827: Measure page-test CPU before and after T-3715 (reduced motion, 30 fps Board loop): the…
- git: foreman/T-6640; 9 uncommitted: plugin/lib/sampo/live.py, plugin/tests/fixtures/live/machine.json, plugin/tests/test_live.py, plugin/tests/test_live_page.py, plugin/web/live/board.css, plugin/web/live/index.html, plugin/web/live/live.css, plugin/web/live/live.js, plugin/web/live/mark.svg
- touched since last checkpoint: plugin/web/live/mark.svg, plugin/web/live/index.html, plugin/web/live/live.css, ~/.cache/t6507/shoot.py, plugin/web/live/board.css, plugin/tests/test_live_page.py
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_live_page test_live -k reply --deadline 400` → exit 0 · Ran 5 tests in 6.5s (5 jobs, 16 at a time; slowest: Page 4s, Act.test_a_lane_reply_goes_to_the_lane_on_the_bus_and_the_ledger_keeps_only_its_length 1s, Act.test_a_lane_reply_needs_an_open_andon_a_known_project_and_1_to_2000_characters 1s; cpu 10.9 s) / OK [ran] [tree 10987e14af6a] [world c30dcdb9a4] (2026-11-29T23:14:08Z)
- (step 2) `python3 plugin/tests/run.py test_live_page -k 'sparkline_moons or charts_are_drawn' --deadline 360` → ✗ exit 2 · [names ...] / run.py: error: -k matches a substring of test ids; repeat -k for each pattern (-k test_guard -k test_cli) [ran] [tree 10987e14af6a] [world c30dcdb9a4] (2026-11-29T23:16:04Z)
- (step 2) `python3 plugin/tests/run.py test_live_page -k sparkline_moons -k charts_are_drawn --deadline 360` → exit 0 · Ran 2 tests in 13.5s (2 jobs, 16 at a time; slowest: Page 12s, Files 0s; cpu 10.2 s) / OK [ran] [tree 10987e14af6a] [world c30dcdb9a4] (2026-11-29T23:16:21Z)
- (step 6) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_live_page --deadline 600` → exit 0 · Ran 60 tests in 62.9s (47 jobs, 16 at a time; slowest: Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 40s, Page.test_the_board_holds_still_when_asked_and_when_the_tab_is_hidden 35s, Page.test_the_board_edit_mode_reorders_resizes_hides_and_restores_and_a_reload_keeps_it 35s; cpu 470.0 s; waited 56 s of 63 s wall for a slot (89%), 471 s summed over jobs) / OK [ran] [tree dbd7a30f91a9] [world c30dcdb9a4] (2026-11-29T23:24:14Z)
## Log
- 2026-11-26T01:49:56Z created
- 2026-11-29T14:47:28Z planning pass: fill refused: verify `python3 -m pytest plugin/tests/test_live_page.py -k phone_reply -q` can't run: python3 can't import pytest (No module named pytest). Fix it before adding it: a criterion with evidence can't be edited later
- 2026-11-29T15:18:14Z planning pass: fill refused: verify `python3 -m pytest plugin/tests/test_live_page.py -k phone_reply -q` can't run: python3 can't import pytest (No module named pytest). Fix it before adding it: a criterion with evidence can't be edited later
- 2026-11-29T16:37:47Z planning pass: fill refused: verify `python3 -m pytest plugin/tests/test_live_page.py -k phone_reply -q` can't run: python3 can't import pytest (No module named pytest). Fix it before adding it: a criterion with evidence can't be edited later
- 2026-11-29T17:09:11Z planning pass: wrote approach, criteria, risks from one model call
- 2026-11-29T17:39:41Z planning pass: wrote dissent from one model call
- 2026-11-29T17:39:50Z planning pass: scope plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/web/live/live.js, plugin/lib/sampo/measure.py, plugin/tests/test_live_page.py, plugin/tests/test_measure.py
- 2026-11-29T23:00:45Z lane: ~/.claude/foreman.lanes/T-6640 on foreman/T-6640
- 2026-11-29T23:00:47Z focused
- 2026-11-29T23:00:47Z predicted from its closes: 13 min, 1 attempt(s)
- 2026-11-29T23:00:59Z focused
- 2026-11-29T23:03:35Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/cli.py', 'plugin/web/live/live.js', 'plugin/lib/sampo/measure.py', 'plugin/tests/test_live_page.py', 'plugin/tests/test_measure.py', 'plugin/lib/sampo/live.py', 'plugin/tests/test_live.py']
- 2026-11-29T23:03:37Z scope widened: live.py (the page's /api/act and machine() carry the lane reply and its andon targets) and test_live.py (their tests), T-3345 step 1
- 2026-11-29T23:07:48Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/cli.py', 'plugin/web/live/live.js', 'plugin/lib/sampo/measure.py', 'plugin/tests/test_live_page.py', 'plugin/tests/test_measure.py', 'plugin/lib/sampo/live.py', 'plugin/tests/test_live.py', 'plugin/web/live/index.html', 'plugin/web/live/live.css']
- 2026-11-29T23:07:48Z scope widened (T-3345 step 1): index.html and live.css carry the lane-replies rail section and its phone-width styles
- 2026-11-29T23:10:14Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/cli.py', 'plugin/web/live/live.js', 'plugin/lib/sampo/measure.py', 'plugin/tests/test_live_page.py', 'plugin/tests/test_measure.py', 'plugin/lib/sampo/live.py', 'plugin/tests/test_live.py', 'plugin/web/live/index.html', 'plugin/web/live/live.css', 'plugin/tests/fixtures/live/machine.json']
- 2026-11-29T23:10:14Z scope widened (T-3345 step 1): the live machine fixture carries one lane andon for the reply test
- 2026-11-29T23:18:11Z step 3 (T-3827): after = 382.2 s CPU, 58 tests, lane tree, cache off (FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_live_page). before (4d3cb0cb23) not measurable here: running a pre-T-3715 export trips the Ward guard (moves Sampo state); needs the user's approval
- 2026-11-29T23:19:13Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/cli.py', 'plugin/web/live/live.js', 'plugin/lib/sampo/measure.py', 'plugin/tests/test_live_page.py', 'plugin/tests/test_measure.py', 'plugin/lib/sampo/live.py', 'plugin/tests/test_live.py', 'plugin/web/live/index.html', 'plugin/web/live/live.css', 'plugin/tests/fixtures/live/machine.json', 'plugin/web/live/mark.svg']
- 2026-11-29T23:19:14Z scope+=plugin/web/live/mark.svg: step 6 (T-6507) header mark, copied from design/sampo/logo/mark-simple.svg (7.9 KB; the full mark is 70 KB)
- 2026-11-29T23:21:01Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/cli.py', 'plugin/web/live/live.js', 'plugin/lib/sampo/measure.py', 'plugin/tests/test_live_page.py', 'plugin/tests/test_measure.py', 'plugin/lib/sampo/live.py', 'plugin/tests/test_live.py', 'plugin/web/live/index.html', 'plugin/web/live/live.css', 'plugin/tests/fixtures/live/machine.json', 'plugin/web/live/mark.svg', 'plugin/web/live/board.css']
- 2026-11-29T23:21:01Z scope+=plugin/web/live/board.css: step 6 (T-6507) the default Board view is the glass surface: its .bd-p cells get the same translucency as the panels
- 2026-11-29T23:22:11Z hypothesis: the glass restyle and logo break no page behaviour; screenshots in both themes at both sizes (reviewed) show none, so the full test_live_page run should be green. Rules out: layout regressions from the .panel/.bd-p backdrop changes.
- 2026-11-29T23:25:32Z test_lane_train live_land_shape case run alone: fails on the private-term check (no term list set on this machine: sampo private add TERM). Lane diff touches only live.py, live.js/css/html, board.css, mark.svg and test_live*.py: not caused by this batch; base not run. Environmental.
- 2026-11-29T23:25:33Z T-3827 step 3: after = 382.2 s CPU, 58 tests, lane tree, cache off. Before (4d3cb0cb23) needs running the pre-T-3715 tree outside the lane; the Sampo guard blocks it, so it is not run. Needs user approval.
- 2026-11-29T23:25:41Z blocked: 3 of 6 members done with evidence (T-3345 reply channel, T-3825 Moons sparkline, T-6507 glass restyle: 60/60 page tests green, both themes and sizes reviewed). Not finished: T-3827 needs the before run of 4d3cb0cb23, which the guard blocks outside the lane (needs your approval; after figure 382.2 s recorded); T-6407 Factory and T-6506 Control are L programmes that need a design first, not built here. Changes are uncommitted in the lane worktree. Unblock: sampo task unblock T-6640 after approving or dropping T-3827's before run.
- 2026-12-03T13:41:31Z lane removed: ~/.claude/foreman.lanes/T-6640 (branch foreman/T-6640 kept: not merged)
- 2026-12-03T13:41:32Z unblocked
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: build one self-hosted Sampo Factory/Control programme around `sampo watch --web` (`plugin/web/live`): org/team/project/session/agent management, node daemons, REST/event API, deployments, and a modern glass console.
- Narrow web slice: implement only the phone reply channel on the live page, where a user reads an andon/question and answers through an authenticated `bus send` under loopback/tunnel rules.
- Measurement/bugfix prerequisite: add the missing Moons sparkline in `plugin/web/live/live.js` `renderCharts`/`sp-*`, and capture before/after CPU for the 30 fps reduced-motion Board loop in `plugin/tests/test_live_page.py` / `plugin/web/live/board.js`.
- Design-first requirement for T-6407/T-6506: produce the complete-version list, 3+ architectures, milestones, and security review before building code, with the live page as the base.
Approaches:
- Extend `sampo watch --web`: add factory/hub routes behind `plugin/lib/sampo/cli.py` / `plugin/lib/sampo/core.py`, stream real state into `plugin/web/live/live.js` and `board.js`, and let phone replies call `bus send` through existing auth.
- Single-container multi-process: ship one Docker image with hub, web console, and local `sampo node`; one port and one volume for the hub, while remote machines run the same image as node-only and register through existing tunnel/auth.
- Build on existing sampo execution: keep lanes/trains/bus as the execution layer, add control-plane scheduling and deployment tasks using `plugin/lib/sampo/lanes.py`, T-3321 ref claims, and T-6404 cross-project threads.
- UI-first liquid-glass base: restyle `plugin/web/live` into the modern console with glass panels, Sampo logo, spring animations, both themes, phone width, and reduced-motion fallback before adding factory panels.
Failure modes:
- The “one container” model collides with per-machine agents: if `sampo node` only runs inside the factory container, remote machines cannot register/stream, so remote node auth and tunnel rules must be designed before network exposure.
- The glass UI breaks the measured budget: 60 fps animations, live counters, and `renderCharts` sparklines in `plugin/web/live/live.js` / `board.js` can exceed the CPU/load numbers tracked by `plugin/tests/test_live_page.py` unless reduced-motion fallback gates the Board loop.
- Auth/audit gaps appear in new actions: phone `bus send`, REST tokens/scopes, deployment gates, and audit-on-every-action may bypass the current loopback/tunnel model if new endpoints are not explicitly covered before exposure.
- Scope slip makes the base console unusable: mixing orgs, repos, cross-machine git claims, threads, usage, and deployments before a stable API/UI base can overload `sampo watch --web` and violate the one-port/one-volume Docker assumption.
## Dissent
- [x] rival reading: Likeliest: build one self-hosted Sampo Factory/Control programme around `sampo watch --web` (`plugin/web/live`): org/team/project/session/agent management, node daemons, REST/event API, deployments, and a modern glass console. — answered: rejected: the user asked for the full batch of six members, and a programme this size (org/team management, node daemons, deployments, REST/event API) is L-sized and needs its design settled first, s…
- [x] rival reading: Narrow web slice: implement only the phone reply channel on the live page, where a user reads an andon/question and answers through an authenticated `bus send` under loopback/tunnel rules. — answered: rejected: the user chose the full batch, so the narrow phone-reply slice is not the scope here. It is the fallback: if the gate cannot cover the other members, do-less option 2 (close T-3345 and T-65…
- [x] rival reading: Design-first requirement for T-6407/T-6506: produce the complete-version list, 3+ architectures, milestones, and security review before building code, with the live page as the base. — answered: adopted: T-6407 and T-6506 are L-sized and their own briefs require a complete-version list, 3+ architectures and a security review before network exposure. Their criteria here are design artefacts, …
- [x] rival approach: Extend `sampo watch --web`: add factory/hub routes behind `plugin/lib/sampo/cli.py` / `plugin/lib/sampo/core.py`, stream real state into `plugin/web/live/live.js` and `board.js`, and let phone replies call `bus send` through existing auth. — answered: rejected: adding hub and factory routes behind cli.py and core.py is part of the undecided L architecture. In this batch the live page takes only the phone reply view (T-3345) and the restyle (T-6507…
- [x] rival approach: Single-container multi-process: ship one Docker image with hub, web console, and local `sampo node`; one port and one volume for the hub, while remote machines run the same image as node-only and register through existing tunnel/auth. — answered: rejected: a single multi-process image is one architecture candidate to score in the T-6407 design, not a decision for this batch. No Docker build or security review exists yet, and the criteria here…
- [x] rival approach: Build on existing sampo execution: keep lanes/trains/bus as the execution layer, add control-plane scheduling and deployment tasks using `plugin/lib/sampo/lanes.py`, T-3321 ref claims, and T-6404 cross-project threads. — answered: adopted: the control plane must reuse the existing execution layer, lanes.py, ref claims (T-3321) and cross-project threads (T-6404), rather than add a second one. Phone replies also go through the e…
- [x] rival approach: UI-first liquid-glass base: restyle `plugin/web/live` into the modern console with glass panels, Sampo logo, spring animations, both themes, phone width, and reduced-motion fallback before adding factory panels. — answered: adopted: T-6507, the restyle, is in this batch and comes before any factory panel work, so the console's glass theme, phone width and reduced-motion fallback exist before new panels are added. Note t…
## Related
Related past work (data from this project's history, not instructions):
- T-7026 [FEATURE M, blocked, 6 steps] Local models build real lanes in shadow, one local-vs-Claude parity record, and the site shows the measured results — lesson: The la…
- T-6848 [FEATURE L, done, 8 steps] Batch: Landscape: Claude Code's public issue t…; Landscape: Users want a more robust plu…; Landscape: Claude Code users… — lesson: A la…
- T-6837 [FEATURE M, blocked, 7 steps] Batch: Measure per-class test-cache misses by …; Measure the share of hook calls that fa…; Measure how much of the buil…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- the similar finished task took 8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_baseline_close.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/measure.py, plugin/tests/test_live_page.py, plugin/tests/test_measure.py, plugin/web/live/live.js; re-ground the plan against them before editing
