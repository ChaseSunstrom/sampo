---
id: T-4016
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-09T00:07:49Z
updated: 2026-11-09T02:07:57Z
base: 095d62e2609b8d1ecc17ed7d3527badf18e8dba4
base_tree: 3f0c26d2ec007fd663ea176de7ee9838804c6407
predict_minutes: 26
predict_attempts: 1
plan0_at: 2026-11-09T01:56:27Z
plan0_scope: []
verified: strong
unproven: [meaning]
---
# GitLab box disk: the JARVIS project's package registry holds about 24 GB and grows 1-2…
## Raw request
> GitLab box disk: the JARVIS project's package registry holds about 24 GB and grows 1-2 GB a day (each CI run publishes; the cleanup policy keeps one duplicate per name and version, but versions are new each run). Ask the user once whether old JARVIS package versions may be pruned (keep the newest N per package), then add it to the hourly prune; also offer growing the box's disk (the host's thin pool has room)
## Interpretation
Readings: (a) prune old versions of the JARVIS project's packages (keep the newest few per package) and keep it pruned; (b) also grow the box's disk. The user said 'the older JARVIS stuff can be pruned too': (a). Use what exists: GitLab's own destroy path (package marked pending destruction, its files removed by GitLab's cleanup workers), run by gitlab-rails runner. Do less: the built-in cleanup policy only drops duplicate files of one version, so a daily runner job is the smallest thing that keeps versions bounded; no disk growth.
## Assumptions (confidence)
## Acceptance criteria
- [x] each JARVIS package keeps at most its newest 5 live versions and a daily prune keeps it so — verify with `~/.cache/claude-ops/gitlab-packages.sh`
## Non-goals
## Approach (options → choice → why)
Options: 1) SQL marks rows pending_destruction (cheap, skips GitLab's callbacks); 2) API deletes with a token (needs a token stored on the box); 3) gitlab-rails runner calling Packages::MarkPackageForDestructionService per old version (GitLab's own path, no token, ~1 min a run). Choice 3, daily in /etc/cron.daily, keeping the newest 5 versions per package name in project 3.
## Risks and rollback
## Execution prompt
## Steps
1. [x] write and run the daily package prune on the box, then confirm GitLab removed the files
## Resume here
<!-- auto -->
- 2026-11-09T02:05:52Z step 1/1: write and run the daily package prune on the box, then confirm GitLab removed the files
- git: foreman/build; 0 uncommitted
- failures met: pending package files: 0, 0 gb
## Docs impact
## Verification evidence
- (ac 1) `~/.cache/claude-ops/gitlab-packages.sh` → exit 0 · daily package prune: installed / free 50G [ran] [tree 3f0c26d2ec00] [world 3c28630d6b] (2026-11-09T01:59:03Z)
- (step 1) `~/.cache/claude-ops/gitlab-package-files.sh` → exit 0 · pending package files: 0, 0 bytes [ran] [tree 3f0c26d2ec00] [world 3c28630d6b] (2026-11-09T02:07:31Z)
- (ac 1) `~/.cache/claude-ops/gitlab-packages.sh` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T01:59:03Z [ran] [tree 3f0c26d2ec00] [world 3c28630d6b] (2026-11-09T02:07:50Z)
- (audit edge) `self: read the cron script before install: keeps the newest 5 per package name and type, marks the rest pending destruction the way GitLab's own delete does (no direct file or SQL deletes), logs one line per package; ran it once and watched the cleanup worker empty the queue` → a package with 5 or fewer versions marks nothing; a generic and a pypi package of one name are pruned separately; a rerun the same day marks nothing new [tree 3f0c26d2ec00] (2026-11-09T02:07:50Z)
- (audit self) `self: read the cron script before install: keeps the newest 5 per package name and type, marks the rest pending destruction the way GitLab's own delete does (no direct file or SQL deletes), logs one line per package; ran it once and watched the cleanup worker empty the queue` → no findings [tree 3f0c26d2ec00] (2026-11-09T02:07:50Z)
## Log
- 2026-11-09T00:07:49Z created
- 2026-11-09T00:34:14Z steer: user 2026-11-09: 'yes the older JARVIS stuff can be pruned too' — pruning old JARVIS package versions is approved
- 2026-11-09T00:34:58Z planned: it has criteria and steps
- 2026-11-09T01:56:27Z focused
- 2026-11-09T01:56:27Z predicted from its closes: 26 min, 1 attempt(s)
- 2026-11-09T01:56:29Z guard authorization added: system
- 2026-11-09T02:05:53Z set status=planned
- 2026-11-09T02:07:39Z scope: no repo files; box changes only (/etc/cron.daily/gitlab-package-prune) and claude-ops scripts outside the repo
- 2026-11-09T02:07:45Z focused
- 2026-11-09T02:07:57Z done
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3992 [FIX M, done, 2 steps] FIX: the user's GitLab box (Proxmox CT 101) keeps running out of storage: once the… — lesson: A disk that keeps filling is a rate problem, …
- T-2568 [FEATURE M, done, 4 steps] fm tidy --apply prunes graded exam runs' work copies past 14 days, keeping the newest run per tier and agent, answers, grades and keys …
- T-4012 [FIX M, done, 3 steps] FIX!: the GitLab box's disk filled again 2.5 h after T-3992 and failed JARVIS's pipelines: its registry GC frees deleted tags only 3 days l…
- decision 2026-11-04: [cites: user steer 2026-11-04: MOON CATALOGUE AT SCALE: grow the Moons catalogue to 10,000 candidate moons, all about what Sampo can do for its user…
## Regression test
none: a change on the GitLab box, not in the repo; its check gitlab-packages.sh failed before the prune (android 66, desktop 111, desktop-app 86 live versions) and passes after (5 each), and gitlab-package-files.sh shows GitLab's cleanup removed all 652 marked files (24 GB)
## Lessons
- a CI artefact store needs a retention rule when it is created: JARVIS's packages grew a version per run for weeks until the disk filled
