---
id: T-3948
type: FIX
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/bus.py, plugin/tests/test_bus.py]
depends_on: []
source: discovered
created: 2026-11-08T17:10:36Z
updated: 2026-11-09T10:04:20Z
builder_model: sonnet
base: afbe9beafb221f7fbfaa7fde819392fc2684ac0b
base_tree: 946b8d1a88a331784fd2f677f7129e5ab590ff7b
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-08T18:34:32Z
plan0_scope: [plugin/lib/sampo/bus.py, plugin/tests/test_bus.py]
builder_returned: 2026-11-08T18:48:37Z
inferred_deps: [T-3940, T-3941]
inferred_why: T-3940: named in its request; T-3941: bare lease drop depends on hunk-level leases
lane_stop: merged 2026-11-09T03:46:12Z
lane_verified: f3015cb56faa65fa82c33cdc38181dc5e898f8e4
group: lane guard, credit and leases
verified: strong
---
# Bare lease drop names the symbol the edit leased, not an inner helper
## Raw request
> sampo lease drop with no args drops the wrong symbol (reported 'dropped: cli.py::needed' after T-3940 took task_prove) or 0 while claims are held (T-3922): leases outlive their lanes
## Interpretation
S: after_edit leases the innermost def an edit landed in (enclosing), so editing inside task_prove's nested helper leases 'needed'; a bare drop then reports dropped: cli.py::needed, a symbol no one named, while the task owns task_prove. Reading ruled out: stale lane pre-claims (release already runs on merge/rm; a bare drop already says lane claims stay).
## Assumptions (confidence)
## Acceptance criteria
- [x] an edit inside a nested def leases the outermost enclosing def, so the bare drop reports that name — verify with `python3 plugin/tests/run.py test_bus`
- [x] an edit in a top-level def and a Write still lease that def and the file (*) — verify with `python3 plugin/tests/run.py test_bus`
## Non-goals
Lane pre-claims and the 'still held: N lane claim(s)' line are unchanged; no lease expiry changes.
## Approach (options → choice → why)
1) do less: only reword the drop output. fails if: the lease key itself is still the inner helper, so another session editing task_prove is not blocked. likely outcome: cosmetic. 2) use what exists: reuse enclosing()/_edits in after_edit, lease the outermost def (top-level def, or class method). fails if: an edit-time conflict check (conflict, line ~548) matches on the symbol and expects innermost names. 3) full: lease expiry on lane merge for every session lease. fails if: it hides held edits. Choice 2 (80%): rival reading (stale leases surviving lanes) ruled out because bus.release runs at merge/rm and a bare drop already reports lane claims.
## Risks and rollback
## Execution prompt
Files: plugin/lib/sampo/bus.py (after_edit ~line 468, enclosing line 434, conflict ~548 which reads v symbol), plugin/tests/test_bus.py. Write the red test first from test_drop_confirms_what_it_dropped_and_lists_no_other_lease. Before changing, grep every caller of enclosing and check conflict() still blocks an edit inside the leased outer def.
## Steps
1. [x] Red first in plugin/tests/test_bus.py: copy test_drop_confirms_what_it_dropped_and_lists_no_other_lease; a file with def outer(): then an indented def inner(): body; simulate bus.after_edit for an edit in inner; assert the lease symbol is outer and 'dropped: f.py::outer' is printed
2. [x] plugin/lib/sampo/bus.py: add a small _outermost(text, region) next to enclosing (walk enclosing upward by indent until the def is at column 0 or a method directly under class) and use it in after_edit instead of enclosing; keep enclosing for span/other callers (grep callers first)
## Resume here
## Docs impact
none: no documented behaviour changed
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_bus -k nested_def` → exit 0 · Ran 1 tests in 57.5s (1 jobs, 16 at a time; slowest: Lease 1s; cpu 1.0 s) / OK [ran] [tree cf05b4d12e2d] [world 3c28630d6b] (2026-11-08T18:39:11Z)
- (audit self) `read bus.enclosing(outer=True): climbs from the region to each def with a smaller indent, stops before a class so a method is its own lease, returns the outermost function; after_edit is the only caller passing outer=True; an edit in a class body (no method) still leases the class; test covers nested def and method-helper` → no issues; indentation-based like before (ponytail note kept) [tree cf05b4d12e2d] (2026-11-08T18:42:24Z)
- (step 2) `python3 plugin/tests/run.py test_bus` → exit 0 · Ran 1 tests in 561.0s (1 jobs, 16 at a time; slowest: Approvals 4s; cpu 2.6 s); 31 more green in the cache / OK [ran] [tree cf05b4d12e2d] [world 3c28630d6b] (2026-11-08T18:48:33Z)
- `python3 plugin/tests/run.py test_bus` → ✗ exit 1 · Ran 34 tests in 20.4s (7 jobs, 16 at a time; slowest: Watch 4s, Approvals 3s, Lease 3s; cpu 14.8 s) / FAILED (2 classes: test_bus.Lease, test_bus.Conductor) (start tree + this task's tests) [ran] [tree 8043ebc781c3] [world 3c28630d6b] (2026-11-09T09:55:39Z)
- `python3 plugin/tests/run.py test_bus` → exit 0 · Ran 32 tests in 14.4s (6 jobs, 16 at a time; slowest: Watch 4s, Lease 4s, Approvals 4s; cpu 12.4 s); 2 more green in the cache / OK [ran] [tree 8043ebc781c3] [world 3c28630d6b] (2026-11-09T09:55:39Z)
- (ac 1) `python3 plugin/tests/run.py test_bus` → exit 0 · Ran 22 tests in 5.5s (4 jobs, 16 at a time; slowest: Watch 3s, Lease 2s, FailingMark 0s; cpu 6.1 s); 24 more green in the cache / OK [ran] [tree ec90b18cc985] [world 3c28630d6b] (2026-11-09T10:03:14Z)
- (ac 2) `python3 plugin/tests/run.py test_bus` → exit 0 · Ran 22 tests in 5.5s (4 jobs, 16 at a time; slowest: Watch 3s, Lease 2s, FailingMark 0s; cpu 6.1 s); 24 more green in the cache / OK [ran] [tree ec90b18cc985] [world 3c28630d6b] (2026-11-09T10:03:14Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9f7a0f9f0)` → as recorded before the merge, after lane tip 9f7a0f9f0 [tree ec90b18cc985] (2026-11-09T10:03:14Z)
## Log
- 2026-11-08T17:10:36Z created
- 2026-11-08T18:25:48Z planned from capture
- 2026-11-08T18:34:12Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3948.builder.md
- 2026-11-08T18:34:32Z focused
- 2026-11-08T18:34:32Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-08T18:41:31Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-09T03:46:12Z merged worktree-agent-a6d56fe4f80bd9c66 in merge train
- 2026-11-09T03:46:18Z land: close refused: T-3948 not finished, nothing ran:; no red→green proof: sampo task prove T-3948 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3948 --run "<test cmd>", both times), or say why there is none (sampo task set T-3948 --section "Regression test" --text "none: <why>"); audit missing: adversary … @ ef30d0ebe711 9f7a0f9f0
- 2026-11-09T03:58:01Z verified: the full suite is green on 980336296, which contains f3015cb56
- 2026-11-09T10:04:10Z done
- 2026-11-09T10:04:15Z committed d305e2183 (1 file)
- 2026-11-09T10:04:20Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a6d56fe4f80bd9c66
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3283 [FIX S, done, 2 steps] A builder's lease take isn't refused by another lane's brief pre-claim (advisory since T-1138 for edits, still refusing in fm lease take) —…
- T-3371 [FIX M, planned, 1 steps] Sampo lease drop run in a lane worktree dropped leases it never claimed (claims.py,…
- T-3950 [FEATURE M, planned, 3 steps] Lease conflict sends the holder a bus note, rate-limited, with a read receipt
- decision 2026-11-06: Recommendation: none to act on; route to plugin/lib/sampo/ rather than the fm*.py aliases, and drop the aliases when their two releases end (T-2742)…
- the similar finished task took 2 steps
- start here (files T-3283 touched): plugin/tests/test_bus.py, plugin/lib/sampo/bus.py, CHANGELOG.md
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_bus.py
## Preflight
Changed in scope since this was planned (2026-11-08): plugin/tests/test_bus.py; re-ground the plan against them before editing
## Close fields
CHANGELOG: A bare sampo lease drop now names the outermost function an edit landed in, not an inner helper; a method inside a class leases the method (T-3948)
TITLE: Lease the outermost def an edit landed in (T-3948)
LESSON: A claim key must name the unit a person would call the work: the outermost function, not the innermost block the text match landed in.
NUMBERS: none: behaviour fix
DOCS: none: no documented behaviour changed
## Measurements
none: behaviour fix
## Lessons
- A claim key must name the unit a person would call the work: the outermost function, not the innermost block the text match landed in.
## Files touched
- plugin/lib/sampo/bus.py
- plugin/tests/test_bus.py
