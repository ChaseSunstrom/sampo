---
id: T-10270
type: PERFORMANCE
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T00:37:29Z
updated: 2026-12-03T07:57:10Z
asked: derived
---
# PERF: measure the detached 90-day task_costs refresh now scanning every lane folder…
## Raw request
> PERF: measure the detached 90-day task_costs refresh now scanning every lane folder (T-6702): 968 foreman project folders, 7405 jsonl, 14.7 GB; the Stop-hook size walk measured 0.11 s warm; project_folders' name+'-lanes-' prefix also matches a sibling project (pre-existing, cost.py:50)
## Interpretation
Reading 1 (chosen): two parts the capture names. (a) the pre-existing defect in cost.project_folders (plugin/lib/sampo/cost.py:50): the name+'-lanes-' prefix also matches a sibling project's transcript folder (e.g. a project at <root>-lanes-demo), so lane scans read it; fix it so only real lane folders (<repo>.lanes/T-NNNN -> '<name>-lanes-T-<digits>') and worktree folders match. (b) measure, with numbers recorded in the task, what a walk or scan over every family folder costs on the real state (968 folders, 7405 jsonl, 14.7 GB): project_folders() listdir plus _transcripts_size() (the Stop-hook walk, 0.11 s warm) on trunk. Reading 2 (ruled out): rewrite task_costs/_refresh_detached to be incremental; that belongs to T-6702 (foreman/T-6702, accepted but not landed: task_costs still reads one folder on trunk) and is not asked, the capture says measure. The timing of the detached --refresh-cache over all lanes can only be taken once T-6702 lands; the builder records trunk numbers and logs that part as waiting on it.
## Assumptions (confidence)
## Acceptance criteria
- [ ] project_folders excludes a sibling project's folder that merely starts with '<name>-lanes-' but keeps '<name>-lanes-T-<digits>' lane folders, the main folder and '--claude-worktrees-' folders — verify with `python3 plugin/tests/run.py test_cost -k ProjectFolders`
## Non-goals
## Approach (options → choice → why)
Option 1: match lane folders by regex on the suffix (name + '-lanes-T-<digits>...' and name + '--claude-worktrees-...'), keep n == name; likely outcome: sibling project folders drop out, real lane folders (all named T-NNNN under <repo>.lanes) stay, one-function change, one test updated (test_cost.py:2246 uses '-lanes-t1', rename to '-lanes-T-1'). Option 2: use-what-exists: ask git worktree list for lane paths and map each through transcripts_dir; likely outcome: misses the ~700 removed lanes whose folders remain and whose sessions still count, and costs a git call on hook paths. Option 3: do-less: leave the prefix and only record numbers; fails if: a sibling project's tokens are counted into this project's by-task costs and lead stats, which is the stated pre-existing defect. Option 4: cache the folder list; fails if: listdir of 1.3k entries is already ms-level, so a cache adds staleness for no gain. Choice 1 (85%): smallest exact fix with the lane-name convention the code already uses (friction.py _LANE), no new I/O; numbers measured by timing the real call.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Add class ProjectFolders(HookCase) to plugin/tests/test_cost.py: under a temp CLAUDE_CONFIG_DIR make the main folder, '<main>-lanes-T-12', '<main>--claude-worktrees-x' and a sibling '<main>-lanes-demo' with one jsonl each; assert project_folders returns the first three only. Run it red.  <- CURRENT
2. [ ] Fix plugin/lib/sampo/cost.py project_folders: match n == name, n.startswith(name + '--claude-worktrees-'), or re.match(re.escape(name) + r'-lanes-T-\d', n); update the docstring to say why, and rename '-lanes-t1' to '-lanes-T-1' in test_cost.py:2246. Run the criterion green, then the whole python3 plugin/tests/run.py test_cost (it holds the lane-transcript test).
3. [ ] Measure on the real state: time cost.project_folders(p) and cost._transcripts_size(p) cold and warm (python3 with sampo on the path, one run each, no load added); record folder count, jsonl count, bytes and seconds in the task finish (--lesson/NUMBERS). If foreman/T-6702 has not landed, say the detached 90-day refresh timing waits on it and capture a follow-up.
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_cost -k ProjectFolders` → ✗ exit 1 · run.py: no test matches test_cost with -k ProjectFolders [ran] [world c30dcdb9a4] (2026-12-03T07:51:38Z)
- (ac 1) `python3 plugin/tests/run.py test_cost -k ProjectFolders` → ✗ exit 1 · run.py: no test matches test_cost with -k ProjectFolders [ran] [world c30dcdb9a4] (2026-12-03T07:57:10Z)
## Log
- 2026-12-03T00:37:29Z created
## Follow-ups captured
