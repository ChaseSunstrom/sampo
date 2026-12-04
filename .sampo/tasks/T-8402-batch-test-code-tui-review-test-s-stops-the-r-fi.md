---
id: T-8402
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/drill.py, plugin/lib/sampo/shadow.py, plugin/lib/fmcodetui.py, plugin/tests/test_code_tui.py, plugin/tests/test_drill.py, plugin/lib/sampo/release.py]
depends_on: []
source: followup
created: 2026-11-29T23:27:33Z
updated: 2026-12-01T03:24:27Z
asked: derived
batch: [T-7221, T-7503, T-7504, T-7505, T-7506, T-7547, T-7578, T-8203]
inferred_deps: [T-5831, T-6300, T-6831]
inferred_why: T-5831: named in its request; T-6300: named in its request; T-6831: named in its request
---
# Batch: test_code_tui.Review.test_s_stops_the_r…; FIX: no-lead drill: an overlapping run'…; FIX: no-lead drill: a night …
## Raw request
> T-7221: test_code_tui.Review.test_s_stops_the_run_and_r_resumes_its_task: the stop key never calls killpg on the run's pid (not in T-6300's diff; base not re-run)
> (a follow-up captured on T-6300)
> T-7503: FIX: no-lead drill: an overlapping run's 'another fm run is already working' is filed as a run stop; treat it as a skip (T-5771 review, LOW, plausible)
> T-7504: FIX: no-lead drill: a night re-runs a stuck S task every night (one headless session each) because ready_s never skips a task that already has an open no-lead stop; skip it or cap the retries (T-5771 review, MEDIUM, confirmed)
> (a follow-up captured on T-5771)
> T-7505: FIX: no-lead drill dedupe: _norm_reason masks digits only, so hex or tmp tokens split one gap into many keys; mask hex ids and path tokens too (T-5771 review, MEDIUM, plausible)
> (a follow-up captured on T-5771)
> T-7506: FIX: sampo drill no-lead --task <closed id> exits 0 with ok false; return non-zero (T-5771 review, LOW, confirmed)
> (a follow-up captured on T-5771)
> T-7547: killpg with a non-zero signal in lib/sampo/drill.py:468 and lib/sampo/shadow.py:462 fails test_killguard TheShape (T-5900 shape; not from T-5831)
> (a follow-up captured on T-5831)
> T-7578: a blocked task whose lane landed is unblocked to planned (the blocked review's retry): it should go to the close retry, never back to a fresh build; T-7369 guards the pool, not the unblock
> (a follow-up captured on T-7369)
> T-8203: FIX: a ship's overlapping known-red classes run once: _baseline_red_first skips classes _red_first already ran green (T-6831 review, edge LOW)
## Interpretation
Reading 1: do T-7221, T-7503, T-7504, T-7505, T-7506, T-7547, T-7578, T-8203 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8402. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-7221: the stop key stops the run's process group and resumes its task — verify with `python3 plugin/tests/run.py test_code_tui`
- [ ] T-7503: an overlapping run's refusal is a skip, not a run stop — verify with `python3 plugin/tests/run.py test_drill`
- [ ] T-7504: a stuck S task with an open no-lead stop is skipped by ready_s — verify with `python3 plugin/tests/run.py test_drill`
- [ ] T-7505: hex ids and path tokens are masked in the no-lead dedupe key — verify with `python3 plugin/tests/run.py test_drill`
- [ ] T-7506: sampo drill no-lead --task on a closed id exits non-zero — verify with `python3 plugin/tests/run.py test_drill`
- [ ] T-7547: killpg with a non-zero signal passes TheShape in test_killguard — verify with `python3 plugin/tests/run.py test_killguard`
- [ ] T-7578: a blocked task whose lane landed goes to the close retry, not a fresh build — verify with `python3 plugin/tests/run.py test_lane_land`
- [ ] T-8203: a ship's overlapping known-red classes run once — verify with `python3 plugin/tests/run.py test_ship`
## Non-goals
## Approach (options → choice → why)
Eight findings across the no-lead drill, the code TUI stop key, the killpg guard, the blocked-task unblock path and the ship known-red run. Each is a local fix with one test. 1. Fix each member at its named function: fmcodetui stop key calls killpg on the run pid (test_code_tui Review.test_s_stops_the_run_and_r_resumes_its_task at line 1561); drill.no_lead treats serve.py's 'another fm run is already working' refusal as a skip (serve.py 2931); drill.ready_s (440) skips a task with an open no-lead stop; drill._norm_reason (366) masks hex ids and path tokens too; drill.no_lead returns non-zero for a closed --task; killpg call sites in drill.py (469) and shadow.py (528) get the non-zero signal path that killsafe accepts; the unblock of a blocked task whose lane landed routes to the close retry; release.py _red_first (1118) and the baseline pass skip classes already green. fails if: the ready_s skip hides a task that a real fix needs, so a skip must carry an expiry. 2. Reuse existing helpers: killsafe.killpg already refuses non-owned pids, so the TUI and drill call through it; drill already has no_lead_active and a reason normaliser to extend. likely outcome: each diff is a few lines. fails if: killsafe rejects the TUI's pid for a reason the TUI cannot see, which then needs the pid recorded at spawn. 3. Do less: fix the two correctness members (T-7503 and T-7506, the wrong refusal and the exit code) and capture the retry cap and the dedupe as follow-ups. likely outcome: a smaller change that leaves a stuck S task re-running every night until the next round. Choice 2 (68%): reuse killsafe and the drill helpers, one test per member, one shared gate run at close. Option 3 is the fallback if the retry cap changes the night schedule.
## Risks and rollback
Touches the no-lead drill (run by sampo night), the code TUI stop key, the shadow and drill process kills (killpg is a destructive signal path, guarded by T-5900), the unblock path for blocked tasks, and the ship known-red baseline. Affected: sampo night, the code TUI, lane close and ship. Rollback: revert the merge commit; no state format changes. The unblock member (T-7578) names a writer not found by name in this tree; locate it before editing.
## Execution prompt
## Steps
1. [ ] Write one failing test per member in test_code_tui, test_drill, test_killguard, test_lane_land and test_ship, and run each alone with -k to see it red.  <- CURRENT
2. [ ] Fix T-7221 in fmcodetui by sending the stop to the run's process group through killsafe.
3. [ ] Fix T-7503, T-7504, T-7505 and T-7506 in drill.py (no_lead, ready_s, _norm_reason).
4. [ ] Fix T-7547 at drill.py:469 and shadow.py:528 with the non-zero signal path.
5. [ ] Locate the blocked-to-planned unblock writer for T-7578 and route a landed lane to the close retry.
6. [ ] Fix T-8203 in release.py where the baseline pass re-runs classes red_first already ran green.
7. [ ] Run the full gates once at close.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:27:33Z created
- 2026-12-01T03:24:27Z set scope=['plugin/lib/sampo/drill.py', 'plugin/lib/sampo/shadow.py', 'plugin/lib/fmcodetui.py', 'plugin/tests/test_code_tui.py', 'plugin/tests/test_drill.py', 'plugin/lib/sampo/release.py']
## Follow-ups captured
