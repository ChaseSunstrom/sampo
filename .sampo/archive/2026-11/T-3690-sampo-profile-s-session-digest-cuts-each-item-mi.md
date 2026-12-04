---
id: T-3690
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T18:36:07Z
updated: 2026-11-08T20:37:02Z
base: 5eca25c4bf631a2a9bdd4331b18654494725cbf3
base_tree: 673f04ab6c3f87a3e243253b800af6cc1f02a9a7
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-07T18:42:50Z
plan0_scope: []
builder_returned: 2026-11-07T18:57:46Z
lane_stop: merged 2026-11-07T23:22:29Z
inferred_deps: [T-3672]
inferred_why: T-3672: digests the profile T-3672 creates
lane_verified: d338e64896abf55f470e83ffc6d402b6f9734733
verified: strong
unproven: [meaning, ui-unshot]
---
# Sampo profile's session digest cuts each item mid-sentence at ~110 chars and fits only 4…
## Raw request
> sampo profile's session digest cuts each item mid-sentence at ~110 chars and fits only 4 of 25 ('Decide wit…'), so privacy, GitHub-over-443 and the visuals meaning never reach a new session: give each item a short form (its headline clause, or a kept '## Digest' section that rebuild preserves) so the ~530 B digest carries all the standing rules in full words; checked by simulating SessionStart in a new folder
## Interpretation
The profile digest (SessionStart, builder brief: DIGEST_MAX 600 B; SubagentStart, smith: BRIEF_MAX 320 B) cuts each item at ITEM_MAX 110 chars with an ellipsis and stops after 4 of 25. Give each item a short form in whole words, pack the short forms with ' · ' in the profile's own order (seed first: autonomy, finishing, CPU, privacy, GitHub, visuals, Sampo), drop whole items last-first and count them (+N more), header pointing at sampo profile show.
## Assumptions (confidence)
## Acceptance criteria
- [x] The session digest keeps whole words (no ellipsis), fits DIGEST_MAX, names autonomy, privacy and GitHub, counts what it dropped; the subagent digest fits BRIEF_MAX — verify with `nice -n 19 python3 plugin/tests/run.py test_profile`
- [x] Hooks, aliases and docs tests stay green — verify with `nice -n 19 python3 plugin/tests/run.py test_profile test_hooks test_rename_aliases test_docs`
## Non-goals
No authored digest section yet; no change to the profile's full text, its FULL_MAX, the scrub or the live line; no model call.
## Approach (options → choice → why)
A. Derive at digest time: short(item) = its headline (words before a first ': ' with no sentence end in it, <=40 chars) plus the leading clause (before ': ') of each later sentence that still fits SHORT_MAX, clauses naming a scrubbed value (<user>, <host>) skipped; an over-long lone clause cut at its last comma, else last space. Likely: the 8 seed rules fit ~590 B in whole words; fails if a rule hides in a long sentence (the visuals meaning). B. A kept '## Digest' section in seed.md that rebuild copies: best wording, but every memory added or changed goes undigested until someone edits it; fails silently as memories change. C. A + B (authored seed lines override, memories derived): best of both, ~2x the code and a mapping from seed items to profile lines; fails if the seed's digest and its items drift. Choice: A (80%): it is recomputed from the current text on every read, so it stays right when memories change, needs no new file format and no rebuild; B/C captured as a follow-up if the derived wording falls short.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Red: tests for whole words, budgets, autonomy/privacy/GitHub, dropped count
2. [x] Green: short() and the packed digest in profile.py
3. [x] Rebuild the real profile and simulate SessionStart in an empty folder
## Resume here
<!-- auto -->
- 2026-11-07T18:48:41Z step 3/3: Rebuild the real profile and simulate SessionStart in an empty folder
- git: worktree-agent-ad5bde32a952cdf3a; 2 uncommitted: plugin/lib/sampo/profile.py, plugin/tests/test_profile.py
- touched since last checkpoint: plugin/lib/sampo/profile.py, plugin/tests/test_profile.py, .fm-scratch/start.json, .fm-scratch/ctx.py
## Docs impact
none: the diff touches only plugin/lib/sampo/profile.py and plugin/tests/test_profile.py.
## Verification evidence
- (step 1) `nice -n 19 python3 plugin/tests/run.py -k test_the_digest_packs test_profile` → ✗ exit 1 · Ran 1 tests in 104.2s (1 jobs, 16 at a time; slowest: Profile 0s) / FAILED (1 classes: test_profile.Profile) [ran] [tree ea991d25c26e] [world 2f1906870a] (2026-11-07T18:46:08Z)
- (ac 1) `nice -n 19 python3 plugin/tests/run.py test_profile 2>&1 | tail -25` → exit 0 · Ran 17 tests in 23.1s (6 jobs, 16 at a time; slowest: Profile 6s, Stories 2s, Capture 2s); 69 more green in the cache / OK [ran] [tree 95333bfb751a] [world 2f1906870a] (2026-11-07T18:47:27Z)
- (step 2) `nice -n 19 python3 plugin/tests/run.py test_profile 2>&1 | tail -25` → exit 0 · Ran 17 tests in 23.1s (6 jobs, 16 at a time; slowest: Profile 6s, Stories 2s, Capture 2s); 69 more green in the cache / OK [ran] [tree 95333bfb751a] [world 2f1906870a] (2026-11-07T18:47:27Z)
- (step 2) `nice -n 19 python3 plugin/tests/run.py test_profile` → exit 0 · Ran 5 tests in 56.0s (5 jobs, 16 at a time; slowest: Stories 2s, Capture 2s, Pseudo 1s); 81 more green in the cache / OK [ran] [tree 95333bfb751a] [world 2f1906870a] (2026-11-07T18:48:27Z)
- (step 3) `python3 plugin/bin/sampo profile rebuild` → exit 0 · profile: 25 items, 3948 chars in ~/.claude/foreman/state/profile/profile.md; a session's digest 592 bytes, a subagent's 284 [ran] [tree 50e15a1ec825] [world 2f1906870a] (2026-11-07T18:51:45Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_doctor test_left_out test_models test_profile test_redefinitions test_rename_aliases test_rename_scan test_suite_hygiene && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → exit 0 · 0 fail / Ran 181 tests across 6 files. [71.85s] [ran] [tree 50e15a1ec825] [world 2f1906870a] (2026-11-07T18:57:28Z)
- (audit self) `Read the merged diff (d338e6489^1..d338e6489: plugin/lib/sampo/profile.py, plugin/tests/test_profile.py): short_form derives a headline plus leading clauses in whole words (clip at a comma or space, skip clauses naming a scrubbed value or pointing at a dropped sentence), digest packs the forms with ' · ' under the header, drops whole items last-first, counts them as '+N more' and checks the byte cap including that suffix, so no ellipsis cut and the cap holds; leaks() is still checked on the full text before any digest is built; ITEM_MAX has no other users (grep). The new test uses a made-up machine-shaped profile and asserts no ellipsis, DIGEST_MAX, autonomy, privacy and GitHub named, and the misleading 'never print it' absent; the real rebuild gave a 592-byte session digest and 284-byte subagent digest (cap 600 and 320). Minor: an item whose short form is empty is skipped but still counted as dropped; harmless.` → no issues [tree 281b9f00f686] (2026-11-08T04:23:50Z)
- (audit adversary) `Read git diff M^1 M (profile.py short_form/digest); read regex use and the leaks() guard` → clean: digest still returns '' when leaks(text) fires on the whole profile before any shortening; pure string/regex work on the local profile, no exec, paths, hashing or deserialization [tree 2e10ced241f2] (2026-11-08T15:37:58Z)
- (audit self) `re-read merged diff (profile.py short_form, _clip, digest): whole-word clipping, DIGEST_MAX/BRIEF_MAX respected by counting bytes with the '+N more' tail, empty result when no item fits; test_profile green (13 ran, rest cached)` → no issues [tree 5c36e2e359fd] (2026-11-08T17:57:26Z)
- (audit adversary) `tried hostile profile items against short_form: no regex has nested unbounded quantifiers (_HEADLINE caps its head at 40 chars, _clip scans one string once), a scrubbed placeholder clause (user/host/private) is skipped rather than echoed, the digest still returns '' when the profile holds a leak, and no exec/network/shell is involved (sha1 flag is incidental)` → held, no issues [tree 5c36e2e359fd] (2026-11-08T17:57:26Z)
- (ac 1) `nice -n 19 python3 plugin/tests/run.py test_profile` → exit 0 · Ran 16 tests in 4.9s (4 jobs, 16 at a time; slowest: Profile 2s, Stories 2s, Capture 1s; cpu 5.6 s); 92 more green in the cache / OK [ran] [tree 30ec4dc6e743] [world 3c28630d6b] (2026-11-08T20:36:49Z)
- (ac 2) `nice -n 19 python3 plugin/tests/run.py test_profile test_hooks test_rename_aliases test_docs` → exit 0 · Ran 189 tests in 14.0s (154 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 10s, RenameAliases 6s, Stop.test_a_busy_project_lock_never_repeats_a_said_once_push 5s; cp [ran] [tree 30ec4dc6e743] [world 3c28630d6b] (2026-11-08T20:36:49Z)
- (step 1) `nice -n 19 python3 plugin/tests/run.py -k test_the_digest_packs test_profile` → exit 0 · Ran 1 tests in 0.6s (1 jobs, 16 at a time; slowest: Profile 0s; cpu 0.5 s) / OK [ran] [tree 30ec4dc6e743] [world 3c28630d6b] (2026-11-08T20:36:49Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 0 unproven [ran] [tree 30ec4dc6e743] [world 3c28630d6b] (2026-11-08T20:36:49Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 23966af7f)` → as recorded before the merge, after lane tip 23966af7f [tree 30ec4dc6e743] (2026-11-08T20:36:49Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 23966af7f)` → as recorded before the merge, after lane tip 23966af7f [tree 30ec4dc6e743] (2026-11-08T20:36:49Z)
## Log
- 2026-11-07T18:36:07Z created
- 2026-11-07T18:42:47Z planned: it has criteria and steps
- 2026-11-07T18:42:48Z set approved=True
- 2026-11-07T18:42:50Z focused
- 2026-11-07T18:42:50Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-07T23:22:29Z merged worktree-agent-ad5bde32a952cdf3a in merge train
- 2026-11-08T00:57:32Z verified: the full suite is green on 4d3cb0cb2, which contains d338e6489
- 2026-11-08T17:57:27Z close-prep: re-recorded self+adversary after diff read
- 2026-11-08T20:36:56Z done
- 2026-11-08T20:37:02Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ad5bde32a952cdf3a
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3672 [FEATURE L, active, 5 steps] Every agent on this machine starts aware of the user, from a machine-local profile no public file carries: Sampo keeps the profile in…
- research mission-20261104-081532: Request: Sampo's own trained model(s), generic across every project built or managed with Sampo (not just the Sampo repo): a better Kev…
- research mission-20261104-002841: Request: Genesis gen 4, Mission 3: #4 Goal to finish. A vague goal becomes a complete plan carried over days, crashes and compactions, …
- decision 2026-11-04: Approve T-2876 (forge re-skin of the pane and the Smith TUI) after the rival read and the second plan read, with all six review points folded in (ba…
## Close fields
CHANGELOG: The short profile summary a new session or subagent gets now lists every standing rule in whole words (autonomy, privacy, GitHub and more) instead of cutting four items off mid-sentence. (T-3690)
TITLE: Profile digest: whole-word short forms for every rule, not 4 cut items (T-3690)
LESSON: A size-capped summary should shrink each item to a short form and count what it drops, not truncate the first few items at a character limit.
NUMBERS: none: not a performance change; the real rebuild gave a 592-byte session digest (cap 600) and a 284-byte subagent digest (cap 320) for 25 items.
DOCS: none: the diff touches only plugin/lib/sampo/profile.py and plugin/tests/test_profile.py.
## Measurements
none: not a performance change; the real rebuild gave a 592-byte session digest (cap 600) and a 284-byte subagent digest (cap 320) for 25 items.
## Lessons
- A size-capped summary should shrink each item to a short form and count what it drops, not truncate the first few items at a character limit.
## Plan gaps
- failed first: step 1 Red: tests for whole words, budgets, autonomy/privacy/GitHub, dropped count
## Files touched
- plugin/tests/test_profile.py
- plugin/lib/sampo/profile.py
- .fm-scratch/start.json
- .fm-scratch/ctx.py
- docs/board.md
- plugin/lib/fmboard.py
- plugin/lib/sampo/board.py
- plugin/lib/sampo/doors.py
- plugin/lib/sampo/louhi.py
- plugin/lib/sampo/map.py
- plugin/lib/sampo/steer.py
- plugin/tests/fixtures/live/snap-1.json
- plugin/tests/fixtures/live/snap-2.json
- plugin/tests/fixtures/live/snap-3.json
- plugin/tests/fixtures/live/snap-4.json
- plugin/tests/fixtures/live/snap-5.json
- plugin/tests/test_affected_symbols.py
- plugin/tests/test_exam_smith_findings.py
- plugin/tests/test_guard_debris.py
- plugin/tests/test_judgment.py
- plugin/tests/test_smith_small.py
- plugin/web/live/board-tokens.json
- plugin/web/live/index.html
- plugin/web/live/live.css
