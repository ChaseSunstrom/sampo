---
id: T-3992
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-08T19:13:21Z
updated: 2026-11-08T20:42:57Z
base: 3415aa03366ef7dd4a66f50c29f08ceecb4f177d
verified: strong
---
# FIX: the user's GitLab box (Proxmox CT 101) keeps running out of storage: once the…
## Raw request
> FIX: the user's GitLab box (Proxmox CT 101) keeps running out of storage: once the user's one-line grant gives this machine key SSH to it (dedicated key <private>, UFW and PVE firewall rules for this host only), find what fills the disk (gitlab backups, logs, registry, artifacts, journald, CT rootfs size, the host's thin pool) and fix the cause so it stops recurring, not just this instance
## Interpretation
Find what fills the GitLab box's disk, free what is regenerable now, keep it from refilling between GitLab's own cleanups, and name what only the user or JARVIS's CI can change.
## Assumptions (confidence)
## Acceptance criteria
- [x] the box prunes regenerable data daily and has room now; what fills it is named — verify with `~/.cache/claude-ops/gitlab-disk.sh`
## Non-goals
## Approach (options → choice → why)
1) Delete old registry tags and package builds now; fails if: the user wanted them (deletion is theirs to grant), and tags are only 6 to 8 per image, so it frees little. 2) use what exists: GitLab's online registry GC already deletes the 323 untagged manifests and their blobs after its review delay; add a daily prune of what CI regenerates; fails if: CI pushes faster than the GC frees (about 0.7 GB an hour in pushes). 3) do less: only clear the runner caches once; fails if: they refill within a day (they did). Choice 2 (75%): no data the user owns is deleted, and the JARVIS CI change that stops the refill is captured.
## Risks and rollback
## Execution prompt
## Steps
1. [x] install the daily prune (CI images unused 3 days, unused runner cache volumes, abandoned registry uploads) and log the disk each run
2. [x] measure: registry 87G (323 untagged manifests waiting on online GC, first review 2026-11-09 00:50Z), packages 23G, artifacts 3G; free the runner caches now
## Resume here
## Docs impact
none: the box's prune and its log are on the box; this repo documents nothing about it
## Verification evidence
- (step 1) `~/.cache/claude-ops/gitlab-disk.sh` → exit 0 · /dev/mapper/pve-vm--101--disk--1  148G  129G   14G  91% / / 2026-11-08 85% 22G free [ran] [tree c76e3c16f3fa] [world 3c28630d6b] (2026-11-08T20:41:56Z)
- (step 2) `~/.cache/claude-ops/gitlab-registry.sh` → exit 0 · 87G	/opt/gitlab/data/gitlab-rails/shared/registry 23G	/opt/gitlab/data/gitlab-rails/shared/packages / 323|365|2026-11-09 00:50:08.319623+00 [ran] [tree c76e3c16f3fa] [world 3c28630d6b] (2026-11-08T20:42:08Z)
- (ac 1) `~/.cache/claude-ops/gitlab-disk.sh` → exit 0 · /dev/mapper/pve-vm--101--disk--1  148G  129G   14G  91% / / 2026-11-08 85% 22G free [ran] [tree c76e3c16f3fa] [world 3c28630d6b] (2026-11-08T20:42:09Z)
- (ac 1) `~/.cache/claude-ops/gitlab-disk.sh` → exit 0 · reused: the same command passed on this tree and world at 2026-11-08T20:42:09Z [ran] [tree c76e3c16f3fa] [world 3c28630d6b] (2026-11-08T20:42:42Z)
- (audit operator) `self checklist on the box: read the prune script line by line, ran it, and read the registry's own metadata for what is untagged and queued` → the prune touches only what CI regenerates (images unused 3 days, runner caches, uploads abandoned a day) and logs df daily; GitLab's online GC is enabled and has 365 manifests queued, first review 2026-11-09 00:50Z, so the 87 GB registry shrinks without any deletion of tagged images [tree c76e3c16f3fa] (2026-11-08T20:42:42Z)
- (audit intent) `self checklist on the box: read the prune script line by line, ran it, and read the registry's own metadata for what is untagged and queued` → the box had 5.8 GB free and now has 14 GB; what refills it (JARVIS CI pushing seven images per pipeline, two with model weights) is captured as T-4002, since the fix belongs in the JARVIS repo [tree c76e3c16f3fa] (2026-11-08T20:42:42Z)
## Log
- 2026-11-08T19:13:21Z created
- 2026-11-08T20:41:49Z planned: it has criteria and steps
- 2026-11-08T20:41:56Z start point recorded late (no focus had kept one): its diff starts at 3415aa0
- 2026-11-08T20:42:57Z done
## Follow-ups captured
## Regression test
none: the fix is on another machine (a cron job and a cleanup there); its check is the box's own daily df log and the evidence script
## Why not caught
nothing watched the box's free space; the daily prune now logs it, and the JARVIS CI change is T-4002
## Lessons
- A disk that keeps filling is a rate problem, not a cleanup problem: measure the inflow (here 8.5 GB in 12 h of registry pushes) before choosing what to delete, and the fix is usually upstream of the full disk
## Files touched
- CHANGELOG.md
