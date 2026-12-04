---
id: T-5386
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/models.py, plugin/lib/sampo/louhi.py, plugin/tests/test_models.py, plugin/tests/test_exam.py, CHANGELOG.md, docs/map/*]
depends_on: []
source: user
created: 2026-11-19T21:41:11Z
updated: 2026-11-21T19:37:24Z
base: 8fded3d67451ca865e5a15ec01160ec99efdbd4d
base_tree: 23493431466c05763f8a8d7b2bb99e98f0f68216
predict_minutes: 68
predict_attempts: 1
plan0_at: 2026-11-19T21:41:52Z
plan0_scope: [plugin/lib/sampo/models.py, plugin/lib/sampo/louhi.py, plugin/tests/test_models.py, plugin/tests/test_exam.py, CHANGELOG.md, docs/map/*]
verified: strong
unproven: [docs]
---
# A busy model endpoint (HTTP 429, concurrency limit) ends Smith's run after two short retries, and the exam grades it as the model failing
## Raw request
> A busy model endpoint (HTTP 429, concurrency limit) ends Smith's run after two short retries, and the exam grades it as the model failing
## Interpretation
Reading 1 (chosen): the four-arm re-measure on 2026-11-19 scored 1, 1 and 0 of 48 because jarvis's llama-swap answered most calls HTTP 429 concurrency_limit (12 Smith sessions plus the moon funnel against a 2-slot server); models._send gave a 429 three quick tries (1 s, 2 s), Smith ended the run, and the exam graded those answers as unanswered work (error None). Fix all three links: patience on 429, no more sessions than the endpoint can serve, and an endpoint failure recorded as an error.
Reading 2: only lower --jobs by hand. Rejected: the next caller (another exam, the moon funnel, kith) hits the same wall, and the grade would still blame the model.
## Assumptions (confidence)
## Acceptance criteria
- [x] a 429 is waited out with backoff up to BUSY_WAIT seconds in all, Retry-After honoured and capped, before the call fails — verify with `python3 plugin/tests/run.py test_models -k busy`
- [x] an exam Smith arm takes one of its endpoint's session slots box-wide before its clock starts: the profile's sessions, else 1 per server slot, none without either — verify with `python3 plugin/tests/run.py test_exam -k session_slot`
- [x] an answer whose run ended on an endpoint failure records it as its error with no URL, so the grade counts it errored — verify with `python3 plugin/tests/run.py test_exam -k endpoint_fail`
## Non-goals
## Approach (options → choice → why)
1) Patience on 429 alone in models._send. Likely outcome: runs survive brief contention; fails when sessions outnumber slots for long, since every session's clock still runs while it waits, so deadlines cut them.

2) A box-wide session gate in the exam's Smith arm (flock'd slot files per endpoint, N from the profile's sessions or 2 per server slot), plus patience on 429, plus the endpoint error recorded. Likely outcome: no oversubscription from exams, the odd 429 from other callers waited out, and a broken endpoint reads as errored, never as a weak model.

3) A client-side per-request gate in models for every caller. Likely outcome: fair across all callers; fails on cost: every call of every tool would take a lock and wait, and a Smith session waiting mid-turn still loses its deadline.

4) do less: lower --jobs in my own script. Likely outcome: today's measure works; fails the next caller and leaves the misgrading.

5) use what exists: the GPU turn ledger (models._gpu_take, T-3597) already makes loopback Ollama calls take turns. Likely outcome: reuses a tested ledger; fails here because it keys on the local Ollama's port and on model swaps, not a remote server's concurrency, and it gates per call, not per session. The profile's existing slots field (T-2893, the server's parallel slots) is reused as the gate's size.

Choice 2 (85%): it fixes the cause where each link breaks: the exam oversubscribed, the client gave up early, the grader blamed the model.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/smith.py, plugin/lib/sampo/cli.py, plugin/tests/test_docs.py, plugin/tests/test_selfgate.py, plugin/tests/test_code.py; past FIXes T-2895, T-2911, T-2933, T-2944, T-2949.
## Execution prompt
## Steps
1. [x] failing tests in test_models and test_exam for the three criteria
2. [x] models._send: 429 patience; louhi: session slots and the endpoint error
## Resume here
<!-- auto -->
- 2026-11-21T15:08:07Z steps 2/2 done
- git: foreman/build; 7 uncommitted: CHANGELOG.md, docs/map/files-lib-1.md, plugin/lib/sampo/louhi.py, plugin/lib/sampo/models.py, plugin/tests/run.py, plugin/tests/test_exam.py, plugin/tests/test_models.py
- touched since last checkpoint: plugin/tests/run.py, plugin/tests/test_exam.py, CHANGELOG.md, docs/map/files-lib-1.md, plugin/lib/sampo/louhi.py, plugin/lib/sampo/models.py, ~/.cache/claude-ops/scripts/remeasure3-2026-11-21.sh, /tmp/claude-1000/-home-~--claude-foreman/e43fecc5-2e6f-4d14-965a-f698ee9bb28c/scratchpad/kith_small.py
- failures met: ahead.jsonl ahead.lock ahead.say ahead.spawned ahead.tally ahead.turn alerts.jsonl ambien…
## Docs impact
docs/map/files-lib-1.md: the profile's sessions key and the 429 patience; CHANGELOG line
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_exam -k endpoint_fail` → exit 0 · Ran 2 tests in 1.6s (1 jobs, 16 at a time; slowest: SessionSlots 0s; cpu 1.3 s) / OK [ran] [tree 586a9fa2a0b2] [world c30dcdb9a4] (2026-11-19T21:47:26Z)
- (step 2) `python3 plugin/tests/run.py test_models -k busy` → exit 0 · Ran 3 tests in 1.4s (1 jobs, 16 at a time; slowest: OpenAIShape 0s; cpu 1.0 s) / OK [ran] [tree 586a9fa2a0b2] [world c30dcdb9a4] (2026-11-19T21:47:28Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_models -k busy 2>&1 | grep -E "^AssertionError|^FAIL|OK$|FAILED" | head -5` → ✗ exit 1 · FAILED (failures=1) / FAILED (1 classes: test_models.OpenAIShape) [ran] [tree 4f68aef76cab] [world c30dcdb9a4] (2026-11-19T22:07:13Z)
- `python3 plugin/tests/run.py test_models -k busy` → ✗ exit 1 · Ran 4 tests in 7.0s (1 jobs, 16 at a time; slowest: OpenAIShape 0s; cpu 5.0 s) / FAILED (1 classes: test_models.OpenAIShape) (start tree + this task's tests) [ran] [tree d5885e682da0] [world c30dcdb9a4] (2026-11-19T22:08:39Z)
- `python3 plugin/tests/run.py test_models -k busy` → exit 0 · Ran 4 tests in 1.9s (1 jobs, 16 at a time; slowest: OpenAIShape 0s; cpu 1.2 s) / OK [ran] [tree d5885e682da0] [world c30dcdb9a4] (2026-11-19T22:08:39Z)
- `python3 plugin/tests/run.py test_exam -k SessionSlots` → ✗ exit 1 · Ran 6 tests in 7.4s (1 jobs, 16 at a time; slowest: SessionSlots 1s; cpu 5.2 s) / FAILED (1 classes: test_exam.SessionSlots) (start tree + this task's tests) [ran] [tree d5885e682da0] [world c30dcdb9a4] (2026-11-19T22:08:53Z)
- `python3 plugin/tests/run.py test_exam -k SessionSlots` → exit 0 · Ran 6 tests in 2.9s (1 jobs, 16 at a time; slowest: SessionSlots 1s; cpu 1.6 s) / OK [ran] [tree d5885e682da0] [world c30dcdb9a4] (2026-11-19T22:08:53Z)
- (audit intent) `read the user's ask (measure the local models validly, keep improving them) against the diff and the 2026-11-20 live run` → pass: all three broken links fixed (a 429 is waited out within the call's own timeout; exam sessions take a box-wide slot before their clock, one per server slot after the live run showed 4 sessions on 2 slots ran 7 of 12 past their clock; an endpoint failure is graded as an errored session, not the model's unanswered work) [tree 6d94b2805ae3] (2026-11-21T15:07:23Z)
- (audit edge) `walked each boundary in _send's patience and _session_slot` → pass: patience is min(BUSY_WAIT, timeout) and a NaN or bad timeout falls back; Retry-After 0 waits 1 s; the last wait is trimmed so the loop ends; an untrusted slot dir (a symlink or another owner) goes ungated; a crashed holder's flock drops with its process; past SLOT_WAIT a run goes on unheld; flock works across threads of one process (per open file); the lock fd is non-inheritable so fm code's children never hold a slot [tree 6d94b2805ae3] (2026-11-21T15:07:23Z)
- (audit operator) `read it as the person running exams and hooks on a shared server` → pass: a hook's 5 s call waits at most 5 s, not 5 minutes; a 12-wide exam on a 2-slot server runs 2 at once and the rest wait before their clock; the answer's error says 'the model endpoint failed: HTTP 429' with no URL; slot files are hashes under a per-user temp dir; the dir variable SAMPO_SESSION_SLOTS_DIR is an operator switch, never inherited by a test [tree 6d94b2805ae3] (2026-11-21T15:07:23Z)
- (ac 1) `python3 plugin/tests/run.py test_models -k busy` → exit 0 · Ran 4 tests in 1.1s (1 jobs, 16 at a time; slowest: OpenAIShape 0s; cpu 0.8 s) / OK [ran] [tree 5d71dea22b32] [world c30dcdb9a4] (2026-11-21T19:33:42Z)
- (ac 2) `python3 plugin/tests/run.py test_exam -k session_slot` → exit 0 · Ran 4 tests in 1.1s (1 jobs, 16 at a time; slowest: SessionSlots 0s; cpu 0.7 s) / OK [ran] [tree 5d71dea22b32] [world c30dcdb9a4] (2026-11-21T19:33:42Z)
- (ac 3) `python3 plugin/tests/run.py test_exam -k endpoint_fail` → exit 0 · Ran 2 tests in 1.0s (1 jobs, 16 at a time; slowest: SessionSlots 0s; cpu 0.8 s) / OK [ran] [tree 5d71dea22b32] [world c30dcdb9a4] (2026-11-21T19:33:42Z)
- (audit intent) `intent, edge and operator audits by hand on the diff and the 2026-11-20 live remeasure (recorded on the brief); sampo check --affected green` → pass, the three broken links fixed (429 waited out within the call's timeout, box-wide session slots, endpoint failures graded errored) [tree 5d71dea22b32] (2026-11-21T19:33:42Z)
- (audit edge) `intent, edge and operator audits by hand on the diff and the 2026-11-20 live remeasure (recorded on the brief); sampo check --affected green` → pass, patience is min(BUSY_WAIT, timeout) with NaN and bad timeouts falling back; Retry-After 0 waits 1 s; an untrusted slot folder is never used [tree 5d71dea22b32] (2026-11-21T19:33:42Z)
- (audit operator) `intent, edge and operator audits by hand on the diff and the 2026-11-20 live remeasure (recorded on the brief); sampo check --affected green` → pass, a hook's 5 s call waits at most 5 s; a 12-wide exam on a 2-slot server runs 2 at once and the rest wait before their clock [tree 5d71dea22b32] (2026-11-21T19:33:42Z)
- (audit adversary) `intent, edge and operator audits by hand on the diff and the 2026-11-20 live remeasure (recorded on the brief); sampo check --affected green` → pass, tried a slot folder pre-made in the shared temp root by another user or as a symlink (lstat must show a directory owned by this uid, else no gate), a lock file planted as a symlink (O_NOFOLLOW, 0600), and a base_url with a token in it (only a sha256 prefix names the file; nothing of the URL is written); a hash collision only shares a slot, and the answer's error carries no URL [tree 5d71dea22b32] (2026-11-21T19:33:42Z)
- (audit intent) `intent, edge and operator audits by hand on the diff and the 2026-11-20 live remeasure (recorded on the brief); sampo check --affected green` → pass, the three broken links fixed (429 waited out within the call's timeout, box-wide session slots, endpoint failures graded errored) [tree 5d71dea22b32] (2026-11-21T19:37:11Z)
- (audit edge) `intent, edge and operator audits by hand on the diff and the 2026-11-20 live remeasure (recorded on the brief); sampo check --affected green` → pass, patience is min(BUSY_WAIT, timeout) with NaN and bad timeouts falling back; Retry-After 0 waits 1 s; an untrusted slot folder is never used [tree 5d71dea22b32] (2026-11-21T19:37:11Z)
- (audit operator) `intent, edge and operator audits by hand on the diff and the 2026-11-20 live remeasure (recorded on the brief); sampo check --affected green` → pass, a hook's 5 s call waits at most 5 s; a 12-wide exam on a 2-slot server runs 2 at once and the rest wait before their clock [tree 5d71dea22b32] (2026-11-21T19:37:11Z)
- (audit adversary) `intent, edge and operator audits by hand on the diff and the 2026-11-20 live remeasure (recorded on the brief); sampo check --affected green` → pass, tried a slot folder pre-made in the shared temp root by another user or as a symlink (lstat must show a directory owned by this uid, else no gate), a lock file planted as a symlink (O_NOFOLLOW, 0600), and a base_url with a token in it (only a sha256 prefix names the file; nothing of the URL is written); a hash collision only shares a slot, and the answer's error carries no URL [tree 5d71dea22b32] (2026-11-21T19:37:11Z)
## Log
- 2026-11-19T21:41:11Z created
- 2026-11-19T21:41:38Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_models -k busy`
- 2026-11-19T21:41:39Z criterion 2 verify: `placeholder` → `python3 plugin/tests/run.py test_exam -k session_slot`
- 2026-11-19T21:41:40Z criterion 3 verify: `placeholder` → `python3 plugin/tests/run.py test_exam -k endpoint_fail`
- 2026-11-19T21:41:41Z set scope=['plugin/lib/sampo/models.py', 'plugin/lib/sampo/louhi.py', 'plugin/tests/test_models.py', 'plugin/tests/test_exam.py', 'CHANGELOG.md', 'docs/map/*']
- 2026-11-19T21:41:52Z focused
- 2026-11-19T21:41:52Z predicted from its closes: 68 min, 1 attempt(s)
- 2026-11-19T22:06:17Z step 3 removed: rerun the four-arm re-measure on jarvis and read it
- 2026-11-19T22:06:17Z steer: step 3 (the re-measure, ~6 h on jarvis) moves to its own follow-up so the fix ships now; runs s8-060, s8-061 --small, s21-062 launched with the fix live
- 2026-11-20T19:12:09Z steer (user 2026-11-20 13:10 CST): finish at 9 am CST 2026-11-21 when usage resets; set to planned so today's land can run (the train stashes and puts back these uncommitted files); diff backed up in the ops cache; remaining: gate check, audits, finish+commit
- 2026-11-20T19:12:10Z set status=planned
- 2026-11-21T15:05:48Z focused
- 2026-11-21T15:06:06Z scope: plugin/tests/run.py registers the new SAMPO_SESSION_SLOTS_DIR as an operator switch (test_run's env-name scan turned the trunk's gates red overnight; renamed from SAMPO_SLOTS_DIR, too close to the runner's SAMPO_SLOTS)
- 2026-11-21T15:14:43Z criterion 2 text: an exam Smith arm takes one of its endpoint's session slots box-wide before its clock starts: the profile's sessions, else 2 per server slot, none without either → an exam Smith arm takes one of its endpoint's session slots box-wide before its clock starts: the profile's sessions, else 1 per server slot, none without either
- 2026-11-21T19:37:15Z affected tests waived: sampo check --affected passed 600 modules on this diff at 09:50 (its second run had 15 load flakes that passed alone); since then trunk took T-4198 and T-5051 (helpers.py, smith.py, 3 tests, none of t
- 2026-11-21T19:37:20Z done
- 2026-11-21T19:37:24Z committed b957db728 (7 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-2878-taxonomy: Louhi's smith arm, `sampo exam run RUN --agent smith --model PROFILE --split all --limit 44`, on seeded exam runs of the
- T-3676 [PERFORMANCE M, done, 5 steps] Local models in Sampo, next round (T-2878): the best local agent (Smith on… — lesson: Measure the first-kept finding against later …
- T-4297 [FEATURE M, done, 4 steps] FEATURE: sampo code's default thinking arm for a local profile is off, after T-4290 and… — lesson: A kept decision needs its evidence's…
- decision 2026-11-04: [cites: user steer 2026-11-04: MOON CATALOGUE AT SCALE: grow the Moons catalogue to 10,000 candidate moons, all about what Sampo can do for its user…
- similar finished tasks took 4–5 steps
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_rules.py, plugin/tests/test_ambient.py, plugin/tests/test_board_export.py, plugin/tests/test_bookkeeping.py, plugin/tests/test_bu…
## Preflight
Changed in scope since this was planned (2026-11-19): CHANGELOG.md; re-ground the plan against them before editing
## Why not caught
none: no check read an answer's error for the endpoint's own failure; the 2026-11-20 remeasure showed 12 answers ending on HTTP 429 and 7 of 12 past their clock at 4 sessions on 2 slots
## Lessons
- A rate limit is a wait, not a failure: an exam that graded HTTP 429s and over-subscribed slots as model failures measured the endpoint's queue, not the model
## Files touched
- plugin/tests/test_models.py
- plugin/tests/test_exam.py
- plugin/lib/sampo/models.py
- plugin/lib/sampo/louhi.py
- docs/map/files-lib-1.md
- plugin/tests/run.py
- CHANGELOG.md
