---
id: T-5959
type: FIX
tier: S
status: planned
priority: normal
scope: []
depends_on: [T-5909]
source: discovered
created: 2026-11-22T19:46:25Z
updated: 2026-12-02T09:45:22Z
asked: derived
---
# Landlock lane follow-ups: a lost record with HEAD on a lane ref blocks cleanly, a lane folder that won't empty blocks, the FIFO-ref stall is documented (T-5909 round-4 LOWs)
## Raw request
> Landlock lane follow-ups: a lost record with HEAD on a lane ref blocks cleanly, a lane folder that won't empty blocks, the FIFO-ref stall is documented (T-5909 round-4 LOWs)
## Interpretation
Reading 1 (chosen): one FIX of three LOW follow-ups from the T-5909 round-4 review in landlock.py: (1) with no record and HEAD on a lane ref, raise Blocked naming git switch before _snapshot, so a FIFO or file ref never hangs 60 s or crashes Run.work; (2) _wipe retries after a chmod walk and blocks when a lane folder cannot be emptied, instead of ignore_errors; (3) the FIFO-ref stall is named in the confinement text. Reading 2: fix (1) only; ruled out because the review named all three and (2) silently leaves update-ref failing. Reading 3: drop the FIFO handling by never writing lane refs as FIFOs; ruled out because it needs the worker side, outside this file.
## Assumptions (confidence)
## Acceptance criteria
- [ ] no record and HEAD on a lane ref (FIFO or file) gives Blocked naming git switch, never a 60 s hang or a traceback; a chmod 000 lane subfolder is emptied or the turn blocks; the confinement doc names the FIFO stall — verify with `python3 plugin/tests/run.py test_landlock -k LaneFollowups`
## Non-goals
## Approach (options → choice → why)
1. use what exists: landlock.lane_recover (line 652) and _wipe (line 546) with the existing Blocked exception; the confinement doc already lives in the ops-2 note. fails if: the chmod walk changes modes on a folder the user owns outside the lane. 2. do less: block on a FIFO or file ref (1) and document (3), leave _wipe ignoring errors; likely outcome: a chmod 000 subfolder still survives and lane_begin returns None. 3. move the lane folder out of the tree rather than wipe; fails if: the moved folder is left behind and grows the disk. Choice 1 (70%): it is the smallest change with all three LOWs answered; option 2 leaves the update-ref failure; option 3 leaves garbage.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Red first: test_landlock.LaneFollowups with a FIFO ref, a file ref, and a chmod 000 subfolder; all fail now  <- CURRENT
2. [ ] landlock.lane_recover: with no record and HEAD on a lane ref, wipe the lane folders and raise Blocked('HEAD is on a worker lane ref: git switch <branch>') before _snapshot
3. [ ] landlock._wipe: chmod-walk and retry once, then Block when a lane folder cannot be emptied (replace ignore_errors)
4. [ ] Confinement note: name the FIFO-ref stall in the ops-2 text
5. [ ] Close: sampo task finish T-5959 with the lens edge: a worker-writable branch after the record is lost stays blocked
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T19:46:25Z created
## Follow-ups captured
