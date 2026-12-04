---
id: T-10346
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-12-03T12:45:45Z
updated: 2026-12-03T19:02:59Z
asked: verbatim
---
# Understanding Smith's general utility (concern K-42802D)
## Raw request
> Understanding Smith's general utility (concern K-42802D)
## Interpretation
Reading 1 (chosen): the user asked how Smith (sampo smith, the task loop the harness runs on any model) works with any project and task, then asked what about all of the features, like the multi-machine and organization stuff, and everything. So prove Smith is generally useful: every Sampo hook-driven feature (fleet claims across machines, drift, guard, concerns) either works in a Smith run on a fixture repo or is named as a gap with a reason and a task id, checked by a test so a new feature cannot land unmapped. Reading 2 (ruled out): build the organization features (orgs, RBAC, quotas, audit) here, because T-6501 already owns that feature map and its gap tasks, and this task is the Smith side only: it cites T-6501 for org rows and does not duplicate them.
## Assumptions (confidence)
## Acceptance criteria
- [ ] plugin/tests/test_smith_general.py class SmithGeneral test HookEventMatrix: every event key in plugin/hooks/hooks.json is either dispatched by plugin/lib/sampo/smith.py (a self.hook call with that event name) or listed in a GAPS table with a one-line reason and an existing task id in the project state tasks folder; no event is in neither, and no dispatched event is listed as a gap — verify with `python3 plugin/tests/run.py test_smith_general -k HookEventMatrix`
- [ ] a whole Smith run (CodeCase, fake model) with FOREMAN_CLAIMS_REMOTE set to a file:// bare remote takes the task's fleet claim at task new --focus (a ref under refs/sampo exists on the remote), releases it when the task closes, and while another machine holds the claim Smith's guard refuses the edit step naming the holder machine — verify with `python3 plugin/tests/run.py test_smith_general -k FleetRun`
- [ ] the same Smith run with FOREMAN_CLAIMS_REMOTE unset, and with the project marked sensitive, makes no ref on the remote and no claim note (fleet stays opt-in and off for a sensitive project in Smith too) — verify with `python3 plugin/tests/run.py test_smith_general -k FleetOff`
- [ ] every task-state and fleet verb a Smith run depends on (task, focus, check, claim, fleet, drift) appears in a VERBS table with a Smith route (run action through the guard) or a reason, and each listed verb exists in the sampo parser; a verb added to the table that does not exist fails — verify with `python3 plugin/tests/run.py test_smith_general -k VerbRoutes`
## Non-goals
## Approach (options → choice → why)
Option 1: a test module plugin/tests/test_smith_general.py with a hook-event matrix (every event in plugin/hooks/hooks.json is dispatched by plugin/lib/sampo/smith.py or listed with a reason and task id), plus one end to end Smith run under the fleet env on a file:// bare remote using the existing CodeCase fake-model harness, fixing whatever the run shows red. likely outcome: a checked matrix and a proven multi-machine path; one or two real gaps found and fixed or filed. Option 2: use-what-exists: extend test_plugin_parity.py and test_fleet_focus.py with Smith cases instead of a new module. likely outcome: fewer files but the Smith matrix is scattered and the fixture run lives in the wrong harness (SampoTestCase has no fake model server). Option 3: do-less: only answer the question in prose. fails if: the user asked about all of the features and multi-machine; prose goes stale at the next feature and proves nothing. Option 4: wire every missing hook event (SessionStart, UserPromptSubmit, Stop) into Smith now. fails if: that is a separate larger change touching the run loop on every task, with a cost multiplied by every Smith step; the matrix should first say which events matter. Choice 1 (75%): checkable, cheap, uses the proven fake-model harness, and every gap becomes a named row.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test first: write plugin/tests/test_smith_general.py (SmithGeneral: HookEventMatrix, FleetRun, FleetOff, VerbRoutes) using CodeCase from test_code and the bare-remote setup from test_fleet_focus; run it red (the GAPS table and the run assertions start empty or failing)  <- CURRENT
2. [ ] Run the Smith fleet run by hand once and read the raw output: does the claim get taken under Smith's env (no CLAUDE_CODE_SESSION_ID, payload session fm-code-T-N), does the cached entry keep the session, does release happen at close; fix each real defect in plugin/lib/sampo/smith.py or fleet.py, test first, and fill the GAPS table (SessionStart, UserPromptSubmit, Stop and the rest) with reasons; file each real gap with sampo capture --source discovered and put its id in the table; cite T-6501 for the organization rows
3. [ ] Run test_smith_general green, then test_fleet_focus, test_plugin_parity and test_claims_remote to prove nothing else moved; add a CHANGELOG line under Unreleased; sampo task finish with the audit and the gap ids as follow-ups
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_smith_general -k HookEventMatrix` → ✗ exit 1 · run.py: no test matches test_smith_general with -k HookEventMatrix [ran] [world c30dcdb9a4] (2026-12-03T19:02:59Z)
- (ac 2) `python3 plugin/tests/run.py test_smith_general -k FleetRun` → ✗ exit 1 · run.py: no test matches test_smith_general with -k FleetRun [ran] [world c30dcdb9a4] (2026-12-03T19:02:59Z)
- (ac 3) `python3 plugin/tests/run.py test_smith_general -k FleetOff` → ✗ exit 1 · run.py: no test matches test_smith_general with -k FleetOff [ran] [world c30dcdb9a4] (2026-12-03T19:02:59Z)
- (ac 4) `python3 plugin/tests/run.py test_smith_general -k VerbRoutes` → ✗ exit 1 · run.py: no test matches test_smith_general with -k VerbRoutes [ran] [world c30dcdb9a4] (2026-12-03T19:02:59Z)
## Log
- 2026-12-03T12:45:45Z created
## Follow-ups captured
