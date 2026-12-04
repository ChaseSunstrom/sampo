---
id: T-6608
type: FEATURE
tier: L
status: blocked
priority: normal
scope: [plugin/lib/sampo/modelup.py, plugin/lib/sampo/session.py, plugin/tests/test_modelup.py, plugin/tests/test_sessions.py, plugin/tests/test_design_works.py, plugin/tests/test_parallel.py]
depends_on: []
source: steer
created: 2026-11-26T01:49:31Z
updated: 2026-12-03T12:49:37Z
asked: derived
batch: [T-3104, T-3116, T-3156, T-3320, T-3323, T-3741, T-3868, T-6295]
inferred_deps: [T-6197]
inferred_why: T-6197: named in its request
rival_at: 2026-12-02T16:36:56Z
rival_split: true
planned_by: run-plan
---
# Batch: Design works at scale: thousands of gen…; Answer the concurrency question from th…; **Opus for design work.** An…
## Raw request
> T-3104: and also how can we make it so svg drawings and actual design and whatever are genuinely good too, also thousands, many different types and stuff too
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3116: how many different builders can you have running at the same time on independant things? also, have you tried using the local models for tasks with you? like the qwen 3.8 27b model for tasks? so you can see its output and help improve sampo to make sure its genuinely better
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3156: how good is the jeff trained model? also, I want opus to design the svg/art walk through cards and such, as it is the best model for UI and stuff, and you can use haiku for moon ideas and cards and whatever if the locals aren't cutting it
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3320: And also the ability to have multiple sessions running in parallel on the same repo/recursive tower improvement like I was talking about, and even on different machines via git/changes/whatever, while still being managed entirely without duplications/drift, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3323: The ability to manage all of that across sessions too, like a consensus thing or something, not sure, and able tot handle tasks like those recursive towers, kalevala, gensis stuff, even without direct access and whatever, and not only one machine managing everything, but working together, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3741: also can you add the ability, if it doesn't exist in sampo, to automatically select new versions of a model from whatever provider if they're available (in CC/Codex or whatever), as a setting, enabled by default, that will for exmaple switch to Opus 6 automatically if it comes out and such? and if a model ever downgrades for whatever, like Fable -> Opus because of a prompt or something, auto reupgrade it back
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-3868: and maybe we still need to tell models or whatever about the routing (if you're not already doing this) so if something is wrong with sampos loading skills are still able to be used, not sure
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
> T-6295: Usage reset (Wed 1 am CST): read ~/.cache/claude-ops/at_reset_pending.md first, then go ham in order (cost, perf, T-6200 kith post-mortem, T-6197 generality, rest), Haiku first, cost under 1/10 native; re-arm the land/ship monitor. kith stays stopped until T-6200 and its fixes land.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
Reading 1: do T-3104, T-3116, T-3156, T-3320, T-3323, T-3741, T-3868, T-6295 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6608. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3104: every kept work renders and passes its type's gates, after at least one critique-and-revise round — verify with `python3 plugin/tests/run.py test_design_works`
- [ ] T-3104: a gallery on the main site shows the works by type with their renders and the picks move rank — verify with `python3 plugin/tests/run.py test_design_works test_site_build`
- [ ] T-3104: at least 3,000 works are kept across at least 10 types, perceptual duplicates removed — verify with `python3 plugin/tests/run.py test_design_works`
- [ ] T-3116: the real maximum number of concurrent builders is reported from the harness, and local-model output is measured against the bar — verify with `python3 plugin/tests/run.py test_parallel`
- [ ] T-3156: visual and UI work is routed to Opus, and haiku is used for moon ideas and cards — verify with `python3 plugin/tests/run.py test_models`
- [ ] T-3320: any number of concurrent sessions on one repo run without duplicate or drifting tasks — verify with `python3 plugin/tests/run.py test_sessions`
- [ ] T-3323: every plan, decision, proof status and claimed task is written to durable cross-session state — verify with `python3 plugin/tests/run.py test_sessions`
- [ ] T-3741: a newer model from the provider is adopted automatically when the setting is on, and a downgrade is reverted — verify with `python3 plugin/tests/run.py test_modelup`
- [ ] T-3868: models are told the skill routing, so a skill load failure still routes the work — verify with `python3 plugin/tests/run.py test_cards_at_prompt`
- [ ] T-6295: at each usage reset the procedure reads the pending file first and keeps kith stopped until T-6200 lands — verify with `sampo check --affected`
## Non-goals
## Approach (options → choice → why)
1. Stage the batch by member, one part at a time, each with a failing test first: T-3104 in four parts (the render-and-check harness, the writer loop, the gallery and picks, the fill to 3,000) in plugin/tests/test_design_works.py and test_site_build.py; T-3116 as a measured report from the harness (plugin/tests/test_parallel.py); T-3156 routing that sends visual and UI work to Opus, tested in plugin/tests/test_models.py; T-3320 and T-3323 multi-session state in plugin/lib/sampo/session.py and plugin/tests/test_sessions.py; T-3741 model auto-adoption in plugin/lib/sampo/modelup.py and plugin/tests/test_modelup.py; T-3868 skill routing in the prompt cards, tested in plugin/tests/test_cards_at_prompt.py; T-6295 is an ops checklist, verified by sampo check. Fails if: part 4 needs 3,000 kept works that the render harness cannot produce in one run, so the fill must run as a background job across sessions. Likely outcome: parts 1 and 2 close now, part 4 waits for its own task. 2. Reuse the existing modules: design_works, modelup, sessions and cards_at_prompt already exist and have tests. Fails if: the session state needs a store the current session module lacks, so a new store is needed and T-3323 becomes its own task. 3. Do less: finish T-3104 part 1 and the three cheap members (T-3741, T-3868, T-6295), then capture the rest as follow-ups. Fails if: the concurrent-session members (T-3320, T-3323) stay open with no owner. Likely outcome: four members close and four are captured. Choice 2 (55%): stage T-3104 by part and reuse the existing modules, closing the members that have a verify command now and capturing the multi-session work as its own task, because the batch is too large to close in one pass.
## Risks and rollback
L-tier and very broad: it touches the design harness, the model routing (a wrong Opus route costs more per task), the session state (a race between sessions could duplicate tasks), and the prompt cards. Rollback: revert the batch merge commit; stage by part so a single part can be reverted alone. Parts 1 and 2 of T-3104 can run in parallel with the routing change because they share no file.
## Execution prompt
## Steps
1. [ ] T-3104: part 1, the render-and-check harness: write the failing test in plugin/tests/test_design_works.py, then the render and gate checks  <- CURRENT
2. [ ] T-3104: part 2, the writer loop: types grid, best of N, critique and revise, pairwise rank
3. [ ] T-3104: part 3, the gallery and the user's picks in plugin/tests/test_site_build.py
4. [ ] T-3104: part 4, the fill to 3,000 kept, with the local-model technique cards measured against the bar
5. [ ] T-3116: the concurrency report from the harness in plugin/tests/test_parallel.py
6. [ ] T-3156: the Opus routing in plugin/tests/test_models.py
7. [ ] T-3320 and T-3323: the cross-session state in plugin/lib/sampo/session.py and plugin/tests/test_sessions.py
8. [ ] T-3741 and T-3868: model adoption in plugin/lib/sampo/modelup.py and the skill routing in the prompt cards, then T-6295 checked with sampo check
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-26T01:49:31Z created
- 2026-12-01T03:26:32Z set scope=['plugin/lib/sampo/modelup.py', 'plugin/lib/sampo/session.py', 'plugin/tests/test_modelup.py', 'plugin/tests/test_sessions.py', 'plugin/tests/test_design_works.py', 'plugin/tests/test_parallel.py']
- 2026-12-02T17:22:13Z planning pass: wrote dissent from one model call
- 2026-12-03T12:49:37Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: the batch is a backlog of standing-rule steers for sampo, each to be recorded via `fm decide --cites 'user steer' --check CMD` with a real check built (T-3104 SVG/design quality at scale, T-3116 parallel builders and local-model (qwen) trials, T-3156 Opus for art/walkthrough cards and Ha…
- T-6295 is a different kind of item: an operational instruction to run after usage reset (read `~/.cache/claude-ops/at_reset_pending.md`, work in order cost → perf → T-6200 → T-6197, use Haiku first, re-arm the land/ship monitor, keep kith stopped). It is a scheduled-work order, not a feature, and t…
- Narrower: only record decisions (`fm decide`) and write checks, with no feature implementation, since the steer lines say "record it ... and build that check".
- Question-only reading: T-3116 and T-3156 ask for information ("how many builders", "how good is the jeff model") that needs an answer, not code.
Approaches:
- Per-ticket decision plus check: one `fm decide --cites 'user steer'` each, with `--check` pointing at a script under `plugin/tests/` (run via `plugin/tests/run.py`), asserting observable behaviour. For T-3741, test the model-resolution code (likely near `plugin/lib/sampo/core.py`/`lanes.py`) with a…
- Check against the user's verbatim wording, not the expansion: each check encodes the original ask (e.g. the setting defaults to enabled; Opus assigned to art cards), so the 22% coverage gap is closed by reading the ticket text.
- For T-3320/T-3323, build a claim/lease check in the task store (`.sampo/tasks/`): two simulated sessions or clones sync via git and try to claim the same task; the check asserts exactly one wins and no duplicated task files appear after merge.
- For T-3868, a check that the generated routing prompt or hook context (`plugin/lib/sampo/hooks.py`) lists skills, and still does when the loader is stubbed to fail.
Failure modes:
- Checks that grep for strings in rule text rather than running behaviour pass trivially, and so don't verify T-3741 (auto-upgrade) or the T-3320 no-drift claim.
- T-3741 flip-flop: the auto re-upgrade fights an intentional downgrade (a user pin, or a fallback after a rate limit), looping between models. It needs a distinction between a user-pinned and a forced downgrade, and the check must cover it.
- Multi-machine consensus via git: concurrent edits to `MASTER.md`, `CHANGELOG.md` or task files conflict on merge, producing duplicate or drifted entries. A single-machine test won't reveal this.
- T-6295 run in this sandbox: the working directory isn't a git repo and `~/.cache/claude-ops/at_reset_pending.md` may be missing, so the ordering, "Haiku first" and the cost cap can't be honoured. Re-arming the monitor or touching kith without that file would act on guesses, and kith must stay stopp…
## Dissent
- [x] rival reading: Likeliest: the batch is a backlog of standing-rule steers for sampo, each to be recorded via `fm decide --cites 'user steer' --check CMD` with a real check built (T-3104 SVG/design quality at scale, T-3116 parallel builders and local-model (qwen) trials, T-3156 Opus for art/walkthrough cards and Ha… — answered: adopted: each member's ticket asks for the steer to be recorded with fm decide and a check built, so each member adds that record and its check when it closes, alongside its feature tests, for: rival…
- [x] rival reading: T-6295 is a different kind of item: an operational instruction to run after usage reset (read `~/.cache/claude-ops/at_reset_pending.md`, work in order cost → perf → T-6200 → T-6197, use Haiku first, re-arm the land/ship monitor, keep kith stopped). It is a scheduled-work order, not a feature, and t… — answered: adopted: the T-6295 member is an operational checklist with no feature code, so it is verified with sampo check and kept out of the feature work, for: rival reading: T-6295 is a different kind of ite…
- [x] rival reading: Narrower: only record decisions (`fm decide`) and write checks, with no feature implementation, since the steer lines say "record it ... and build that check". — answered: rejected: the members name features with DONE-WHEN criteria, and recording decisions alone would leave the features open; the decide record is added on top, not instead, for: rival reading: Narrower:…
- [x] rival reading: Question-only reading: T-3116 and T-3156 ask for information ("how many builders", "how good is the jeff model") that needs an answer, not code. — answered: adopted: for T-3116 the answer is a measured report from the harness, as the approach already has, but rejected for T-3156, which also directs the Opus routing and so needs a feature, for: rival read…
- [x] rival approach: Per-ticket decision plus check: one `fm decide --cites 'user steer'` each, with `--check` pointing at a script under `plugin/tests/` (run via `plugin/tests/run.py`), asserting observable behaviour. For T-3741, test the model-resolution code (likely near `plugin/lib/sampo/core.py`/`lanes.py`) with a… — answered: adopted: each steer gets one fm decide record whose --check points at a script under plugin/tests/, run through plugin/tests/run.py, asserting observable behaviour, for: rival approach: Per-ticket de…
- [x] rival approach: Check against the user's verbatim wording, not the expansion: each check encodes the original ask (e.g. the setting defaults to enabled; Opus assigned to art cards), so the 22% coverage gap is closed by reading the ticket text. — answered: adopted: the checks encode the user's verbatim wording, such as the setting defaulting to enabled and Opus assigned to art cards, so the 22% coverage gap of the expander is not the reference, for: ri…
- [x] rival approach: For T-3320/T-3323, build a claim/lease check in the task store (`.sampo/tasks/`): two simulated sessions or clones sync via git and try to claim the same task; the check asserts exactly one wins and no duplicated task files appear after merge. — answered: adopted: a claim or lease check in the task store with two simulated sessions syncing through git, asserting exactly one wins and no duplicate task file after merge, added to test_sessions, for: riva…
- [x] rival approach: For T-3868, a check that the generated routing prompt or hook context (`plugin/lib/sampo/hooks.py`) lists skills, and still does when the loader is stubbed to fail. — answered: adopted: the T-3868 check asserts the routing prompt or hook context lists the skills and still does when the loader is stubbed to fail, for: rival approach: For T-3868, a check that the generated ro…
