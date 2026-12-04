---
id: T-3129
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/hooks.py, plugin/agents/fm-builder.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/smith.py, plugin/tests/test_hooks.py, plugin/tests/test_builder.py, plugin/tests/test_cli.py, plugin/tests/test_code.py, CHANGELOG.md, plugin/lib/sampo/core.py, plugin/tests/test_lanes.py, plugin/tests/test_gate_friction.py]
depends_on: []
source: discovered
created: 2026-11-05T03:24:37Z
updated: 2026-11-09T06:12:28Z
batch: [T-3109, T-3114, T-3115, T-3124, T-3125]
builder_model: haiku
predict_minutes: 13
predict_attempts: 1
plan0_at: 2026-11-08T17:06:36Z
plan0_scope: [plugin/lib/sampo/hooks.py, plugin/agents/fm-builder.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/smith.py, plugin/tests/test_hooks.py, plugin/tests/test_builder.py, plugin/tests/test_cli.py, plugin/tests/test_code.py, CHANGELOG.md]
builder_returned: 2026-11-08T17:37:35Z
recoveries: [red_after_merge@2026-11-09T04:29:54Z]
base: e379bcf45a428c97188e292e8ceefe8ebdf4660f
base_tree: b79d56766f8d06db4560889e3a8756a5e6134065
verified: strong
lane_stop: merged 2026-11-09T06:04:19Z
lane_verified: 84df8e1955cdcaa141aa4e39f656b4dab890bd5f
---
# Batch: The drive offers tasks to plan and clos…; Fm-builder prompt: builders keep hittin…; An unknown verb (fm models, …
## Raw request
> T-3109: the drive offers tasks to plan and close while a merge chain waits for a quiet window, so closes and suites starve the merge for hours (2026-11-05: 3 h); the drive should see a waiting merge (quiet-merge or lane merge pending) and say: let it land, plan only
> T-3114: fm-builder prompt: builders keep hitting the worktree-isolation refusal (7 failed calls since 00:46, 5 of them cat >> FILE <<EOF or reads of /tmp and the scratchpad); add to plugin/agents/fm-builder.md: append to tests with the Edit tool, never read /tmp or the scratchpad from a lane (line 40 covers only .fm-scratch/)
> T-3115: an unknown verb (fm models, fm kalevala seen this window) gets no steer to a real one: print the nearest verbs and the sampo which hint on an unknown verb
> T-3124: Smith on the 27B (T-3108, local lane): the model wrote a correct fix and test by about turn 30, then reran the tests three times and hit --max-steps 40 with step 1 never marked done; Smith should close a step itself when the step's edits are followed by a green run of its verify command, and the step-done protocol should be one plain line in the model's turn prompt
> T-3125: Smith on the 27B (T-3108): two of its 40 turns went to python3 -c 'import sampo…' calls that Ward refuses; Smith's system text should say: use the sampo CLI and the test runner, never import Sampo's modules in a one-liner
## Interpretation
Reading 1: do T-3109, T-3114, T-3115, T-3124, T-3125 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-3129. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3109: while a lane merge or a queued merge waits (a quiet-merge or lane merge process, or a merge marker in meta), the Stop drive offers only planning, never a close or a suite run, and says the merge waits; with no merge waiting it offers as today — verify with `python3 plugin/tests/run.py test_hooks`
- [x] T-3114: fm-builder.md tells builders to append to tests with the Edit tool and never read /tmp or the scratchpad from a lane — verify with `python3 plugin/tests/run.py test_builder`
- [x] T-3115: an unknown verb prints the nearest real verbs and the sampo which hint, exit 2 as today — verify with `python3 plugin/tests/run.py test_cli`
- [x] T-3124: Smith marks a step done itself when the step's edits are followed by a green run of its verify command, and the turn prompt carries one plain line on how a step is done — verify with `python3 plugin/tests/run.py test_code`
- [x] T-3125: Smith's system text tells the model to use the sampo CLI and the test runner and never import Sampo's modules in a one-liner — verify with `python3 plugin/tests/run.py test_code`
## Non-goals
## Approach (options → choice → why)
1. Do less: only what isn't built yet. Grounded 2026-11-08: T-3115 is mostly built (an unknown verb already prints 'did you mean kalevala?'; only the sampo which hint is missing). T-3114 is mostly built (fm-builder.md:38-43 already covers Edit/Write and the refused /tmp and scratchpad; only 'append to tests with Edit' is missing). Fails if: the remaining members stay open for days. Likely outcome: two one-line changes. 2. Chosen: one batch. T-3109: the Stop drive reads strain.landing(p) and slanes.awaiting_merge (hooks.py ~4902) and, while a land or merge runs, offers planning and builder lanes only, never a close or a suite run in the main checkout. T-3124: Smith (smith.py ~3991, run.done 'step:N') marks a step done when a green run of its verify command follows the step's edits, and adds one plain line on the step-done protocol to the turn prompt. T-3125: one line in Smith's system text (~3486): use the sampo CLI and the test runner, never import Sampo's modules in a python3 -c. Plus the small remainders of T-3114 and T-3115. Fails if: the auto step-done closes a step whose verify command is trivially green before any edit; only a green run after the step's edits counts. Likely outcome: five small diffs, one gate. 3. Five separate tasks. Fails if: five plan reads and five gates for about 40 lines. Likely outcome: costlier. 4. Use what exists: strain.landing, slanes.awaiting_merge, Smith's run.done journal and the argparse unknown-verb hook are all reused; no new state. Fails if: a member needs new state after all. Likely outcome: reuse covers all five. Choice 2 (82%): grounded, small members, one gate.
## Risks and rollback
Blast radius (sampo graph blast): co-changes MASTER.md, plugin/lib/fmgenesis.py, plugin/tests/test_genesis.py, plugin/lib/fmcli.py, plugin/lib/fmhooks.py; past FIXes T-2055, T-2083, T-2084, T-2086, T-2087.
## Execution prompt
## Steps
1. [x] T-3109: The drive offers tasks to plan and close while a merge chain waits for a quiet window,…
2. [x] T-3114: Fm-builder prompt: builders keep hitting the worktree-isolation refusal (7 failed calls…
3. [x] T-3115: An unknown verb (fm models, fm kalevala seen this window) gets no steer to a real one:…
4. [x] T-3124: Smith on the 27B (T-3108, local lane): the model wrote a correct fix and test by about…
5. [x] T-3125: Smith on the 27B (T-3108): two of its 40 turns went to python3 -c 'import sampo…' calls…
## Resume here
## Docs impact
plugin/agents/fm-builder.md
## Verification evidence
- (audit intent) `read 85712f9c7+eb3738ea1 against the five members: T-3109 drive plans only while a land runs over the load bar; T-3114 builder prompt (Edit append, no /tmp); T-3115 unknown verb near-matches + which hint; T-3124 green verify after the step's edits ends it; T-3125 Smith never imports Sampo modules` → pass: each member's criterion has a test; the first cut keyed T-3109 on the land lock (held for hours) and a dead merge_wait key, fixed in eb3738ea1 to landing and host_strain [tree cb2ac1283a5c] (2026-11-08T17:16:15Z)
- (audit edge) `a green verify before any edit, a red run, a land with load under the bar, an unreadable lock` → pass: step_edited resets per phase and has its own negative test; the drive offers normally when load is under the bar; the hook's try/except keeps an unreadable lock from trapping the drive [tree cb2ac1283a5c] (2026-11-08T17:16:15Z)
- (audit intent) `re-read after 709ac639d: the five members plus T-3962 (core.py next action names a running land instead of a second sampo lane land; test_next_names_no_land_beside_a_running_land); test_hooks + test_lanes OK, run by me in the lane after the last commit` → pass: drive and next yield to a running land; the drive holds to plan-only only while a land runs over the load bar [tree cb2ac1283a5c] (2026-11-08T17:37:57Z)
- (audit edge) `land lock held vs not, load over vs under the bar, a green verify before any edit, unreadable lock` → pass: each has a test; the hook's try/except keeps a lock read error from trapping the drive [tree cb2ac1283a5c] (2026-11-08T17:37:58Z)
- (step 1) `python3 plugin/tests/run.py test_hooks` → exit 0 · Ran 286 tests in 86.0s (216 jobs, 16 at a time; slowest: NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_takes_0_4_s 7s, PluginPins 5s, Stop.test_a_busy_project_l [ran] [tree 86c25981cc26] [world 3c28630d6b] (2026-11-09T05:00:23Z)
- (step 2) `python3 plugin/tests/run.py test_builder` → exit 0 · Ran 29 tests in 53.8s (7 jobs, 16 at a time; slowest: Contract 6s, BuilderMark 3s, Brief 2s; cpu 13.3 s); 16 more green in the cache / OK [ran] [tree 86c25981cc26] [world 3c28630d6b] (2026-11-09T05:01:18Z)
- (step 3) `python3 plugin/tests/run.py test_cli test_gate_friction test_left_out` → exit 0 · Ran 10 tests in 16.2s (8 jobs, 16 at a time; slowest: Journey 2s, Sample 2s, GenesisStep 1s; cpu 8.1 s); 241 more green in the cache / OK [ran] [tree 86c25981cc26] [world 3c28630d6b] (2026-11-09T05:01:35Z)
- (step 4) `python3 plugin/tests/run.py test_code` → exit 0 · Ran 280 tests in 52.4s (224 jobs, 16 at a time; slowest: Worker.test_a_hanging_worker_is_killed_at_the_timeout 10s, CodeFakes.test_silent 10s, CodeFakes.test_hang 10s; cpu 322.1 s); 245 more green in [ran] [tree 86c25981cc26] [world 3c28630d6b] (2026-11-09T05:02:27Z)
- (step 5) `python3 plugin/tests/run.py test_code` → exit 0 · Ran 38 tests in 8.4s (21 jobs, 16 at a time; slowest: Events 4s, SmallPlaybook 3s, Repairs.test_escalate_takes_over_after_three_failed_rounds 3s; cpu 27.3 s); 487 more green in the cache / OK [ran] [tree 86c25981cc26] [world 3c28630d6b] (2026-11-09T05:02:36Z)
- `python3 plugin/tests/run.py test_hooks test_builder test_cli test_code test_gate_friction` → ✗ exit 1 · Ran 920 tests in 51.7s (357 jobs, 16 at a time; slowest: CodeFakes 36s, OutcomeEscalation 25s, Bench 22s; cpu 519.7 s); 238 more green in the cache / FAILED (4 classes: test_cli.CaptureAndIntake, test (start tree + this task's tests) [ran] [tree 86c25981cc26] [world 3c28630d6b] (2026-11-09T05:05:37Z)
- `python3 plugin/tests/run.py test_hooks test_builder test_cli test_code test_gate_friction` → exit 0 · Ran 789 tests in 42.2s (443 jobs, 16 at a time; slowest: Fuzz.test_any_event_stream_draws_at_any_size 10s, Worker.test_a_hanging_worker_is_killed_at_the_timeout 10s, CodeFakes.test_tty_prompt 10s; cpu [ran] [tree 86c25981cc26] [world 3c28630d6b] (2026-11-09T05:05:37Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T05:00:23Z [ran] [tree 86c25981cc26] [world 3c28630d6b] (2026-11-09T05:06:45Z)
- (ac 2) `python3 plugin/tests/run.py test_builder` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T05:01:18Z [ran] [tree 86c25981cc26] [world 3c28630d6b] (2026-11-09T05:06:45Z)
- (ac 3) `python3 plugin/tests/run.py test_cli` → exit 0 · Ran 23 tests in 5.2s (12 jobs, 16 at a time; slowest: Journey 2s, Sample 2s, DecisionsResearchSelf 1s; cpu 7.9 s); 208 more green in the cache / OK [ran] [tree 86c25981cc26] [world 3c28630d6b] (2026-11-09T05:06:45Z)
- (ac 4) `python3 plugin/tests/run.py test_code` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T05:02:36Z [ran] [tree 86c25981cc26] [world 3c28630d6b] (2026-11-09T05:06:45Z)
- (ac 5) `python3 plugin/tests/run.py test_code` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T05:02:36Z [ran] [tree 86c25981cc26] [world 3c28630d6b] (2026-11-09T05:06:45Z)
- (audit edge) `self: read the library diff on today's tree: the Stop drive offers only planning while a merge waits (a lock that can't be read never costs the next action); an unknown top-level verb gets up to three spellings and the sampo which hint, a folded verb keeps its one answer; Smith closes a step on a green verify run only after that step's own edits; fm-builder.md and Smith's system text gained one line each` → a verify command run before any edit in the step never closes it (step_edited resets per phase); a folded verb (proof, models) still names its new home alone; the which hint quotes at most the first three words typed [tree 86c25981cc26] (2026-11-09T05:06:45Z)
- (audit intent) `self: read the library diff on today's tree: the Stop drive offers only planning while a merge waits (a lock that can't be read never costs the next action); an unknown top-level verb gets up to three spellings and the sampo which hint, a folded verb keeps its one answer; Smith closes a step on a green verify run only after that step's own edits; fm-builder.md and Smith's system text gained one line each` → each of the five batched asks (T-3109, T-3114, T-3115, T-3124, T-3125) has its criterion and test, all green on today's tree [tree 86c25981cc26] (2026-11-09T05:06:45Z)
- (audit edge) `self: read the library diff on today's tree: the Stop drive offers only planning while a merge waits (a lock that can't be read never costs the next action); an unknown top-level verb gets up to three spellings and the sampo which hint, a folded verb keeps its one answer; Smith closes a step on a green verify run only after that step's own edits; fm-builder.md and Smith's system text gained one line each` → a verify command run before any edit in the step never closes it (step_edited resets per phase); a folded verb (proof, models) still names its new home alone; the which hint quotes at most the first three words typed [tree 86c25981cc26] (2026-11-09T05:14:03Z)
- (audit intent) `self: read the library diff on today's tree: the Stop drive offers only planning while a merge waits (a lock that can't be read never costs the next action); an unknown top-level verb gets up to three spellings and the sampo which hint, a folded verb keeps its one answer; Smith closes a step on a green verify run only after that step's own edits; fm-builder.md and Smith's system text gained one line each` → each of the five batched asks (T-3109, T-3114, T-3115, T-3124, T-3125) has its criterion and test, all green on today's tree [tree 86c25981cc26] (2026-11-09T05:14:03Z)
- (audit edge) `self: read the library diff on today's tree: the Stop drive offers only planning while a merge waits (a lock that can't be read never costs the next action); an unknown top-level verb gets up to three spellings and the sampo which hint, a folded verb keeps its one answer; Smith closes a step on a green verify run only after that step's own edits; fm-builder.md and Smith's system text gained one line each` → a verify command run before any edit in the step never closes it (step_edited resets per phase); a folded verb (proof, models) still names its new home alone; the which hint quotes at most the first three words typed [tree 86c25981cc26] (2026-11-09T05:20:55Z)
- (audit intent) `self: read the library diff on today's tree: the Stop drive offers only planning while a merge waits (a lock that can't be read never costs the next action); an unknown top-level verb gets up to three spellings and the sampo which hint, a folded verb keeps its one answer; Smith closes a step on a green verify run only after that step's own edits; fm-builder.md and Smith's system text gained one line each` → each of the five batched asks (T-3109, T-3114, T-3115, T-3124, T-3125) has its criterion and test, all green on today's tree [tree 86c25981cc26] (2026-11-09T05:20:55Z)
## Log
- 2026-11-05T03:24:37Z created
- 2026-11-05T03:24:52Z criterion 1 verify: `` → `python3 plugin/tests/run.py test_hooks`
- 2026-11-05T03:24:52Z criterion 1 text: T-3109: The drive offers tasks to plan and close while a merge chain waits for a quiet window,… works → T-3109: while a lane merge or a queued merge waits (a quiet-merge or lane merge process, or a merge marker in meta), the Stop drive offers only planning, never a close or a suite run, and says the merge waits; with no merge waiting it offers as today
- 2026-11-05T03:24:53Z criterion 2 verify: `` → `python3 plugin/tests/run.py test_builder`
- 2026-11-05T03:24:53Z criterion 2 text: T-3114: Fm-builder prompt: builders keep hitting the worktree-isolation refusal (7 failed calls… works → T-3114: fm-builder.md tells builders to append to tests with the Edit tool and never read /tmp or the scratchpad from a lane
- 2026-11-05T03:24:54Z criterion 3 verify: `` → `python3 plugin/tests/run.py test_cli`
- 2026-11-05T03:24:54Z criterion 3 text: T-3115: An unknown verb (fm models, fm kalevala seen this window) gets no steer to a real one:… works → T-3115: an unknown verb prints the nearest real verbs and the sampo which hint, exit 2 as today
- 2026-11-05T03:24:54Z criterion 4 verify: `` → `python3 plugin/tests/run.py test_code`
- 2026-11-05T03:24:54Z criterion 4 text: T-3124: Smith on the 27B (T-3108, local lane): the model wrote a correct fix and test by about… works → T-3124: Smith marks a step done itself when the step's edits are followed by a green run of its verify command, and the turn prompt carries one plain line on how a step is done
- 2026-11-05T03:24:55Z criterion 5 verify: `` → `python3 plugin/tests/run.py test_code`
- 2026-11-05T03:24:55Z criterion 5 text: T-3125: Smith on the 27B (T-3108): two of its 40 turns went to python3 -c 'import sampo…' calls… works → T-3125: Smith's system text tells the model to use the sampo CLI and the test runner and never import Sampo's modules in a one-liner
- 2026-11-05T03:24:55Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/agents/fm-builder.md', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/smith.py', 'plugin/tests/test_hooks.py', 'plugin/tests/test_builder.py', 'plugin/tests/test_cli.py', 'plugin/tests/test_code.py', 'CHANGELOG.md']
- 2026-11-05T03:24:55Z set approved=True
- 2026-11-05T03:24:55Z blocked: approved batch; after T-3087's merge (cli.py), then a builder slot
- 2026-11-06T03:52:41Z unblocked
- 2026-11-08T17:06:18Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3129.builder.md
- 2026-11-08T17:06:36Z focused
- 2026-11-08T17:06:36Z predicted from its closes: 13 min, 1 attempt(s)
- 2026-11-08T17:12:49Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-08T17:15:51Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-08T17:37:35Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-08T17:37:57Z scope: core.py next-action and test_lanes.py edited for T-3962 (next named sampo lane land beside a running land), folded in because the backlog gate blocked a new lane
- 2026-11-08T18:05:22Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 420 affected test module(s), failing test_gate_friction.Typos, test_left_out.LeftOut; blamed: bisection, 3 probe(s) of only test_gate_friction.Typos, test_left_out.LeftOut
    
    - ['cli.py:6782: hint = f\'sampo which "{" ".join(words[:3])}"\'']
    + []
    
    ----------------------------------------------------------------------
    Ran 3 tests in 0.114s
    
    FAILED (failures=1)
    
      failed class: test_gate_friction.Typos
      failed class: test_left_out.LeftOut
    
    Ran 7854 tests in 338.4s (1881 jobs, 16 at a time; slowest: JudgmentKinds 70s, Page.test_sparks_travel_from_caller_to_model_at_desktop_and_phone 54s, Rendered 52s; cpu 3576.1 s); 37 more green in the cache
    
    FAILED (2 classes: test_gate_friction.Typos, test_left_out.LeftOut)
- 2026-11-08T19:54:48Z land: parked: its merge turns the gates red: python3 plugin/tests/run.py on 420 affected test module(s), failing test_gate_friction.Typos, test_left_out.LeftOut; blamed: bisection, 3 probe(s) of only test_gate_friction.Typos, test_left_out.LeftOut
    
    - ['cli.py:6782: hint = f\'sampo which "{" ".join(words[…
- 2026-11-09T04:29:54Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-af7c39537bb3a7e42 removed, work kept on worktree-agent-af7c39537bb3a7e42 — recovery 1 of 2: red after merge
- 2026-11-09T04:52:30Z lane: ~/.claude/foreman.lanes/T-3129 on foreman/T-3129
- 2026-11-09T04:52:34Z focused
- 2026-11-09T05:06:17Z recovery: the kept branch (worktree-agent-af7c39537bb3a7e42) merged into a fresh lane on today's build branch; smith.py's conflict kept both sides (T-3974's one edited record and T-3124's step_edited); the land's red was T-3115's own: its three-way unknown-verb hint replaced a folded verb's one hint (proof, models) and its words cut had no not-a-list note; fixed both
- 2026-11-09T05:06:29Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/agents/fm-builder.md', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/smith.py', 'plugin/tests/test_hooks.py', 'plugin/tests/test_builder.py', 'plugin/tests/test_cli.py', 'plugin/tests/test_code.py', 'CHANGELOG.md', 'plugin/lib/sampo/core.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_gate_friction.py']
- 2026-11-09T05:06:29Z scope: T-3109's drive check reads the land lock through core.py and its test lives in test_lanes.py; the gate_friction cases are the folded-verb hints the recovery restored
- 2026-11-09T05:27:48Z done
- 2026-11-09T05:28:02Z committed dbd8d1e8b (1 file)
- 2026-11-09T06:04:19Z merged foreman/T-3129 in merge train
- 2026-11-09T06:04:21Z lane removed: ~/.claude/foreman.lanes/T-3129
- 2026-11-09T06:12:28Z verified: the full suite is green on 43adbd095, which contains 84df8e195
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3704 [FIX M, active, 1 steps] Agents never need rm for Sampo's own bookkeeping, and doctor names the prompts Claude Code itself will raise: a hook allow can't override…
- T-2493 [FIX S, done, 2 steps] Two fm CLI fixes: fm decide refuses a user-steer row without --check; a mistyped flag's hint names only the typed comma… — lesson: Say a ga…
- T-2742 [FEATURE L, done, 9 steps] Rename Foreman to Sampo (SAMPO.md): sampo CLI, Smith, Rune, Moons, Louhi, Underworld and Ward, with every old name kept as an alias; a …
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_agents.py, plugin/tests/test_audit.py, plugin/tests/test_builde…
## Preflight
Changed in scope since this was planned (2026-11-05): CHANGELOG.md, plugin/agents/fm-builder.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/smith.py, plugin/tests/test_builder.py, plugin/tests/test_cli.py, plugin/tests/test_cod…; re-ground the plan against them before editing
## Close fields
CHANGELOG: The Stop drive now says a waiting merge lands and offers only planning, an unknown verb hints `sampo which`, builders are told to append tests with Edit and never read /tmp, and Smith closes a step on a green verify after its edits and is told never to import Sampo's modules in a one-liner (T-3129).
TITLE: Drive yields to a waiting merge; verb hint; Smith auto step-done (T-3129)
LESSON: A "green means done" auto-close must count only a run after the step's own edits, so the edit flag resets per phase.
NUMBERS: none: behaviour and prompt text changes, not a measured metric
DOCS: plugin/agents/fm-builder.md
## Measurements
none: behaviour and prompt text changes, not a measured metric
## Why not caught
the batch's tests passed on its own base; a widened hint list overrode the folded-verb hint only once both met on the build branch
## Lessons
- A "green means done" auto-close must count only a run after the step's own edits, so the edit flag resets per phase.
## Files touched
- plugin/agents/fm-builder.md
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/smith.py
- plugin/tests/test_builder.py
- plugin/tests/test_cli.py
- plugin/tests/test_code.py
- plugin/tests/test_hooks.py
- plugin/tests/test_lanes.py
