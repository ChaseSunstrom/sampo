---
id: T-6501
type: RESEARCH
tier: M
status: active
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-25T19:04:42Z
updated: 2026-12-04T01:04:27Z
asked: verbatim
builder: 2026-12-04T00:45:50Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_6d4234eb-e87-123
lane_branch: worktree-wf_6d4234eb-e87-123
base: 52d370569bfbd8255ba6fb6153b03fd5a2ef6b4e
base_tree: 241c7cf1b43de099d5a28e5842588c15fa7dbaed
predict_minutes: 9
predict_attempts: 1
plan0_at: 2026-12-04T01:01:28Z
plan0_scope: []
base_note: Calibration: this plan states Choice 80% where RESEARCH M closes (48) held on the first finish 100% of the time: 20 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
lane_started: 2026-12-04T01:01:47Z
---
# Orchestration and organization features from coder.com (workspaces, templates, Tasks for…
## Raw request
> RESEARCH: orchestration and organization features from coder.com (workspaces, templates, Tasks for AI agents, prebuilds, agent boundaries, orgs/RBAC/quotas, audit) and peers; map each to Sampo's runner/lanes, capture the gaps as tasks
## Interpretation
Reading 1 (chosen): the user asked what about all of the features, like multi machine and organization stuff. Deliver one grounded feature map, research/coder-feature-map.md, covering every orchestration and organization feature of Coder-style platforms and peers (workspaces, templates, Tasks for AI agents, prebuilds, agent boundaries and egress, orgs, RBAC, quotas, audit, multi-machine and remote runners, fleet claims, shared lessons and identity, spend budgets, devcontainers, MCP): one row per feature with a status of built, partial or gap, a path in this repo that proves a built or partial row, and for each gap the id of a task that exists in the queue (captured with sampo capture --source discovered, or an existing task; T-6502 already covers prebuilds). Reading 2 (ruled out): build every feature here; that is many L tasks across unrelated subsystems and this task is RESEARCH tier M, whose own request says capture the gaps as tasks. The map plus gap tasks is the deliverable; each gap becomes its own task, planned later.
## Assumptions (confidence)
## Acceptance criteria
- [ ] research/coder-feature-map.md has one table row per feature for at least these 14 areas: workspaces, templates, Tasks for AI agents, prebuilds, agent boundaries and egress, organizations, RBAC, quotas, audit logs, multi-machine claims, remote runners, spend budgets, devcontainers, MCP; each row names a status (built, partial, gap or unverified), every built or partial row names a file path that exists in the repo, and every gap row names a task id that exists in the state tasks folder — verify with `python3 plugin/tests/run.py test_coder_feature_map`
## Non-goals
## Approach (options → choice → why)
Option 1: write the map by hand from a grep of the repo (sandbox.py net allow, fleet.py claims, claims.py, profile.py machines identity, cost.py/budget.py spend, lanes and runner) plus the recon already logged on the task (4 grounded gaps: prebuild pool, egress allowlist, dollar spend budgets, remote runners; unverified: audit logs, templates, devcontainers, MCP, peers); a test parses the doc. likely outcome: a checked, linked map; some rows stay marked unverified. Option 2: use-what-exists: sampo research ask for the web side, then sampo capture for each gap, and a test using the existing test helpers to check rows, evidence paths and gap task ids. likely outcome: same result with cited claims. Option 3: do-less: close with the 4 recon gaps only. fails if: the user asked for all the features and multi machine and organization; the map would leave orgs, RBAC, quotas, audit and fleet unanswered. Option 4: build a new feature-map CLI verb. fails if: a one-off document gets a verb nobody reuses, and costs more than the doc. Choice 2 (80%): cited, checkable, cheap, and every gap becomes a queued task.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Test-first: plugin/tests/test_coder_feature_map.py (class CoderFeatureMap) parses research/coder-feature-map.md: the 14 areas present, each status valid, built and partial rows cite a path that exists in the repo, gap rows cite a T-N that has a task file in the project state tasks folder; red now because the file is missing
2. [ ] Ground each area: grep the repo for the existing mechanism (sandbox net allow, fleet.py and claims.py, profile machines identity, cost.py and budget.py, lanes, runner, audit ledger, plugins for MCP), run sampo recall and sampo research ask for the web side of Coder and peers, and mark a claim unverified when no source is found  <- CURRENT
3. [ ] Write research/coder-feature-map.md: the table, a one-paragraph read on multi machine and organization (what fleet claims, machine identity and shared lessons do today and what remote runners, orgs, RBAC and quotas would add), and the ranked gap list
4. [ ] File each gap as its own task with sampo capture --source discovered (skip prebuilds: T-6502 exists); put each id in its row; run the test green; sampo task finish with the audit and the gap ids as follow-ups
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_coder_feature_map` → ✗ exit 1 · run.py: no test matches test_coder_feature_map [ran] [world c30dcdb9a4] (2026-12-03T19:01:24Z)
- (ac 1) `python3 plugin/tests/run.py test_coder_feature_map` → ✗ exit 1 · run.py: no test matches test_coder_feature_map [ran] [world c30dcdb9a4] (2026-12-04T00:45:26Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_coder_feature_map` → ✗ exit 1 · Ran 6 tests in 8.6s (1 jobs, 16 at a time; slowest: CoderFeatureMap 0s; cpu 5.9 s) / FAILED (1 classes: test_coder_feature_map.CoderFeatureMap) [ran] [tree 524a23de3c62] [world c30dcdb9a4] (2026-12-04T01:03:31Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_coder_feature_map` → ✗ exit 1 · Ran 6 tests in 5.3s (1 jobs, 16 at a time; slowest: CoderFeatureMap 0s; cpu 2.5 s) / FAILED (1 classes: test_coder_feature_map.CoderFeatureMap) [ran] [tree 0d27ace6ae8b] [world c30dcdb9a4] (2026-12-04T01:03:41Z)
- (ac 1) `nice -n 15 python3 plugin/tests/run.py test_coder_feature_map` → exit 0 · Ran 6 tests in 5.6s (1 jobs, 16 at a time; slowest: CoderFeatureMap 0s; cpu 3.4 s) / OK [ran] [tree 1dc13a79e674] [world c30dcdb9a4] (2026-12-04T01:04:27Z)
- (step 1) `nice -n 15 python3 plugin/tests/run.py test_coder_feature_map` → exit 0 · Ran 6 tests in 5.6s (1 jobs, 16 at a time; slowest: CoderFeatureMap 0s; cpu 3.4 s) / OK [ran] [tree 1dc13a79e674] [world c30dcdb9a4] (2026-12-04T01:04:27Z)
## Log
- 2026-11-25T19:04:42Z created
- 2026-11-25T19:07:02Z recon: 4 grounded gaps (prebuild pool, egress allowlist, dollar spend budgets, remote runners); unverified: audit logs (404), templates, devcontainers, MCP, peers
- 2026-12-04T00:45:50Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6501.builder.md
- 2026-12-04T01:01:28Z focused
- 2026-12-04T01:01:28Z predicted from its closes: 9 min, 1 attempt(s)
- 2026-12-04T01:01:42Z focused
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-10346 [FEATURE M, planned, 3 steps] Understanding Smith's general utility (concern K-42802D)
- T-10345 [FEATURE M, planned, 4 steps] Why Smith is not used by Claude (concern K-EA50EA)
- T-10144 [FEATURE L, planned, 4 steps] Showcase page: one-page scroll artifact of Sampo's whole architecture and pipeline…
- decision 2026-11-29: Scope: the requested relative-cd fix plus the review's adversary and maintainer items that the class covers
