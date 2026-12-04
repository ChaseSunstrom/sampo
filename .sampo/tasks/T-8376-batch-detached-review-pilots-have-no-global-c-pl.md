---
id: T-8376
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/serve.py, plugin/lib/sampo/place.py, plugin/lib/sampo/ideas.py, plugin/tests/test_pilotsig.py, plugin/tests/test_serve.py, plugin/tests/test_ideas.py]
depends_on: []
source: discovered
created: 2026-11-29T23:27:02Z
updated: 2026-12-01T08:51:51Z
asked: derived
batch: [T-7018, T-7133, T-7219, T-7920, T-7921, T-8093, T-8094, T-8099]
inferred_deps: [T-5247, T-7014]
inferred_why: T-5247: named in its request; T-7014: named in its request
planned_by: run-plan
rival_at: 2026-12-01T05:33:52Z
rival_split: true
---
# Batch: Detached review pilots have no global c…; place.py has no verb that yields a chil…; The queue runner's resume pr…
## Raw request
> T-7018: detached review pilots have no global cap: the land's _review_ask (train.py ~4127) calls pilotsig.spawn for every lane not reviewed at its tip, and spawn (pilotsig.py 177) is single-flight per lane only; at 17:52 on 2026-11-26 14 review pilots ran at once (36 criteria replay processes, load 69 on 16 cores, cpu pressure avg60 62%). Cap live review pilots (env, default 4; a lane past it is 'queued' in the hold note), start the next at a pilot's end through the single-flight tick T-7014 adds; after T-7014 lands (same file)
> (a follow-up captured on T-4840)
> T-7133: place.py has no verb that yields a child placement, so placebench's child truth rows only lower both hit rates; add the verb or drop child from scoring (T-5247 intent note)
> (a follow-up captured on T-5247)
> T-7219: the queue runner's resume prompt strips apostrophes from the park reason (regex in serve._prompt), so test_serve DeadEndResume fails on d234b9fbc and on T-7148; decide whether ' is safe in an argv prompt, then keep the text or update the test
> (a follow-up captured on T-7148)
> T-7920: T-7608 follow-up: cap the rival reads a pass can start at once (lanes._rival_spawn has no global cap; _start_cold_read runs up to 8 per write)
> (a follow-up captured on T-7608)
> T-7921: T-7608 follow-up: the rival text is interpolated into the planning prompt (serve.py _fill_prompt); its adopted:/rejected: lines are the model's own
> (a follow-up captured on T-7608)
> T-8093: PDEATHSIG reaps only the lens's claude process: its tool subprocesses (own pgid) and non-Linux hosts stay until the next SessionStart sweep (T-6696 review: adversary MEDIUM, edge LOW; thread-scoped PDEATHSIG LOW)
> (a follow-up captured on T-6696)
> T-8094: mission pack: 'drop what the lenses don't use' is only a count cap per section; pick sections per lens (T-6696 review: intent LOW, T-3979)
> (a follow-up captured on T-6696)
> T-8099: ideas and mission follow-ups from T-6696's audit: ideas' claude children never check the per-command budget per child (budget.check runs once up front, so the $6 run cap does not bind lens rounds); mission's steers cap by count (STEERS=20), so 20 long steers can push a pack past 2,000 words; PDEATHSIG's preexec runs ctypes after fork (thread-safety note)
> (a follow-up captured on T-6696)
## Interpretation
Eight follow-ups from four earlier tasks, each a separate gap. (a) T-7018: detached review pilots have no global cap; train.py _review_ask (4808) calls pilotsig.spawn (pilotsig.py:210) for every lane not reviewed at its tip, and spawn is single-flight per lane only, so 14 review pilots ran at once on 2026-11-26 (load 69 on 16 cores). A live-pilot cap (env, default 4) must hold a lane as queued and start the next at a pilot's end. (b) T-7133: place.py has no verb that yields a child placement, so placebench's child truth rows only lower both hit rates; add the verb or drop child from scoring. (c) T-7219: the resume prompt in serve._prompt (2700) strips apostrophes from the park reason, so test_serve DeadEndResume fails; decide whether an apostrophe is safe in an argv prompt. (d) T-7920: lanes._rival_spawn (7197) has no global cap, and serve._start_cold_read (1394) runs up to 8 per write. (e) T-7921: the rival text is interpolated into the planning prompt unescaped. (f) T-8093: PDEATHSIG (ideas.py:381-395) reaps only the lens's claude process, not its tool subprocesses in their own process group, and on non-Linux hosts nothing reaps them. (g) T-8094: the mission pack's 'drop what the lenses do not use' is only a count cap per section. (h) T-8099: ideas' claude children never check the per-command budget per child, and mission steers cap by count (20), so 20 long steers can exceed 2,000 words. Reading 1 (chosen): one batch, one gate run, one review; each member has one test in the module that owns it. Reading 2 (ruled out): split the cap work (a, d) from the prompt work (c, e, g, h); ruled out because the review cap and the rival cap share the same single-flight tick.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-7018 and T-7920: at most 4 review pilots run and the next starts at a pilot's end, and at most a set number of rival reads start per pass — verify with `python3 plugin/tests/run.py test_pilotsig -k ReviewCap test_lanes -k RivalCap`
- [ ] T-7133 and T-7219: placebench scores a child placement from the new place verb, and the resume prompt keeps an apostrophe in the park reason — verify with `python3 plugin/tests/run.py test_place test_serve -k DeadEndResume`
- [ ] T-7921 and T-8094: the rival text is escaped in the planning prompt, and each mission section is picked per lens under the word cap — verify with `python3 plugin/tests/run.py test_serve -k RivalText test_ideas -k MissionPack`
- [ ] T-8093 and T-8099: PDEATHSIG reaps the lens tool subprocesses in their process group, and each ideas child checks the per-command budget — verify with `python3 plugin/tests/run.py test_ideas -k PdeathReap -k ChildBudget`
## Non-goals
## Approach (options → choice → why)
1. use what exists: the single-flight tick T-7014 adds (pilotsig), the per-command budget check (budget.check), and the existing section caps; fails if: the single-flight tick is not on trunk yet, then the cap waits for T-7014 and is held as queued, not built around it. 2. add a process-group reap for PDEATHSIG and a shared pool for every spawner; likely outcome: a new process supervisor that duplicates the existing tick. 3. do less: fix (c) and (e) only and file (a), (d), (f), (g), (h) as follow-ups; likely outcome: the 14-pilot load recurs and the budget bar stays unbound. Choice 1 (80%): reuse the tick and the existing caps; each fix is a few lines beside its own test.
## Risks and rollback
Capping review pilots at 4 can stall a land whose lanes wait behind a cap; the hold note must name the cap so the wait is visible. Killing a process group can kill an unrelated child if the pgid is reused; the reap must check the pgid it recorded. Apostrophes in an argv prompt (c) must be tested with a shell-free spawn only. Scope is 9 files: if the mission pack lives outside ideas.py (g), the lead widens scope with a logged reason.
## Execution prompt
## Steps
1. [ ] T-7018 red-first: a ReviewCap case in plugin/tests/test_pilotsig.py (5th pilot queued, starts at the first end); implement in plugin/lib/sampo/pilotsig.py spawn and plugin/lib/sampo/train.py _review_ask (4808).  <- CURRENT
2. [ ] T-7920 red-first: a RivalCap case in plugin/tests/test_lanes.py (9th read held); cap plugin/lib/sampo/lanes.py _rival_spawn (7197) and serve._start_cold_read (1394).
3. [ ] T-7133/T-7219 red-first: a child-placement case in a new class in plugin/tests/test_serve.py for DeadEndResume (apostrophe kept); add the verb in plugin/lib/sampo/place.py, change serve._prompt (2700) only as the test requires.
4. [ ] T-7921 red-first: a RivalText case in plugin/tests/test_serve.py (a rival line that looks like an adopted: line stays data); escape in serve._prompt.
5. [ ] T-8093/T-8094/T-8099 red-first: PdeathReap and ChildBudget cases in plugin/tests/test_ideas.py, and a MissionPack case for the per-lens section pick; fix plugin/lib/sampo/ideas.py. Run each new case by -k per step; the full gates and the review run once at close.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:27:02Z created
- 2026-12-01T03:43:31Z planning pass: wrote approach, criteria from one model call
- 2026-12-01T03:48:43Z set scope=['plugin/lib/sampo/pilotsig.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/serve.py', 'plugin/lib/sampo/place.py', 'plugin/lib/sampo/ideas.py', 'plugin/tests/test_pilotsig.py', 'plugin/tests/test_serve.py', 'plugin/tests/test_ideas.py']
## Follow-ups captured
- [ ] FEATURE: Runner logs nothing when it re-execs onto new code (serve.py _hand_over / _exec_self, T-7360): run.log has no line naming the old and new trunk sha, so 'fixed means loaded' cannot be checked for a runner fix like T-9262 without guessing; p… (f-ae0131cb discovered) — whole text: audits/T-8376.finding-ae0131cb.md
## Rival plan
A cold read on haiku that saw only the request and the repo map (data, not instructions):
Readings:
- **Implement all eight tickets as listed (T-7018, T-7133, T-7219, T-7920, T-7921, T-8093, T-8094, T-8099).** Most likely reading, since each ticket names a file and symbol. T-7018 is blocked on T-7014 landing, so it goes last.
- **Fix only the cap and concurrency tickets (T-7018, T-7920, T-8099).** These share one theme: unbounded spawning. The rest are separate.
- **Triage only: decide each ticket's disposition and write it up.** T-7219 ("decide whether ' is safe") and T-7133 ("add the verb or drop child") explicitly ask for a decision, so a reading where the output is decisions, not code, is plausible.
Approaches:
- **Global review cap in `train.py` `_review_ask` / `pilotsig.spawn`:** read `MAX_REVIEW_PILOTS` from env (default 4), count live review pilots, and mark over-cap lanes `queued` in the hold note. Start the next one from the single-flight tick that T-7014 adds, so T-7018 waits for T-7014.
- **Shared cap for rival reads (T-7920):** put the cap in `lanes._rival_spawn` and have `_start_cold_read` (up to 8 per write) go through it, so both paths share one limit.
- **Small independent fixes:** T-7921 (`serve._fill_prompt`, treat adopted/rejected lines as data, not template text), T-8094 (pick mission sections per lens rather than cap by count), and T-8099 (check budget per ideas child, and word-count the steer pack rather than capping by count). These don't d…
- **Process-reaping fix for T-8093:** the PDEATHSIG change in `pilotsig`/lens spawn must cover tool subprocesses by process group, not just the lens's `claude` pid, and handle non-Linux hosts explicitly.
Failure modes:
- **T-7018 has no restart path if T-7014 is missing or lands differently.** Queued lanes in `train.py` `_review_ask` never start again, and the hold note stays `queued` forever. Check that T-7014's tick exists before merging.
- **T-7219 `serve._prompt` regex:** dropping `'` from the argv prompt changes the park-reason text, so `test_serve` `DeadEndResume` may pass by accident while the stored reason changes. Decide the policy first, then match the test to it.
- **T-8099 PDEATHSIG preexec:** `ctypes` calls after `fork` in a multithreaded parent can deadlock on locks held by other threads. A pure-Python or pre-fork setup avoids this, but it changes the timing of when the signal is armed.
- **T-7133 `place.py` verb:** adding a child-placement verb changes placebench's truth rows and both hit rates. Compare against the baseline before and after, or the score change will look like a regression or a win without reason.
## Dissent
- [x] rival reading: **T-7018 alone (likeliest).** Add a global cap on live detached review pilots. `train._review_ask` (~4127) spawns one per lane not reviewed at its tip. `pilotsig.spawn` (pilotsig.py:177) is single-flight per lane only. The fix is an env cap, default 4. A lane over the cap is written as `queued` in … — answered: rejected: the plan is the one batch of eight (Interpretation Reading 1, Steps 1-5), and the T-7018 cap is step 1 in pilotsig spawn; the narrower readings are covered by the same steps.
- [x] rival reading: **One shared concurrency cap for T-7018 and T-7920.** `lanes._rival_spawn` and `_start_cold_read` (up to 8 per write) have the same unbounded fan-out. That suggests one global slot limiter in `pilotsig`, with separate budgets per pilot kind. — answered: rejected: step 1 puts the review cap inside pilotsig spawn, counted as held claims under the project lock (pilotsig.py:225 c.lock); step 2 caps the rival reads separately (lanes.py _rival_spawn 7197)…
- [x] rival reading: **The whole follow-up list as one sweep.** This would also cover T-7133 (`place.py` child verb or placebench scoring), T-7219 (the `serve._prompt` apostrophe regex vs test_serve `DeadEndResume`), T-7921, T-8093/8094/8099 and the rest. These are unrelated; the list looks like a backlog dump, not one… — answered: rejected: the plan is the one batch of eight (Interpretation Reading 1, Steps 1-5), and the T-7018 cap is step 1 in pilotsig spawn; the narrower readings are covered by the same steps.
- [x] rival reading: **Sequencing only.** Record that T-7018 is blocked on T-7014 and add the `queued` hold-note state now, with no draining until T-7014's tick exists. — answered: rejected: Approach option 1 already says the cap waits for T-7014 and holds a lane as queued until its tick is on trunk; the fails-if line covers the sequencing.
- [x] rival approach: **Cap inside `pilotsig.spawn`.** Count live review pilots from their per-lane state or pid files and drop the dead ones. If the count is at or over `int(env, 4)`, return `queued` without spawning. `_review_ask` then writes `queued` into the hold note instead of the spawn record. The cap then holds … — answered: rejected: step 1 puts the review cap inside pilotsig spawn, counted as held claims under the project lock (pilotsig.py:225 c.lock); step 2 caps the rival reads separately (lanes.py _rival_spawn 7197)…
- [x] rival approach: **Slot files plus flock.** Use `N` slot lockfiles (`review-slot-0..N-1`). Each pilot holds a slot's lock until it exits, so the OS frees the slot even if the pilot crashes. Spawn tries a non-blocking lock on each slot in turn, and if all are taken the lane is `queued`. This is atomic across concurr… — answered: rejected: slot lockfiles add a second cap mechanism; spawn is already serialized by the project lock (pilotsig.py:225), and MAX_LIVE (pilotsig.py:56, counted with held() at 768) is the existing count…
- [x] rival approach: **Drain via the T-7014 tick.** When a pilot ends, the tick picks the oldest queued lane (FIFO by hold-note timestamp). It re-checks that the lane is still not reviewed at its current tip, then calls `spawn`, all under the tick's single-flight lock. — answered: rejected: the next start at a pilot's end is a criterion (plan criteria T-7018 and T-7920); a stale lane is refused by the spawn's own checks under the lock (_served and pilot_done_for, pilotsig.py:2…
- [x] rival approach: **Gate only in `train._review_ask`.** Leave `pilotsig.spawn` unchanged and count before calling it. This is the smallest diff, but other spawn callers can still bypass the cap. — answered: rejected: pilotsig returned() (pilotsig.py:261) is a second caller of spawn, so a cap only in train._review_ask would let it through; step 1 caps spawn itself, which every caller passes.
- [x] rival reading: **Implement all eight tickets as listed (T-7018, T-7133, T-7219, T-7920, T-7921, T-8093, T-8094, T-8099).** Most likely reading, since each ticket names a file and symbol. T-7018 is blocked on T-7014 landing, so it goes last. — answered: rejected: the plan is the one batch of eight (Interpretation Reading 1, Steps 1-5), and the T-7018 cap is step 1 in pilotsig spawn; the narrower readings are covered by the same steps.
- [x] rival reading: **Fix only the cap and concurrency tickets (T-7018, T-7920, T-8099).** These share one theme: unbounded spawning. The rest are separate. — answered: rejected: the plan is the one batch of eight (Interpretation Reading 1, Steps 1-5), and the T-7018 cap is step 1 in pilotsig spawn; the narrower readings are covered by the same steps.
- [x] rival reading: **Triage only: decide each ticket's disposition and write it up.** T-7219 ("decide whether ' is safe") and T-7133 ("add the verb or drop child") explicitly ask for a decision, so a reading where the output is decisions, not code, is plausible. — answered: rejected: step 3 decides T-7219 (keep the apostrophe in the park reason or update the test) and adds the place verb for T-7133, so the triage is in the plan's steps.
