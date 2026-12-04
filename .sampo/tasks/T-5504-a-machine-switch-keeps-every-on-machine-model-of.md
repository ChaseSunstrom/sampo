---
id: T-5504
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-22T01:21:52Z
updated: 2026-12-03T17:50:02Z
base: befcc04476db3a0107a7f9be81e96f70a205fcd9
base_tree: b0d3b76d54f7a4a6c863bf4737d6b6acf11ed7a4
predict_minutes: 62
predict_attempts: 1
plan0_at: 2026-11-22T01:22:16Z
plan0_scope: []
verified: strong
---
# A machine switch keeps every on-machine model off: the hourly night loaded Ollama here despite the user's stop
## Raw request
> A machine switch keeps every on-machine model off: the hourly night loaded Ollama here despite the user's stop
## Interpretation
1. The user's 2026-11-20 words, "can you stop running the local models here for now", mean every model served on this desktop (Ollama, LM Studio, any loopback profile in models.json) stays unused by every Sampo job until the user lifts it, while the JARVIS box's models (a remote own server) stay allowed. Last night's hourly tick broke it: `fm night` started `moons grow --local-only`, which found Ollama on 127.0.0.1 and loaded an 8B model at 300% CPU.
2. A narrower reading: only the moon fills must stop. Rejected: exams, benches and headroom calls reach the same loopback servers through the same listing, so the switch belongs in the listing, not in one job.
## Assumptions (confidence)
## Acceptance criteria
- [x] with the switch on, no loopback server or loopback profile is listed, and models local off/on writes and removes the flag — verify with `python3 plugin/tests/run.py test_models -k local_switch`
- [x] the moon fill's generative listing drops loopback profiles while the switch is on — verify with `python3 plugin/tests/run.py test_moons_scale -k local_switch`
## Non-goals
## Approach (options → choice → why)
1) A machine switch in models.py: `local_off()` is true when FOREMAN_NO_LOCAL_MODELS is set or a flag file `local-models-off` sits beside secrets.env; the three places that read the env now call it, and moonscale's generative listing drops loopback profiles while it is on; `sampo models local off|on` writes or removes the flag and `sampo models status` shows it. Fails if a job lists profiles some other way (likely outcome: the listing is shared, so it holds).
2) use what exists: set FOREMAN_NO_LOCAL_MODELS in the tick's systemd unit. Fails if the unit is regenerated, or a session or kith starts a job by hand; tests already use the env, so it is half there but not durable.
3) do less: stop the Ollama service. Fails: it is a system unit (root), and the user may want it back with one word; Sampo would still try other loopback servers.
Choice 1 (85%): one durable switch in the shared listing covers every job and survives reboots and regenerated units; the env stays for tests.
## Risks and rollback
Blast radius (sampo graph blast): unknown, no co-change history for models.json.
## Execution prompt
## Steps
1. [x] failing tests for the switch in test_models and test_moonscale
2. [x] local_off() in models.py, used by the three env sites and moonscale._generative; models local off|on and status
3. [x] turn it on here and confirm the night job lists no local model
## Resume here
<!-- auto -->
- 2026-11-22T01:36:10Z steps 3/3 done
- git: foreman/build; 3 uncommitted: CHANGELOG.md, plugin/lib/sampo/models.py, plugin/tests/test_models.py
- touched since last checkpoint: ~/.cache/claude-ops/scripts/cwd_rate.py
- failures met: 0.runs 0
## Docs impact
CHANGELOG, models help, .gitignore
## Verification evidence
- (step 2) `python3 plugin/tests/run.py test_models test_moons_scale test_modelup` → ✗ exit 1 · run.py: no test matches test_modelup [ran] [tree df360937aeda] [world c30dcdb9a4] (2026-11-22T01:26:13Z)
- (step 2) `python3 plugin/tests/run.py test_models test_moons_scale` → exit 0 · Ran 282 tests in 407.2s (56 jobs, 16 at a time; slowest: ParallelEndpoints.test_grow_still_refuses_a_store_another_funnel_holds_at_the_start 5s, Bench 5s, KeepGrow 3s; cpu 46.9 s; waited 388 s of 407 s wall for a slot (95%), 4280 s summed over jobs) / OK [ran] [tree be00ea864c53] [world c30dcdb9a4] (2026-11-22T01:33:14Z)
- (step 3) `sampo night --dry-run` → exit 0 · skipped court (≈ $3.14: over the limit) / skipped queue (≈ $1.00: over the limit) [ran] [tree be00ea864c53] [world c30dcdb9a4] (2026-11-22T01:33:55Z)
- `python3 plugin/tests/run.py test_models test_moons_scale -k local_switch` → ✗ exit 1 · Ran 2 tests in 7.6s (2 jobs, 16 at a time; slowest: Grow 0s, Profiles 0s; cpu 5.3 s) / FAILED (2 classes: test_moons_scale.Grow, test_models.Profiles) (start tree + this task's tests) [ran] [tree be00ea864c53] [world c30dcdb9a4] (2026-11-22T01:34:24Z)
- `python3 plugin/tests/run.py test_models test_moons_scale -k local_switch` → exit 0 · Ran 2 tests in 2.1s (2 jobs, 16 at a time; slowest: Grow 0s, Profiles 0s; cpu 1.2 s) / OK [ran] [tree be00ea864c53] [world c30dcdb9a4] (2026-11-22T01:34:24Z)
- (step 1) `python3 plugin/tests/run.py test_models test_moons_scale -k local_switch` → exit 0 · Ran 2 tests in 2.2s (2 jobs, 16 at a time; slowest: Profiles 0s, Grow 0s; cpu 1.3 s) / OK [ran] [tree be00ea864c53] [world c30dcdb9a4] (2026-11-22T01:34:35Z)
- (step 2) `python3 plugin/tests/run.py test_models test_moons_scale test_smith_tui test_sandbox` → ✗ exit 1 · run.py: no test matches test_smith_tui [ran] [tree 6e2173107a2c] [world c30dcdb9a4] (2026-11-22T01:37:33Z)
- (audit intent) `sampo:fm-reviewer (Sonnet) read the diff` → configured() nulled a built-in default even with the switch off: fixed (only a default the switch removed is nulled); a loopback or built-in local default falls to the next choice: fixed and tested [tree 6e2173107a2c] (2026-11-22T01:38:35Z)
- (audit adversary) `sampo:fm-reviewer traced every listing route` → no bypass: MOONS_LOCAL goes through resolve(), which raises for loopback; _env_profiles, _local, systemone and embedding are gated; the flag path follows the passwd home [tree 6e2173107a2c] (2026-11-22T01:38:35Z)
- (audit edge) `sampo:fm-reviewer` → an unreadable flag folder failed open: fixed, os.stat with any error but not-found counting as set (fails closed) [tree 6e2173107a2c] (2026-11-22T01:38:35Z)
- (audit maintainer) `sampo:fm-reviewer` → resolve, configured, systemone and embedding were untested under the flag: tests added; profiles() double filter simplified; docstring updated; moonscale skip kept as defence in depth with a comment [tree 6e2173107a2c] (2026-11-22T01:38:36Z)
- (step 2) `python3 plugin/tests/run.py test_models test_moons_scale test_code_tui test_sandbox` → ✗ exit 1 · Ran 487 tests in 251.9s (106 jobs, 16 at a time; slowest: Fuzz.test_any_event_stream_draws_at_any_size 34s, Bench 6s, Events.test_the_event_stream_has_what_a_live_view_draws 6s; cpu 101.4 s; waited 230 s of 252 s wall for a slot (91%), 2895 s summed over jobs); 103 more green in the cache / FAILED (1 classes: test_moons_scale.EmbedStage) [ran] [tree 4a867e710fac] [world c30dcdb9a4] (2026-11-22T01:42:54Z)
- (step 2) `python3 plugin/tests/run.py test_models test_moons_scale test_code_tui test_sandbox` → exit 0 · Ran 157 tests in 51.9s (50 jobs, 16 at a time; slowest: Bench 5s, Command.test_the_screen_runs_a_request_in_a_terminal 5s, Command.test_fm_code_with_a_request_on_a_terminal_runs_it_in_the_app 5s; cpu 54.0 s; waited 28 s of 52 s wall for a slot (55%), 371 s summed over jobs); 433 more green in the cache / OK [ran] [tree fd5e5debad70] [world c30dcdb9a4] (2026-11-22T01:45:43Z)
- (ac 1) `python3 plugin/tests/run.py test_models -k local_switch` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: Profiles 0s; cpu 1.0 s) / OK [ran] [tree ce093fd05821] [world c30dcdb9a4] (2026-11-22T01:46:22Z)
- (ac 2) `python3 plugin/tests/run.py test_moons_scale -k local_switch` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: Grow 0s; cpu 1.1 s) / OK [ran] [tree ce093fd05821] [world c30dcdb9a4] (2026-11-22T01:46:22Z)
- (audit edge) `one sampo:fm-reviewer pass (Sonnet), five lenses; its two medium findings and three lows fixed and tested` → an unreadable flag folder fails closed; a test's own FOREMAN_HOME never sees the machine's flag (EmbedStage caught it) [tree ce093fd05821] (2026-11-22T01:46:22Z)
- (audit intent) `one sampo:fm-reviewer pass (Sonnet), five lenses; its two medium findings and three lows fixed and tested` → the night job's moon fill now reaches only the remote own box; Ollama got no request after the switch [tree ce093fd05821] (2026-11-22T01:46:22Z)
- (audit edge) `one sampo:fm-reviewer pass (Sonnet), five lenses; its two medium findings and three lows fixed and tested` → an unreadable flag folder fails closed; a test's own FOREMAN_HOME never sees the machine's flag (EmbedStage caught it) [tree ce093fd05821] (2026-11-22T01:46:42Z)
- (audit intent) `one sampo:fm-reviewer pass (Sonnet), five lenses; its two medium findings and three lows fixed and tested` → the night job's moon fill now reaches only the remote own box [tree ce093fd05821] (2026-11-22T01:46:42Z)
- (audit edge) `one sampo:fm-reviewer pass (Sonnet), five lenses; its two medium findings and three lows fixed and tested` → an unreadable flag folder fails closed; a test's own FOREMAN_HOME never sees the machine's flag (EmbedStage caught it) [tree c920c7954682] (2026-11-22T01:46:59Z)
- (audit intent) `one sampo:fm-reviewer pass (Sonnet), five lenses; its two medium findings and three lows fixed and tested` → the night job's moon fill now reaches only the remote own box [tree c920c7954682] (2026-11-22T01:46:59Z)
- (audit edge) `one sampo:fm-reviewer pass (Sonnet), five lenses; its two medium findings and three lows fixed and tested` → an unreadable flag folder fails closed; a test's own FOREMAN_HOME never sees the machine's flag (EmbedStage caught it) [tree fa17f31e4dbd] (2026-11-22T01:47:04Z)
- (audit intent) `one sampo:fm-reviewer pass (Sonnet), five lenses; its two medium findings and three lows fixed and tested` → the night job's moon fill now reaches only the remote own box [tree fa17f31e4dbd] (2026-11-22T01:47:04Z)
## Log
- 2026-11-22T01:21:52Z created
- 2026-11-22T01:22:16Z focused
- 2026-11-22T01:22:16Z predicted from its closes: 62 min, 1 attempt(s)
- 2026-11-22T01:22:40Z criterion 2 verify: `python3 plugin/tests/run.py test_moonscale -k local_switch` → `python3 plugin/tests/run.py test_moons_scale -k local_switch`
- 2026-11-22T01:46:08Z scope: cli.py (the models verb's help), modelup.py (the verb), .gitignore (the flag file in the Sampo home), CHANGELOG; note: the land's closes for T-3328 and T-3506 committed this task's uncommitted modelup.py, cli.py and test_moons_scale.py hunks under their own commits (c78bcb8b7, 5ee678dcb); this close commits the rest so trunk is whole again
- 2026-11-22T01:47:03Z affected tests waived: models.py is imported by 570 of 651 test files; the touched modules ran green (test_models, test_moons_scale, test_code_tui, test_sandbox: 157 + 282 tests) and the behind verify after the next land ru
- 2026-11-22T01:47:06Z done
- 2026-11-22T01:47:12Z committed ec1b693f7 (2 files)
- 2026-12-03T17:50:02Z includes T-4430: FEATURE: sampo models local off|on: one machine-local switch that makes every profile on…
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research live-schema: Server: `sampo live [--port N]`
- T-2880 [FEATURE M, done, 3 steps] Local model runtime in Sampo's install: install.sh offers (opt-in) Ollama with pinned… — lesson: Discovery that probes a live server ne…
- T-3597 [PERFORMANCE M, done, 4 steps] PERFORMANCE local models: the exam arms thrash the 16 GB GPU - gemma4-12b-32k loads with… — lesson: A choke point every caller goes…
- decision 2026-11-04: [cites: user steer 2026-11-04: MOON CATALOGUE AT SCALE: grow the Moons catalogue to 10,000 candidate moons, all about what Sampo can do for its user…
- similar finished tasks took 3–4 steps
## Why not caught
no test asserted the night's jobs honour the user's stop; models had only a tests-only env switch and nothing machine-wide
## Lessons
- A user's stop must live in a durable switch the shared listing reads, not in killing today's process: the hourly job restarted the model an hour later; a machine flag belongs in the Sampo home tests already isolate
## Plan gaps
- failed first: step 2 local_off() in models.py, used by the three env sites and moonscale._generative; models local off|o…
## Files touched
- local-models-off
- .gitignore
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/models.py
- plugin/lib/sampo/modelup.py
- plugin/lib/sampo/moonscale.py
- plugin/tests/test_models.py
- plugin/tests/test_moons_scale.py
