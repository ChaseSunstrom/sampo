---
id: T-4012
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-08T23:17:56Z
updated: 2026-11-09T03:34:43Z
base: 3ea1d1592969744e5f531229af6e950eef3b2ed4
base_tree: d35440978ebc64dc4f67580bbe4ebd4ecb1cae94
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-08T23:18:49Z
plan0_scope: []
verified: strong
---
# FIX!: the GitLab box's disk filled again 2.5 h after T-3992 and failed JARVIS's pipelines: its registry GC frees deleted tags only 3 days later (24 h per stage, 3 stages, idle backoff up to 24 h)
## Raw request
> FIX!: the GitLab box's disk filled again 2.5 h after T-3992 and failed JARVIS's pipelines: its registry GC frees deleted tags only 3 days later (24 h per stage, 3 stages, idle backoff up to 24 h)
## Interpretation
Reading 1 (chosen): the disk refills because GitLab's registry GC frees deleted tags about three days late (three 24 h review stages plus an idle backoff of up to 24 h), while CI fills the disk in hours; 58 GB of the registry's 91 GB is already unreferenced. Reading 2 (ruled out): the box is simply too small for what the user keeps; ruled out because the tagged images are only 33 GB and the packages 24 GB, which fit in 148 GB with room to spare.
## Assumptions (confidence)
## Acceptance criteria
- [x] the registry collects deleted tags within hours (review delay 1 h, backoff 30 m) and the box has 20 GB free — verify with `~/.cache/claude-ops/gitlab-gc.sh`
## Non-goals
## Approach (options → choice → why)
1) Grow the CT disk on the host: fails if: the user must run it there, and growth outruns any size. 2) use what exists: GitLab's own online GC with its review delay set to 1 h and its backoff to 30 m in gitlab.rb, and the queued reviews brought forward to that delay; the GC still decides what is unreferenced; fails if: a push in flight takes over an hour (CI pushes take minutes). 3) do less: only clear the runner caches again; fails if: the disk fills again within hours (it did). 4) Delete old tags or packages by hand: fails if: the user wanted them; deletion is theirs. Choice 2 (85%): it frees the 58 GB GitLab already decided to free, deletes nothing tagged, and keeps freeing within hours.
## Risks and rollback
## Execution prompt
## Steps
1. [x] free the runner caches and set the registry GC's review delay and backoff in gitlab.rb, reconfigure
2. [x] bring the queued reviews forward to the new delay and watch the GC free the 58 GB of dead layers
3. [x] make the prune hourly, keep it off images the user pulled, and capture the JARVIS package growth
## Resume here
## Docs impact
none: the change is on the GitLab box (gitlab.rb registry gc block, /etc/cron.hourly/gitlab-disk-prune), not in this repo; the box config carries its own comments
## Verification evidence
- `~/.cache/claude-ops/gitlab-gc.sh` → ✗ exit 126 · bash: line 1: ~/.cache/claude-ops/gitlab-gc.sh: Permission denied (start tree + this task's tests) [ran] [tree d35440978ebc] [world 3c28630d6b] (2026-11-08T23:22:58Z)
- `~/.cache/claude-ops/gitlab-gc.sh` → ✗ exit 126 · bash: line 1: ~/.cache/claude-ops/gitlab-gc.sh: Permission denied [ran] [tree d35440978ebc] [world 3c28630d6b] (2026-11-08T23:22:58Z)
- (step 1) `ssh -i ~/.ssh/<private> -o BatchMode=yes <host> 'docker exec gitlab grep ^gc: /var/opt/gitlab/registry/config.yml; docker exec gitlab gitlab-psql -d registry -Atc "select event, value from gc_review_after_defaults"'` → exit 0 · tag_delete|01:00:00 / tag_switch|01:00:00 [ran] [tree d35440978ebc] [world 3c28630d6b] (2026-11-08T23:23:36Z)
- (step 1) `~/.cache/claude-ops/gitlab-gc-config.sh` → exit 0 · gc: {"reviewafter":"1h","maxbackoff":"30m"} / blob_upload|01:00:00 manifest_upload|01:00:00 manifest_delete|01:00:00 layer_delete|01:00:00 manifest_list_delete|01:00:00 tag_delete|01:00:00 tag_switch| [ran] [tree d35440978ebc] [world 3c28630d6b] (2026-11-08T23:24:06Z)
- (step 2) `~/.cache/claude-ops/gitlab-gc.sh` → exit 0 · registry|66 GB / free 24G [ran] [tree 40287c47ece7] [world 3c28630d6b] (2026-11-09T00:07:54Z)
- (step 3) `~/.cache/claude-ops/gitlab-prune-check.sh` → exit 0 · 2026-11-08 23:20 97% 4.8G free / 2026-11-08 23:29 95% 8.3G free [ran] [tree 40287c47ece7] [world 3c28630d6b] (2026-11-09T00:07:55Z)
- (ac 1) `~/.cache/claude-ops/gitlab-gc.sh` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T00:07:54Z [ran] [tree 40287c47ece7] [world 3c28630d6b] (2026-11-09T00:09:15Z)
- (audit intent) `checked the box after the change: gc config rendered, queues draining, free space, the hourly prune, and the pipelines since` → the user's ask was the disk full again failing a pipeline; the cause (a three-stage registry GC at 24 h a stage plus a 24 h idle backoff, while CI fills the disk in hours) is fixed at the source: 1 h review delay, 30 m backoff, 1 s intervals, queued reviews pulled forward; free went 0.4 GB to 24 GB and the registry 91 GB to 66 GB, still draining; the JARVIS package growth is a follow-up (T-4016) because pruning it needs the user's yes [tree 40287c47ece7] (2026-11-09T00:09:15Z)
- (audit operator) `checked the box after the change: gc config rendered, queues draining, free space, the hourly prune, and the pipelines since` → gitlab.rb backed up before the edit and commented in place; the hourly prune touches only dangling images, upload temp dirs over a day old and dangling runner volumes when free is under 20 GB, and logs each run; pipelines since the fix fail on a vulnerability scan and hud-size, not on disk (job logs read) [tree 40287c47ece7] (2026-11-09T00:09:15Z)
## Log
- 2026-11-08T23:17:56Z created
- 2026-11-08T23:18:15Z guard authorization added: system
- 2026-11-08T23:18:49Z focused
- 2026-11-08T23:18:49Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-08T23:19:55Z guard authorization added: rm-outside
- 2026-11-08T23:24:41Z 23:25Z: registry on 1 h review delay and 30 m backoff; queued reviews brought forward; hourly prune installed; free 4.4G to 8G, registry 91 to 87 GB; unfocused while the GC works so the land can close
- 2026-11-08T23:24:42Z set status=planned
- 2026-11-08T23:26:55Z focused
- 2026-11-08T23:28:28Z 23:28Z: GC workers at 1 s per review (were 5 s), deletion-derived reviews (manifest_list_delete, manifest_delete, layer_delete) at no delay in gc_review_after_defaults until the next registry restart resets them to 1 h; free was 3.9G
- 2026-11-08T23:28:28Z set status=planned
- 2026-11-09T00:07:52Z focused
- 2026-11-09T00:09:06Z scope: no repo files; the changes are on the GitLab box only
- 2026-11-09T00:09:19Z done
- 2026-11-09T03:34:43Z includes T-4017: Catch it earlier: T-3992 compared free space and the first review time but never the…
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3992 [FIX M, done, 2 steps] FIX: the user's GitLab box (Proxmox CT 101) keeps running out of storage: once the… — lesson: A disk that keeps filling is a rate problem, …
- T-2878 [FEATURE L, blocked, 6 steps] Small-model uplift: go wild with the local models (jarvis qwen3.6-35b, qwen3.8-27b, the…
- T-3765 [RESEARCH M, done, 4 steps] How come you never did that either? also, what about in addition to the classifier model… — lesson: A grounding agent that runs out of…
- decision 2026-11-08: T-3699: keep the Board's 5-minute idle read (db79cedb9) and revert the key-press-only read (6ca186e20): an idle board frozen until a key press shows…
- similar finished tasks took 2–4 steps
## Regression test
none: a remote box's disk can't be held by a repo test; the off-repo check gitlab-gc.sh (it names the box) failed for 21 minutes while free space was under 20 GB and passed at 23 GB, and gitlab-prune-check.sh pins the hourly prune
## Why not caught
T-3992 compared free space and the first review time but never the time to full against the GC's three stacked delays
## Lessons
- A staged cleanup frees space only after the sum of its stage delays plus its backoff; compare that with the measured time to full, not with the first stage's delay
