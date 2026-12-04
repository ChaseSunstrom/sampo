---
id: T-6590
type: SECURITY
tier: L
status: planned
priority: normal
scope: [plugin/lib/sampo/steer.py, plugin/lib/sampo/steerrecur.py, plugin/lib/sampo/steermeter.py, plugin/lib/sampo/userwords.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cli.py, plugin/tests/test_core.py, plugin/tests/test_todo.py]
depends_on: [T-4844, T-4845]
source: discovered
created: 2026-11-26T01:49:20Z
updated: 2026-12-04T00:22:50Z
asked: derived
batch: [T-2247, T-4917, T-4918]
planned_by: run-plan
rival_at: 2026-12-02T22:10:53Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_steer, python3 plugin/tests/run.py test_userwords, python3 plugin/tests/run.py test_ship_waits_for_ship]
lane_branch: foreman/T-6590
base: ef72848001e865a6c369b7c79c4e9645b69ae2bd
base_tree: 9c9d40b95df46181e8b1b0441d8fedc6d1b41b56
lane_born: 2026-12-02T22:39:50Z
plan0_at: 2026-12-02T22:39:59Z
plan0_scope: [plugin/lib/sampo/steer.py, plugin/lib/sampo/steerrecur.py, plugin/lib/sampo/steermeter.py, plugin/lib/sampo/userwords.py, plugin/lib/sampo/hooks.py]
builder_model: haiku
review_tree: b65b856fe9bc
ptier: risky
ptier_why: claimed L; SECURITY
verified: strong
dead_ask_said: 24fe1daa8b04e18d2e6dc5185459130c410dd1f5
pilot_tip: a71817792c94d4aa9bc1a525f732871786eb2d2f
pilot_inputs: 8074bbca17a8f8e02cb25d1100aa8e1f77f781650d56d443ffd4ff22731faa36
pilot_code: 689ba8f5e534
pilot_ok: [edge:a71817792c94d4aa9bc1a525f732871786eb2d2f, maintainer:a71817792c94d4aa9bc1a525f732871786eb2d2f]
pilot_relayed: 2026-12-02T23:33:18Z
pilot_reason: reviewed at a71817792c94, changes needed: waiting for the builder's next commit
pilot_escalated: after one builder relaunch, still red: intent, adversary, operator (2 fix rounds): 1 fix round spent
pilot_for: tip:a71817792c94d4aa9bc1a525f732871786eb2d2f
pilot_done_at: 2026-12-03T23:47:13Z
pilot_exc_tip: a71817792c94d4aa9bc1a525f732871786eb2d2f
pilot_exc_tries: 2
pilot_exc_code: 689ba8f5e534
pilot_exc_at: 2026-12-03T23:47:13Z
run_kept: ~/.claude/foreman.lanes/T-6590
recoveries: [run_unfinished@2026-12-03T00:15:18Z]
changes_asked: a08dee24fad3a936c
changes_asked_at: 2026-12-03T01:13:01Z
changes_asked_tree: a215680c6d79
deferred_to: T-10282
deferred_tree: b41b994e3c51
reviewed_tip: cf42ffff222c11ac7b94f423b1bd6cfc3cbd89ab
accepted_tip: cf42ffff222c11ac7b94f423b1bd6cfc3cbd89ab
accepted_at: 1796302858.0
lane_stop: refused 2026-12-03T04:04:45Z
lane_stop_tip: 63fd9fd4153f4054717c51fe5d1c51c047c5c07c
pilot_done_for: tip:a71817792c94d4aa9bc1a525f732871786eb2d2f
pilot_done_tip: a71817792c94d4aa9bc1a525f732871786eb2d2f
pilot_outcome: exception
---
# Batch: Only the user's own prompts count as st…; A counted steer row can retire another …; ship_waiting reads the user'…
## Raw request
> T-2247: SECURITY (for the user, final report): steer provenance. Any session can write a decision row that reads as a user steer (fm decide ... --cites "user steer"), and steer rows drive the cold read's charter, steer_checks, and (T-2160) every gen-2+ seed, mission pack and drift. Anchor a steer to the user's own words: e.g. only rows the UserPromptSubmit hook records from the user's prompt (with its hash) count as steers, or a steer must quote a user prompt verbatim
> T-4917: A counted steer row can retire another user rule with any genuine quote: sampo decide 'x' --cites 'user steer: <an unrelated sentence the user said>' --revisited '<words of the rule>' settles it (core._settled reads only the tag words). Settling should need the user's own quoted words to name or contradict the rule it retires (T-4845 review follow-up)
> T-4918: ship_waiting reads the user's push grant from steer rule text with regexes (core.PUSH_GRANT / NO_PUSH): word lists reading meaning, which the user ruled out; 'Push to main is forbidden' reads as a grant. Judge the grant with a model once per new steer row (cached by its stamp), or make the grant an explicit field the user's quote must carry (T-4845 follow-up)
## Interpretation
Reading 1: do T-2247, T-4917, T-4918 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6590. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-2247: steer_rules and every steer consumer read steers through one accessor (core.verified_steers) that counts a row only when its text is, verbatim (whitespace-normalized, at least 20 characters), part of a 'prompt' event the UserPromptSubmit hook recorded with a valid MAC, and builds each rule from those quoted words, never from the row's paraphrase; unverified rows are listed with why, never used — verify with `python3 plugin/tests/run.py test_genesis test_core -k steer`
- [x] T-2247: the record is the ledger's existing 'prompt' events (redacted, pasted blocks stripped, 2,000 characters, none in a sensitive project): the hook adds an HMAC under the account key selfgate already guards (~/.config/sampo, 0600), no sampo verb can write a 'prompt' event, and a line appended to the ledger by hand fails the MAC — verify with `python3 plugin/tests/run.py test_hooks -k prompt_mac`
- [x] T-2247: a steer verified once stays verified: the accessor stamps the row with the prompt event's ledger hash at record time, so later ledger rotation or a prompt past the 2,000-character cap (checked against the session transcript, as _first_prompt reads it) never drops it silently — verify with `python3 plugin/tests/run.py test_core -k steer_stamp`
- [x] T-4917: A counted steer row can retire another user rule with any genuine quote: sampo decide… works — verify with `python3 plugin/tests/run.py test_core -k settle_quote`
- [x] T-4918: ship_waiting reads the user's push grant from steer rule text with regexes… works — verify with `python3 plugin/tests/run.py test_core -k push_grant_field`
## Non-goals
## Approach (options → choice → why)
1. use what exists: reuse the ledger's 'prompt' events and selfgate's account key; the hook adds an HMAC and core.verified_steers becomes the only steer reader. Fails if: a steer that reaches the 2,000-character cap is cut before its MAC is written, so it never verifies. 2. do more: a model judges each steer and decides the push grant, with a cache keyed by the row's stamp. Likely outcome: grants vary between runs and every new steer row costs a model call. 3. explicit field: the user's verified quote must carry a grant field that ship_waiting reads as-is. Fails if: existing steer rows have no such field, so the grant silently lapses until the user re-records it. 4. do less: anchor steers to verified prompts (T-2247) and leave the settle rule and the grant regexes for later. Likely outcome: T-4917 and T-4918 stay open and any genuine quote still retires a rule or reads as a grant. Choice 1 (65%): reuse the ledger and account key so no new store is needed for T-2247. Choice 3 for the grant in T-4918, because a regex or a model judgement cannot be audited and a field taken only from a verified quote can. T-4917 takes option 1 with a check that the quoted words name or contradict the rule. Confidence is 65% because the 2,000-character cap behaviour is not yet verified.
## Risks and rollback
If the change is wrong, steers counted before the accessor lands may stop counting, so standing user rules can lapse and the push grant can be lost; ship_waiting then blocks a push it should allow, which is the safer failure. This directory is not a git repository, so before editing, copy hooks.py, core.py and every steer reader to a backup directory; restoring those copies undoes the change. Old readers ignore the new MAC and grant fields, so rows written before the change need no migration.
Blast radius (sampo graph blast): co-changes plugin/tests/test_hooks.py, plugin/tests/test_lanes.py, plugin/lib/sampo/core.py, plugin/tests/test_cost.py, CHANGELOG.md; past FIXes T-6188, T-6359, T-6441, T-6668, T-6689.
## Execution prompt
## Steps
1. [x] T-2247: list every reader of steer rows (grep plugin/lib for decision rows of kind steer and their helpers) into the brief; red tests: a MACed prompt event verifies a verbatim steer, a hand-appended or un-MACed one doesn't, a rule is built from the quoted words only, text from a pasted block doesn't verify, a stamped steer survives rotation
2. [x] T-2247: hooks.py: an HMAC on each 'prompt' event under selfgate's account key (_secret), refusing nothing if the key is unusable but marking those events unverifiable; core.verified_steers with the record-time stamp; route steer_rules, steer_checks, the charter, seeds and every reader from step 1 through it; a structural test that no module reads steer rows except through the accessor
3. [x] T-4917: A counted steer row can retire another user rule with any genuine quote: sampo decide…
4. [x] T-4918: ship_waiting reads the user's push grant from steer rule text with regexes…
## Resume here
<!-- auto -->
- 2026-12-03T01:12:19Z steps 4/4 done
- git: foreman/T-6590; 0 uncommitted
- touched since last checkpoint: plugin/tests/test_core.py, plugin/lib/sampo/core.py
- ruled out: a tags key (replay with new tags passes)
## Docs impact
No repo docs describe the push grant. The user-facing change is recorded as a costly decision (decide --review): a push grant now comes from the field 'grant: push main' in the user's own quoted words; earlier grants written as plain words lapse until re-recorded.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_core -k settle_quote -k push_grant_field -k steer_stamp -k ship_waiting -k standing` → ✗ exit 1 · Ran 7 tests in 14.4s (1 jobs, 14 at a time; slowest: VerifiedSteers 0s; cpu 7.0 s; waited 5 s of 14 s wall for a slot (35%), 5 s summed over jobs) / FAILED (1 classes: test_core.VerifiedSteers) (start tree + this task's tests) [ran] [tree 4019319de3a0] [world c30dcdb9a4] (2026-12-02T22:48:07Z)
- (step 1) `python3 plugin/tests/run.py test_core -k settle_quote -k push_grant_field -k steer_stamp -k ship_waiting -k standing` → exit 0 · Ran 7 tests in 2.5s (1 jobs, 14 at a time; slowest: VerifiedSteers 0s; cpu 1.4 s) / OK [ran] [tree 4019319de3a0] [world c30dcdb9a4] (2026-12-02T22:48:07Z)
- (step 1) `python3 plugin/tests/run.py test_core -k VerifiedSteers` → exit 0 · Ran 26 tests in 8.0s (1 jobs, 14 at a time; slowest: VerifiedSteers 7s; cpu 6.8 s) / OK [ran] [tree 4019319de3a0] [world c30dcdb9a4] (2026-12-02T22:48:24Z)
- (step 2) `python3 plugin/tests/run.py test_hooks -k prompt_mac` → exit 0 · Ran 7 tests in 2.8s (1 jobs, 14 at a time; slowest: PromptMac 1s; cpu 2.1 s) / OK [ran] [tree 4019319de3a0] [world c30dcdb9a4] (2026-12-02T22:48:31Z)
- (step 3) `python3 plugin/tests/run.py test_core -k settle_quote -k standing -k only_a_counted` → exit 0 · Ran 5 tests in 1.5s (1 jobs, 14 at a time; slowest: VerifiedSteers 0s; cpu 1.3 s) / OK [ran] [tree 4019319de3a0] [world c30dcdb9a4] (2026-12-02T22:48:35Z)
- (step 4) `python3 plugin/tests/run.py test_core -k push_grant_field` → exit 0 · Ran 3 tests in 1.5s (1 jobs, 14 at a time; slowest: VerifiedSteers 0s; cpu 1.3 s) / OK [ran] [tree 4019319de3a0] [world c30dcdb9a4] (2026-12-02T22:48:44Z)
- (ac 3) `python3 plugin/tests/run.py test_core -k steer_stamp` → exit 0 · Ran 1 tests in 7.6s (1 jobs, 14 at a time; slowest: VerifiedSteers 0s; cpu 1.5 s) / OK [ran] [tree 4019319de3a0] [world c30dcdb9a4] (2026-12-02T23:08:23Z)
- (ac 4) `python3 plugin/tests/run.py test_core -k settle_quote` → exit 0 · Ran 2 tests in 5.2s (1 jobs, 14 at a time; slowest: VerifiedSteers 1s; cpu 1.5 s) / OK [ran] [tree 4019319de3a0] [world c30dcdb9a4] (2026-12-02T23:08:24Z)
- (ac 5) `python3 plugin/tests/run.py test_core -k push_grant_field` → exit 0 · Ran 3 tests in 4.4s (1 jobs, 14 at a time; slowest: VerifiedSteers 1s; cpu 1.5 s) / OK [ran] [tree 4019319de3a0] [world c30dcdb9a4] (2026-12-02T23:08:26Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks -k prompt_mac` → exit 0 · Ran 7 tests in 19.9s (7 jobs, 14 at a time; slowest: PromptMac.test_prompt_mac_a_capped_prompt_signs_its_whole_texts_digest 1s, PromptMac.test_prompt_mac_changes_with_each_of_text_session_and_time 1s, PromptMac.test_prompt_mac_an_unusable_key_records_the_event_unmarked_and_the_prompt_goes_through 1s; cpu 3.9 s; waited 15 s of 20 s wall for a slot (74%), 66 s summed over jobs; left free slots to others: a priority run 3 s of 20 s wall) / OK [ran] [tree 4019319de3a0] [world c30dcdb9a4] (2026-12-02T23:08:29Z)
- (ac 1) `python3 plugin/tests/run.py test_genesis test_core -k steer` → exit 0 · Ran 32 tests in 43.1s (6 jobs, 14 at a time; slowest: VerifiedSteers 13s, GenesisRead 9s, GenesisDrift 9s; cpu 14.5 s; waited 27 s of 43 s wall for a slot (64%), 95 s summed over jobs; left free slots to others: a priority run 6 s of 43 s wall) / OK [ran] [tree 4019319de3a0] [world c30dcdb9a4] (2026-12-02T23:08:47Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k VerifiedSteers` → exit 0 · Ran 28 tests in 7.1s (1 jobs, 14 at a time; slowest: VerifiedSteers 6s; cpu 6.5 s) / OK [ran] [tree a15da3173f77] [world c30dcdb9a4] (2026-12-02T23:13:23Z)
- (ac 4) `python3 plugin/tests/run.py test_core -k settle_quote` → exit 0 · Ran 3 tests in 1.6s (1 jobs, 14 at a time; slowest: VerifiedSteers 0s; cpu 1.3 s) / OK [ran] [tree a15da3173f77] [world c30dcdb9a4] (2026-12-02T23:13:23Z)
- (ac 5) `python3 plugin/tests/run.py test_core -k push_grant_field` → exit 0 · Ran 4 tests in 1.7s (1 jobs, 14 at a time; slowest: VerifiedSteers 0s; cpu 1.3 s) / OK [ran] [tree a15da3173f77] [world c30dcdb9a4] (2026-12-02T23:13:25Z)
- (ac 3) `python3 plugin/tests/run.py test_core -k steer_stamp` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 14 at a time; slowest: VerifiedSteers 0s; cpu 1.3 s) / OK [ran] [tree a15da3173f77] [world c30dcdb9a4] (2026-12-02T23:13:25Z)
- (ac 3) `python3 plugin/tests/run.py test_core -k steer_stamp` → exit 0 · Ran 1 tests in 2.7s (1 jobs, 14 at a time; slowest: VerifiedSteers 0s; cpu 1.4 s) / OK [ran] [tree 832225a7bcfc] [world c30dcdb9a4] (2026-12-02T23:19:54Z)
- (ac 5) `python3 plugin/tests/run.py test_core -k push_grant_field` → exit 0 · Ran 5 tests in 3.1s (1 jobs, 14 at a time; slowest: VerifiedSteers 1s; cpu 1.4 s) / OK [ran] [tree 832225a7bcfc] [world c30dcdb9a4] (2026-12-02T23:19:57Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k VerifiedSteers` → exit 0 · Ran 30 tests in 11.0s (1 jobs, 14 at a time; slowest: VerifiedSteers 9s; cpu 7.2 s) / OK [ran] [tree 832225a7bcfc] [world c30dcdb9a4] (2026-12-02T23:19:59Z)
- (ac 4) `python3 plugin/tests/run.py test_core -k settle_quote` → exit 0 · Ran 4 tests in 3.7s (1 jobs, 14 at a time; slowest: VerifiedSteers 1s; cpu 1.4 s) / OK [ran] [tree 832225a7bcfc] [world c30dcdb9a4] (2026-12-02T23:20:00Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks -k prompt_mac` → exit 0 · Ran 7 tests in 4.2s (7 jobs, 14 at a time; slowest: PromptMac.test_prompt_mac_a_prompt_a_program_sent_is_recorded_unsigned 1s, PromptMac.test_prompt_mac_a_capped_prompt_signs_its_whole_texts_digest 1s, PromptMac.test_prompt_mac_changes_with_each_of_text_session_and_time 1s; cpu 3.6 s) / OK [ran] [tree 832225a7bcfc] [world c30dcdb9a4] (2026-12-02T23:20:03Z)
- (audit intent) `round 2 reviewer read of the diff; the 'name or contradict' gap` → LOW: built 'name' only; a contradiction also names the retired words; decided in the log, no code change [tree 832225a7bcfc] (2026-12-02T23:20:26Z)
- (audit adversary) `round 2 reviewer read; re-checked by tests after the fixes` → fixed: grant field anchored (negated sentence grants nothing); non-ISO-dated rows refused and named; plain rows never retire a user steer; revocation by 'grant: no push main'. Prose revocation dropped by design (logged decision) [tree 832225a7bcfc] (2026-12-02T23:20:27Z)
- (audit edge) `round 2 reviewer read of the changed paths` → no findings; the undated-row and negated-field edges are covered by tests [tree 832225a7bcfc] (2026-12-02T23:20:27Z)
- (audit operator) `round 2 reviewer read; quote parse and counted_keys made lazy` → fixed: quotes parsed only on a word match; counted_keys only when a costly or outward row exists. Read verbs can seal steer-legacy.json on first read, as other readers already do: a follow-up, not changed here [tree 832225a7bcfc] (2026-12-02T23:20:28Z)
- (audit maintainer) `round 2 reviewer read; test_todo.py gained the costly-decision case` → fixed: a refused steer never settles a costly decision (test_todo). Plan verify test_ship_waits_for_ship fails identically on the base commit ef72848001: pre-existing [tree 832225a7bcfc] (2026-12-02T23:20:29Z)
- (ac 1) `python3 plugin/tests/run.py test_genesis test_core -k steer` → exit 0 · Ran 33 tests in 5.7s (6 jobs, 14 at a time; slowest: VerifiedSteers 5s, GenesisDrift 3s, GenesisRead 2s; cpu 10.9 s) / OK [ran] [tree 832225a7bcfc] [world c30dcdb9a4] (2026-12-02T23:21:16Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks -k prompt_mac` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T23:20:03Z [ran] [tree 832225a7bcfc] [world c30dcdb9a4] (2026-12-02T23:21:16Z)
- (ac 3) `python3 plugin/tests/run.py test_core -k steer_stamp` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T23:19:54Z [ran] [tree 832225a7bcfc] [world c30dcdb9a4] (2026-12-02T23:21:16Z)
- (ac 4) `python3 plugin/tests/run.py test_core -k settle_quote` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T23:20:00Z [ran] [tree 832225a7bcfc] [world c30dcdb9a4] (2026-12-02T23:21:16Z)
- (ac 5) `python3 plugin/tests/run.py test_core -k push_grant_field` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T23:19:57Z [ran] [tree 832225a7bcfc] [world c30dcdb9a4] (2026-12-02T23:21:16Z)
- (ac 1) `python3 plugin/tests/run.py test_genesis test_core -k steer` → exit 0 · Ran 33 tests in 11.3s (6 jobs, 14 at a time; slowest: VerifiedSteers 8s, GenesisDrift 4s, GenesisRead 4s; cpu 13.4 s) / OK [ran] [tree 3507471f846f2779b9091e3940a594e225c869a9] [world c30dcdb9a4] (2026-12-02T23:23:22Z)
- (ac 2) `python3 plugin/tests/run.py test_hooks -k prompt_mac` → exit 0 · Ran 7 tests in 5.7s (7 jobs, 14 at a time; slowest: PromptMac.test_prompt_mac_a_capped_prompt_signs_its_whole_texts_digest 0s, PromptMac.test_prompt_mac_the_switch_records_it_unmarked_so_tests_never_open_the_users_key 0s, PromptMac.test_prompt_mac_an_unusable_key_records_the_event_unmarked_and_the_prompt_goes_through 0s; cpu 3.4 s; left free slots to others: a priority run 1 s of 6 s wall) / OK [ran] [tree 3507471f846f2779b9091e3940a594e225c869a9] [world c30dcdb9a4] (2026-12-02T23:23:22Z)
- (ac 3) `python3 plugin/tests/run.py test_core -k steer_stamp` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 14 at a time; slowest: VerifiedSteers 0s; cpu 1.3 s) / OK [ran] [tree 3507471f846f2779b9091e3940a594e225c869a9] [world c30dcdb9a4] (2026-12-02T23:23:22Z)
- (ac 4) `python3 plugin/tests/run.py test_core -k settle_quote` → exit 0 · Ran 4 tests in 1.5s (1 jobs, 14 at a time; slowest: VerifiedSteers 0s; cpu 1.2 s) / OK [ran] [tree 3507471f846f2779b9091e3940a594e225c869a9] [world c30dcdb9a4] (2026-12-02T23:23:22Z)
- (ac 5) `python3 plugin/tests/run.py test_core -k push_grant_field` → exit 0 · Ran 5 tests in 1.8s (1 jobs, 14 at a time; slowest: VerifiedSteers 0s; cpu 1.3 s) / OK [ran] [tree 3507471f846f2779b9091e3940a594e225c869a9] [world c30dcdb9a4] (2026-12-02T23:23:22Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 3507471f846f] (2026-12-02T23:31:14Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 3507471f846f] (2026-12-02T23:31:15Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 3507471f846f] (2026-12-02T23:31:17Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 3507471f846f] (2026-12-02T23:31:46Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 3507471f846f] (2026-12-02T23:31:47Z)
- (step 3) `python3 plugin/tests/run.py test_genesis test_core -k steer` → exit 0 · Ran 35 tests in 36.9s (6 jobs, 14 at a time; slowest: VerifiedSteers 28s, GenesisDrift 14s, GenesisRead 10s; cpu 13.9 s) / OK [ran] [tree 51d0c6c67cce] [world c30dcdb9a4] (2026-12-03T00:25:50Z)
- (step 3) `python3 plugin/tests/run.py test_hooks -k prompt_mac` → exit 0 · Ran 7 tests in 8.6s (1 jobs, 14 at a time; slowest: PromptMac 3s; cpu 2.2 s) / OK [ran] [tree 51d0c6c67cce] [world c30dcdb9a4] (2026-12-03T00:26:02Z)
- (step 3) `python3 plugin/tests/run.py test_core -k steer_stamp -k settle_quote -k push_grant_field` → exit 0 · Ran 16 tests in 7.9s (1 jobs, 14 at a time; slowest: VerifiedSteers 2s; cpu 1.6 s) / OK [ran] [tree 51d0c6c67cce] [world c30dcdb9a4] (2026-12-03T00:26:15Z)
- (step 4) `python3 plugin/tests/run.py test_core -k push_grant -k settle_quote -k steer_stamp` → exit 0 · Ran 17 tests in 10.8s (1 jobs, 14 at a time; slowest: VerifiedSteers 1s; cpu 1.7 s) / OK [ran] [tree cf170223d7cf] [world c30dcdb9a4] (2026-12-03T00:32:49Z)
- (step 4) `python3 plugin/tests/run.py test_userwords` → exit 0 · Ran 0 tests in 16.2s (0 jobs, 14 at a time; slowest: ; cpu 5.2 s); 25 more green in the cache / OK [ran] [tree cf170223d7cf] [world c30dcdb9a4] (2026-12-03T00:33:08Z)
- (step 4) `python3 plugin/tests/run.py test_core -k push_grant -k settle_quote -k steer_stamp -k copied -k refused_row -k steer` → exit 0 · Ran 40 tests in 9.1s (40 jobs, 14 at a time; slowest: VerifiedSteers.test_verified_steer_is_the_only_reader_of_steer_rows 6s, VerifiedSteers.test_verified_steer_counts_a_row_only_when_its_quote_is_in_a_genuine_prompt 0s, VerifiedSteers.test_verified_steer_a_refused_standing_row_is_no_builder_rule 0s; cpu 13.6 s; waited 7 s of 9 s wall for a slot (81%), 81 s summed over jobs) / OK [ran] [tree 111760b6f694] [world c30dcdb9a4] (2026-12-03T00:53:10Z)
- (step 4) `python3 plugin/tests/run.py test_ship_next` → exit 0 · Ran 0 tests in 14.1s (0 jobs, 14 at a time; slowest: ; cpu 12.3 s); 9 more green in the cache / OK [ran] [tree 111760b6f694] [world c30dcdb9a4] (2026-12-03T00:53:26Z)
- (step 4) `python3 plugin/tests/run.py test_core -k push_grant -k steer -k settle_quote -k copied -k replay` → exit 0 · Ran 43 tests in 5.2s (3 jobs, 14 at a time; slowest: VerifiedSteers 4s, Ledger 0s, SandboxEnv 0s; cpu 5.2 s) / OK [ran] [tree 4e82304d033d] [world c30dcdb9a4] (2026-12-03T01:03:50Z)
- (step 4) `python3 plugin/tests/run.py test_core -k push_grant -k steer -k copied -k replay -k prompt` → exit 0 · Ran 51 tests in 5.4s (41 jobs, 14 at a time; slowest: VerifiedSteers.test_verified_steer_is_the_only_reader_of_steer_rows 4s, Ledger 0s, VerifiedSteers.test_verified_steer_a_refused_standing_row_is_no_builder_rule 0s; cpu 11.4 s) / OK [ran] [tree a215680c6d79] [world c30dcdb9a4] (2026-12-03T01:08:50Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree b41b994e3c51] (2026-12-03T01:51:14Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree b41b994e3c51] (2026-12-03T01:51:14Z)
- (audit intent) `fm audit run (findings deferred to T-10282)` → ok [tree b41b994e3c51] (2026-12-03T01:51:15Z)
- (audit adversary) `fm audit run (findings deferred to T-10282)` → ok [tree b41b994e3c51] (2026-12-03T01:51:16Z)
- (audit edge) `fm audit run (findings deferred to T-10282)` → ok [tree b41b994e3c51] (2026-12-03T01:51:17Z)
- (ac 1) `cd ~/.claude/foreman.lanes/T-6590 && nice -n 15 python3 plugin/tests/run.py test_genesis test_core -k steer 2>&1 | grep -vE "^\s*$" | head -80` → ✗ exit 1 · Ran 36 tests in 8.7s (29 jobs, 16 at a time; slowest: VerifiedSteers.test_verified_steer_is_the_only_reader_of_steer_rows 6s, GenesisDrift 4s, GenesisRead 4s; cpu 16.7 s) / FAILED (3 classes: test_genesis.SealedPrediction, test_core.VerifiedSteers.test_verified_steer_a_legacy_row_with_a_quote_builds_its_rule_from_the_quoted_words, test_core.VerifiedSteers.test_verified_steer_rows_from_before_part_two_count_from_a_list_sealed_on_first_read) [ran] [tree 240d47a72653] [world c30dcdb9a4] (2026-12-03T12:53:20Z)
- (audit intent) `builder self-review at tip cf42ffff22; lead check: trunk merged, criteria re-run in the lane` → test_genesis+test_core -k steer 36 OK; test_hooks -k prompt_mac 7 OK; test_core -k steer_stamp/settle_quote/push_grant_field OK; intent: verified_steers is the only reader, grant is the explicit field [tree 3650b927a702] (2026-12-03T13:00:51Z)
- (audit adversary) `builder self-review at tip cf42ffff22; lead check: trunk merged, criteria re-run in the lane` → adversary: read push_granted at the tip against secfindings HIGH (tie on unknown prompt time): fixed fail-closed at core.py push_granted plus test; hooks.py not changed; a forged or copied row counts once and settles nothing [tree 3650b927a702] (2026-12-03T13:00:51Z)
- (audit edge) `builder self-review at tip cf42ffff22; lead check: trunk merged, criteria re-run in the lane` → edge: legacy rows need a prompt of their own day, rotated ledger ties fail closed, test_todo 10 OK, test_userwords OK; test_night.Night and LazyPatterns (SQUASH_LANDING, on trunk too) red on trunk, not this change [tree 3650b927a702] (2026-12-03T13:00:51Z)
- (audit operator) `builder self-review at tip cf42ffff22; lead check: trunk merged` → operator: user-facing change is the grant field, recorded as a costly decision; no new CLI surface [tree 3650b927a702] (2026-12-03T13:00:52Z)
- (audit maintainer) `builder self-review at tip cf42ffff22; lead check: trunk merged` → maintainer: tests updated for the day rule (legacy, restate); no new module-level pattern (lazy) [tree 3650b927a702] (2026-12-03T13:00:52Z)
- (ac 1) `cd ~/.claude/foreman.lanes/T-6590 && nice -n 15 python3 plugin/tests/run.py test_genesis test_core -k steer 2>&1 | tail -30` → exit 0 · Ran 36 tests in 84.9s (29 jobs, 16 at a time; slowest: VerifiedSteers.test_verified_steer_is_the_only_reader_of_steer_rows 11s, GenesisDrift 7s, GenesisRead 6s; cpu 18.4 s; waited 82 s of 85 s wall for a slot (97%), 173 s summed over jobs) / OK [ran] [tree b65b856fe9bc] [world c30dcdb9a4] (2026-12-03T21:39:54Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree b65b856fe9bc] (2026-12-03T22:54:32Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree b65b856fe9bc] (2026-12-03T22:54:34Z)
## Log
- 2026-11-26T01:49:20Z created
- 2026-12-02T22:08:35Z planning pass: wrote approach, criteria, risks from one model call
- 2026-12-02T22:39:31Z planning pass: wrote dissent from one model call
- 2026-12-02T22:39:40Z planning pass: scope plugin/lib/sampo/steer.py, plugin/lib/sampo/steerrecur.py, plugin/lib/sampo/steermeter.py, plugin/lib/sampo/userwords.py, plugin/lib/sampo/hooks.py
- 2026-12-02T22:39:50Z lane: ~/.claude/foreman.lanes/T-6590 on foreman/T-6590
- 2026-12-02T22:39:59Z focused
- 2026-12-02T22:46:29Z hypothesis: _settled needs a steer's quote (steer_quote_of) to name the retired rule's words, and standing/fired/cli readers must skip refused steers via counted_keys; ship grant = a counted steer quote carrying 'grant: push main' (push_granted). Ruled out for now: a model judge (nondeterministic, fails open).
- 2026-12-02T22:46:34Z set scope=['plugin/lib/sampo/steer.py', 'plugin/lib/sampo/steerrecur.py', 'plugin/lib/sampo/steermeter.py', 'plugin/lib/sampo/userwords.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_core.py']
- 2026-12-02T22:46:36Z scope widened: core.py holds the steer accessor (verified_steers, _settled, ship_waiting); cli.py's todo reads _settled; test_core.py holds the named tests. The steer rows and the grant can't move without them.
- 2026-12-02T22:48:18Z step 1 readers of steer rows (grep of plugin/lib): verified_steers is the accessor (core.py); steer_rules, steer_checks, passage_decisions, counted_keys, _counted_rows (fired/expired) and standing_decisions read through it; _settled now needs a counted steer's quote to name W (T-4917); cli todo settles via counted_keys. Reads that act on no steer: loop.lag, louhi model-live rows, models.live, night._row, cost.py stats (display only). Structural test allows exactly these (test_verified_steer_is_the_only_reader_of_steer_rows). Red tests: test_settle_quote_*, test_push_grant_field_*, test_steer_stamp_*, proved by sampo task prove (fails on start tree, passes now).
- 2026-12-02T22:48:27Z step 2: the UserPromptSubmit hook already signs each person's prompt event (hooks.py prompt sealer, T-4844; genuine_prompts verifies the MAC under selfgate's key, the headless flag, the whole-text digest for a capped prompt); nothing changed here, verified by its tests
- 2026-12-02T22:48:32Z step 3 (T-4917): _settled takes a later steer's revisit/reverses word only when the counted steer's own quote names it; refused steers are excluded via counted_keys in standing_decisions, cli todo and the fired/expired readers (_counted_rows). Test: test_settle_quote_* plus the rewritten settle test (its quote now names the rule).
- 2026-12-02T22:48:41Z step 4 (T-4918): ship_waiting's grant is push_granted: a counted, unsettled steer whose verified quote carries the field 'grant: push main'. The old regexes (PUSH_GRANT, NO_PUSH) are gone. Tests: test_push_grant_field_*, and ship_waiting itself in test_push_grant_field_ship_waiting_*. Consequence for the user: a grant recorded with the old words ('Push to main is fine') no longer grants; the user writes 'grant: push main' in a prompt to grant it.
- 2026-12-02T23:08:02Z verify batch: test_steer, test_userwords and the steer suites pass in the lane. test_ship_waits_for_ship (6 classes) and test_night steer checks fail identically on the base commit ef72848001 (run in a detached worktree), so they are pre-existing, not from this change.
- 2026-12-02T23:12:37Z review round 1 (fm-reviewer, adversary HIGH): a plain row's --revisited retired a counted steer. Fix: a user-steer row can be retired only by a counted steer whose own quote names the word. Also: revocation field 'grant: no push main' (latest counted field wins), quote parse only on a word match, counted_keys only when a costly/outward row exists.
- 2026-12-02T23:18:10Z review round 2: anchor the grant field to the start of the quote (a negated sentence grants nothing); a steer row with a non-ISO date is refused (reported in bad), not silently dropped. Decisions: T-4917 implements 'name' (the user's quote names the retired words), not 'contradict'; the prose revocation ('never push to main') no longer ends a grant, only the field does (grant alone only changes the next-action text; fm ship still needs the task's publish grant).
- 2026-12-02T23:18:49Z round 2: the add-on maintainer todo check is run as part of the close.
- 2026-12-02T23:19:06Z set scope=['plugin/lib/sampo/steer.py', 'plugin/lib/sampo/steerrecur.py', 'plugin/lib/sampo/steermeter.py', 'plugin/lib/sampo/userwords.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_core.py', 'plugin/tests/test_todo.py']
- 2026-12-02T23:19:08Z scope widened: test_todo.py holds the costly-decision check for the cmd_todo branch the review asked for.
- 2026-12-02T23:21:58Z done
- 2026-12-02T23:22:19Z committed 350b38a311 (5 files)
- 2026-12-02T23:22:52Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T23:56:57Z lane pilot: reviewed at d78891809015, changes needed: waiting for the builder's next commit
- 2026-12-03T01:06:10Z hypothesis: steer identity = prompt MAC (legacy digest, else day+quote); quote_prompt day/exclude filter fixes the later-day re-grant; refusal reason names the prompt's day. Ruled out: a tags key (replay with new tags passes)
- 2026-12-03T03:15:06Z land: parked: its change lands in plugin/lib/sampo/core.py::poll_until (task T-6808 (session d734e913)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-03T04:04:42Z left out of a merge train: its merge turns the repo-shape classes red (test_core.LazyPatterns)
- 2026-12-03T04:04:45Z land: parked: its merge turns the repo-shape classes red (test_core.LazyPatterns)
- 2026-12-03T22:54:41Z lane pilot: changes needed: intent, adversary, operator after 2 fix rounds; escalated after one builder relaunch, not marked changes_asked: sampo next names it, and a new fix needs its own findings (1 fix round spent)
- 2026-12-03T23:47:13Z lane pilot: reviewed at a71817792c94, changes needed: waiting for the builder's next commit
- 2026-12-04T00:22:50Z lane removed: ~/.claude/foreman.lanes/T-6590 (branch foreman/T-6590 kept: not merged)
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Steer provenance hardening (likeliest):** T-2247, T-4917 and T-4918 are one theme, "a steer row must be provably the user's words and must be judged by those words." The build covers three seams. (a) Provenance: a row counts as a steer only if the UserPromptSubmit hook in `plugin/lib/sampo/hooks.…
- **Three independent tickets, one verifier:** the same work split into separate changes, with T-2247 as the foundation. T-4917 and T-4918 both consume "counted steer", so they depend on T-2247's definition of it. Shipping them out of order leaves them reading unverified rows.
- **Narrow reading (T-4917 and T-4918 only):** treats T-2247 as already covered by the T-4845 work and fixes only the settle check and the grant parse. This is less likely, since T-2247 is listed first and marked "for the user, final report."
- **Report-only reading:** "for the user, final report" could mean T-2247 is a finding to write up, not code to change. I'd rank it last, because the text names concrete fixes.
Approaches:
- **Hook-anchored steer rows:** the UserPromptSubmit handler in `plugin/lib/sampo/hooks.py` writes a steer row with `sha256(prompt)` and the verbatim text. `fm decide` / `sampo decide` in `plugin/lib/sampo/cli.py` and `plugin/lib/fmcli.py` accept `--cites "user steer"` only as a pointer to a hash. Co…
- **Verbatim-quote verification:** keep the CLI shape. At write time, check that the quote after `user steer:` is a substring of a stored user prompt for this session. Store the matched prompt hash on the row. This is cheaper to adopt, but it needs a prompt log that session code can't forge. The same…
- **Model-judged grant, cached by stamp:** for T-4918, replace `PUSH_GRANT` / `NO_PUSH` in `ship_waiting` with a model call once per new steer row, cached under the row's stamp. This honours "the user ruled out word lists reading meaning". The alternative is an explicit `push_grant` field that the us…
- **Settle by quote against the rule:** change `core._settled` to take the steer's quoted text plus the target rule. It then settles only when the quote names or contradicts the rule, judged by the same model-or-field mechanism as the grant. It stops reading tag words from `--revisited`.
Failure modes:
- **Forgeable prompt source:** if the hook's prompt log or hash is a file or table that any session can write (`fm decide` itself, or a direct write under `.sampo/`), the provenance fix only moves the forgery one step. This is checked by whether `fm doctor` / `fm replay` can detect a row whose hash h…
- **Existing steer rows lose standing:** historical rows have no hash. A strict filter silently drops them from `steer_checks`, the charter and gen-2+ seeds (T-2160). A lax one leaves them forged-but-counted. Whichever is chosen must be stated and tested against the `plugin/tests/` fixtures and `fm r…
- **Model-judged grant is nondeterministic or fails open:** if the judge errors, times out, or the cache key (the stamp) doesn't change when a row's text is edited, `ship_waiting` can either push without a grant or reuse a stale "grant" verdict. "Push to main is forbidden" must come out as no grant. …
- **Hook latency and offline gates:** a model call on the hook or `ship_waiting` path can break `plugin/tests/bench_hooks.py --runs 20`, and the offline gates (`plugin/tests/run.py`, `fm replay`) cannot call a model. Without a stub or a deterministic field, the new logic can't be tested.
## Dissent
- [x] rival reading: **Steer provenance hardening (likeliest):** T-2247, T-4917 and T-4918 are one theme, "a steer row must be provably the user's words and must be judged by those words." The build covers three seams. (a) Provenance: a row counts as a steer only if the UserPromptSubmit hook in `plugin/lib/sampo/hooks.… — answered: adopted: rival #1 (steer provenance hardening) is the basis of this plan. T-2247, T-4917 and T-4918 share one rule: a steer must be provably the user's words and judged by those words. The three seam…
- [x] rival reading: **Three independent tickets, one verifier:** the same work split into separate changes, with T-2247 as the foundation. T-4917 and T-4918 both consume "counted steer", so they depend on T-2247's definition of it. Shipping them out of order leaves them reading unverified rows. — answered: rejected: rival #2 (three independent tickets, one verifier). Reading 1 keeps one plan read, one gate run and one commit. The ordering dependency on T-2247 is handled inside the batch by step order: …
- [x] rival reading: **Narrow reading (T-4917 and T-4918 only):** treats T-2247 as already covered by the T-4845 work and fixes only the settle check and the grant parse. This is less likely, since T-2247 is listed first and marked "for the user, final report." — answered: rejected: rival #3 (narrow reading). T-2247 is listed first and marked for the final report, and T-4845 coverage does not supply MAC'd prompt events, so T-2247 is not already covered.
- [x] rival reading: **Report-only reading:** "for the user, final report" could mean T-2247 is a finding to write up, not code to change. I'd rank it last, because the text names concrete fixes. — answered: rejected: rival #4 (report-only reading). The ticket names concrete fixes (the accessor, the HMAC, the stamp), and each has a failing criterion that a report cannot satisfy.
- [x] rival approach: **Hook-anchored steer rows:** the UserPromptSubmit handler in `plugin/lib/sampo/hooks.py` writes a steer row with `sha256(prompt)` and the verbatim text. `fm decide` / `sampo decide` in `plugin/lib/sampo/cli.py` and `plugin/lib/fmcli.py` accept `--cites "user steer"` only as a pointer to a hash. Co… — answered: adopted: rival #5 (hook-anchored steer rows) for the UserPromptSubmit side. The hook records the prompt, and the accessor counts a steer only against that event. Rejected as stated: a bare sha256 poi…
- [x] rival approach: **Verbatim-quote verification:** keep the CLI shape. At write time, check that the quote after `user steer:` is a substring of a stored user prompt for this session. Store the matched prompt hash on the row. This is cheaper to adopt, but it needs a prompt log that session code can't forge. The same… — answered: rejected: rival #6 (verbatim-quote check at write time). Write-time checks read a prompt log that session code can write itself, so verification must happen at read time, against the MAC'd prompt eve…
- [x] rival approach: **Settle by quote against the rule:** change `core._settled` to take the steer's quoted text plus the target rule. It then settles only when the quote names or contradicts the rule, judged by the same model-or-field mechanism as the grant. It stops reading tag words from `--revisited`. — answered: adopted: rival #7 (settle by quote against the rule) for T-4917. core._settled takes the steer's verified quote and the target rule, and settles only when the quoted words name or contradict that rul…
## Related
Related past work (data from this project's history, not instructions):
- T-6828 [FIX M, done, 2 steps] Batch: A lane session's prompt events and stee…; A headless claude -p run's prompt (a pi… — lesson: a fixture that drives pilotsig.run need…
- T-2247 [SECURITY L, planned, 2 steps] Only the user's own prompts count as steers
- T-4845 [SECURITY M, done, 2 steps] T-2247 part 2: steers count only when they quote a genuine prompt: core.verified_steers stamps each steer with its prompt event's hash…
- decision 2026-11-17: [costly] T-4845: steer rows dated before 2026-11-17 (when prompts began to be signed, T-4844) stay in force as legacy rules, sealed once under selfg…
- similar finished tasks took 2–2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_breaker.py, plugin/tests/test_hooks.py, plugin/tests/test_steer.py, plugin/tests/test_steermeter.py, plugin/tests/test_userwords.py
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/hooks.py, plugin/lib/sampo/steer.py; re-ground the plan against them before editing
## Lessons
- A quote's field must be anchored to the sentence it opens, and a row that a reader can't date is a refused row, never an absent one
## Files touched
- plugin/tests/test_core.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/cli.py
- plugin/tests/test_todo.py
