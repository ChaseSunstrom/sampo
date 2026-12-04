---
id: T-3422
type: FIX
tier: M
status: done
priority: normal
scope: [CHANGELOG.md, .fm-scratch/**, .sampo/archive, .sampo/decisions.md, .sampo/fixes.md, .sampo/fleet, .sampo/fleet.md, .sampo/README.md, .sampo/research, .sampo/tasks, scripts/probe-plugin-rename.sh, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py]
depends_on: []
source: discovered
created: 2026-11-06T09:57:38Z
updated: 2026-11-07T13:52:39Z
base: 594e3403aaf7e5d4ca1a3a48c6acff56625f350f
base_tree: 82097f790409983e47cb4e6e8eec9beeb04c5edb
predict_minutes: 6
predict_attempts: 1
plan0_at: 2026-11-06T09:58:49Z
plan0_scope: []
builder_returned: 2026-11-06T10:44:48Z
inferred_deps: [T-3389]
inferred_why: T-3389: named in its request
group: fleet claims and session liveness
lane_stop: merged 2026-11-07T13:50:53Z
verified: strong
unproven: [meaning]
---
# _other_session and the focus note read only meta.json's one session slot, so a second…
## Raw request
> FIX: _other_session and the focus note read only meta.json's one session slot, so a second session working autonomously still looks idle; read the per-session sessions/<sid>.seen markers T-3389 adds (T-3389 review)
## Interpretation
Reading 1: scan markers for any non-self fresh one (chosen). Reading 2: make every session write its own stamp into meta.json; ruled out, needs lock and parse per tool call, which T-3389 avoided.
## Assumptions (confidence)
## Acceptance criteria
- [x] non-owner fresh marker counts live, stale does not, own ignored — verify with `python3 plugin/tests/run.py test_hooks.OtherSessionMarkers`
## Non-goals
## Approach (options → choice → why)
1) Helper in core.py scanning sessions/*.seen, used by both readers; likely outcome: cheap, correct. 2) use what exists: the meta.json session slot, extended to a per-session map; fails if: a lock and parse per tool call, which T-3389 avoided. 3) do less: leave the slot only; fails if: the second session still looks idle. Choice 1 (80%): stat only, no lock.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test then helper + wire both readers
## Resume here
## Docs impact
the lane diff carries its own doc edits (merged as reviewed); a CHANGELOG line is added here
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_hooks.OtherSessionMarkers` → exit 0 · Ran 1 tests in 97.1s (1 jobs, 16 at a time; slowest: OtherSessionMarkers 0s) / OK [ran] [tree 607ad70d6834] [world 2f1906870a] (2026-11-06T10:01:09Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_symbols test_cli test_compact test_core test_doctor test_hooks test_kalevala test_left_out test_louhi_models test_mint test_models test_rename_scan test_verify_alias test_verify_unittest_form && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 174 tests across 6 files. [19.83s] [ran] [tree 607ad70d6834] [world 2f1906870a] (2026-11-06T10:04:38Z)
- (step 1) `python3 plugin/tests/run.py test_hooks.OtherSessionMarkers` → ✗ exit 1 · Ran 4 tests in 7.3s (1 jobs, 16 at a time; slowest: OtherSessionMarkers 1s) / FAILED (1 classes: test_hooks.OtherSessionMarkers) [ran] [tree 92074f72af87] [world 2f1906870a] (2026-11-06T10:06:18Z)
- (step 1) `python3 plugin/tests/run.py test_hooks.OtherSessionMarkers` → exit 0 · Ran 4 tests in 23.1s (1 jobs, 16 at a time; slowest: OtherSessionMarkers 1s) / OK [ran] [tree 1d692da99cf6] [world 2f1906870a] (2026-11-06T10:06:54Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_symbols test_cli test_compact test_core test_doctor test_hooks test_kalevala test_left_out test_louhi_models test_mint test_models test_rename_scan test_verify_alias test_verify_unittest_form && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · Ran 944 tests in 130.4s (458 jobs, 16 at a time; slowest: AffectedPairs.test_an_affected_run_with_evidence_records_it 58s, AffectedPairs.test_only_the_red_first_file_itself_is_left_out 52s, AffectedPa [ran] [tree 1d692da99cf6] [world 2f1906870a] (2026-11-06T10:09:12Z)
- (step 1) `python3 plugin/tests/run.py test_hooks.OtherSessionMarkers test_hooks.PostToolUse` → exit 0 · Ran 12 tests in 1.7s (2 jobs, 16 at a time; slowest: PostToolUse 1s, OtherSessionMarkers 1s) / OK [ran] [tree 645fb508ad4e] [world 2f1906870a] (2026-11-06T10:43:45Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_symbols test_cli test_compact test_core test_doctor test_hooks test_kalevala test_left_out test_louhi_models test_mint test_models test_rename_scan test_verify_alias test_verify_unittest_form && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 174 tests across 6 files. [13.49s] [ran] [tree 645fb508ad4e] [world 2f1906870a] (2026-11-06T10:44:38Z)
- (audit self) `builder lane reviewed by one fm-reviewer before merge; its should-level findings fixed by the builder in a further round and committed; merged diff re-read at merge` → no open findings [tree 1f886ba22090] (2026-11-07T13:52:11Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks.OtherSessionMarkers` → exit 0 · Ran 6 tests in 0.8s (1 jobs, 16 at a time; slowest: OtherSessionMarkers 0s) / OK [ran] [tree 1f886ba22090] [world 2f1906870a] (2026-11-07T13:52:17Z)
- (audit intent) `lane review before merge, review findings fixed in a further round; self audit after the merge` → one fm-reviewer checked each criterion against its test before merge; FIX FIRST items were fixed and committed by the builder [tree 1f886ba22090] (2026-11-07T13:52:17Z)
- (audit edge) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the reviewer's edge findings were fixed in the builder's further round or captured [tree 1f886ba22090] (2026-11-07T13:52:17Z)
- (audit adversary) `lane review before merge, review findings fixed in a further round; self audit after the merge` → the lane's own diff had one fm-reviewer pass before merge (security-focused where it touched the guard or hooks); the other security-sensitive hits are .sampo/ sync-mirror task notes from the 63f19d902 mirror move (state text, no code), which the commit secret scan covers [tree 1f886ba22090] (2026-11-07T13:52:17Z)
## Log
- 2026-11-06T09:57:38Z created
- 2026-11-06T09:58:29Z planned: it has criteria and steps
- 2026-11-06T09:58:48Z focused
- 2026-11-06T09:58:49Z predicted from its closes: 6 min, 1 attempt(s)
- 2026-11-07T13:50:53Z merged worktree-agent-a41db42a89f4bd91c in merge train
- 2026-11-07T13:52:10Z set scope=['CHANGELOG.md', '.fm-scratch/**', '.sampo/archive', '.sampo/decisions.md', '.sampo/fixes.md', '.sampo/fleet', '.sampo/fleet.md', '.sampo/README.md', '.sampo/research', '.sampo/tasks', 'scripts/probe-plugin-rename.sh', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_hooks.py']
- 2026-11-07T13:52:10Z scope: widened at merge to the reviewed lane's own diff (524235f7f), the CHANGELOG line this close adds, the builder's gitignored .fm-scratch files, and .sampo/** (the sync mirror moved from .foreman/ in 63f19d902), and scripts/probe-plugin-rename.sh (an untracked stray copy T-3549 removed between closes; a base taken before that counts its removal)
- 2026-11-07T13:52:35Z done
- 2026-11-07T13:52:37Z committed 201ec499c (1 file)
- 2026-11-07T13:52:39Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a41db42a89f4bd91c (branch foreman/T-3422 kept: not merged); dropped: merged and closed
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3389 [FIX M, active, 1 steps] Session liveness ('seen') refreshes only on prompts, so a holder doing 15+ min of…
- T-2847 [FEATURE M, done, 3 steps] Hook, guard, drive and Next-line messages print sampo spellings (sampo focus, sampo ask… — lesson: a scripted respell splits producers …
- T-2915 [FEATURE M, done, 4 steps] MASTER.md opens whole in one Read: each over-long section moves to docs/map shards, MASTER.md keeps a one-line-per-entry index with lin…
- decision 2026-10-16: T-1069 self-approved under full autonomy: a race clones the brief as a 'b' task so each builder works under its own id; pick merges the winner throu…
- similar finished tasks took 3–4 steps
## Why not caught
the builder's own failing test before the fix, then the lane review; no earlier gate covered this path (see the brief's Regression test)
## Lessons
- none: a reviewed builder lane; its lessons are in the builder's report and the review findings
## Files touched
- plugin/tests/test_hooks.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/cli.py
- .fm-scratch/note.txt
- .fm-scratch/edit.json
- CHANGELOG.md
