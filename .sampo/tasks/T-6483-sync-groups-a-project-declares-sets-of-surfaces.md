---
id: T-6483
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/sync.py, plugin/tests/test_sync.py, plugin/lib/sampo/docs.py, plugin/lib/sampo/readme.py]
depends_on: []
source: user
created: 2026-11-25T18:12:52Z
updated: 2026-12-03T05:41:04Z
asked: verbatim
builder: 2026-12-03T05:37:34Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
plan_verify: [python3 -m unittest discover -s plugin/tests -p test_sync.py]
---
# Sync groups: a project declares sets of surfaces that must agree (website, docs, README,…
## Raw request
> FEATURE: sync groups: a project declares sets of surfaces that must agree (website, docs, README, CHANGELOG, CLI help, MASTER map), each with its anchors (a verb list, version, feature claims, counts); a lane that changes one member without the others is held at review and its brief gets the sibling edits as steps, with a cheap checker (extract the claims, compare) run at land; works for any repo via a config file
## Interpretation
Reading 1 (chosen): a repo config file (.sampo/sync-groups.json) declares groups of surface files with anchors (regex-with-capture, a json key, a count of matches, or a verb list from a command's output); a new sampo/syncgroups.py extracts each anchor per member and compares across members; the lane review hold (lanes._review_hold) holds a lane that touches one member and not its siblings or leaves anchors disagreeing, and the brief gets the sibling files as steps. Reading 2 (ruled out): extend the Sampo-only README/site claim tests (test_readme_claims, test_site_claims) because they are table-driven for Sampo's own docs and cannot work for any repo via a config.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a group in .sampo/sync-groups.json whose members' anchors (regex capture, json key, match count) disagree is reported as a finding naming the group, anchor and members, and agreeing members give none; a repo with no config gives none — verify with `python3 plugin/tests/run.py test_syncgroups -k SyncGroupCheck`
- [ ] a lane that changed one member of a group and none of its siblings is held at review with a REVIEW_HELD cause naming the siblings, and a lane that changed all members with agreeing anchors is not held — verify with `python3 plugin/tests/run.py test_syncgroups -k SyncGroupHold`
- [ ] the brief of a lane touching a group member lists each sibling file as a step to edit, and sampo docs --sync prints the findings for any repo — verify with `python3 plugin/tests/run.py test_syncgroups -k SyncGroupBrief`
## Non-goals
## Approach (options → choice → why)
Option 1: one new module syncgroups.py (load config, extract anchors, check(root, changed_files) -> findings, sibling_steps) plus a small hook in lanes._review_hold and the brief step builder; likely outcome: small, testable without git lanes except the hold test. Option 2: use-what-exists: docs.claims/check_docs already compare doc claims to code for the task's own docs; likely outcome: only checks CLI flags and paths, no cross-surface agreement, no config, no lane hold, so it covers a fraction. Option 3: do-less: only the checker verb (sampo docs --sync) with no lane hold or brief steps; fails if the request's core (a lane changing one member without the others is held, brief gets sibling steps) is not met. Option 4: a generic claims DSL with a parser for prose claims; fails if it needs a model or grows past M, and the user asked for a cheap extract-and-compare. Choice 1 (75%): config-driven extractors with a cheap compare, hooked at the existing review hold and the brief, no new gate machinery.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write plugin/tests/test_syncgroups.py first with SyncGroupCheck, SyncGroupHold and SyncGroupBrief on a temp git repo fixture (README, CHANGELOG, a docs page) and see all three red  <- CURRENT
2. [ ] Add plugin/lib/sampo/syncgroups.py: load(root) reading .sampo/sync-groups.json (groups: name, members, anchors of kind regex/json/count/verbs), extract(root, member, anchor), check(root, changed=None) -> findings, and siblings(root, files) -> sibling steps; failing closed on a broken config as one finding, never raising
3. [ ] Wire the hold into lanes._review_hold (after the reviewed check, using lane_files for the lane's changed paths, returning REVIEW_HELD plus the sync cause) and the sibling steps into the lane brief step builder; add a --sync flag to docs.cmd_docs in cli.py
4. [ ] Run the three test classes green plus test_lanes and test_docs for regressions, then add a README line and a docs mention of the config format
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_syncgroups -k SyncGroupCheck` → ✗ exit 1 · run.py: no test matches test_syncgroups with -k SyncGroupCheck [ran] [world c30dcdb9a4] (2026-12-03T05:36:44Z)
- (ac 2) `python3 plugin/tests/run.py test_syncgroups -k SyncGroupHold` → ✗ exit 1 · run.py: no test matches test_syncgroups with -k SyncGroupHold [ran] [world c30dcdb9a4] (2026-12-03T05:36:44Z)
- (ac 3) `python3 plugin/tests/run.py test_syncgroups -k SyncGroupBrief` → ✗ exit 1 · run.py: no test matches test_syncgroups with -k SyncGroupBrief [ran] [world c30dcdb9a4] (2026-12-03T05:36:44Z)
## Log
- 2026-11-25T18:12:52Z created
- 2026-12-03T05:37:34Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6483.builder.md
- 2026-12-03T05:41:04Z planning pass: scope plugin/lib/sampo/sync.py, plugin/tests/test_sync.py, plugin/lib/sampo/docs.py, plugin/lib/sampo/readme.py
## Follow-ups captured
