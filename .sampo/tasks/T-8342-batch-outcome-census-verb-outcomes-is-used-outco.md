---
id: T-8342
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/outcomes.py, plugin/tests/test_outcomes.py, plugin/tests/test_outcome_probes.py, plugin/lib/sampo/cli.py, plugin/tests/test_lanepilot_trigger.py, plugin/lib/sampo/mcp.py, plugin/lib/sampo/hooks.py, plugin/lib/fmguard.py, plugin/lib/sampo/drill.py, plugin/lib/sampo/core.py, plugin/skills/intake/references/procedure.md, docs/map/ops-1.md, docs/map/ops-5.md]
depends_on: []
source: discovered
created: 2026-11-29T23:26:20Z
updated: 2026-11-30T11:31:03Z
asked: derived
batch: [T-6902, T-6907, T-7252, T-7255, T-7625, T-7629, T-7946, T-7950]
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_lanes -k BuilderChecklist, python3 -m unittest plugin.tests.test_lanepilot_trigger, sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*']
base: 735d467bfb64126df6752b7242cd7ea1c0cc64c5
base_tree: 6317b82f3e3386e95fa818bae1eca132e45469c7
predict_minutes: 23
predict_attempts: 1
plan0_at: 2026-11-30T08:37:15Z
plan0_scope: [plugin/lib/sampo/outcomes.py, plugin/tests/test_outcomes.py, plugin/tests/test_outcome_probes.py]
builder_model: haiku
review_tree: c5f95b95f736
ptier: normal
ptier_why: claimed M; 4 files; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/outcomes.py
verified: strong
unproven: [docs]
pilot_tip: 33aee6676002ebcbbcf6cc9e71b10ad1fff71234
pilot_inputs: 6fe75feb38dbb386a6027e16b1fdc98d038198408d1467b2edb7ff364620cb92
pilot_code: 726a5b58a5c8
pilot_ok: [adversary:33aee6676002ebcbbcf6cc9e71b10ad1fff71234, edge:33aee6676002ebcbbcf6cc9e71b10ad1fff71234]
changes_asked: a2ee2ab9a4982e9c7
changes_asked_at: 2026-11-30T10:31:33Z
changes_asked_tree: bccd4cad7ce1
pilot_outcome: accepted
pilot_reason: 
recoveries: [run_unfinished@2026-11-30T09:50:37Z]
builder_returned: 2026-11-30T10:53:19Z
returned_tip: 8cef94c057d0e235d66654bdd661176c2f53d5ad
deferred_to: T-8792
deferred_tree: c5f95b95f736
reviewed_tip: 6d5561ac48681c86f14b502d3bda0424237a4fa2
accepted_tip: 6d5561ac48681c86f14b502d3bda0424237a4fa2
accepted_at: 1796036290.7
lane_stop: merged 2026-11-30T11:30:59Z
---
# Batch: Outcome census: verb outcomes is used, …; Outcome census: verb adopt is never use…; Outcome census: verb agents …
## Raw request
> T-6902: Outcome census: verb outcomes is used, never effective in 14 days: wire it in (who should reach it, when) or retire it (--predictions has 0 catches)
> T-6907: Outcome census: verb adopt is never used in 14 days: wire it in (who should reach it, when) or retire it
> T-7252: Outcome census: verb agents is never used in 14 days: wire it in (who should reach it, when) or retire it
> T-7255: Outcome census: verb ahead is never used in 14 days: wire it in (who should reach it, when) or retire it
> T-7625: Outcome census: verb approve-reads is never used in 14 days: wire it in (who should reach it, when) or retire it
> T-7629: Outcome census: verb ask is never used in 14 days: wire it in (who should reach it, when) or retire it
> T-7946: Outcome census: verb at is never used in 14 days: wire it in (who should reach it, when) or retire it
> T-7950: Outcome census: verb autonomy is never used in 14 days: wire it in (who should reach it, when) or retire it
## Interpretation
Reading 1: do T-6902, T-6907, T-7252, T-7255, T-7625, T-7629, T-7946, T-7950 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8342. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-6902: Outcome census: verb outcomes is used, never effective in 14 days: wire it in (who should reach it, when) or retire it (--predictions has 0 catches) works — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T6902`
- [x] T-6907: Outcome census: verb adopt is never used in 14 days: wire it in (who should reach it, when) or retire it works — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T6907`
- [x] T-7252: Outcome census: verb agents is never used in 14 days: wire it in (who should reach it, when) or retire it works — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7252`
- [x] T-7255: Outcome census: verb ahead is never used in 14 days: wire it in (who should reach it, when) or retire it works — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7255`
- [x] T-7625: Outcome census: verb approve-reads is never used in 14 days: wire it in (who should reach it, when) or retire it works — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7625`
- [x] T-7629: Outcome census: verb ask is never used in 14 days: wire it in (who should reach it, when) or retire it works — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7629`
- [x] T-7946: Outcome census: verb at is never used in 14 days: wire it in (who should reach it, when) or retire it works — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7946`
- [x] T-7950: Outcome census: verb autonomy is never used in 14 days: wire it in (who should reach it, when) or retire it works — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7950`
## Non-goals
## Approach (options → choice → why)
1. use what exists: wire each verb into the caller that already runs on the default path, naming the audience and trigger in the plan; fails if: the default path never reaches the new caller, so the census still reads 0 in 14 days. 2. do less: retire each verb and delete its code, docs and listing; likely outcome: the census clears, but any external script that calls the verb breaks. 3. new entry point: add a dedicated command for a named audience; likely outcome: adds surface nobody asked for and the census stays at 0. Choice 2 (65%): retiring is cheaper and reversible through git, and the brief allows either path, so retire unless a verb has a named caller.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cli.py, plugin/tests/test_gate_ledger.py, CHANGELOG.md, plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py.
## Execution prompt
## Steps
1. [x] T-6902: Outcome census: verb outcomes is used, never effective in 14 days: wire it in (who should reach it, when) or retire it (--predictions has 0 catches)
2. [x] T-6907: Outcome census: verb adopt is never used in 14 days: wire it in (who should reach it, when) or retire it
3. [x] T-7252: Outcome census: verb agents is never used in 14 days: wire it in (who should reach it, when) or retire it
4. [x] T-7255: Outcome census: verb ahead is never used in 14 days: wire it in (who should reach it, when) or retire it
5. [x] T-7625: Outcome census: verb approve-reads is never used in 14 days: wire it in (who should reach it, when) or retire it
6. [x] T-7629: Outcome census: verb ask is never used in 14 days: wire it in (who should reach it, when) or retire it
7. [x] T-7946: Outcome census: verb at is never used in 14 days: wire it in (who should reach it, when) or retire it
8. [x] T-7950: Outcome census: verb autonomy is never used in 14 days: wire it in (who should reach it, when) or retire it
## Resume here
<!-- auto -->
- 2026-11-30T10:24:51Z steps 8/8 done
- git: foreman/T-8342; 3 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/outcomes.py, plugin/tests/test_lanepilot_trigger.py
- touched since last checkpoint: plugin/lib/sampo/cli.py, plugin/lib/sampo/outcomes.py, plugin/tests/test_lanepilot_trigger.py
## Docs impact
docs/map/ops-5.md: REACHED names each verb's reacher and emitter file; never-used stays a frequency; the hook path is not run in tests (T-8738)
## Verification evidence
- (ac 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T6902 2>&1 | grep -v "^ File" | head -30` → ✗ exit 1 · Ran 1 test in 0.025s / FAILED (errors=1) [ran] [tree d61719b1124e] [world c30dcdb9a4] (2026-11-30T08:40:47Z)
- (step 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T6902` → exit 0 · Ran 1 tests in 20.3s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.4 s; waited 19 s of 20 s wall for a slot (92%), 19 s summed over jobs) / OK [ran] [tree 022d8a83de84] [world c30dcdb9a4] (2026-11-30T08:43:49Z)
- (step 2) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T6907` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.4 s) / OK [ran] [tree 022d8a83de84] [world c30dcdb9a4] (2026-11-30T08:43:52Z)
- (step 3) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7252` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.4 s) / OK [ran] [tree 022d8a83de84] [world c30dcdb9a4] (2026-11-30T08:43:55Z)
- (step 4) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7255` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.4 s) / OK [ran] [tree 022d8a83de84] [world c30dcdb9a4] (2026-11-30T08:43:58Z)
- (step 5) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7625` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.4 s) / OK [ran] [tree 022d8a83de84] [world c30dcdb9a4] (2026-11-30T08:44:01Z)
- (step 6) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7629` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.4 s) / OK [ran] [tree 022d8a83de84] [world c30dcdb9a4] (2026-11-30T08:44:03Z)
- (step 7) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7946` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.4 s) / OK [ran] [tree 022d8a83de84] [world c30dcdb9a4] (2026-11-30T08:44:06Z)
- (step 8) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7950` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.4 s) / OK [ran] [tree 022d8a83de84] [world c30dcdb9a4] (2026-11-30T08:44:09Z)
- (ac 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T6902` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.3 s) / OK [ran] [tree 022d8a83de84] [world c30dcdb9a4] (2026-11-30T08:44:21Z)
- (ac 2) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T6907` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.3 s) / OK [ran] [tree 022d8a83de84] [world c30dcdb9a4] (2026-11-30T08:44:24Z)
- (ac 3) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7252` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.4 s) / OK [ran] [tree 022d8a83de84] [world c30dcdb9a4] (2026-11-30T08:44:27Z)
- (ac 4) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7255` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.4 s) / OK [ran] [tree 022d8a83de84] [world c30dcdb9a4] (2026-11-30T08:44:29Z)
- (ac 5) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7625` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.3 s) / OK [ran] [tree 022d8a83de84] [world c30dcdb9a4] (2026-11-30T08:44:32Z)
- (ac 6) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7629` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.4 s) / OK [ran] [tree 022d8a83de84] [world c30dcdb9a4] (2026-11-30T08:44:35Z)
- (ac 7) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7946` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.3 s) / OK [ran] [tree 022d8a83de84] [world c30dcdb9a4] (2026-11-30T08:44:37Z)
- (ac 8) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7950` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.4 s) / OK [ran] [tree 022d8a83de84] [world c30dcdb9a4] (2026-11-30T08:44:40Z)
- (audit adversary) `sampo:fm-reviewer ab54de28ed91e97cf` → approve with nits, 0 findings [tree 022d8a83de84] (2026-11-30T08:50:22Z)
- (audit edge) `sampo:fm-reviewer ab54de28ed91e97cf` → approve with nits, 0 findings [tree 022d8a83de84] (2026-11-30T08:50:22Z)
- (audit intent) `the reviewer's report` → clean [tree 0e2571e1a2d0] (2026-11-30T08:52:59Z)
- (audit adversary) `the reviewer's report` → clean [tree 0e2571e1a2d0] (2026-11-30T08:52:59Z)
- (audit edge) `the reviewer's report` → clean [tree 0e2571e1a2d0] (2026-11-30T08:53:00Z)
- (ac 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T6902` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.3 s) / OK [ran] [tree 0e2571e1a2d0] [world c30dcdb9a4] (2026-11-30T08:53:43Z)
- (ac 2) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T6907` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.4 s) / OK [ran] [tree 0e2571e1a2d0] [world c30dcdb9a4] (2026-11-30T08:53:43Z)
- (ac 3) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7252` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.4 s) / OK [ran] [tree 0e2571e1a2d0] [world c30dcdb9a4] (2026-11-30T08:53:43Z)
- (ac 4) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7255` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.4 s) / OK [ran] [tree 0e2571e1a2d0] [world c30dcdb9a4] (2026-11-30T08:53:43Z)
- (ac 5) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7625` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.4 s) / OK [ran] [tree 0e2571e1a2d0] [world c30dcdb9a4] (2026-11-30T08:53:43Z)
- (ac 6) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7629` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.4 s) / OK [ran] [tree 0e2571e1a2d0] [world c30dcdb9a4] (2026-11-30T08:53:43Z)
- (ac 7) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7946` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.4 s) / OK [ran] [tree 0e2571e1a2d0] [world c30dcdb9a4] (2026-11-30T08:53:43Z)
- (ac 8) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7950` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.4 s) / OK [ran] [tree 0e2571e1a2d0] [world c30dcdb9a4] (2026-11-30T08:53:43Z)
- (audit intent) `test_lanepilot_trigger 109 OK; test_outcomes + test_census_night 91 OK; fm-reviewer pass: 1 MEDIUM captured as T-8738, 2 LOW fixed` → MEDIUM REACHED tests check text not the live call (captured T-8738); LOW reach rendered and agents wording fixed [tree 0e2571e1a2d0] (2026-11-30T08:53:43Z)
- (audit adversary) `test_lanepilot_trigger 109 OK; test_outcomes + test_census_night 91 OK; fm-reviewer pass: 1 MEDIUM captured as T-8738, 2 LOW fixed` → no findings; five destructive sinks go through core.kill_group [tree 0e2571e1a2d0] (2026-11-30T08:53:43Z)
- (audit edge) `test_lanepilot_trigger 109 OK; test_outcomes + test_census_night 91 OK; fm-reviewer pass: 1 MEDIUM captured as T-8738, 2 LOW fixed` → no findings; one dict lookup per item; cli.py change is refusal text only [tree 0e2571e1a2d0] (2026-11-30T08:53:43Z)
- (ac 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T6902` → exit 0 · Ran 1 tests in 22.2s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.4 s; waited 20 s of 22 s wall for a slot (91%), 20 s summed over jobs) / OK [ran] [tree 18b1f025f40232867097fe47b630702b9075ccdb] [world c30dcdb9a4] (2026-11-30T09:02:15Z)
- (ac 2) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T6907` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.4 s) / OK [ran] [tree 18b1f025f40232867097fe47b630702b9075ccdb] [world c30dcdb9a4] (2026-11-30T09:02:15Z)
- (ac 3) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7252` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.3 s) / OK [ran] [tree 18b1f025f40232867097fe47b630702b9075ccdb] [world c30dcdb9a4] (2026-11-30T09:02:15Z)
- (ac 4) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7255` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.4 s) / OK [ran] [tree 18b1f025f40232867097fe47b630702b9075ccdb] [world c30dcdb9a4] (2026-11-30T09:02:15Z)
- (ac 5) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7625` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.4 s) / OK [ran] [tree 18b1f025f40232867097fe47b630702b9075ccdb] [world c30dcdb9a4] (2026-11-30T09:02:15Z)
- (ac 6) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7629` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.4 s) / OK [ran] [tree 18b1f025f40232867097fe47b630702b9075ccdb] [world c30dcdb9a4] (2026-11-30T09:02:15Z)
- (ac 7) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7946` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.4 s) / OK [ran] [tree 18b1f025f40232867097fe47b630702b9075ccdb] [world c30dcdb9a4] (2026-11-30T09:02:15Z)
- (ac 8) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7950` → exit 0 · Ran 1 tests in 8.5s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.4 s; waited 6 s of 8 s wall for a slot (76%), 6 s summed over jobs) / OK [ran] [tree 18b1f025f40232867097fe47b630702b9075ccdb] [world c30dcdb9a4] (2026-11-30T09:02:15Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 18b1f025f402] (2026-11-30T09:04:29Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 18b1f025f402] (2026-11-30T09:04:30Z)
- (step 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T6902` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.4 s) / OK [ran] [tree bccd4cad7ce1] [world c30dcdb9a4] (2026-11-30T10:29:30Z)
- (step 2) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T6907` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.4 s) / OK [ran] [tree bccd4cad7ce1] [world c30dcdb9a4] (2026-11-30T10:29:33Z)
- (step 3) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7252` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.4 s) / OK [ran] [tree bccd4cad7ce1] [world c30dcdb9a4] (2026-11-30T10:29:35Z)
- (step 4) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7255` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.4 s) / OK [ran] [tree bccd4cad7ce1] [world c30dcdb9a4] (2026-11-30T10:29:38Z)
- (step 5) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7625` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.4 s) / OK [ran] [tree bccd4cad7ce1] [world c30dcdb9a4] (2026-11-30T10:29:41Z)
- (step 6) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7629` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.4 s) / OK [ran] [tree bccd4cad7ce1] [world c30dcdb9a4] (2026-11-30T10:29:43Z)
- (step 7) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7946` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.4 s) / OK [ran] [tree bccd4cad7ce1] [world c30dcdb9a4] (2026-11-30T10:29:46Z)
- (step 8) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7950` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.4 s) / OK [ran] [tree bccd4cad7ce1] [world c30dcdb9a4] (2026-11-30T10:29:49Z)
- (step 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T6902` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.4 s) / OK [ran] [tree 7f44a0714ceb] [world c30dcdb9a4] (2026-11-30T10:32:59Z)
- (step 2) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T6907` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.4 s) / OK [ran] [tree 7f44a0714ceb] [world c30dcdb9a4] (2026-11-30T10:33:02Z)
- (step 3) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7252` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.3 s) / OK [ran] [tree 7f44a0714ceb] [world c30dcdb9a4] (2026-11-30T10:33:05Z)
- (step 4) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7255` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.4 s) / OK [ran] [tree 7f44a0714ceb] [world c30dcdb9a4] (2026-11-30T10:33:07Z)
- (step 5) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7625` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.4 s) / OK [ran] [tree 7f44a0714ceb] [world c30dcdb9a4] (2026-11-30T10:33:10Z)
- (step 6) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7629` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.4 s) / OK [ran] [tree 7f44a0714ceb] [world c30dcdb9a4] (2026-11-30T10:33:13Z)
- (step 7) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7946` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.4 s) / OK [ran] [tree 7f44a0714ceb] [world c30dcdb9a4] (2026-11-30T10:33:16Z)
- (step 8) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7950` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.4 s) / OK [ran] [tree 7f44a0714ceb] [world c30dcdb9a4] (2026-11-30T10:33:19Z)
- (audit intent) `sampo:fm-reviewer round 1 (changes needed), fixed, re-verified by unittest` → Round 1 changes needed (2 MEDIUM, 2 LOW). Fixed: census_captures excuses only the never-used flag (a used, never effective reached verb is still captured, asserted); the reached() check now runs the real census() path and asserts its reach note; doc ops-5 names the real emitter files and states the hook path is not run (T-8738). Accepted gap: the emitter probes do not drive the Stop hook (hooks.py ahead.spawn_detached); the census flag stays a frequency by decision (sampo decide, confidence 70). test_lanepilot_trigger 109 OK after the fixes. [tree 7f44a0714ceb] (2026-11-30T10:33:29Z)
- (audit adversary) `sampo:fm-reviewer round 1` → No verified finding. Destructive sinks cleared; the new class mocks subprocess.Popen; vacuous_hint quotes with shlex.quote. [tree 7f44a0714ceb] (2026-11-30T10:33:30Z)
- (audit edge) `sampo:fm-reviewer round 1` → No verified finding; the change is a static dict, a string and a filter. The exclusion now matches only the never-used flag. [tree 7f44a0714ceb] (2026-11-30T10:33:30Z)
- (audit edge) `sampo:fm-reviewer round 1 (intent: changes needed, fixed; adversary, edge: no finding); eight emitter probes run per criterion (test_lanepilot_trigger -k T6902..T7950); full test_lanepilot_trigger 109 OK; test_lanes and test_guard failures verified identical on HEAD` → census_captures excuses only the never-used flag; a used, never effective reached verb is still captured (asserted) [tree 7f44a0714ceb] (2026-11-30T10:34:02Z)
- (ac 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T6902` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.5 s) / OK [ran] [tree 7f44a0714ceb16ee717e8c28b2dd5d9d42a35588] [world c30dcdb9a4] (2026-11-30T10:53:41Z)
- (ac 2) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T6907` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.5 s) / OK [ran] [tree 7f44a0714ceb16ee717e8c28b2dd5d9d42a35588] [world c30dcdb9a4] (2026-11-30T10:53:41Z)
- (ac 3) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7252` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.5 s) / OK [ran] [tree 7f44a0714ceb16ee717e8c28b2dd5d9d42a35588] [world c30dcdb9a4] (2026-11-30T10:53:41Z)
- (ac 4) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7255` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.5 s) / OK [ran] [tree 7f44a0714ceb16ee717e8c28b2dd5d9d42a35588] [world c30dcdb9a4] (2026-11-30T10:53:41Z)
- (ac 5) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7625` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.5 s) / OK [ran] [tree 7f44a0714ceb16ee717e8c28b2dd5d9d42a35588] [world c30dcdb9a4] (2026-11-30T10:53:41Z)
- (ac 6) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7629` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.5 s) / OK [ran] [tree 7f44a0714ceb16ee717e8c28b2dd5d9d42a35588] [world c30dcdb9a4] (2026-11-30T10:53:41Z)
- (ac 7) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7946` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.5 s) / OK [ran] [tree 7f44a0714ceb16ee717e8c28b2dd5d9d42a35588] [world c30dcdb9a4] (2026-11-30T10:53:41Z)
- (ac 8) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7950` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: OutcomeCensusReached 0s; cpu 1.5 s) / OK [ran] [tree 7f44a0714ceb16ee717e8c28b2dd5d9d42a35588] [world c30dcdb9a4] (2026-11-30T10:53:41Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 7f44a0714ceb] (2026-11-30T10:55:51Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 7f44a0714ceb] (2026-11-30T10:55:51Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree c5f95b95f736] (2026-11-30T10:58:06Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree c5f95b95f736] (2026-11-30T10:58:06Z)
- (audit intent) `fm audit run (findings deferred to T-8792)` → ok [tree c5f95b95f736] (2026-11-30T10:58:07Z)
## Log
- 2026-11-29T23:26:20Z created
- 2026-11-30T08:36:21Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T08:37:10Z planning pass: scope plugin/lib/sampo/outcomes.py, plugin/tests/test_outcomes.py, plugin/tests/test_outcome_probes.py
- 2026-11-30T08:37:13Z lane: ~/.claude/foreman.lanes/T-8342 on foreman/T-8342
- 2026-11-30T08:37:15Z focused
- 2026-11-30T08:37:15Z predicted from its closes: 23 min, 1 attempt(s)
- 2026-11-30T08:37:27Z focused
- 2026-11-30T08:40:24Z set scope=['plugin/lib/sampo/outcomes.py', 'plugin/tests/test_outcomes.py', 'plugin/tests/test_outcome_probes.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_lanepilot_trigger.py', 'plugin/lib/sampo/mcp.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/fmguard.py', 'plugin/lib/sampo/drill.py', 'plugin/lib/sampo/core.py', 'plugin/skills/intake/references/procedure.md', 'docs/map/ops-1.md']
- 2026-11-30T08:40:25Z scope widened: the census's reached verbs are checked against their named callers (outcomes.REACHED); the test for each verb lives in test_lanepilot_trigger.py as the brief's verify commands require; sampo at gets a --vacuous hint in cli.py (wired, not retired)
- 2026-11-30T08:43:18Z set scope=['plugin/lib/sampo/outcomes.py', 'plugin/tests/test_outcomes.py', 'plugin/tests/test_outcome_probes.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_lanepilot_trigger.py', 'plugin/lib/sampo/mcp.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/fmguard.py', 'plugin/lib/sampo/drill.py', 'plugin/lib/sampo/core.py', 'plugin/skills/intake/references/procedure.md', 'docs/map/ops-1.md', 'docs/map/ops-5.md']
- 2026-11-30T08:43:19Z scope widened: docs/map/ops-5.md gets the census paragraph (docs impact)
- 2026-11-30T08:54:02Z done
- 2026-11-30T08:54:15Z committed e6942ea0e8 (5 files)
- 2026-11-30T09:01:24Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T10:01:39Z andon: resolved; ANDON.md (git-ignored) question answered by decision above; reacher probes replace the static pointer check; sampo at hint now shell-quoted (edge LOW)
- 2026-11-30T10:33:55Z scope: CHANGELOG.md gets the one changelog line the close writes (sampo task finish --changelog)
- 2026-11-30T10:34:26Z done
- 2026-11-30T10:34:35Z committed 8cef94c057 (4 files)
- 2026-11-30T10:53:19Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T11:30:59Z merged foreman/T-8342 in merge train
- 2026-11-30T11:31:03Z lane removed: ~/.claude/foreman.lanes/T-8342
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8341 [FEATURE M, planned, 8 steps] Batch: Outcome census: verb conductor is never…; Outcome census: verb misses is used, ne…; Outcome census: night census…
- T-8345 [FEATURE M, planned, 8 steps] Batch: Outcome census: skill capture is never …; Outcome census: skill coverage is used,…; Outcome census: skill debug-…
- T-8344 [FEATURE M, planned, 8 steps] Batch: Outcome census: playbook build/INDEX is…; Outcome census: playbook build/cpp-buil…; Outcome census: playbook bui…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_outcomes.py
## Lessons
- A verb no Bash call names can still be reached by a hook, night job or guard text; the census must check named callers, not only Bash use
- A reach claim is proven by running each emitter and reading its needle out, not by grepping a static exemption table; a suppression must match only the flag it was decided for
## Files touched
- plugin/tests/test_lanepilot_trigger.py
- plugin/lib/sampo/outcomes.py
- plugin/lib/sampo/cli.py
- docs/map/ops-5.md
- CHANGELOG.md
