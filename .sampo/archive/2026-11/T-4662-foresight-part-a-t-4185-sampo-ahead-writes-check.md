---
id: T-4662
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-14T16:17:42Z
updated: 2026-11-15T08:47:24Z
builder_model: haiku
base: 1dff8583dce24ca5b1f97e12ebfe110ce2c2dd48
base_tree: 08d91c93fffdfac14b8f5225564fe8696ef6f257
predict_minutes: 52
predict_attempts: 1
plan0_at: 2026-11-14T16:18:04Z
plan0_scope: []
builder_returned: 2026-11-14T20:25:31Z
lane_stop: merged 2026-11-14T23:33:30Z
lane_verified: 3a071fc9f611082304a3b40cbd4e2af9faa0a8ac
inferred_deps: [T-4185]
inferred_why: T-4185: named in its request
group: Foresight parts A, B, C
verified: strong
unproven: [docs]
---
# Foresight part A (T-4185): sampo ahead writes checked predictions of the user's next steer as rows
## Raw request
> Foresight part A (T-4185): sampo ahead writes checked predictions of the user's next steer as rows
## Interpretation
Reading 1 (chosen): the first of three parts of T-4185 (read its brief: sampo task show T-4185). This part builds the module and its record, with nothing acting on it yet: plugin/lib/sampo/ahead.py with tick(p), which hands a local model (through the models layer other local readers use, e.g. steermeter.py and foresight.local_predict: never a paid model, refused while the project is paused) the turn's final reply, a few lines of live state, the standing profile and the nearest avoidable steers from the steer meter's rows, and parses a strict line format (not one large JSON: small models fail on it) into up to three predictions: what the user would say; the missed thought; a probe from a closed set of state facts Sampo can already read (unpushed commits; an open concern or ask without proof; a task claimed done without surface evidence; a wait over its typical time; CPU over the user's goal; idle lanes with queued work; an unanswered message this turn) or none; and an action (do now: a sampo verb line; capture: a task line; tell). Each prediction is checked before it is believed: its probe is run and a false one is booked as dropped. Rows (id, turn, text, missed thought, probe, verdict, action, acted=false) go in a jsonl file under the project's state through core's writers. 'sampo ahead' lists them (--json too); 'sampo ahead --tick' runs one tick by hand. Parts B (sampo next and the drive act on confirmed rows) and C (scoring against the user's next message, learned muting, the status line and Board row) are separate tasks and must not be started here. Reading 2 (ruled out): build acting and scoring in the same lane; three parts in one diff cannot be reviewed or bisected. Reading 3 (ruled out): a keyword list of past complaints as the predictor; the user ruled out word lists for reading meaning.
## Assumptions (confidence)
## Acceptance criteria
- [x] a tick with a fake local model writes up to three prediction rows in the strict line format, each with a probe from the closed set or none, and a malformed model reply writes no row — verify with `python3 plugin/tests/run.py test_ahead -k tick`
- [x] a prediction whose probe is false is booked as dropped and one with probe none can only capture or tell, never interrupt — verify with `python3 plugin/tests/run.py test_ahead -k probe`
- [x] sampo ahead and sampo ahead --json list the open predictions with probe, verdict and action; with no rows they print one quiet line — verify with `python3 plugin/tests/run.py test_ahead -k show`
## Non-goals
Nothing reads the rows to act (part B); no scoring or muting (part C); no hook is changed in this part (tick is called by hand or by tests); no paid model; the rules file is not touched.
## Approach (options → choice → why)
1) use what exists: steermeter.py's rows and its way of calling the local model, foresight.local_predict's scoring record as a model for the rows file, selfcheck.py and concerns.py for the probes' facts (each probe is a thin function over an existing reader: find it with grep before writing a new one), core's state writers and paused check, cli's verb table. Measure: tests in plugin/tests/test_ahead.py with a fake model: the three criteria, plus: a probe that raises is treated as false and booked with the error; at most three rows per tick; no row and no model call while paused or with zero steer rows and no state gap; the prompt holds no word list of complaints (asserted on the prompt text against the fixture's steer words not being hard-coded). Likely outcome: rows that part B can act on; fails if: a probe has no existing reader (then leave that probe out, say which, never invent state). 2) extend foresight.py in place. Likely outcome: fewer files; fails if: foresight.py's next-request guesser and this checked-prediction record have different lifecycles and the module grows two jobs. 3) do less: only the probes as a 'sampo ahead' report with no model. Likely outcome: useful gaps list at once; fails if: it is selfcheck again under a new name. Choice 1 (80%).
## Risks and rollback
Risk: none at runtime until part B wires it; the verb is new. Rollback: revert the commit.
Blast radius (sampo graph blast): co-changes CHANGELOG.md, plugin/lib/sampo/cli.py, docs/map/files-lib-3.md, docs/map/files-lib-2.md, plugin/lib/sampo/core.py; past FIXes T-2430, T-2532, T-2610, T-2616, T-2624.
## Execution prompt
## Steps
1. [x] failing tests in plugin/tests/test_ahead.py (fake model, fixture project); plugin/lib/sampo/ahead.py: the prompt, the line parser, the closed set of probes over state Sampo already has, the rows file, tick(p) and the sampo ahead verb with --json and --tick; map note and MASTER.md line
## Resume here
<!-- auto -->
- 2026-11-14T16:34:21Z steps 1/1 done
- git: worktree-agent-ac3bfb94871e47a61; 6 uncommitted: MASTER.md, docs/map/files-lib-1.md, plugin/lib/sampo/cli.py, plugin/lib/fmahead.py, plugin/lib/sampo/ahead.py, plugin/tests/test_ahead.py
- touched since last checkpoint: .fm-scratch/notes.txt, plugin/lib/sampo/ahead.py, plugin/lib/fmahead.py, plugin/lib/sampo/cli.py, plugin/tests/test_ahead.py, docs/map/files-lib-1.md, MASTER.md
## Docs impact
MASTER.md (fmahead bullet), docs/map/files-lib-1.md (fmahead entry), `sampo ahead` help text.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_ahead` → exit 0 · Ran 3 tests in 9.1s (1 jobs, 8 at a time; slowest: AheadCommand 2s; cpu 4.0 s); 40 more green in the cache / OK [ran] [tree 29e49b4d7c85] [world c30dcdb9a4] (2026-11-14T16:31:01Z)
- (step 1) `python3 plugin/tests/run.py test_ahead -k probe` → exit 0 · Ran 15 tests in 95.1s (4 jobs, 8 at a time; slowest: Probes 1s, Show 0s, Tick 0s; cpu 1.7 s; waited 93 s of 95 s wall for a slot (98%), 262 s summed over jobs) / OK [ran] [tree 29e49b4d7c85] [world c30dcdb9a4] (2026-11-14T16:37:45Z)
- (step 1) `python3 plugin/tests/run.py test_ahead -k show` → exit 0 · Ran 8 tests in 2.7s (1 jobs, 8 at a time; slowest: Show 1s; cpu 1.2 s) / OK [ran] [tree 29e49b4d7c85] [world c30dcdb9a4] (2026-11-14T16:37:50Z)
- (audit self) `ahead.py (420 lines) and the lane diff read whole from the main checkout: seven probes are thin wrappers over selfcheck, concerns and hooks readers; parse accepts only the four-line blocks or NONE; a do action must be one plain sampo command naming a known verb with no shell characters; rows are written once under one lock; nothing reads the rows to act` → pass: builder ran test_ahead 30 tests green plus shape and related modules (125 tests) [tree 6e84c416fbd3] (2026-11-14T16:49:43Z)
- (audit intent) `asked: part A only, the module, its rows and the verb; a local model, never a paid one; refused while paused; no word list in the prompt; a false probe books dropped; probe none can only capture or tell` → pass: a do with probe none is demoted to tell, may_interrupt needs a confirmed state probe; no hook is changed [tree 6e84c416fbd3] (2026-11-14T16:49:44Z)
- (audit edge) `paused project, another tick running, same turn asked twice, no steer rows and no state gap, no local model, transport error, reply that fails twice, probe that raises` → pass with three limits recorded for part B: the newest transcript may be another session's; idle_lanes stays true for a single-session user with planned tasks; the module leans on four private steermeter helpers [tree 6e84c416fbd3] (2026-11-14T16:49:44Z)
- (audit self) `after the train left it out: trunk merged in; test_doctor's drift test pinned the first verbs alphabetically and the new verb sorts into them; it now asserts the named verbs as a set; ahead.py unchanged since it was read whole` → pass: test_doctor, test_ahead, test_help, test_which, test_cli and the shape modules green in the lane (382 run) [tree 5854ad850707] (2026-11-14T20:26:05Z)
- (audit intent) `unchanged: part A only, local model, refused while paused, rows written once, nothing acts on them` → pass [tree 5854ad850707] (2026-11-14T20:26:05Z)
- (audit edge) `unchanged from the first audit (paused, concurrent tick, same turn, no model, bad reply twice, raising probe)` → pass with the three limits already logged for part B [tree 5854ad850707] (2026-11-14T20:26:06Z)
- (ac 1) `python3 plugin/tests/run.py test_ahead -k tick` → exit 0 · Ran 21 tests in 2.4s (2 jobs, 8 at a time; slowest: Tick 1s, Show 1s; cpu 1.5 s) / OK [ran] [tree 1e5a352eab1d] [world c30dcdb9a4] (2026-11-15T01:47:27Z)
- (ac 2) `python3 plugin/tests/run.py test_ahead -k probe` → exit 0 · Ran 15 tests in 2.2s (4 jobs, 8 at a time; slowest: Probes 1s, Tick 0s, Show 0s; cpu 1.4 s) / OK [ran] [tree 1e5a352eab1d] [world c30dcdb9a4] (2026-11-15T01:47:27Z)
- (ac 3) `python3 plugin/tests/run.py test_ahead -k show` → exit 0 · Ran 8 tests in 2.0s (1 jobs, 8 at a time; slowest: Show 1s; cpu 1.2 s) / OK [ran] [tree 1e5a352eab1d] [world c30dcdb9a4] (2026-11-15T01:47:27Z)
- (audit intent) `merged in train n; ahead.py read before the train (predictions written with a check command, probed on a tick, shown by sampo ahead)` → part A of foresight: checked predictions are written, probed and shown; acting on them is T-4664 [tree 1e5a352eab1d] (2026-11-15T01:47:27Z)
- (audit adversary) `merged in train n; ahead.py read before the train (predictions written with a check command, probed on a tick, shown by sampo ahead)` → sha1() is used only to name a prediction's record (an id from its text), never to protect or verify anything; a prediction's probe is one of the module's own named functions, chosen from that known set (ahead.parse), so no command is built from model text [tree 1e5a352eab1d] (2026-11-15T01:47:27Z)
- (audit edge) `merged in train n; ahead.py read before the train (predictions written with a check command, probed on a tick, shown by sampo ahead)` → a prediction whose check cannot run is shown as unchecked, never as true; the tick is bounded and skips when one is running [tree 1e5a352eab1d] (2026-11-15T01:47:27Z)
## Log
- 2026-11-14T16:17:42Z created
- 2026-11-14T16:17:44Z set depends_on=[]
- 2026-11-14T16:17:46Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4662.builder.md
- 2026-11-14T16:18:04Z focused
- 2026-11-14T16:18:04Z predicted from its closes: 52 min, 1 attempt(s)
- 2026-11-14T16:35:24Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-14T16:38:00Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-14T16:41:14Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-14T16:41:18Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-14T16:49:44Z audit notes for part B: last_reply reads the project's newest transcript (may be another session's turn); idle_lanes true for any free slot with planned work; uses steermeter private helpers _standing/_clip/_read_rows/_epoch; map note sits in files-lib-1.md
- 2026-11-14T19:09:16Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 554 affected test module(s), failing test_doctor.Checks; blamed: bisection, 3 probe(s) of only test_doctor.Checks
      File "/tmp/sampo-train-wdf6ls0r/plugin/tests/test_doctor.py", line 447, in test_self_docs_flags_drift
        self.assertIn(needle, r.detail)
        ~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^
    AssertionError: 'MASTER.md lacks fm adopt, agents, approve-reads, ask' not found in "plugin/rules/foreman.md: `fm teleport` isn't an fm command; MASTER.md lacks fm adopt, agents, ahead, approve-reads, ask, at, audit, autonomy, away, backtest, batch, bench, big, bisect, budget, burden, bus, canary, capture, card, check, checkpoint, ci-watch, claude, clauses, code, codemod, compact-output, complete, concerns, conductor, contract, cost, cpu, critique, data, decide, demo, deps, design, desk, dev, digest, do, docs, doctor, dojo, draft, dream, drill, drive, edit, evals, evolve, exam, explain, export, extras, fail, find, fix, flakes, fleet, flow, focus, friction, fsck, gatemap, gates, genesis, glance, goal, graph, guard, help, home, hotfn, ideas, img, impact, inbox, init, install-user, intake, kalevala, landscape, lane, lease, lib, log, logs, looks, loop, lsp, machine, mandate, map, marks, mcp, migrate, misses, mission, models, motion, move, new, next, night, notify, oops, oracle, orders, outbound, outcomes, outline, page, panels, pause, playbooks, plugins, posture, pr, private, profile, projects, prove, quiet, readme, recall, record, recover, relate, release, release-check, repeats, replay, repro, research, resume, rewrite, risk, rollback, round, rule, run, sandbox, scene, scout, second, secrets, sensitive, sentinel, serve, session, settings, shape, share, ship, shot, show, smoke, snapshots, spar, spec, standing, status, steers, stories, sub, surprise, sym, sync, task, taste, tidy, timeline, todo, tour, trace, triage, trial, triggers, trust, ui, uninstall-user, usage, verify-ledger, vetoes, watch, which, why, whyred, wiring, works; MASTER.md doesn't mention the skill extra; README.md doesn't document install.sh --no-wiring; README.md lists --frobnicate, which install.sh doesn't have"
    
    ----------------------------------------------------------------------
    Ran 38 tests in 1.063s
    
    FAILED (failures=1)
    
      failed class: test_doctor.Checks
    
    Ran 10076 tests in 1456.6s (4506 jobs, 8 at a time; slowest: Worker 138s, Compare 114s, Rendered 103s; cpu 5348.8 s; waited 1402 s of 1457 s wall for a slot (96%), 2808 s summed over jobs); 187 more green in the cache
    
    FAILED (1 classes: test_doctor.Checks)
- 2026-11-14T20:25:31Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-14T21:01:09Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 504 affected test module(s), failing test_migrate.Migrate; blamed: its diff touches what test_migrate tests
    
    fm fsck: 2 broken lanes; the rest is left for a person (fm lane list in its project; a torn ledger: fm verify-ledger)
    
    
    ----------------------------------------------------------------------
    Ran 1 test in 3.790s
    
    FAILED (failures=1)
    
      failed class: test_migrate.Migrate.test_moves_links_backs_up_and_the_record_reads_back
      failed class: test_migrate.Migrate.test_a_run_killed_after_the_move_resumes
    
    Ran 9978 tests in 1530.3s (4308 jobs, 8 at a time; slowest: Worker 144s, Compare 112s, Rendered 90s; cpu 5542.9 s; waited 1485 s of 1530 s wall for a slot (97%), 2974 s summed over jobs); 108 more green in the cache
    
    FAILED (2 classes: test_migrate.Migrate.test_moves_links_backs_up_and_the_record_reads_back, test_migrate.Migrate.test_a_run_killed_after_the_move_resumes)
- 2026-11-14T23:33:30Z merged worktree-agent-ac3bfb94871e47a61 in merge train
- 2026-11-14T23:33:44Z land: close refused: T-4662 not finished, nothing ran:; audit missing: adversary or edge or maintainer or operator (files changed since the audit; re-audit) (security-sensitive: sha1(); record it in this close: --lens "adversary: <what you tried and what held>"; audit missing: adversary (security-sensitive: sha1(); record it in this close: --lens "adversary: <what you tried and what held>"; its lane is kept @ b5b1ebae6e13 47c13f1b8 ce877f66e15a
- 2026-11-15T00:06:59Z verified: the full suite is green on f2b4aef03, which contains 3a071fc9f
- 2026-11-15T02:07:16Z done
- 2026-11-15T08:47:24Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ac3bfb94871e47a61
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4185 [FEATURE L, planned, 4 steps] STEER 2026-11-10 (verbatim): 'and its not just those things either, i want the AI to…
- T-4181 [FEATURE M, done, 4 steps] A standing steer meter read by a local model (part 1 of T-4169): every user message,… — lesson: Run a new meter on the real data before…
- T-4357 [FIX M, done, 4 steps] Sampo code on local models: loops are still the top failure class after the… — lesson: Before a count drives a plan, open the raw records b…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
- similar finished tasks took 4–4 steps
## Close fields
CHANGELOG: `sampo ahead` asks a local model what the user would otherwise have to say next, books the checked predictions as write-once rows, and acts on none of them (T-4662).
TITLE: Foresight part A: sampo ahead (T-4662)
LESSON: Ground every model-made prediction in an existing reader and re-run its probe after the model answers, so the row's verdict comes from live state, not from the model.
NUMBERS: none: new verb, no metric moved.
DOCS: MASTER.md (fmahead bullet), docs/map/files-lib-1.md (fmahead entry), `sampo ahead` help text.
## Measurements
none: new verb, no metric moved.
## Why not caught
none: a new feature
## Lessons
- A foresight feature is only as good as its checks: store each prediction with the command that can prove it wrong.
## Files touched
- plugin/tests/test_ahead.py
- .fm-scratch/notes.txt
- plugin/lib/sampo/ahead.py
- plugin/lib/fmahead.py
- plugin/lib/sampo/cli.py
- docs/map/files-lib-1.md
- MASTER.md
- plugin/tests/test_doctor.py
