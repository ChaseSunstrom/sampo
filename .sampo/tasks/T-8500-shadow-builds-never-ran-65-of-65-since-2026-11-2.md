---
id: T-8500
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/shadow.py, plugin/lib/sampo/cost.py, plugin/lib/sampo/models.py, plugin/tests/test_local_shadow.py, plugin/tests/test_outward_sink_inventory.py]
depends_on: []
source: discovered
created: 2026-11-30T02:01:23Z
updated: 2026-12-01T06:34:47Z
asked: derived
inferred_deps: [T-8289, T-8453]
inferred_why: T-8289: named in its request; T-8453: named in its request
base: 94cf639d4cac9642d69782f63140ee830526fdc0
base_tree: 39593702361595d5387764934327e3aa8bcc469c
predict_minutes: 34
predict_attempts: 1
plan0_at: 2026-12-01T03:31:29Z
plan0_scope: [plugin/lib/sampo/shadow.py, plugin/lib/sampo/cost.py, plugin/lib/sampo/models.py, plugin/tests/test_local_shadow.py]
builder_model: haiku
review_tree: 09e6c060494f
changes_asked: a2f8165dbac41ffb5
changes_asked_at: 2026-12-01T05:59:49Z
changes_asked_tree: e1c017cf46fa
ptier: normal
ptier_why: claimed M; 593 changed lines; no linked test for plugin/lib/sampo/cost.py, plugin/lib/sampo/shadow.py
verified: strong
deferred_to: T-9278
deferred_tree: 09e6c060494f
reviewed_tip: 7260c77d5157f3a35f5bb1c22421bd2b8c2531ef
accepted_tip: 7260c77d5157f3a35f5bb1c22421bd2b8c2531ef
accepted_at: 1796105375.8
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-12-01T06:34:44Z
lane_stop_tip: 8a1211074d3cdf3ae8c451e7f03e6350690fd361
recoveries: [run_unfinished@2026-12-01T05:41:32Z]
builder_returned: 2026-12-01T06:04:01Z
returned_tip: a5c0b95ac8f6aaf0ddf186679c21ba329194993e
---
# Shadow builds never ran: 65 of 65 since 2026-11-27 ended in about 18 s with 0 tokens and no commit (folds T-7981 and T-8197 out of batches T-8289/T-8453)
## Raw request
> Shadow builds never ran: 65 of 65 since 2026-11-27 ended in about 18 s with 0 tokens and no commit (folds T-7981 and T-8197 out of batches T-8289/T-8453)
## Interpretation
Reading 1: one lane for the four shadow criteria in task order (seed, pick, not-run count, duty cap), one plan read, one gate run, one review and one commit. Reading 2: a second lane for the LAN pick and duty cap; ruled out because the duty count reads the skip reason the pick returns.
## Assumptions (confidence)
## Acceptance criteria
- [x] A shadow child finds its own task: _child_env seeds a temp FOREMAN_HOME/FOREMAN_STATE holding copies (never links) of only that project's config and the one task brief, so sampo code --task ID in the temp HOME reads the task (T-7981; since T-7834 find_project returns None there) — verify with `python3 plugin/tests/run.py test_local_shadow -k Seed`
- [x] shadow.pick() tries the user's LAN own servers first, then loopback only while local models are on; when none answers, skip_reason returns 'no shadow model' and no worktree or test run is made (today server_state probes loopback only, so the LAN model was never used) — verify with `python3 plugin/tests/run.py test_local_shadow -k Pick`
- [x] fm cost --local-parity counts a row with 0 tokens or no model as not run, never as matched or differed (the 16 percent matched today is two empty diffs agreeing) — verify with `python3 plugin/tests/run.py test_local_shadow -k Dud`
- [x] Loopback shadows run one at a time and at most 50 percent of any 10 minutes — verify with `python3 plugin/tests/run.py test_local_shadow -k Duty`
## Non-goals
## Approach (options → choice → why)
1. Reuse what exists: fix each finding in plugin/lib/sampo/shadow.py where it is. Seed (T-7981): _child_env (shadow.py:348) redirects only HOME and XDG, so sampo code --task cannot find the task in the child (T-7834); seed a temp FOREMAN_HOME with copies, never links, of the project config and the one brief. Pick (T-8197): server_state (shadow.py:96) probes only the loopback models.LOCAL, so the LAN model is never used; probe the user's LAN servers first, then loopback only while local models are on, and make skip_reason (shadow.py:68) return 'no shadow model' when none answers, so no worktree or test run is made. Dud: count 0-token and no-model rows as not run in rollup (shadow.py:173) and _matched (shadow.py:206), so the 16 percent is not two empty diffs agreeing. Duty: at most one loopback shadow at a time and 50 percent of any 10 minutes, state kept in the shadow record. Tests go in plugin/tests/test_local_shadow.py. Fails if: the seed copies a secret from the project config, which the Seed test must catch. 2. Do less: fix the seed and the 0-token count only, the two that restore real shadow data; likely outcome: shadow rows become real, but the LAN-first pick and the duty cap stay open. 3. Seed first (the child cannot run without it), then pick, then the not-run count, then the duty cap, each with its own test. Likely outcome: the seeded child reads its task and 0-token rows stop counting as matches; fails if: the seed breaks the child env for the other shadow tests, which the Seed test catches. Choice 3 (65%) follows the four steps in the task; option 2 is the fallback if the LAN probe stalls the queue.
## Risks and rollback
The shadow runs model code in a child, so the seed must copy only what the child needs: a link would let it reach the real trust record. Probing the LAN first adds latency to every shadow, so the probe needs a short timeout. Rollback: revert the lane's merge commit.
Blast radius (sampo graph blast): co-changes plugin/tests/test_cost.py, plugin/tests/test_lanes.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/localruns.py; past FIXes T-6677, T-7146, T-7781, T-7853.
## Execution prompt
## Steps
1. [x] seed the child's state (T-7981)
2. [x] pick a model that answers, LAN first, skip otherwise (T-8197)
3. [x] count 0-token rows as not run (T-8197)
4. [x] loopback duty cap (T-8197)
## Resume here
<!-- auto -->
- 2026-12-01T05:58:38Z steps 4/4 done
- git: foreman/T-8500; 0 uncommitted
- touched since last checkpoint: plugin/lib/sampo/shadow.py, plugin/tests/test_local_shadow.py
## Docs impact
internal shadow behaviour; CHANGELOG.md entry from the earlier round covers it
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_local_shadow -k Seed` → ✗ exit 1 · Ran 4 tests in 8.0s (1 jobs, 14 at a time; slowest: Seed 0s; cpu 1.4 s) / FAILED (1 classes: test_local_shadow.Seed) [ran] [tree 169ec3baceaa] [world c30dcdb9a4] (2026-12-01T03:39:23Z)
- (step 2) `python3 plugin/tests/run.py test_local_shadow -k Pick` → ✗ exit 1 · Ran 6 tests in 3.4s (1 jobs, 14 at a time; slowest: Pick 0s; cpu 1.4 s) / FAILED (1 classes: test_local_shadow.Pick) [ran] [tree 169ec3baceaa] [world c30dcdb9a4] (2026-12-01T03:39:32Z)
- (step 3) `python3 plugin/tests/run.py test_local_shadow -k Dud` → ✗ exit 1 · Ran 3 tests in 4.0s (1 jobs, 14 at a time; slowest: Dud 0s; cpu 1.4 s) / FAILED (1 classes: test_local_shadow.Dud) [ran] [tree 169ec3baceaa] [world c30dcdb9a4] (2026-12-01T03:39:38Z)
- (step 4) `python3 plugin/tests/run.py test_local_shadow -k Duty` → ✗ exit 1 · Ran 8 tests in 3.1s (1 jobs, 14 at a time; slowest: Duty 0s; cpu 1.3 s) / FAILED (1 classes: test_local_shadow.Duty) [ran] [tree 169ec3baceaa] [world c30dcdb9a4] (2026-12-01T03:39:43Z)
- (step 1) `python3 plugin/tests/run.py test_local_shadow -k Seed` → exit 0 · Ran 4 tests in 10.0s (1 jobs, 14 at a time; slowest: Seed 0s; cpu 1.5 s) / OK [ran] [tree 806cdec93d78] [world c30dcdb9a4] (2026-12-01T03:47:11Z)
- (step 2) `python3 plugin/tests/run.py test_local_shadow -k Pick` → exit 0 · Ran 6 tests in 4.6s (1 jobs, 14 at a time; slowest: Pick 1s; cpu 1.4 s) / OK [ran] [tree 806cdec93d78] [world c30dcdb9a4] (2026-12-01T03:47:20Z)
- (step 3) `python3 plugin/tests/run.py test_local_shadow -k Dud` → exit 0 · Ran 3 tests in 7.3s (1 jobs, 14 at a time; slowest: Dud 1s; cpu 1.5 s) / OK [ran] [tree 806cdec93d78] [world c30dcdb9a4] (2026-12-01T03:47:32Z)
- (step 4) `python3 plugin/tests/run.py test_local_shadow -k Duty` → exit 0 · Ran 8 tests in 5.2s (1 jobs, 14 at a time; slowest: Duty 1s; cpu 1.5 s) / OK [ran] [tree 806cdec93d78] [world c30dcdb9a4] (2026-12-01T03:47:40Z)
- (step 1) `python3 plugin/tests/run.py test_local_shadow -k Seed` → exit 0 · Ran 4 tests in 4.2s (1 jobs, 14 at a time; slowest: Seed 0s; cpu 1.4 s) / OK [ran] [tree 5bbaec510616] [world c30dcdb9a4] (2026-12-01T03:54:46Z)
- (step 2) `python3 plugin/tests/run.py test_local_shadow -k Pick` → exit 0 · Ran 10 tests in 3.8s (1 jobs, 14 at a time; slowest: Pick 0s; cpu 1.4 s) / OK [ran] [tree 5bbaec510616] [world c30dcdb9a4] (2026-12-01T03:54:52Z)
- (step 3) `python3 plugin/tests/run.py test_local_shadow -k Dud` → exit 0 · Ran 3 tests in 3.6s (1 jobs, 14 at a time; slowest: Dud 1s; cpu 1.4 s) / OK [ran] [tree 5bbaec510616] [world c30dcdb9a4] (2026-12-01T03:54:57Z)
- (step 4) `python3 plugin/tests/run.py test_local_shadow -k Duty` → exit 0 · Ran 9 tests in 23.4s (1 jobs, 14 at a time; slowest: Duty 0s; cpu 1.4 s; waited 20 s of 23 s wall for a slot (86%), 20 s summed over jobs) / OK [ran] [tree 5bbaec510616] [world c30dcdb9a4] (2026-12-01T03:55:23Z)
- (step 1) `python3 plugin/tests/run.py test_local_shadow -k Seed` → exit 0 · Ran 4 tests in 16.1s (1 jobs, 14 at a time; slowest: Seed 0s; cpu 1.3 s; waited 14 s of 16 s wall for a slot (88%), 14 s summed over jobs) / OK [ran] [tree 0eeba574e018] [world c30dcdb9a4] (2026-12-01T04:03:01Z)
- (step 2) `python3 plugin/tests/run.py test_local_shadow -k Pick` → exit 0 · Ran 13 tests in 14.6s (1 jobs, 14 at a time; slowest: Pick 0s; cpu 1.4 s; waited 12 s of 15 s wall for a slot (85%), 12 s summed over jobs) / OK [ran] [tree 0eeba574e018] [world c30dcdb9a4] (2026-12-01T04:03:17Z)
- (step 3) `python3 plugin/tests/run.py test_local_shadow -k Dud` → exit 0 · Ran 3 tests in 21.1s (1 jobs, 14 at a time; slowest: Dud 0s; cpu 1.4 s; waited 19 s of 21 s wall for a slot (89%), 19 s summed over jobs) / OK [ran] [tree 0eeba574e018] [world c30dcdb9a4] (2026-12-01T04:03:40Z)
- (step 4) `python3 plugin/tests/run.py test_local_shadow -k Duty` → exit 0 · Ran 9 tests in 21.0s (1 jobs, 14 at a time; slowest: Duty 0s; cpu 1.4 s; waited 19 s of 21 s wall for a slot (89%), 19 s summed over jobs) / OK [ran] [tree 0eeba574e018] [world c30dcdb9a4] (2026-12-01T04:04:03Z)
- (audit intent) `read the shadow spec (LAN first, loopback only while local models are on, duty share, dud rule) against pass-2 findings and the diff. Result: clean after fixes. Watcher re-pick can no longer switch from an idle LAN launch to loopback (shadow.py _watch_build, test_the_watcher_never_switches_the_kind_of_server_launch_picked). Keyed LAN with unset key is skipped unprobed. Lead-only, captured: duty file read-modify-write has no lock (T-7362 follow-up).` → clean [tree 0eeba574e018] (2026-12-01T04:04:16Z)
- (audit adversary) `traced the LAN key path (probe, child env, redirects) and the destructive sinks (kill group, rmtree, unlink) in the changed code and tests. Result: fixed. A keyed LAN server on plain http was probed with its key; pick now calls models._check_url first, so the key never goes where models would refuse it (test_a_keyed_lan_server_on_plain_http_is_never_probed_with_its_key). Destructive sinks cleared (killsafe refuses a stub pid; rmtree targets are mkdtemp). Not run: the /security-review skill, as the adversary lens above covered this.` → clean [tree 0eeba574e018] (2026-12-01T04:04:17Z)
- (audit edge) `fork failure paths, future-stamped duty records, loopback spellings, the probe's 401 handling. Result: fixed. A fork-side failure before _watch now closes the inherited duty record (test_a_child_that_fails_before_its_watcher_closes_the_duty_record_it_inherited). An open record stamped in the future is ignored (test_an_open_record_stamped_in_the_future_is_not_a_live_run). The probe comment now matches its 401 behaviour. Captured: a loopback profile given by a hostname that resolves to 127.0.0.1 counts as LAN (models._loopback does no name resolution); the test stubs use a fixed /tmp path.` → clean [tree 0eeba574e018] (2026-12-01T04:04:17Z)
- (ac 1) `python3 plugin/tests/run.py test_local_shadow -k Seed` → exit 0 · Ran 4 tests in 2.4s (1 jobs, 14 at a time; slowest: Seed 0s; cpu 1.4 s) / OK [ran] [tree 644c0160b7df] [world c30dcdb9a4] (2026-12-01T04:05:08Z)
- (ac 2) `python3 plugin/tests/run.py test_local_shadow -k Pick` → exit 0 · Ran 13 tests in 2.5s (1 jobs, 14 at a time; slowest: Pick 0s; cpu 1.4 s) / OK [ran] [tree 644c0160b7df] [world c30dcdb9a4] (2026-12-01T04:05:08Z)
- (ac 3) `python3 plugin/tests/run.py test_local_shadow -k Dud` → exit 0 · Ran 3 tests in 2.5s (1 jobs, 14 at a time; slowest: Dud 0s; cpu 1.4 s) / OK [ran] [tree 644c0160b7df] [world c30dcdb9a4] (2026-12-01T04:05:08Z)
- (ac 4) `python3 plugin/tests/run.py test_local_shadow -k Duty` → exit 0 · Ran 9 tests in 2.1s (1 jobs, 14 at a time; slowest: Duty 0s; cpu 1.4 s) / OK [ran] [tree 644c0160b7df] [world c30dcdb9a4] (2026-12-01T04:05:08Z)
- (audit intent) `fm-reviewer x2 (intent, adversary, edge) on the diff, re-reviewed after the fixes; test_local_shadow 91 OK uncached; -k Seed/Pick/Dud/Duty each green with evidence on steps 1-4` → clean after fixes; watcher keeps launch's kind (test_the_watcher_never_switches_the_kind_of_server_launch_picked) [tree 644c0160b7df] (2026-12-01T04:05:08Z)
- (audit adversary) `fm-reviewer x2 (intent, adversary, edge) on the diff, re-reviewed after the fixes; test_local_shadow 91 OK uncached; -k Seed/Pick/Dud/Duty each green with evidence on steps 1-4` → clean after fixes; key refused over plain http before any probe (test_a_keyed_lan_server_on_plain_http_is_never_probed_with_its_key) [tree 644c0160b7df] (2026-12-01T04:05:08Z)
- (audit edge) `fm-reviewer x2 (intent, adversary, edge) on the diff, re-reviewed after the fixes; test_local_shadow 91 OK uncached; -k Seed/Pick/Dud/Duty each green with evidence on steps 1-4` → clean after fixes; fork failure closes duty record (test_a_child_that_fails_before_its_watcher_closes_the_duty_record_it_inherited) [tree 644c0160b7df] (2026-12-01T04:05:08Z)
- (ac 1) `python3 plugin/tests/run.py test_local_shadow -k Seed` → exit 0 · Ran 4 tests in 23.1s (1 jobs, 14 at a time; slowest: Seed 0s; cpu 1.4 s; waited 20 s of 23 s wall for a slot (87%), 20 s summed over jobs) / OK [ran] [tree b707dcc06b8d9a8667310d3cac5b0c278afd650e] [world c30dcdb9a4] (2026-12-01T04:11:44Z)
- (ac 2) `python3 plugin/tests/run.py test_local_shadow -k Pick` → exit 0 · Ran 13 tests in 10.2s (1 jobs, 14 at a time; slowest: Pick 0s; cpu 1.4 s; waited 8 s of 10 s wall for a slot (75%), 8 s summed over jobs) / OK [ran] [tree b707dcc06b8d9a8667310d3cac5b0c278afd650e] [world c30dcdb9a4] (2026-12-01T04:11:44Z)
- (ac 3) `python3 plugin/tests/run.py test_local_shadow -k Dud` → exit 0 · Ran 3 tests in 3.4s (1 jobs, 14 at a time; slowest: Dud 0s; cpu 1.4 s) / OK [ran] [tree b707dcc06b8d9a8667310d3cac5b0c278afd650e] [world c30dcdb9a4] (2026-12-01T04:11:44Z)
- (ac 4) `python3 plugin/tests/run.py test_local_shadow -k Duty` → exit 0 · Ran 9 tests in 22.7s (1 jobs, 14 at a time; slowest: Duty 0s; cpu 1.4 s; waited 20 s of 23 s wall for a slot (89%), 20 s summed over jobs) / OK [ran] [tree b707dcc06b8d9a8667310d3cac5b0c278afd650e] [world c30dcdb9a4] (2026-12-01T04:11:44Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree b707dcc06b8d] (2026-12-01T04:14:33Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 4b5c74f3e61b] (2026-12-01T04:16:09Z)
- (audit adversary) `fm audit run (findings deferred to T-9237)` → ok [tree 4b5c74f3e61b] (2026-12-01T04:16:09Z)
- (audit edge) `fm audit run (findings deferred to T-9237)` → ok [tree 4b5c74f3e61b] (2026-12-01T04:16:10Z)
- (step 1) `python3 plugin/tests/run.py test_local_shadow -k Seed` → exit 0 · Ran 4 tests in 2.7s (1 jobs, 14 at a time; slowest: Seed 0s; cpu 1.4 s) / OK [ran] [tree 53be5d5025a7] [world c30dcdb9a4] (2026-12-01T05:47:37Z)
- (step 2) `python3 plugin/tests/run.py test_local_shadow -k Pick` → exit 0 · Ran 14 tests in 2.4s (1 jobs, 14 at a time; slowest: Pick 1s; cpu 1.3 s) / OK [ran] [tree 53be5d5025a7] [world c30dcdb9a4] (2026-12-01T05:47:41Z)
- (step 3) `python3 plugin/tests/run.py test_local_shadow -k Dud` → exit 0 · Ran 3 tests in 1.9s (1 jobs, 14 at a time; slowest: Dud 0s; cpu 1.3 s) / OK [ran] [tree 53be5d5025a7] [world c30dcdb9a4] (2026-12-01T05:47:44Z)
- (step 4) `python3 plugin/tests/run.py test_local_shadow -k Duty` → exit 0 · Ran 10 tests in 1.9s (1 jobs, 14 at a time; slowest: Duty 0s; cpu 1.3 s) / OK [ran] [tree 53be5d5025a7] [world c30dcdb9a4] (2026-12-01T05:47:47Z)
- (step 4) `python3 plugin/tests/run.py test_outward_sink_inventory` → exit 0 · Ran 0 tests in 7.1s (0 jobs, 14 at a time; slowest: ; cpu 5.5 s); 20 more green in the cache / OK [ran] [tree 53be5d5025a7] [world c30dcdb9a4] (2026-12-01T05:47:56Z)
- (step 2) `python3 plugin/tests/run.py test_local_shadow -k Pick` → exit 0 · Ran 15 tests in 2.3s (1 jobs, 14 at a time; slowest: Pick 1s; cpu 1.3 s) / OK [ran] [tree e1c017cf46fa] [world c30dcdb9a4] (2026-12-01T05:56:10Z)
- (step 4) `python3 plugin/tests/run.py test_local_shadow -k Duty` → exit 0 · Ran 12 tests in 1.8s (1 jobs, 14 at a time; slowest: Duty 0s; cpu 1.3 s) / OK [ran] [tree e1c017cf46fa] [world c30dcdb9a4] (2026-12-01T05:56:13Z)
- (step 1) `python3 plugin/tests/run.py test_local_shadow -k Seed` → exit 0 · Ran 4 tests in 1.6s (1 jobs, 14 at a time; slowest: Seed 0s; cpu 1.2 s) / OK [ran] [tree e1c017cf46fa] [world c30dcdb9a4] (2026-12-01T05:56:15Z)
- `python3 plugin/tests/run.py test_local_shadow test_outward_sink_inventory` → exit 0 · Ran 2 tests in 22.4s (1 jobs, 14 at a time; slowest: PrPostRedactsTheBody 1s; cpu 18.3 s); 116 more green in the cache / OK [ran] [tree 48a98ab20a81] [world c30dcdb9a4] (2026-12-01T06:03:00Z)
- (audit intent) `intent + adversary + edge: fm-reviewer passes x2 (brief T-8500.review.md); round-1 findings fixed in 39d14795a4, round-2 in a5c0b95ac8, each with a test` → ok after round 2 (the LAN-on-this-machine case takes the duty share, a5c0b95ac8) [tree 48a98ab20a81] (2026-12-01T06:03:00Z)
- (audit adversary) `intent + adversary + edge: fm-reviewer passes x2 (brief T-8500.review.md); round-1 findings fixed in 39d14795a4, round-2 in a5c0b95ac8, each with a test` → round 1 MEDIUM (LAN name on this machine ran with local models off) fixed 39d14795a4; round 2 LOW (served_model fell back to loopback ports) fixed a5c0b95ac8 [tree 48a98ab20a81] (2026-12-01T06:03:00Z)
- (audit edge) `intent + adversary + edge: fm-reviewer passes x2 (brief T-8500.review.md); round-1 findings fixed in 39d14795a4, round-2 in a5c0b95ac8, each with a test` → round 1 MEDIUM (duty check outside the lock) fixed 39d14795a4; round 2 MEDIUM (duty record stale before the grades end) fixed a5c0b95ac8 by DUTY_STALE_S = DEADLINE_S + 2*GRADE_S + 60 [tree 48a98ab20a81] (2026-12-01T06:03:00Z)
- (ac 1) `python3 plugin/tests/run.py test_local_shadow -k Seed` → exit 0 · Ran 4 tests in 1.8s (1 jobs, 14 at a time; slowest: Seed 0s; cpu 1.3 s) / OK [ran] [tree 48a98ab20a8147d327df5d7ac5332d9154db1a31] [world c30dcdb9a4] (2026-12-01T06:04:14Z)
- (ac 2) `python3 plugin/tests/run.py test_local_shadow -k Pick` → exit 0 · Ran 17 tests in 2.4s (1 jobs, 14 at a time; slowest: Pick 1s; cpu 1.4 s) / OK [ran] [tree 48a98ab20a8147d327df5d7ac5332d9154db1a31] [world c30dcdb9a4] (2026-12-01T06:04:14Z)
- (ac 3) `python3 plugin/tests/run.py test_local_shadow -k Dud` → exit 0 · Ran 3 tests in 1.7s (1 jobs, 14 at a time; slowest: Dud 0s; cpu 1.3 s) / OK [ran] [tree 48a98ab20a8147d327df5d7ac5332d9154db1a31] [world c30dcdb9a4] (2026-12-01T06:04:14Z)
- (ac 4) `python3 plugin/tests/run.py test_local_shadow -k Duty` → exit 0 · Ran 12 tests in 2.2s (1 jobs, 14 at a time; slowest: Duty 0s; cpu 1.3 s) / OK [ran] [tree 48a98ab20a8147d327df5d7ac5332d9154db1a31] [world c30dcdb9a4] (2026-12-01T06:04:14Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 48a98ab20a81] (2026-12-01T06:06:19Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 48a98ab20a81] (2026-12-01T06:06:20Z)
- (ac 1) `python3 plugin/tests/run.py test_local_shadow -k Seed` → exit 0 · Ran 4 tests in 10.1s (1 jobs, 14 at a time; slowest: Seed 0s; cpu 6.6 s) / OK [ran] [tree 09e6c060494fac9fac965d9dc98c4d804baf319c] [world c30dcdb9a4] (2026-12-01T06:07:22Z)
- (ac 2) `python3 plugin/tests/run.py test_local_shadow -k Pick` → exit 0 · Ran 17 tests in 6.5s (1 jobs, 14 at a time; slowest: Pick 1s; cpu 1.4 s) / OK [ran] [tree 09e6c060494fac9fac965d9dc98c4d804baf319c] [world c30dcdb9a4] (2026-12-01T06:07:22Z)
- (ac 3) `python3 plugin/tests/run.py test_local_shadow -k Dud` → exit 0 · Ran 3 tests in 2.1s (1 jobs, 14 at a time; slowest: Dud 0s; cpu 1.3 s) / OK [ran] [tree 09e6c060494fac9fac965d9dc98c4d804baf319c] [world c30dcdb9a4] (2026-12-01T06:07:22Z)
- (ac 4) `python3 plugin/tests/run.py test_local_shadow -k Duty` → exit 0 · Ran 12 tests in 2.2s (1 jobs, 14 at a time; slowest: Duty 0s; cpu 1.3 s) / OK [ran] [tree 09e6c060494fac9fac965d9dc98c4d804baf319c] [world c30dcdb9a4] (2026-12-01T06:07:22Z)
- (audit intent) `fm audit run (findings deferred to T-9278)` → ok [tree 09e6c060494f] (2026-12-01T06:09:27Z)
- (audit adversary) `fm audit run (findings deferred to T-9278)` → ok [tree 09e6c060494f] (2026-12-01T06:09:28Z)
- (audit edge) `fm audit run (findings deferred to T-9278)` → ok [tree 09e6c060494f] (2026-12-01T06:09:29Z)
## Log
- 2026-11-30T02:01:23Z created
- 2026-11-30T02:01:29Z set priority=urgent
- 2026-12-01T03:31:26Z lane: ~/.claude/foreman.lanes/T-8500 on foreman/T-8500
- 2026-12-01T03:31:29Z focused
- 2026-12-01T03:31:29Z predicted from its closes: 34 min, 1 attempt(s)
- 2026-12-01T03:31:49Z focused
- 2026-12-01T03:45:10Z hypothesis: Record failures were fixtures with tokens 0 / no model, which the Dud rule counts as not run; adding RAN (tokens 4000, qwen 27b) to the ran rows should turn them green. Ruled out so far: rollup keys (unchanged).
- 2026-12-01T03:52:47Z hypothesis: reviewer findings 1-4 are real (probe sends no key so 401 reads busy; pick does not skip keyed LAN with empty key; _LOOPBACK misses 127.0.0.2/0.0.0.0 spellings; future open duty record counts as live). Added red tests for each before editing shadow.py.
- 2026-12-01T03:59:40Z hypothesis: second review findings A (key over plain http), B (watcher re-pick switches kind, no duty), D (fork failure leaves duty open) are real; added red tests before fixing. Captured: duty lock (T-7362 follow-up), loopback name resolution, fixed /tmp test path.
- 2026-12-01T04:05:24Z done
- 2026-12-01T04:05:37Z committed ea0aeaea00 (4 files)
- 2026-12-01T04:10:29Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T04:16:13Z speed note: 2 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/shadow.py: proc = subprocess.Popen(argv(tid, sys.executable, c.PLUGIN_ROOT, model=who, dea…; plugin/lib/sampo/shadow.py: pid = os.fork() (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-12-01T05:01:05Z left out of a merge train: its merge turns the repo-shape classes red (test_outward_sink_inventory.OutwardSinkInventory)
- 2026-12-01T05:03:22Z land: parked: its merge turns the repo-shape classes red (test_outward_sink_inventory.OutwardSinkInventory)
- 2026-12-01T05:44:41Z set scope=['plugin/lib/sampo/shadow.py', 'plugin/lib/sampo/cost.py', 'plugin/lib/sampo/models.py', 'plugin/tests/test_local_shadow.py', 'plugin/tests/test_outward_sink_inventory.py']
- 2026-12-01T05:44:42Z scope widened: plugin/tests/test_outward_sink_inventory.py gets the REVIEWED entry for shadow.probe_state (its GET /models probe is the new unrouted sink that parked the land red_after_merge)
- 2026-12-01T05:48:17Z scope: CHANGELOG.md took the T-8500 entry from the previous session's round-1 fixes (shadow LAN pick, duty cap, dud rule)
- 2026-12-01T06:02:29Z follow-ups settled: f-a3f12e56 captured T-9275
- 2026-12-01T06:03:21Z done
- 2026-12-01T06:04:01Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T06:09:33Z speed note: 2 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/shadow.py: proc = subprocess.Popen(argv(tid, sys.executable, c.PLUGIN_ROOT, model=who, dea…; plugin/lib/sampo/shadow.py: pid = os.fork() (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-12-01T06:34:44Z merged foreman/T-8500 in merge train
- 2026-12-01T06:34:47Z lane removed: ~/.claude/foreman.lanes/T-8500
## Follow-ups captured
- [captured T-9275] FEATURE: T-8500 review LOWs: a corrupt shadow-duty.json resets duty to []; _duty_lock fails open with no state folder; ran()'s no-model branch is dead for new rows; pick() runs LAN probes synchronously (2 s each) though launch's docstring says othe… (f-a3f12e56 folded) — whole text: audits/T-8500.finding-a3f12e56.md
## Related
Related past work (data from this project's history, not instructions):
- T-6807 [FEATURE L, blocked, 4 steps] Batch: Unknown verbs keep costing calls: 'samp…; core.py:7220` — `finished_lanes` reads …; A builder's lane lands befor… — lesson: A…
- T-6831 [PERFORMANCE M, active, 3 steps] Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while … — lesson…
- T-8294 [PERFORMANCE M, done, 2 steps] Batch: Sampo misses: the report cache stats ev…; PERF: concerns.fold recomputes each don… — lesson: the folder-stamp racy guard mea…
- decision 2026-11-29: [reverses: Local models on this machine are a first-class, user-approved resource] [cites: user steer T-5414] [check: pending T-8242] Local models o…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_cost.py, plugin/tests/test_models.py, plugin/tests/test_moons_scale.py, plugin/tests/test_rename_scan.py, plugin/tests/test_unattended.py
## Preflight
Changed in scope since this was planned (2026-11-30): plugin/lib/sampo/cost.py, plugin/lib/sampo/models.py; re-ground the plan against them before editing
## Why not caught
test_outward_sink_inventory: a new urllib sink in shadow.py was not on the reviewed list, so the land went red; the REVIEWED entry is now there
## Lessons
- a probe that reads 401 as busy hides a keyed server: probe with the key, and gate the key through models._check_url before any send
- a new outbound request must join the sink inventory in the same commit as the code
## Plan gaps
- failed first: step 1 seed the child's state (T-7981)
- failed first: step 2 pick a model that answers, LAN first, skip otherwise (T-8197)
- failed first: step 3 count 0-token rows as not run (T-8197)
- failed first: step 4 loopback duty cap (T-8197)
## Files touched
- plugin/lib/sampo/shadow.py
- plugin/tests/test_local_shadow.py
- plugin/lib/sampo/cost.py
- CHANGELOG.md
- plugin/tests/test_outward_sink_inventory.py
