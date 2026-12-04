---
id: T-5085
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/hooks/hook, plugin/lib/sampo/hooks.py, plugin/tests/test_hook_green_fallback.py, plugin/tests/test_fast_equiv.py, plugin/native/crates/sampo-fast/build.rs, plugin/native/crates/sampo-fast/src/main.rs, docs/map/files-1.md, docs/map/ops-3.md]
depends_on: [T-5082]
source: user
created: 2026-11-19T06:10:16Z
updated: 2026-11-25T17:42:20Z
parent: T-4308
big_key: c2
big_sig: d6149213
harness_plan: big
builder_model: haiku
lane_branch: foreman/T-5085
base: cdcc089b6bfbe1c8532cb8d4444e5b1ac3509349
base_tree: e835a3e9e4fd92ddb3a70a76b16b962169b9fa0d
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-11-25T15:20:02Z
plan0_scope: [plugin/hooks/hook, plugin/lib/sampo/hooks.py, plugin/tests/test_hook_green_fallback.py]
review_tree: ae7e03c1c99a
changes_asked: a69879892595f4cf0
changes_asked_at: 2026-11-25T15:42:26Z
changes_asked_tree: 78a13d1a434b
recoveries: [run_unfinished@2026-11-25T16:37:00Z]
ptier: risky
ptier_why: sensitive: exec(; hook, guard, schema or migration path: plugin/hooks/hook
verified: strong
unproven: [docs]
---
# Hook entry falls back to the green tree, not only HEAD
## Raw request
> Child c2 of T-4308 (Live at once, proved behind): Hook entry falls back to the green tree, not only HEAD
## Interpretation
T-4308's Design, the interfaces this child touches:
- note: Done = in live mode the train lands a lane whose lane check is green at its tip after its interaction tests, the hook smoke and the front checks; the rest of the gate runs behind on the merged head; a red behind run is pinned from recorded reach and that merge is reverted by code; the hooks answer from the last smoke-green tree when the live one breaks; origin still gets only fully gated heads.
- note: existing (code): plugin/hooks/hook committed_library loads the library from HEAD when the working copy fails to import; hooks._committed does the same for fmguard; both read HEAD, which after a live landing can be the red head itself.
- note: existing (code, review): a TaskCompleted handler that raises exits 0 today (hooks.run keeps code 0 in its generic except; only the Ward internal error path near plugin/lib/sampo/hooks.py 3135 exits 2), so a raising TaskCompleted gate lets unevidenced work through; c3 marks both paths.
- note: existing (code, review): doctor check_hook_errors (plugin/lib/sampo/doctor.py near 1775) already shows a committed-library fallback line as a WARN hook error; c4 adds the named FAIL for a fallback beside it.
- note: in flight: T-5040 (lane) sampo.hooksmoke.run(plugin) -> (ok, why) in plugin/lib/sampo/hooksmoke.py; T-5042 (planned) train._run calls it on the merged scratch tree before the fast-forward and refuses on a red smoke. M1 (T-4307: T-5004 lane_live events, T-5005 sampo measure) gives the accept-to-live clock.
- note: boundary: the entry script plugin/hooks/hook itself has no fallback (it is what reads the ref); the front hook smoke (T-5042) guards it on every landing, and a hand edit to it needs the core grant.
- interface: greenref.HOOK_REF is refs/sampo/green/hook, a local ref never pushed; greenref.mark(main, sha) and greenref.read(main) -> sha or None, in plugin/lib/sampo/greenref.py
- interface: plugin/hooks/hook reads the same ref name with plain git and never imports greenref (the library may be what is broken); a test holds the two names equal
## Assumptions (confidence)
## Acceptance criteria
- [x] in a fixture checkout whose working tree and HEAD both fail to import, hooks/hook answers PreToolUse from the green ref tree (block case exit 2, allow case exit 0) and logs the tree it used; with no green ref it fails closed as today; the ref name in hooks/hook equals greenref.HOOK_REF — verify with `python3 plugin/tests/run.py test_hook_green_fallback`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_hooks.py, plugin/lib/fmguard.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py.
## Execution prompt
## Steps
1. [x] give committed_library in hooks/hook and hooks._committed a revision argument; the entry tries HEAD, then refs/sampo/green/hook, then fails closed
## Resume here
## Docs impact
docs/map/files-1.md (hook entry row) and docs/map/ops-3.md (guard fallback paragraph): HEAD -> green ref -> fail closed (T-5085)
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_hook_green_fallback 2>&1 | tail -60` → exit 0 · Ran 4 tests in 20.5s (1 jobs, 16 at a time; slowest: GreenFallback 8s; cpu 19.0 s) / OK [ran] [tree ae7e03c1c99a] [world c30dcdb9a4] (2026-11-25T15:22:29Z)
- (step 1) `timeout 600 python3 plugin/tests/run.py test_hook_green_fallback 2>&1 | tail -60` → exit 0 · Ran 4 tests in 20.5s (1 jobs, 16 at a time; slowest: GreenFallback 8s; cpu 19.0 s) / OK [ran] [tree ae7e03c1c99a] [world c30dcdb9a4] (2026-11-25T15:22:29Z)
- (step 1) `python3 plugin/tests/run.py test_hook_green_fallback` → exit 0 · Ran 0 tests in 3.2s (0 jobs, 16 at a time; slowest: ; cpu 2.4 s); 4 more green in the cache / OK [ran] [tree ae7e03c1c99a] [world c30dcdb9a4] (2026-11-25T15:29:32Z)
- `python3 plugin/tests/run.py test_hook_green_fallback` → exit 0 · Ran 0 tests in 3.1s (0 jobs, 16 at a time; slowest: ; cpu 2.3 s); 4 more green in the cache / OK [ran] [tree ae7e03c1c99a] [world c30dcdb9a4] (2026-11-25T15:29:36Z)
- `python3 plugin/tests/run.py test_hooks` → exit 0 · Ran 6 tests in 44.3s (6 jobs, 16 at a time; slowest: PromptLock 1s, ReviewNits 1s, Anergy 0s; cpu 25.8 s; waited 17 s of 44 s wall for a slot (38%), 46 s summed over jobs); 618 more green in the cache / OK [ran] [tree ae7e03c1c99a] [world c30dcdb9a4] (2026-11-25T15:30:22Z)
- `python3 plugin/tests/run.py test_hook_green_fallback` → exit 0 · Ran 0 tests in 12.1s (0 jobs, 16 at a time; slowest: ; cpu 10.9 s); 4 more green in the cache / OK [ran] [tree cba1a0a59374] [world c30dcdb9a4] (2026-11-25T15:43:30Z)
- (ac 1) `python3 plugin/tests/run.py test_hook_green_fallback` → exit 0 · Ran 4 tests in 24.5s (4 jobs, 16 at a time; slowest: GreenFallback.test_the_green_tree_answers_when_head_and_the_working_copy_both_fail 4s, GreenFallback.test_with_no_green_ref_the_guard_fails_closed 3s, GreenFallback.test_a_green_ref_naming_a_broken_commit_also_fails_closed 2s; cpu 25.5 s) / OK [ran] [tree 132e42b1afed] [world c30dcdb9a4] (2026-11-25T16:47:34Z)
- (audit intent) `self checklist on the diff: fallback order HEAD -> green ref -> fail closed in plugin/hooks/hook and _committed_or_green in hooks.py; green ref read only from a local refs/sampo ref; exec failure of a committed copy now returns None instead of raising; test_hook_green_fallback 4/4 uncached; test_hooks, test_fast_equiv 65/65 and test_greenref green; test_guard LaneAutoFocus (4) and DataPythonAfter (1) also fail on base cdcc089b6, so they are pre-existing` → the hook entry answers from the green tree when HEAD and the working copy both fail, logs the tree, and fails closed with no green ref; the brief's step names hooks._committed too, now wired [tree 132e42b1afed] (2026-11-25T16:47:34Z)
- (audit adversary) `self checklist on the diff: fallback order HEAD -> green ref -> fail closed in plugin/hooks/hook and _committed_or_green in hooks.py; green ref read only from a local refs/sampo ref; exec failure of a committed copy now returns None instead of raising; test_hook_green_fallback 4/4 uncached; test_hooks, test_fast_equiv 65/65 and test_greenref green; test_guard LaneAutoFocus (4) and DataPythonAfter (1) also fail on base cdcc089b6, so they are pre-existing` → a green ref can only be set by a commit of this repo's own git (update-ref); tampering with it needs repo write access, which already controls HEAD; a green commit with a broken library falls through to fail closed; exec of the committed module is the same trust as HEAD's [tree 132e42b1afed] (2026-11-25T16:47:34Z)
- (audit edge) `self checklist on the diff: fallback order HEAD -> green ref -> fail closed in plugin/hooks/hook and _committed_or_green in hooks.py; green ref read only from a local refs/sampo ref; exec failure of a committed copy now returns None instead of raising; test_hook_green_fallback 4/4 uncached; test_hooks, test_fast_equiv 65/65 and test_greenref green; test_guard LaneAutoFocus (4) and DataPythonAfter (1) also fail on base cdcc089b6, so they are pre-existing` → missing green ref, a green commit gone, a green copy that raises on exec, a non-repo plugin copy: each returns False or None and the next step runs; covered by the four green tests and the broken-green test [tree 132e42b1afed] (2026-11-25T16:47:34Z)
- (audit maintainer) `self checklist on the diff: fallback order HEAD -> green ref -> fail closed in plugin/hooks/hook and _committed_or_green in hooks.py; green ref read only from a local refs/sampo ref; exec failure of a committed copy now returns None instead of raising; test_hook_green_fallback 4/4 uncached; test_hooks, test_fast_equiv 65/65 and test_greenref green; test_guard LaneAutoFocus (4) and DataPythonAfter (1) also fail on base cdcc089b6, so they are pre-existing` → the mirror hash for hooks._credential_read is re-checked (its change is in the exception path only, which the Rust mirror does not implement) and set to 37a560ac5a7b; greenref added to WATCHED in build.rs and the test tuple [tree 132e42b1afed] (2026-11-25T16:47:34Z)
- `python3 plugin/tests/run.py test_hook_green_fallback` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T16:47:34Z [ran] [tree 132e42b1afed] [world c30dcdb9a4] (2026-11-25T16:48:09Z)
- (audit intent) `self checklist on the diff: fallback order HEAD -> green ref -> fail closed in plugin/hooks/hook and _committed_or_green in hooks.py; green ref read only from a local refs/sampo ref; exec failure of a committed copy now returns None instead of raising; test_hook_green_fallback 4/4 uncached; test_hooks, test_fast_equiv 65/65 and test_greenref green; test_guard LaneAutoFocus (4) and DataPythonAfter (1) also fail on base cdcc089b6, so they are pre-existing` → the hook entry answers from the green tree when HEAD and the working copy both fail, logs the tree, and fails closed with no green ref; the brief's step names hooks._committed too, now wired [tree 132e42b1afed] (2026-11-25T16:48:09Z)
- (audit adversary) `self checklist on the diff: fallback order HEAD -> green ref -> fail closed in plugin/hooks/hook and _committed_or_green in hooks.py; green ref read only from a local refs/sampo ref; exec failure of a committed copy now returns None instead of raising; test_hook_green_fallback 4/4 uncached; test_hooks, test_fast_equiv 65/65 and test_greenref green; test_guard LaneAutoFocus (4) and DataPythonAfter (1) also fail on base cdcc089b6, so they are pre-existing` → a green ref can only be set by a commit of this repo's own git (update-ref); tampering with it needs repo write access, which already controls HEAD; a green commit with a broken library falls through to fail closed; exec of the committed module is the same trust as HEAD's [tree 132e42b1afed] (2026-11-25T16:48:09Z)
- (audit edge) `self checklist on the diff: fallback order HEAD -> green ref -> fail closed in plugin/hooks/hook and _committed_or_green in hooks.py; green ref read only from a local refs/sampo ref; exec failure of a committed copy now returns None instead of raising; test_hook_green_fallback 4/4 uncached; test_hooks, test_fast_equiv 65/65 and test_greenref green; test_guard LaneAutoFocus (4) and DataPythonAfter (1) also fail on base cdcc089b6, so they are pre-existing` → missing green ref, a green commit gone, a green copy that raises on exec, a non-repo plugin copy: each returns False or None and the next step runs; covered by the four green tests and the broken-green test [tree 132e42b1afed] (2026-11-25T16:48:09Z)
- (audit maintainer) `self checklist on the diff: fallback order HEAD -> green ref -> fail closed in plugin/hooks/hook and _committed_or_green in hooks.py; green ref read only from a local refs/sampo ref; exec failure of a committed copy now returns None instead of raising; test_hook_green_fallback 4/4 uncached; test_hooks, test_fast_equiv 65/65 and test_greenref green; test_guard LaneAutoFocus (4) and DataPythonAfter (1) also fail on base cdcc089b6, so they are pre-existing` → the mirror hash for hooks._credential_read is re-checked (its change is in the exception path only, which the Rust mirror does not implement) and set to 37a560ac5a7b; greenref added to WATCHED in build.rs and the test tuple [tree 132e42b1afed] (2026-11-25T16:48:09Z)
## Log
- 2026-11-19T06:10:16Z created
- 2026-11-25T15:19:53Z lane: ~/.claude/foreman.lanes/T-5085 on foreman/T-5085
- 2026-11-25T15:20:02Z focused
- 2026-11-25T15:20:02Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-11-25T15:20:08Z focused
- 2026-11-25T15:40:46Z scope: docs/map/files-1.md and docs/map/ops-3.md describe the green-tree fallback (the docs impact of the hook change)
- 2026-11-25T15:43:30Z decide: the _committed rev argument is reverted (dead: the entry's green load reaches every in-library import through its finder); the log says HEAD did not load
- 2026-11-25T16:42:27Z scope widened (T-5085): plugin/tests/test_fast_equiv.py, plugin/native/crates/sampo-fast/build.rs, src/main.rs: the hook now loads lib/sampo/greenref.py (WATCHED needs it) and hooks._credential_read changed in its exception path, so its MIRRORS hash is re-checked (Rust decides no fallback path) and set to 37a560ac5a7b
- 2026-11-25T16:42:28Z set scope=['plugin/hooks/hook', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_hook_green_fallback.py', 'plugin/tests/test_fast_equiv.py', 'plugin/native/crates/sampo-fast/build.rs', 'plugin/native/crates/sampo-fast/src/main.rs']
- 2026-11-25T16:46:33Z set scope=['plugin/hooks/hook', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_hook_green_fallback.py', 'plugin/tests/test_fast_equiv.py', 'plugin/native/crates/sampo-fast/build.rs', 'plugin/native/crates/sampo-fast/src/main.rs', 'docs/map/files-1.md', 'docs/map/ops-3.md']
- 2026-11-25T16:46:34Z scope: docs/map/files-1.md and docs/map/ops-3.md updated for the green-ref fallback (the hook entry row and the guard fallback paragraph)
- 2026-11-25T16:48:22Z affected tests waived: lane worker cannot run the full gate (T-6441); affected set is 82% of tests; the merge's full gate covers this tree; the targeted suites above ran green, and test_guard's LaneAutoFocus and DataPythonA
- 2026-11-25T16:48:33Z done
- 2026-11-25T16:48:46Z committed e275a8655 (9 files)
- 2026-11-25T17:42:20Z lane removed: ~/.claude/foreman.lanes/T-5085 (branch foreman/T-5085 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5088 [FEATURE M, planned, 2 steps] A guard or gate that raises on the live tree is answered by the green tree
- T-6158 [FEATURE M, done, 3 steps] Sampo does a builder's bookkeeping, so the builder only reads, edits and runs tests. (1)… — lesson: Bookkeeping a builder does by hand …
- T-4239 [PERFORMANCE M, done, 4 steps] Fast path part 1: the land never waits for a ship; every land line carries its time — lesson: core.mirror_env renames SAMPO_X to FO…
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
- similar finished tasks took 3–4 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_rules.py, plugin/tests/test_agents.py, plugin/tests/test_audit.py, plugin/tests/test_audit_run.…
## Preflight
Changed in scope since this was planned (2026-11-19): plugin/lib/sampo/hooks.py; re-ground the plan against them before editing
## Lessons
- a fallback that reads a second copy needs its own mirror-hash and WATCHED entries: a new import in hooks.py changes what the hook loads, so fast-equiv fails until WATCHED and MIRRORS are updated
## Files touched
- plugin/hooks/hook
- plugin/lib/sampo/hooks.py
- plugin/tests/test_hook_green_fallback.py
- docs/map/files-1.md
- docs/map/ops-3.md
- plugin/tests/test_fast_equiv.py
- plugin/native/crates/sampo-fast/build.rs
- plugin/native/crates/sampo-fast/src/main.rs
