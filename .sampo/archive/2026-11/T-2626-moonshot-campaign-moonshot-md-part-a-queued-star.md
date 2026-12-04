---
id: T-2626
type: FEATURE
tier: L
status: done
priority: normal
scope: [plugin/lib/fmmoonshot.py, plugin/lib/fmgenesis.py, plugin/lib/fmcli.py, plugin/tests/test_moonshot.py, site/genesis/genesis.js, site/genesis/index.html, CHANGELOG.md, MASTER.md, README.md]
depends_on: []
source: user
created: 2026-11-02T18:12:34Z
updated: 2026-11-08T19:00:13Z
rival_at: 2026-11-02T18:48:40Z
rival_split: true
base: f73d4efb8d8ff46ea8f8aac46e536f1935663c9d
base_tree: 7b7e0c4e1373a5fc9ad1c36cdeb342d198229b63
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-11-02T18:52:31Z
plan0_scope: [plugin/lib/fmmoonshot.py, plugin/lib/fmgenesis.py, plugin/lib/fmcli.py, plugin/tests/test_moonshot.py, site/genesis/genesis.js, site/genesis/index.html, CHANGELOG.md, MASTER.md, README.md]
verified: strong
---
# Every Genesis generation advances the moonshot campaign (MOONSHOT.md A, steer 2026-11-02): one catalogue across generations toward 100 on the six-tier mix, cold tiers from the strongest model, kill tests for extreme and massive, the dependency map and climb fm orders, a floor of one extreme or massive stage a generation, the seed showing it and the steer exam's held-out rate, the Genesis page carrying the catalogue
## Raw request
> FEATURE: moonshot campaign (MOONSHOT.md part A): queued, starts automatically once gen-0's DONE-WHEN holds; 100 moonshots on a six-tier scale (5 low, 10 medium, 15 high, 20 xhigh, 25 extreme, 25 massive), far-domain lenses, cold-reviewer tiers kept beside the author's, kill tests first for all 50 extreme/massive, dependency map, climb, staged builds, re-check, a floor for the top each generation, a moonshot catalogue page
## Interpretation
Reading 1 (chosen): MOONSHOT part A runs inside every generation, not after DONE-WHEN. The tower already gives each generation one moonshot Mission (seed row 8, from gen 2): a far-domain lens, a frontier digest, Prior art and Better by lines, a cold novelty read, a spiked pick, a failed spike in not-yet. That Mission becomes the campaign's per-generation slice. A catalogue, research/genesis/moonshot.md (### M-NN · title blocks with Tier, Domain, Lens, Prior art, Better by, Novelty, Needs, Unblocks, Kill, Stage, Measure lines), carries across generations toward 100 on the 5/10/15/20/25/25 mix. Each generation adds moonshots under its lens (inversion and 2030-back for xhigh and up; crossbreeds named), runs fm genesis moonshot rate (the strongest model tiers what's unrated; a tier typed into the file counts for nothing, as with novelty), runs kill tests for its extreme and massive ones (viable with Needs, or not-yet with its blocker), keeps Needs/Unblocks as the dependency map, builds the stages fm genesis moonshot order names, and writes 'Advanced: M-NN <stage> (T-NNNN)' in its mission-moonshot.md. fm genesis check holds the shape, and from gen 3 the floor: a generation with a later one must have advanced an extreme or massive by a stage. The seed's Moonshot section shows the campaign state and the steer exam's held-out rate (part B in each generation). The Genesis page carries the catalogue. Reading 2 (ruled out by the user's steer of 2026-11-02): a campaign queued until report.md.
## Assumptions (confidence)
## Acceptance criteria
- [x] each generation's seed carries the campaign: the catalogue's tier counts against the 5/10/15/20/25/25 mix (author and reviewer), the lens (far-domain; inversion and 2030-back for xhigh and up), the climb's next stages, the floor, and the steer exam's held-out rate — verify with `python3 plugin/tests/run.py test_moonshot.Seed`
- [x] fm genesis check refuses a catalogue over the mix, a moonshot missing its Domain, Prior art, Better by or Novelty line, a duplicate of built or queued work or of another moonshot, a reviewer tier fm genesis moonshot rate didn't record, a staged extreme or massive with no kill result, and a built one with no measure — verify with `python3 plugin/tests/run.py test_moonshot.Shape`
- [x] fm genesis moonshot rate reads every unrated moonshot on the strongest model, never the author, keeps the author's tier beside the reviewer's and logs each demotion — verify with `python3 plugin/tests/run.py test_moonshot.Rate`
- [x] the climb orders lower tiers by how many big moonshots they unblock, then big ones whose needs are met, staged kill, slice, full, lower tiers that unblock nothing last; a generation whose moonshot Mission advanced no extreme or massive stage is red once a later generation exists — verify with `python3 plugin/tests/run.py test_moonshot.Climb`
- [x] the Genesis export and page carry the catalogue: both tiers, domain, novelty, stage, what it unblocks, and whether the user asked for it — verify with `python3 plugin/tests/run.py test_moonshot.Page`
- [x] the genesis suites still pass — verify with `python3 plugin/tests/run.py test_moonshot test_genesis`
## Non-goals
## Approach (options → choice → why)
1) A module fmmoonshot.py (parse, check, rate, order, summary) that the tower calls: seed() writes its summary into the Moonshot section, check() adds its problems, export adds the catalogue. Likely outcome: one catalogue file, the novelty-store pattern for cold tiers, no new state beyond a rate store. 2) Fold it into fmgenesis.py directly. Fails if: fmgenesis is already 3,500+ lines and the lean check weighs module growth. 3) A JSON catalogue (moonshots.json) the session edits. Fails if: every tower doc is markdown filed through fm genesis put and cold-read; a JSON file sidesteps the cold read and drift. 4) Do less: only the seed text and the floor check. Likely outcome: the mix, the cold tier and the climb rest on the session's memory each generation. 5) Use what exists: moonshot_check, the novelty store (typed marks count for nothing), REVIEW_MODELS and _rank, fmideas.run_child, FAR's lens rotation, moonshots()' asked computation, the export/page path. Likely outcome: fmmoonshot reuses all of them. Choice: 1 built on 5 (80%).
## Risks and rollback
Today's tower: the seed heading stays the same constant (gens already filed still check), the floor starts at gen 3 (CAMPAIGN_FROM) and only judges a generation once a later one exists, and a missing catalogue is no problem before its first moonshot. Cost: one strongest-model call per 25 unrated moonshots, once per generation. Rollback: git revert; moonshot.md and the rate store are tower state.
Blast radius (fm graph blast): co-changes plugin/tests/test_genesis.py, plugin/lib/fmcore.py, plugin/lib/fmhooks.py, plugin/lib/fmexam.py, plugin/tests/test_exam.py; past FIXes T-1056, T-1106, T-1117, T-1122, T-1124.
## Execution prompt
## Steps
1. [x] red tests: seed, shape, rate, climb, page
2. [x] fmmoonshot: parse, check, rate, order, summary
3. [x] wire: the seed's Moonshot section, fm genesis check, fm genesis moonshot rate|order, export and page
4. [x] docs: CHANGELOG, MASTER, README; the standing rule's check
## Resume here
## Docs impact
CHANGELOG (Unreleased: the campaign in every generation, gens covered and left out); MASTER.md fmmoonshot bullet; README Seeds itself bullet; fm genesis --help (moonshot); site/genesis page section C (the catalogue table).
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_moonshot` → ✗ exit 1 · Ran 7 tests in 0.5s (5 classes, 16 at a time; slowest: Shape 0s, Climb 0s, Seed 0s) / FAILED (5 classes: test_moonshot.Climb, test_moonshot.Shape, test_moonshot.Page, test_moonshot.Rate, test_moonshot [ran] [tree 7ec18b8fb5dd] [world 2f1906870a] (2026-11-02T18:54:27Z)
- (step 2) `python3 plugin/tests/run.py test_moonshot` → exit 0 · Ran 7 tests in 0.6s (5 classes, 16 at a time; slowest: Climb 0s, Shape 0s, Seed 0s) / OK [ran] [tree 6944c62e395c] [world 2f1906870a] (2026-11-02T18:56:37Z)
- (step 3) `python3 plugin/tests/run.py test_moonshot test_genesis test_steer test_cli test_docs test_site test_redefinitions` → ✗ exit 1 · Ran 525 tests in 24.4s (123 classes, 16 at a time; slowest: TaskLifecycle 24s, GenerationReview 16s, GenesisRead 16s) / FAILED (1 classes: test_docs.PluginFiles) [ran] [tree 6944c62e395c] [world 2f1906870a] (2026-11-02T18:57:02Z)
- (step 3) `python3 plugin/tests/run.py test_moonshot test_genesis test_steer test_cli test_docs test_site test_redefinitions` → exit 0 · Ran 525 tests in 24.4s (123 classes, 16 at a time; slowest: TaskLifecycle 24s, GenerationReview 16s, GenesisRead 16s) / OK [ran] [tree 20ba68f967a2] [world 2f1906870a] (2026-11-02T18:58:16Z)
- (step 4) `python3 plugin/tests/run.py test_docs test_docsdrift test_moonshot` → exit 0 · Ran 110 tests in 8.4s (29 classes, 16 at a time; slowest: Fences 8s, DocsProof 2s, TaskLifecycle 1s) / OK [ran] [tree 20ba68f967a2] [world 2f1906870a] (2026-11-02T18:58:31Z)
- (step 3) `python3 plugin/tests/run.py test_moonshot test_genesis test_steer test_docs test_redefinitions` → exit 0 · Ran 348 tests in 17.1s (63 classes, 16 at a time; slowest: GenerationReview 14s, GenesisRead 13s, ProofBeforePresentation 13s) / OK [ran] [tree 9bafd8039253] [world 2f1906870a] (2026-11-02T18:59:19Z)
- (step 3) `python3 plugin/tests/run.py test_moonshot test_genesis test_steer test_docs test_redefinitions test_site` → exit 0 · Ran 384 tests in 18.3s (83 classes, 16 at a time; slowest: GenerationReview 15s, GenesisRead 13s, ProofBeforePresentation 13s) / OK [ran] [tree 8abb98b7c8a0] [world 2f1906870a] (2026-11-02T19:03:13Z)
- (ac 1) `python3 plugin/tests/run.py test_moonshot.Seed` → exit 0 · Ran 1 tests in 0.4s (1 classes, 16 at a time; slowest: Seed 0s) / OK [ran] [tree 8abb98b7c8a0] [world 2f1906870a] (2026-11-02T19:03:47Z)
- (ac 2) `python3 plugin/tests/run.py test_moonshot.Shape` → exit 0 · Ran 2 tests in 0.6s (1 classes, 16 at a time; slowest: Shape 0s) / OK [ran] [tree 8abb98b7c8a0] [world 2f1906870a] (2026-11-02T19:03:47Z)
- (ac 3) `python3 plugin/tests/run.py test_moonshot.Rate` → exit 0 · Ran 1 tests in 0.4s (1 classes, 16 at a time; slowest: Rate 0s) / OK [ran] [tree 8abb98b7c8a0] [world 2f1906870a] (2026-11-02T19:03:47Z)
- (ac 4) `python3 plugin/tests/run.py test_moonshot.Climb` → exit 0 · Ran 2 tests in 0.8s (1 classes, 16 at a time; slowest: Climb 1s) / OK [ran] [tree 8abb98b7c8a0] [world 2f1906870a] (2026-11-02T19:03:47Z)
- (ac 5) `python3 plugin/tests/run.py test_moonshot.Page` → exit 0 · Ran 1 tests in 0.4s (1 classes, 16 at a time; slowest: Page 0s) / OK [ran] [tree 8abb98b7c8a0] [world 2f1906870a] (2026-11-02T19:03:47Z)
- (ac 6) `python3 plugin/tests/run.py test_moonshot test_genesis` → exit 0 · Ran 219 tests in 14.8s (29 classes, 16 at a time; slowest: GenerationReview 13s, ProofBeforePresentation 12s, GenesisRead 12s) / OK [ran] [tree 8abb98b7c8a0] [world 2f1906870a] (2026-11-02T19:03:47Z)
- (audit intent) `one foreman:fm-reviewer pass (research T-2626-review): HIGH (a typed Advanced line plus any done task met the floor) fixed: the task must be done and name the moonshot, the catalogue's Stage must have reached the stage, and only a moonshot the reviewer rated extreme or massive counts; MEDIUM (the floor only judged a generation once the next existed) fixed: fm genesis sweep N holds gen N's floor itself; MEDIUM (no green or bypass floor test) fixed with both; LOWs fixed: the mix on the effective tier, per-item moves logged, ratings keyed by id so an edit can't re-roll, 'not viable' isn't viable, a kill result cites evidence, brief words computed once, the table's first column labelled; LOW rejected: crediting an unblocker toward the floor (an honest path always exists: add an extreme idea and kill-test it); the live expansion T-2631 of the same steer added gens-covered and flag-a-gen-lacking-it, both built` → the campaign runs inside every generation (seed lines, fm genesis moonshot, the sweep's floor row) per the user's steer; gens 1-2 left as filed, gen 3 guided by fm genesis moonshot, gen 4 on carry it in their seeds [tree 8abb98b7c8a0] (2026-11-02T19:03:47Z)
- (audit adversary) `one foreman:fm-reviewer pass (research T-2626-review): HIGH (a typed Advanced line plus any done task met the floor) fixed: the task must be done and name the moonshot, the catalogue's Stage must have reached the stage, and only a moonshot the reviewer rated extreme or massive counts; MEDIUM (the floor only judged a generation once the next existed) fixed: fm genesis sweep N holds gen N's floor itself; MEDIUM (no green or bypass floor test) fixed with both; LOWs fixed: the mix on the effective tier, per-item moves logged, ratings keyed by id so an edit can't re-roll, 'not viable' isn't viable, a kill result cites evidence, brief words computed once, the table's first column labelled; LOW rejected: crediting an unblocker toward the floor (an honest path always exists: add an extreme idea and kill-test it); the live expansion T-2631 of the same steer added gens-covered and flag-a-gen-lacking-it, both built` → a typed tier, a typed Advanced line, an unrelated done task, an edited block and 'not viable' each fail to satisfy the rules; tests cover each [tree 8abb98b7c8a0] (2026-11-02T19:03:47Z)
- (audit edge) `one foreman:fm-reviewer pass (research T-2626-review): HIGH (a typed Advanced line plus any done task met the floor) fixed: the task must be done and name the moonshot, the catalogue's Stage must have reached the stage, and only a moonshot the reviewer rated extreme or massive counts; MEDIUM (the floor only judged a generation once the next existed) fixed: fm genesis sweep N holds gen N's floor itself; MEDIUM (no green or bypass floor test) fixed with both; LOWs fixed: the mix on the effective tier, per-item moves logged, ratings keyed by id so an edit can't re-roll, 'not viable' isn't viable, a kill result cites evidence, brief words computed once, the table's first column labelled; LOW rejected: crediting an unblocker toward the floor (an honest path always exists: add an extreme idea and kill-test it); the live expansion T-2631 of the same steer added gens-covered and flag-a-gen-lacking-it, both built` → no catalogue is no problem; gen 3's seed predates the campaign and isn't flagged; a not-yet big returns for its kill test once its needs are built [tree 8abb98b7c8a0] (2026-11-02T19:03:47Z)
- (audit operator) `one foreman:fm-reviewer pass (research T-2626-review): HIGH (a typed Advanced line plus any done task met the floor) fixed: the task must be done and name the moonshot, the catalogue's Stage must have reached the stage, and only a moonshot the reviewer rated extreme or massive counts; MEDIUM (the floor only judged a generation once the next existed) fixed: fm genesis sweep N holds gen N's floor itself; MEDIUM (no green or bypass floor test) fixed with both; LOWs fixed: the mix on the effective tier, per-item moves logged, ratings keyed by id so an edit can't re-roll, 'not viable' isn't viable, a kill result cites evidence, brief words computed once, the table's first column labelled; LOW rejected: crediting an unblocker toward the floor (an honest path always exists: add an extreme idea and kill-test it); the live expansion T-2631 of the same steer added gens-covered and flag-a-gen-lacking-it, both built` → one strongest-model call per 25 unrated moonshots, it says how many remain; brief words tokenized once per check [tree 8abb98b7c8a0] (2026-11-02T19:03:47Z)
- (audit maintainer) `one foreman:fm-reviewer pass (research T-2626-review): HIGH (a typed Advanced line plus any done task met the floor) fixed: the task must be done and name the moonshot, the catalogue's Stage must have reached the stage, and only a moonshot the reviewer rated extreme or massive counts; MEDIUM (the floor only judged a generation once the next existed) fixed: fm genesis sweep N holds gen N's floor itself; MEDIUM (no green or bypass floor test) fixed with both; LOWs fixed: the mix on the effective tier, per-item moves logged, ratings keyed by id so an edit can't re-roll, 'not viable' isn't viable, a kill result cites evidence, brief words computed once, the table's first column labelled; LOW rejected: crediting an unblocker toward the floor (an honest path always exists: add an extreme idea and kill-test it); the live expansion T-2631 of the same steer added gens-covered and flag-a-gen-lacking-it, both built` → one module like fmsteer, the tower calls it from seed, check, sweep, step, export; tests map to the five criteria [tree 8abb98b7c8a0] (2026-11-02T19:03:47Z)
## Log
- 2026-11-02T18:12:34Z created
- 2026-11-02T18:48:14Z planned from capture
- 2026-11-02T18:51:58Z set title=Every Genesis generation advances the moonshot campaign (MOONSHOT.md A, steer 2026-11-02): one catalogue across generations toward 100 on the six-tier mix, cold tiers from the strongest model, kill tests for extreme and massive, the dependency map and climb fm orders, a floor of one extreme or massive stage a generation, the seed showing it and the steer exam's held-out rate, the Genesis page carrying the catalogue
- 2026-11-02T18:52:29Z focused
- 2026-11-02T18:52:31Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-11-02T19:00:04Z steer: the live expansion of the user's words (T-2631, 19% method rate) added: list the generations covered and left out with the reason, and flag any generation lacking the campaign. Covered: gen 3 (running; its seed predates the steer, so fm genesis step points its moonshot Mission at fm genesis moonshot, and the floor judges it once gen 4 exists) and every later generation (fm genesis seed writes the campaign lines; check flags a seed from gen 4 without them). Left out: gens 1 and 2, closed before the steer; rewriting filed tower history would break their drift seals and cold reads
- 2026-11-02T19:04:44Z done
- 2026-11-02T19:04:47Z committed 6b4fc57d (9 files)
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Likeliest: a queued, self-triggering campaign spec/runner for the `fm` CLI.** MOONSHOT.md part A defines a gen-N pipeline (generate 100 moonshots on the 5/10/15/20/25/25 tier scale, apply far-domain lenses, kill-test the 50 extreme/massive ones first, build a dependency map, climb, staged builds,…
- **Documentation-only reading:** MOONSHOT.md is the deliverable (prose protocol an agent follows), plus the catalogue page; no executable orchestration. "Queued, starts automatically" is then satisfied by a skill under `plugin/skills/` that a hook invokes.
- **Content-generation reading:** the 100 moonshots themselves are the deliverable this session. This is data in a catalogue (`site/genesis/genesis.json` style) rather than machinery, and the tier counts are a validated schema.
- **Catalogue-page-centric reading:** the main visible output is a new page under `site/` (next to `site/genesis/index.html`) fed by a JSON file, and the campaign is mostly the producer of that data.
Approaches:
- **State-machine in `fmcore.py` + `fmcli.py` subcommand (`fm moonshot ...`):** a persisted campaign record (generation, phase, tier counts, per-item status) with phases generate → kill-test (extreme/massive first) → map → climb → staged build → re-check → floor. The gen-0 DONE-WHEN watcher lives in …
- **Skill-driven (`plugin/skills/moonshot/`):** each phase is a skill prompt with the schema validated by a small `plugin/lib/fmmoonshot.py`; the CLI only validates, queues and records. Cheapest, but the auto-start depends on a hook reading the gen-0 state.
- **Data-first via `site/genesis/genesis.json`-style file:** moonshots.json is the single source (id, tier, lens, author_review, cold_review, kill_test, deps, stage). The catalogue page and the dependency map are both rendered from it, and a validator enforces 5/10/15/20/25/25 = 100 and kill-test pre…
- **Separate cold-reviewer record:** store author tier and cold-reviewer tier as sibling fields and never overwrite either; disagreement is surfaced in the catalogue rather than reconciled.
Failure modes:
- **Auto-start trigger misfires:** the gen-0 DONE-WHEN check in `fmhooks.py` fires twice, fires before it holds, or never fires after restart because the queued state isn't durable. This also risks hurting hook latency, which `plugin/tests/bench_hooks.py --runs 20` gates.
- **Tier arithmetic and ordering drift:** the counts sum to 100 (5+10+15+20+25+25), but "50 extreme/massive" is easy to mis-wire. Kill tests must run before any build or climb on those 50; if the climb or the floor reorders items, a moonshot is built without its kill test having been run.
- **Author vs. cold-reviewer tier overwritten:** a re-check or climb step writes a single `tier` field, silently losing the cold reviewer's tier. The catalogue then shows only one, and `fm replay` no longer reproduces the history.
- **Dependency map cycles and stale floors:** the dependency map allows cycles or edges to killed moonshots, so staged builds deadlock or build on dead items. The per-generation floor for the top then protects a moonshot whose dependency was killed in the re-check.
## Dissent
- [x] rival reading: **Likeliest: a queued, self-triggering campaign spec/runner for the `fm` CLI.** MOONSHOT.md part A defines a gen-N pipeline (generate 100 moonshots on the 5/10/15/20/25/25 tier scale, apply far-domain lenses, kill-test the 50 extreme/massive ones first, build a dependency map, climb, staged builds,… — answered: adopted in part: the campaign is executable, but per the user's steer of 2026-11-02 it runs inside every generation rather than queued
- [x] rival reading: **Documentation-only reading:** MOONSHOT.md is the deliverable (prose protocol an agent follows), plus the catalogue page; no executable orchestration. "Queued, starts automatically" is then satisfied by a skill under `plugin/skills/` that a hook invokes. — answered: rejected: prose alone left the campaign's rules on the session's memory; fm checks the mix, tiers, kill results and floor
- [x] rival reading: **Content-generation reading:** the 100 moonshots themselves are the deliverable this session. This is data in a catalogue (`site/genesis/genesis.json` style) rather than machinery, and the tier counts are a validated schema. — answered: rejected: the 100 are written by the generations (the tower's Missions author them); this task builds the machinery that holds them to the rules
- [x] rival reading: **Catalogue-page-centric reading:** the main visible output is a new page under `site/` (next to `site/genesis/index.html`) fed by a JSON file, and the campaign is mostly the producer of that data. — answered: adopted in part: the Genesis page carries the catalogue, fed by genesis.json; the campaign is more than its producer
- [x] rival approach: **State-machine in `fmcore.py` + `fmcli.py` subcommand (`fm moonshot ...`):** a persisted campaign record (generation, phase, tier counts, per-item status) with phases generate → kill-test (extreme/massive first) → map → climb → staged build → re-check → floor. The gen-0 DONE-WHEN watcher lives in … — answered: rejected: no fmcore state machine or new verb family; the tower's files are the state, as with every Genesis stage, and fm genesis moonshot rate|order are the two verbs
- [x] rival approach: **Skill-driven (`plugin/skills/moonshot/`):** each phase is a skill prompt with the schema validated by a small `plugin/lib/fmmoonshot.py`; the CLI only validates, queues and records. Cheapest, but the auto-start depends on a hook reading the gen-0 state. — answered: rejected: a skill can't enforce the mix or the floor; fm genesis check does, and the seed carries the instructions
- [x] rival approach: **Data-first via `site/genesis/genesis.json`-style file:** moonshots.json is the single source (id, tier, lens, author_review, cold_review, kill_test, deps, stage). The catalogue page and the dependency map are both rendered from it, and a validator enforces 5/10/15/20/25/25 = 100 and kill-test pre… — answered: rejected: JSON sidesteps fm genesis put's cold read and drift; markdown blocks with fixed lines, parsed by fmmoonshot
- [x] rival approach: **Separate cold-reviewer record:** store author tier and cold-reviewer tier as sibling fields and never overwrite either; disagreement is surfaced in the catalogue rather than reconciled. — answered: adopted: author and reviewer tiers are sibling values (the reviewer's in the rate store), never overwritten; disagreement shows on the page and inflation is logged
## Related
Related past work (data from this project's history, not instructions):
- decision 2026-11-02: [costly] [reverses: queued and starts automatically once gen-0's DONE-WHEN holds] [cites: user steer 2026-11-02: Honestly integrate MOOMSHOT into ea…
- decision 2026-11-02: [costly] [cites: user steer 2026-11-02: MOONSHOT.md part A] [check: pending T-2626] Standing rule (MOONSHOT.md part A): the moonshot campaign is que…
- T-2187 [FEATURE L, done, 4 steps] Moonshot Mission each generation from gen 2 (steer 2026-10-30 #5): fm genesis seed N (N… — lesson: A rule over model marks must treat a…
- research draft-mission-genesis-gen1: Task: T-2093 (brief 1, fm genesis check), T-2095 (brief 2, fm genesis step), T-2099 (brief 3, fm genesis draft/spec), T-2102 (brief …
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_cli.py, plugin/tests/test_design_gates.py, plugin/tests/test_design_lint.py, plugin/tests/test_design_sprint.py, plugin/tests/test_docs.py…
## Lessons
- A rule checked only once the next stage exists is checked too late: put the gate in the stage's own sweep and keep the retroactive check as a backstop
## Plan gaps
- failed first: step 1 red tests: seed, shape, rate, climb, page
- failed first: step 3 wire: the seed's Moonshot section, fm genesis check, fm genesis moonshot rate|order, export and page
## Files touched
- plugin/tests/test_moonshot.py
- plugin/lib/fmmoonshot.py
- plugin/lib/fmcli.py
- plugin/lib/fmgenesis.py
- site/genesis/genesis.js
- site/genesis/index.html
- CHANGELOG.md
- MASTER.md
- README.md
## Outcome
verb:genesis

Read it: sampo outcomes --silent
