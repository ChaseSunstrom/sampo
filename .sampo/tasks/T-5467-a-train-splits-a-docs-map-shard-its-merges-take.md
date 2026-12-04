---
id: T-5467
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-21T21:04:48Z
updated: 2026-11-29T17:39:33Z
builder: 2026-11-22T08:32:38Z
builder_model: sonnet
builder_proc: archbox-hardened|pid:[4026531836]|5376|721280
done_in: T-6676
---
# A train splits a docs/map shard its merges take over the cap instead of parking the lanes
## Raw request
> A train splits a docs/map shard its merges take over the cap instead of parking the lanes
## Interpretation
Reading 1 (chosen): when the merged train tree takes a docs/map shard over MAP_FILE_BYTES, the train itself splits that shard mechanically and lands every lane, because 8 lanes parked on files-lib-4.md at 15:03 on 2026-11-21 and each earlier split (T-4907, T-5346) was done by hand days later. Reading 2 (ruled out): raise MAP_FILE_BYTES, because the cap is what one Read opens whole (T-2915), so a bigger file stops being readable in one call.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a train whose merged lanes take a docs/map shard past MAP_FILE_BYTES moves a block of that shard's entries to a new shard (next free number), fixes the heading ranges and the MASTER.md links, commits it in the train tree and lands every lane — verify with `python3 plugin/tests/run.py test_lane_train -k split`
- [ ] the split shard and the new one both pass doctor's map checks (size, line length, every MASTER.md link resolves) — verify with `python3 plugin/tests/run.py test_doctor -k map`
## Non-goals
## Approach (options → choice → why)
1) Split in the train at _over_cap: runs only when a merge would park, so no lane parks on map size again; fails when a lane edits an entry that moved, but docs/map/*.md is merge=union, so that edit lands as a duplicate line doctor names. 2) A nightly split keeping each shard 2000 bytes under its cap (selfcheck MAP_ROOM): fails when one train adds more than the room left (8 lanes added about 4 KB on 2026-11-21). 3) Use what exists: selfcheck already names a shard near its cap and says 'split it'; fails because nothing acts on it, so each split waited days for a hand (T-4907, T-5346). 4) Do less: split files-lib-4 by hand once; fails because the next shard fills the same way. 5) Raise MAP_FILE_BYTES: fails the one-Read rule (T-2915). Choice 1 (80%): it fixes the cause at the one place lanes park, reuses selfcheck's shard rules, and the hand split of files-lib-4 happens anyway after the running train.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test: a train of two lanes that each add an entry to a near-full shard lands both, with a new shard holding the tail entries and MASTER.md links moved  <- CURRENT
2. [ ] train._over_cap: on a docs/map shard over the cap, split it (header and ### range heading kept, tail entries by bytes to docs/map/<prefix>-<N+1>.md, MASTER.md '[→ old](docs/map/old.md)' links for moved entries rewritten) and commit before parking anything; park only if the split still leaves it over
3. [ ] MASTER.md over the cap keeps parking (it is the index, not a shard)
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-21T21:04:48Z created
- 2026-11-22T08:32:38Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5467.builder.md
- 2026-11-26T01:50:20Z batched into T-6676
- 2026-11-29T17:39:33Z done in T-6676 (batch)
## Follow-ups captured
