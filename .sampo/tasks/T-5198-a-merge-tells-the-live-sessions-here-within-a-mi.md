---
id: T-5198
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/train.py, plugin/lib/sampo/reach.py, plugin/tests/test_reach_land.py]
depends_on: [T-5197, T-5004, T-5007, T-5194]
source: user
created: 2026-11-19T06:11:46Z
updated: 2026-11-26T01:51:10Z
parent: T-4311
big_key: c2
big_sig: 3a4b91c9
harness_plan: big
batched_in: T-6773
---
# A merge tells the live sessions here within a minute
## Raw request
> Child c2 of T-4311 (Other machines within a minute): A merge tells the live sessions here within a minute
## Interpretation
T-4311's Design, the interfaces this child touches:
- note: existing, done: hooks run per event from the plugin root, read in place (plugin/hooks/hook:20-22; a directory marketplace, plugin/lib/sampo/doctor.py:2246-2251), so plugin/lib and hook script changes are live at the next call after the train fast-forward (plugin/lib/sampo/train.py:1359 _fast_forward, called once at train.py:1282 inside train._run, which the land and the single-lane merge at plugin/lib/sampo/lanes.py:3381 both reach)
- note: existing, done: T-3851 new skills told to live sessions over the bus (train.py:1947 announce_skills, called only by the land and after the closes at train.py:2243-2247); T-3852 the live page server re-execs on new code within 30 s (plugin/lib/sampo/live.py:941-1006, _code_id); T-4239 the ship_done ledger event (train.py:1536 _ship_end)
- note: companions: c1 adds plugin/lib/fmreach.py (test_rename_aliases wants an old-path shim per module), one MASTER.md bullet (test_docs wants one per module) and a docs/map entry; T-3516 (parked, triaged REWORK) rewrites every MASTER.md bullet on the trunk it lands on, so c1 does not wait on it
- note: reach.code_id is the rule that live._code_id (live.py:944) and train._code_id (train.py:2478) already hold; c1 adds it once for the monitor and leaves those two alone
- interface: reach.needs(root, a, b) -> {"now": [paths], "reload": [paths], "restart": [paths], "read": [paths]} in plugin/lib/sampo/reach.py: what a running session must do for the change between commits a and b; one path-pattern table kept as data in the module
## Assumptions (confidence)
## Acceptance criteria
- [ ] a fixture train merging a hooks.json and a rules change sends one bus note to all naming /reload-plugins and the rules file to Read before its first close runs, a merge of plugin/lib alone sends none, a train in a repo that is not the Sampo checkout the plugin runs from or onto an integration branch sends none, and each train that moved the live branch writes reach_sessions with the seconds since its merge — verify with `python3 plugin/tests/run.py test_reach_land`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing test over a fixture land whose stand-in close records when it ran  <- CURRENT
2. [ ] reach.tell and reach.after_merge in reach.py; one guarded call in train._run right after the fast-forward (merged_at from T-5004), and announce_skills moved from the land loop into after_merge
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:11:46Z created
- 2026-11-19T06:19:08Z set depends_on=['T-5197', 'T-5004', 'T-5007', 'T-5194']
- 2026-11-26T01:51:10Z batched into T-6773
## Follow-ups captured
