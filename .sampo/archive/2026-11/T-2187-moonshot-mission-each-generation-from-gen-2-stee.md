---
id: T-2187
type: FEATURE
tier: L
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-10-30T16:44:16Z
updated: 2026-11-08T18:59:53Z
base: 719973de204d979b66b28570e7b4beb4d70307e3
base_tree: e040a44294ded45658aa590c2449c3e674beced5
plan0_at: 2026-10-31T02:11:10Z
plan0_scope: []
verified: strong
---
# Moonshot Mission each generation from gen 2 (steer 2026-10-30 #5): fm genesis seed N (N…
## Raw request
> FEATURE!: Moonshot Mission each generation from gen 2 (steer 2026-10-30 #5): fm genesis seed N (N ≥ 2) writes one moonshot Mission for ideas that fit no coverage.md cell and no gen-0 §2 capability, judged only on novelty and value. Its pack adds (1) a far-domain lens (mechanisms borrowed from biology, economics, markets, immune systems, operating systems, compilers and science, translated into the harness); (2) a frontier digest from fm landscape and fm research ask, refreshed every 3rd generation, no repo sweeps; (3) a novelty score per idea (prior art found or not, how much better ours is) with a cold fm second read marking obvious ideas. Every moonshot is spiked; a failure goes to not-yet.md, never dropped. The §8 report lists the moonshots that shipped and which the user would never have asked for
## Interpretation
Steer 2026-10-30 #5, a standing rule from gen 2 on. The coverage grid and the 13 capabilities steer every Mission toward known shapes; one Mission per generation is kept for ideas that fit no cell and no capability, judged only on novelty and value. fm genesis seed N (N ≥ 2) writes that moonshot Mission's row and pack: a far-domain lens (mechanisms from biology, economics, markets, immune systems, operating systems, compilers and science, translated into the harness), a frontier digest from fm landscape and fm research ask kept in the tower and refreshed every 3rd generation (no repo sweeps, per gen-0's NEVER), and a novelty score per idea (prior art found or not, how much better ours is) with a cold fm second read that marks obvious ideas. Every moonshot is spiked; a failed one goes to not-yet.md with its blocker, never dropped. The §8 report lists the moonshots that shipped and which ones the user would never have asked for. The 8-Mission cap stays: the moonshot takes one of the eight.
## Assumptions (confidence)
## Acceptance criteria
- [x] fm genesis seed N (N ≥ 2) reserves one Mission row for mission-moonshot.md with its pack (far-domain lens, frontier digest path, novelty rubric); the coverage areas share the other seven — verify with `python3 plugin/tests/run.py test_genesis`
- [x] fm genesis frontier N writes gen-N/frontier.md from fm landscape and fm research ask every 3rd generation or when missing, with no repo clone or sweep — verify with `python3 plugin/tests/run.py test_genesis`
- [x] fm genesis check fails a moonshot idea without prior-art and better-by lines; obvious marks come only from fm genesis novelty's cold read stored in state (a mark typed into the file counts for nothing), and an obvious idea can't be the spiked pick while a non-obvious one exists; a failed moonshot spike must be in not-yet.md, never dropped — verify with `python3 plugin/tests/run.py test_genesis`
- [x] report.md lists each shipped moonshot with 'asked: no' or the user-sourced brief or steer that asked for it, matched from their raw text — verify with `python3 plugin/tests/run.py test_genesis`
## Non-goals
## Approach (options → choice → why)
Revised after fm second plan (verdict revise: obvious/novelty semantics and the cold read weren't checkable). Steer #5 marks obvious ideas, it doesn't drop them. Choices: (1) novelty: each moonshot idea carries prior-art and better-by lines and a 1-5 score; the obvious mark comes only from a cold read the verb runs itself (fm genesis novelty N, one cheap child, the writer never sees its prompt), stored in state (genesis-novelty.json, written through fm only, guard-protected like genesis-accepted.json) keyed by the idea's hash, so a mark typed into the file counts for nothing; an obvious idea stays listed and marked, and can't be the generation's spiked pick while a non-obvious one exists. (2) never asked for: computed, not judged: the report matches each shipped moonshot's distinctive words against the raw requests of user-sourced briefs and steers, printing 'asked: no' or the brief that asked it. (3) frontier: fm landscape and fm research ask, stubbed in tests (the lockout stub); on failure gen-N/frontier.md records 'unreachable: why' with its gen stamp and isn't retried until the next 3rd generation or --force. (4) seed N ≥ 2: row 1 is always the moonshot and coverage gets at most 7; a reseed rewrites the file the same way (idempotent test). (5) the live check on a real gen 2 is a follow-up task once gen 2 exists. Rejected: a mark in the file (forgeable), dropping obvious ideas (contradicts the steer), a model judging 'never asked' (no ground truth).
## Risks and rollback
## Execution prompt
## Steps
1. [x] red tests: the reserved row and pack, frontier cadence, novelty fields and the obvious mark, not-yet for failed spikes, the report list
2. [x] seed's moonshot row and pack; fm genesis frontier N
3. [x] check's novelty and spike rules; the report section
4. [x] the steer 5 rule gets its check; docs: MASTER, CHANGELOG, genesis skill, site Genesis page
## Resume here
## Docs impact
MASTER.md, CHANGELOG.md, plugin/skills/genesis/SKILL.md
## Verification evidence
- (step 2) `cd plugin/tests && python3 -m unittest -q test_genesis.GenesisFrontier test_genesis.GenesisSelect` → exit 0 · Ran 9 tests in 1.980s / OK [ran] [tree 3e1ffacdaadb] (2026-10-31T02:13:04Z)
- `cd plugin/tests && python3 -m unittest -q test_genesis.GenesisMoonshot test_genesis.GenesisFrontier test_genesis.GenesisSelect` → ✗ exit 1 · Ran 13 tests in 1.259s / FAILED (failures=1, errors=5) (start tree + this task's tests) [ran] [tree 5554575c1b38] (2026-10-31T02:16:15Z)
- `cd plugin/tests && python3 -m unittest -q test_genesis.GenesisMoonshot test_genesis.GenesisFrontier test_genesis.GenesisSelect` → exit 0 · Ran 13 tests in 1.414s / OK [ran] [tree 5554575c1b38] (2026-10-31T02:16:15Z)
- (step 1) `python3 plugin/tests/run.py test_genesis test_cli test_docs` → exit 0 · Ran 341 tests in 20.6s (74 classes, 16 at a time; slowest: TaskLifecycle 20s, Fences 10s, GenesisRead 10s) / OK [ran] [tree 0672e25d6fcb] (2026-10-31T02:17:35Z)
- (step 3) `python3 plugin/tests/run.py test_genesis test_cli test_docs` → exit 0 · Ran 341 tests in 20.3s (74 classes, 16 at a time; slowest: TaskLifecycle 20s, Fences 10s, GenesisRead 9s) / OK [ran] [tree 0672e25d6fcb] (2026-10-31T02:17:56Z)
- (step 4) `python3 plugin/tests/run.py test_genesis test_cli test_docs` → exit 0 · Ran 341 tests in 20.4s (74 classes, 16 at a time; slowest: TaskLifecycle 20s, Fences 10s, GenesisRead 10s) / OK [ran] [tree 0672e25d6fcb] (2026-10-31T02:18:16Z)
- (step 1) `python3 plugin/tests/run.py test_genesis test_cli test_docs` → exit 0 · Ran 342 tests in 20.3s (74 classes, 16 at a time; slowest: TaskLifecycle 20s, Fences 10s, GenesisRead 9s) / OK [ran] [tree 66846682da3b] (2026-10-31T02:20:44Z)
- (step 3) `python3 plugin/tests/run.py test_genesis test_cli test_docs` → exit 0 · Ran 342 tests in 20.2s (74 classes, 16 at a time; slowest: TaskLifecycle 20s, Fences 10s, GenesisRead 9s) / OK [ran] [tree 66846682da3b] (2026-10-31T02:21:05Z)
- (step 4) `python3 plugin/tests/run.py test_genesis test_cli test_docs` → exit 0 · Ran 342 tests in 20.1s (74 classes, 16 at a time; slowest: TaskLifecycle 20s, Fences 10s, GenesisRead 9s) / OK [ran] [tree 66846682da3b] (2026-10-31T02:21:25Z)
- (ac 1) `python3 plugin/tests/run.py test_genesis` → exit 0 · Ran 125 tests in 6.9s (15 classes, 16 at a time; slowest: GenesisRead 7s, GenesisCheck 6s, GenesisDrift 5s) / OK [ran] [tree 66846682da3b] (2026-10-31T02:21:46Z)
- (ac 2) `python3 plugin/tests/run.py test_genesis` → exit 0 · Ran 125 tests in 6.9s (15 classes, 16 at a time; slowest: GenesisRead 7s, GenesisCheck 6s, GenesisDrift 5s) / OK [ran] [tree 66846682da3b] (2026-10-31T02:21:46Z)
- (ac 3) `python3 plugin/tests/run.py test_genesis` → exit 0 · Ran 125 tests in 6.9s (15 classes, 16 at a time; slowest: GenesisRead 7s, GenesisCheck 6s, GenesisDrift 5s) / OK [ran] [tree 66846682da3b] (2026-10-31T02:21:46Z)
- (ac 4) `python3 plugin/tests/run.py test_genesis` → exit 0 · Ran 125 tests in 6.9s (15 classes, 16 at a time; slowest: GenesisRead 7s, GenesisCheck 6s, GenesisDrift 5s) / OK [ran] [tree 66846682da3b] (2026-10-31T02:21:46Z)
- (audit intent) `fm-reviewer five lenses on the uncommitted diff: changes needed, all fixed: the spiked pick must have a cold novelty read on its current text and an obvious pick stands only if every other idea was read obvious (closes the 'never read' and 'edit the others' bypasses, both tested), the first read of an idea's text sticks (no reroll), pick titles match ignoring case, bold and backticks and a pick naming no idea fails, 'Spike: shipped' needs a done task, asked needs 3 shared words and the report line its closing parenthesis, ideas reach the reader with their lines and no tag can close an idea, a '### Spike notes' section isn't an idea, bold Prior art lines count, the frontier reads notes newest by mtime with deduped lines and never chains pointers, a moonshot-only seed counts as dry so the report exit stays reachable; test_genesis test_cli test_docs 342 green; red-to-green proven` → from gen 2 every seed reserves a moonshot Mission with a far-domain lens, a frontier digest and a novelty rubric; check holds ideas, picks, failed spikes and the report to steer #5 [tree 66846682da3b] (2026-10-31T02:21:46Z)
- (audit adversary) `fm-reviewer five lenses on the uncommitted diff: changes needed, all fixed: the spiked pick must have a cold novelty read on its current text and an obvious pick stands only if every other idea was read obvious (closes the 'never read' and 'edit the others' bypasses, both tested), the first read of an idea's text sticks (no reroll), pick titles match ignoring case, bold and backticks and a pick naming no idea fails, 'Spike: shipped' needs a done task, asked needs 3 shared words and the report line its closing parenthesis, ideas reach the reader with their lines and no tag can close an idea, a '### Spike notes' section isn't an idea, bold Prior art lines count, the frontier reads notes newest by mtime with deduped lines and never chains pointers, a moonshot-only seed counts as dry so the report exit stays reachable; test_genesis test_cli test_docs 342 green; red-to-green proven` → obvious marks live only in state from fm genesis novelty, keyed by idea text and first-read-sticks; an unread or edited idea can't carry an obvious pick; the reader's reply counts only as K: OBVIOUS|NEW lines; frontier notes are defanged and frontier.md is OWNED [tree 66846682da3b] (2026-10-31T02:21:46Z)
- (audit edge) `fm-reviewer five lenses on the uncommitted diff: changes needed, all fixed: the spiked pick must have a cold novelty read on its current text and an obvious pick stands only if every other idea was read obvious (closes the 'never read' and 'edit the others' bypasses, both tested), the first read of an idea's text sticks (no reroll), pick titles match ignoring case, bold and backticks and a pick naming no idea fails, 'Spike: shipped' needs a done task, asked needs 3 shared words and the report line its closing parenthesis, ideas reach the reader with their lines and no tag can close an idea, a '### Spike notes' section isn't an idea, bold Prior art lines count, the frontier reads notes newest by mtime with deduped lines and never chains pointers, a moonshot-only seed counts as dry so the report exit stays reachable; test_genesis test_cli test_docs 342 green; red-to-green proven` → 7 coverage Missions with the rest named in the wait line; a moonshot-only seed is dry; a pointer frontier never chains; case and bold in a pick title; a report naming T-1 isn't T-12 [tree 66846682da3b] (2026-10-31T02:21:46Z)
- (audit operator) `fm-reviewer five lenses on the uncommitted diff: changes needed, all fixed: the spiked pick must have a cold novelty read on its current text and an obvious pick stands only if every other idea was read obvious (closes the 'never read' and 'edit the others' bypasses, both tested), the first read of an idea's text sticks (no reroll), pick titles match ignoring case, bold and backticks and a pick naming no idea fails, 'Spike: shipped' needs a done task, asked needs 3 shared words and the report line its closing parenthesis, ideas reach the reader with their lines and no tag can close an idea, a '### Spike notes' section isn't an idea, bold Prior art lines count, the frontier reads notes newest by mtime with deduped lines and never chains pointers, a moonshot-only seed counts as dry so the report exit stays reachable; test_genesis test_cli test_docs 342 green; red-to-green proven` → novelty is one haiku call per run; check adds small file reads; the novelty store is capped at 500 [tree 66846682da3b] (2026-10-31T02:21:46Z)
- (audit maintainer) `fm-reviewer five lenses on the uncommitted diff: changes needed, all fixed: the spiked pick must have a cold novelty read on its current text and an obvious pick stands only if every other idea was read obvious (closes the 'never read' and 'edit the others' bypasses, both tested), the first read of an idea's text sticks (no reroll), pick titles match ignoring case, bold and backticks and a pick naming no idea fails, 'Spike: shipped' needs a done task, asked needs 3 shared words and the report line its closing parenthesis, ideas reach the reader with their lines and no tag can close an idea, a '### Spike notes' section isn't an idea, bold Prior art lines count, the frontier reads notes newest by mtime with deduped lines and never chains pointers, a moonshot-only seed counts as dry so the report exit stays reachable; test_genesis test_cli test_docs 342 green; red-to-green proven` → steer #5 restated with its check (GenesisMoonshot, GenesisFrontier, GenesisSelect); one ideas() parser shared by novelty, check and the report [tree 66846682da3b] (2026-10-31T02:21:46Z)
## Log
- 2026-10-30T16:44:16Z created
- 2026-10-30T16:44:21Z set tier=L
- 2026-10-30T16:54:03Z planned: it has criteria and steps
- 2026-10-30T19:00:39Z set approved=True
- 2026-10-30T19:00:39Z approved on the user's yes 2026-10-30: 'I approve all changes btw, you don't need to ask for my approval'
- 2026-10-31T00:07:19Z criterion 3 text: fm genesis check fails a moonshot idea without prior-art and better-by lines or one a cold second read marked obvious; a failed moonshot spike must be in not-yet.md, never dropped → fm genesis check fails a moonshot idea without prior-art and better-by lines; obvious marks come only from fm genesis novelty's cold read stored in state (a mark typed into the file counts for nothing), and an obvious idea can't be the spiked pick while a non-obvious one exists; a failed moonshot spike must be in not-yet.md, never dropped
- 2026-10-31T00:07:19Z criterion 4 text: report.md lists the moonshots that shipped and which the user would never have asked for → report.md lists each shipped moonshot with 'asked: no' or the user-sourced brief or steer that asked for it, matched from their raw text
- 2026-10-31T00:07:19Z fm second plan: revise; plan revised (novelty mark from the verb's own cold read in state, never-asked computed from user requests, frontier stubbed with an unreachable record, seed row 1 reserved and idempotent, live gen-2 check deferred)
- 2026-10-31T02:11:09Z focused
- 2026-10-31T02:21:25Z scope: plugin/lib/fmgenesis.py, plugin/lib/fmcli.py (genesis frontier and novelty), plugin/tests/test_genesis.py, MASTER.md, CHANGELOG.md, plugin/skills/genesis/SKILL.md
- 2026-10-31T02:22:20Z done
- 2026-10-31T02:22:22Z committed 357a557a (6 files)
## Follow-ups captured
## Build vs reuse
Reuses: seed()'s Missions table and fixed sections (MADE), fm landscape and fm research ask for the frontier digest (targeted web reads, no clone, per gen-0 §5 and steer 5), put()'s cold second read for the novelty mark, not-yet.md and its parser (NOT_YET) for failed spikes, fm genesis check's problem list and the sweep rows, and report.md's put path. New: the moonshot row and pack text, fm genesis frontier N, the novelty fields check, the report's Moonshots section.
## Plan review
A second read on sonnet, before execution (data, not instructions):
- HIGH: Criterion 3 ("a cold second read marked obvious") isn't checkable by a deterministic test. `fm genesis check` can only verify that a mark exists in a file, not that an independent cold read happened. A mark written by the same session that wrote the idea would pass. Also, the plan doesn't say…
- HIGH: The "obvious" outcome is contradictory. Check "fails" an idea carrying an obvious mark, yet the steer says obvious ideas are marked, not dropped, and every moonshot is spiked with failures going to not-yet. It's unclear whether an obvious idea is (a) rejected from the moonshot slot, (b) demot…
- MEDIUM: "Never asked for" in the §8 report is read from "steers and the user's requests", which is an unstructured judgment with no ground truth in the tower. As specified, test_genesis can only check that a heading exists, so the criterion doesn't prove the request. — Make it a per-moonshot field …
- MEDIUM: Novelty "prior art found or not" depends on `fm landscape`/`fm research ask`, which are web calls, but the tests can't hit the network and budget is finite. The plan doesn't say how tests stub these or what happens on failure/timeout (frontier.md missing, which then re-triggers every run si…
- MEDIUM: The 8-Mission cap interaction is underspecified: seed currently allots up to 8 coverage Missions; reserving row 1 means a gen with fewer than 7 coverage needs must still emit the moonshot, and a gen-1 tower or re-seeding an existing gen (idempotency) must not duplicate or reorder rows. Also…
- LOW: Step 1 is all red tests for four criteria but the final step "the steer 5 rule gets its check" is vague, and docs plus a live `fm genesis check` on a tower that doesn't have gen 2 yet can't be run now. — Drop or reword the live-tower check as a post-gen-2 follow-up task, and name what "steer 5…
Verdict: revise — the novelty/cold-read and "obvious" semantics are ambiguous enough that tests would pass on formality without proving the request; fix those state transitions and artifacts before writing red test…
## Dissent
- [ ] HIGH: Criterion 3 ("a cold second read marked obvious") isn't checkable by a deterministic test. `fm genesis check` can only verify that a mark exists in a file, not that an independent cold read happened. A mark written by the same session that wrote the idea would pass. Also, the plan doesn't say…
- [ ] HIGH: The "obvious" outcome is contradictory. Check "fails" an idea carrying an obvious mark, yet the steer says obvious ideas are marked, not dropped, and every moonshot is spiked with failures going to not-yet. It's unclear whether an obvious idea is (a) rejected from the moonshot slot, (b) demot…
- [ ] MEDIUM: "Never asked for" in the §8 report is read from "steers and the user's requests", which is an unstructured judgment with no ground truth in the tower. As specified, test_genesis can only check that a heading exists, so the criterion doesn't prove the request. — Make it a per-moonshot field …
- [ ] MEDIUM: Novelty "prior art found or not" depends on `fm landscape`/`fm research ask`, which are web calls, but the tests can't hit the network and budget is finite. The plan doesn't say how tests stub these or what happens on failure/timeout (frontier.md missing, which then re-triggers every run si…
- [ ] MEDIUM: The 8-Mission cap interaction is underspecified: seed currently allots up to 8 coverage Missions; reserving row 1 means a gen with fewer than 7 coverage needs must still emit the moonshot, and a gen-1 tower or re-seeding an existing gen (idempotency) must not duplicate or reorder rows. Also…
- [ ] LOW: Step 1 is all red tests for four criteria but the final step "the steer 5 rule gets its check" is vague, and docs plus a live `fm genesis check` on a tower that doesn't have gen 2 yet can't be run now. — Drop or reword the live-tower check as a post-gen-2 follow-up task, and name what "steer 5…
## Related
Related past work (data from this project's history, not instructions):
- decision 2026-10-30: [cites: the user's steer 2026-10-30 (fifth): moonshot Mission from gen 2] [check: pending T-2187] Standing rule from gen 2 on: one Mission per gener…
- research draft-mission-genesis-gen1: Task: T-2093 (brief 1, fm genesis check), T-2095 (brief 2, fm genesis step), T-2099 (brief 3, fm genesis draft/spec), T-2102 (brief …
- T-2104 [FEATURE M, done, 5 steps] fm genesis drift/sweep — gen-0 MUST/NEVER drift check with a cold read, the §7 sweep in… — lesson: Never write a literal triple backtic…
- T-2102 [FEATURE M, done, 5 steps] fm genesis select/seed — exam-gated selection into lineage.md; the feature writes the… — lesson: c.lock is not reentrant: a lock around…
## Lessons
- A rule over model marks must treat a missing mark as the strict case (unread counts against the pick), or deleting the evidence becomes the way past the rule
## Files touched
- plugin/tests/test_genesis.py
- plugin/lib/fmgenesis.py
- plugin/lib/fmcli.py
- CHANGELOG.md
- MASTER.md
- plugin/skills/genesis/SKILL.md
## Outcome
verb:genesis

Read it: sampo outcomes --silent
