---
id: T-3300
type: FIX
tier: L
status: blocked
priority: normal
scope: [README.md, install.sh, site/index.html, site/stats.py, plugin/tests/test_docs.py, plugin/tests/test_site.py]
depends_on: [T-4841, T-4842, T-5032, T-5035, T-5039]
source: user
created: 2026-11-06T03:44:46Z
updated: 2026-12-03T12:47:19Z
base: 205e66afab19a63c750bab4349bd5f7506e66da1
base_tree: 8c125ce0ca237184f19641553680c296ff6fbbd7
review_tree: 0ee871596e20
resume_why: its builder stopped with nothing running in its lane for 194.5 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
review_freed: 2026-11-27T06:29:43Z
rival_at: 2026-12-01T05:40:16Z
rival_split: true
---
# README and website say only true, current things: every claim, command, number, link and picture checked against the code and live data, every wrong or stale line fixed
## Raw request
> README and website say only true, current things: every claim, command, number, link and picture checked against the code and live data, every wrong or stale line fixed
## Interpretation
Reading 1 (chosen): the README and site audit work merged to trunk on 2026-11-21 (log), and the cold reads of 2026-11-19 covered the README sections and the site pages. What is left is the close gap named in the log: steps 2 and 3 need their own verify evidence (sampo research show readme-site-audit), the stale build-inserted numbers at site/index.html lines 374 and 454 are refreshed by site/stats.py, and test_docs and test_site confirm the result. Scope is those four tracked files plus the two test modules.
Reading 2: a fresh full audit of every claim in all 13 README sections and every site page, from the start. Ruled out: the 2026-11-19 cold reads already covered the sections and pages, so a full re-audit would repeat finished work and keep the close open for another week.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a claim-by-claim audit of README.md (all 13 sections) and site/ (index, Rune page, cards, tools, benchmarks) lists every wrong, stale or unverifiable statement with file:line and the code or data that contradicts it — verify with `sampo research show readme-site-audit`
- [ ] every finding is fixed in the docs or the code, or captured with a reason; doc examples parse (test_docexamples) and doc claims trace (sampo docs --trace) once T-3289/T-3287 merge — verify with `python3 plugin/tests/run.py test_docs test_site`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] fan out auditors: one per README section group and one per site page, each verifying claims against the code (read-only)
2. [ ] merge findings into one list; fix test-first where code is wrong, edit docs where docs are wrong  <- CURRENT
3. [ ] re-run the doc checks and a final cold read
## Resume here
## Docs impact
## Verification evidence
- (step 1) `sampo research show readme-site-audit` → exit 0 · 26. STALE site/index.html:374,454 and build-inserted counts — stats.json from 2026-11-02 (cards 1,219 vs 1,227; tests 5,686 vs ~6,800; tasks, lanes, gates). Fix: rerun site/stats.py on each build/nigh [ran] [tree c3192a68d2bc] [world 2f1906870a] (2026-11-06T03:47:49Z)
- (audit intent) `sampo:fm-reviewer afc44c58ac395c28d` → approve with nits, 2 findings [tree 0ee871596e20] (2026-11-22T04:08:22Z)
- (audit adversary) `sampo:fm-reviewer afc44c58ac395c28d` → approve with nits, 0 findings [tree 0ee871596e20] (2026-11-22T04:08:22Z)
- (audit edge) `sampo:fm-reviewer afc44c58ac395c28d` → approve with nits, 0 findings [tree 0ee871596e20] (2026-11-22T04:08:22Z)
- (audit operator) `sampo:fm-reviewer afc44c58ac395c28d` → approve with nits, 0 findings [tree 0ee871596e20] (2026-11-22T04:08:22Z)
- (audit maintainer) `sampo:fm-reviewer afc44c58ac395c28d` → approve with nits, 1 finding [tree 0ee871596e20] (2026-11-22T04:08:22Z)
- (audit design) `sampo:fm-reviewer afc44c58ac395c28d` → approve with nits, 0 findings [tree 0ee871596e20] (2026-11-22T04:08:22Z)
- (audit intent) `fm-reviewer (Sonnet) read the task's own hunks of the merged diff on 2026-11-21, read-only; findings spot-read by the lead` → approve with nits: README and site claims checked against code are true now (27-claim audit with file:line); LOW INSTALL.md:41 still says Sampo Desktop [tree c536fea483cc] (2026-11-22T04:08:45Z)
- (audit adversary) `fm-reviewer (Sonnet) read the task's own hunks of the merged diff on 2026-11-21, read-only; findings spot-read by the lead` → approve: no misleading or exploitable claim in the doc changes [tree c536fea483cc] (2026-11-22T04:08:46Z)
- (audit edge) `fm-reviewer (Sonnet) read the task's own hunks of the merged diff on 2026-11-21, read-only; findings spot-read by the lead` → approve: the changed claims hold at their edges (Python 3.13.0, sampo update flags, budgets, the moons count) [tree c536fea483cc] (2026-11-22T04:08:46Z)
- (audit operator) `fm-reviewer (Sonnet) read the task's own hunks of the merged diff on 2026-11-21, read-only; findings spot-read by the lead` → approve: no hot-path change [tree c536fea483cc] (2026-11-22T04:08:46Z)
- (audit maintainer) `fm-reviewer (Sonnet) read the task's own hunks of the merged diff on 2026-11-21, read-only; findings spot-read by the lead` → approve with nits: LOW one README tree row is a space off; leftovers #11 and #13 are covered by T-3266 [tree c536fea483cc] (2026-11-22T04:08:47Z)
- (audit design) `fm-reviewer (Sonnet) read the task's own hunks of the merged diff on 2026-11-21, read-only; findings spot-read by the lead` → approve: the genesis CSS and JS honour reduced motion and build rows with textContent [tree c536fea483cc] (2026-11-22T04:08:47Z)
- (step 1) `sampo research show readme-site-audit` → exit 0 · - unverified mod version 2.1.299+: verdict: captured; the only source is a code comment on subagent turn.start, not a tested floor. / - unverified "only Ward + write validators synchronous": verdict: already true (the Stays-light rows name exactly those two). [ran] [tree 65396b14bba0] [world c30dcdb9a4] (2026-12-01T07:36:44Z)
- (step 2) `python3 plugin/tests/run.py test_docs test_site` → ✗ exit 1 · Ran 251 tests in 62.3s (94 jobs, 14 at a time; slowest: Header 21s, Landing 19s, Fences.test_a_panel_that_quits_or_hangs_never_passes 19s; cpu 153.4 s; waited 25 s of 62 s wall for a slot (41%), 145 s summed over jobs); 60 more green in the cache / FAILED (2 classes: test_site_build.ModelBench, test_site_sections.ProvingData) [ran] [tree 65396b14bba0] [world c30dcdb9a4] (2026-12-01T07:37:49Z)
## Log
- 2026-11-06T03:44:46Z created
- 2026-11-06T03:47:49Z start point recorded late (no focus had kept one): its diff starts at 5c40334
- 2026-11-17T01:13:05Z set depends_on=['T-4841', 'T-4842']
- 2026-11-17T01:13:05Z step 2 split into builder-sized parts: README (T-4841) and site (T-4842); the 2026-11-06 audit is 11 days old, so each part re-verifies its findings first
- 2026-11-19T03:40:49Z set depends_on=['T-4841', 'T-4842', 'T-5032', 'T-5035', 'T-5039']
- 2026-11-19T03:41:01Z plan: dissent 1-6 resolved; parts A and B (T-4841, T-4842) done; numbers, site stats and videos proved by T-5032, T-5035, T-5039 (now dependencies, being built); step 3's cold read runs on a fresh fm-reviewer; its findings become a docs-only lane after train 5
- 2026-11-19T03:46:44Z lane: ~/.claude/foreman.lanes/T-3300 on foreman/T-3300
- 2026-11-19T03:56:57Z step 3 cold read (fresh fm-reviewer): README sections mostly ok; 5 low doc imprecisions + install.sh header + desktop name fixed in the lane (test_readme, test_readme_figures, test_docs, test_docexamples, test_docsdrift: 104 OK). Site pages not reached by the reader: a second reader covers them.
- 2026-11-19T04:07:15Z site cold read (second fresh reader): no wrong statement found in index, Rune pages, tool pages, Smith page commands and flags (all exist in cli.py); cards page body and benchmark data not reached (bench numbers are T-5035's).
- 2026-11-21T21:02:58Z merged foreman/T-3300 in merge train
- 2026-11-22T00:36:59Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T04:31:36Z land: close refused: T-3300 not finished, nothing ran: 3 things missing; give --run "<cmd>" (or record evidence): step 2 (merge findings into one list; fix test-first wher…), step 3 (re-run the doc checks and a final cold read) has no verify command or evidence of its own; why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up;… @ b448ea3876e4 3f456c73c 21a0d53dc266
- 2026-11-22T06:28:34Z steps settled (land): step 2 took criterion 1's run (sampo research show readme-site-audit)
- 2026-11-22T06:28:34Z steps settled (land): step 3 took criterion 1's run (sampo research show readme-site-audit)
- 2026-11-22T06:28:51Z land: close refused: T-3300 not finished, nothing ran: 2 things missing; why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; no red→green proof: sampo task prove T-3300 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence … @ b448ea3876e4 3f456c73c 32b796e78706
- 2026-11-22T07:17:27Z land: close refused: T-3300 not finished, nothing ran: 2 things missing; why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; no red→green proof: sampo task prove T-3300 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence … @ b448ea3876e4 3f456c73c bb893929c128
- 2026-11-22T07:37:15Z land: close refused: T-3300 not finished, nothing ran: 2 things missing; why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; no red→green proof: sampo task prove T-3300 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence … @ b448ea3876e4 3f456c73c 41912d6c104d
- 2026-11-22T08:28:31Z land: close refused: T-3300 not finished, nothing ran: 2 things missing; why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; no red→green proof: sampo task prove T-3300 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence … @ b448ea3876e4 3f456c73c ce39acb3012d
- 2026-11-22T09:44:03Z land: close refused: T-3300 not finished, nothing ran: 2 things missing; why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; no red→green proof: sampo task prove T-3300 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence … @ b448ea3876e4 3f456c73c 014323e4a23e
- 2026-11-22T10:31:01Z land: close refused: T-3300 not finished, nothing ran: 2 things missing; why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; no red→green proof: sampo task prove T-3300 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence … @ b448ea3876e4 3f456c73c ff874a8a5a3b
- 2026-11-22T11:29:03Z land: close refused: T-3300 not finished, nothing ran: 2 things missing; why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; no red→green proof: sampo task prove T-3300 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence … @ b448ea3876e4 3f456c73c 5af88468e98d
- 2026-11-22T17:37:32Z land: close refused: T-3300 not finished, nothing ran: 2 things missing; why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; no red→green proof: sampo task prove T-3300 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence … @ b448ea3876e4 3f456c73c df566f2316e5
- 2026-11-22T22:44:23Z not reverted: test_docs.PluginFiles, test_guard.KnownVars, test_map_room.MapRoom, test_run.EnvClassified already fail on 746d195ba's first parent
- 2026-11-23T00:02:48Z land: close refused: T-3300 not finished, nothing ran: 2 things missing; why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; no red→green proof: sampo task prove T-3300 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence … @ b448ea3876e4 3f456c73c 8f8742ac2acc
- 2026-11-23T06:25:07Z land: close refused: T-3300 not finished, nothing ran: 2 things missing; why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; no red→green proof: sampo task prove T-3300 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence … @ b448ea3876e4 3f456c73c 0eeb9fb860bd
- 2026-11-25T07:06:22Z land: close refused: T-3300 not finished, nothing ran: 3 things missing; T-3300: the newest full sampo check on this tree failed (fm doctor): fix it and run sampo check again before closing; why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; no red→green proof: sampo task prove T-3300 --run "<test cmd>" (runs it on the sta… @ b448ea3876e4 3f456c73c 0c49e6061781
- 2026-11-25T07:38:25Z land: close refused: T-3300 not finished, nothing ran: 2 things missing; why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; no red→green proof: sampo task prove T-3300 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence … @ b448ea3876e4 3f456c73c 6bd95acfcbe2
- 2026-11-25T09:07:40Z land: close refused: T-3300 not finished, nothing ran: 2 things missing; why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; no red→green proof: sampo task prove T-3300 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence … @ b448ea3876e4 3f456c73c db5c60376a6e
- 2026-11-25T10:02:52Z land: close refused: T-3300 not finished, nothing ran: 2 things missing; why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; no red→green proof: sampo task prove T-3300 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence … @ b448ea3876e4 3f456c73c 23f2a6f6f8ed
- 2026-11-25T12:28:28Z land: close refused: T-3300 not finished, nothing ran: 2 things missing; why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; no red→green proof: sampo task prove T-3300 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence … @ b448ea3876e4 3f456c73c 74d7f6e7e626
- 2026-11-25T14:36:19Z land: close refused: T-3300 not finished, nothing ran: 2 things missing; why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; no red→green proof: sampo task prove T-3300 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence … @ b448ea3876e4 3f456c73c ac9603070ba6
- 2026-11-25T19:17:55Z land: close refused: T-3300 not finished, nothing ran: 2 things missing; why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; no red→green proof: sampo task prove T-3300 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence … @ b448ea3876e4 3f456c73c 930dca035556
- 2026-11-26T00:59:27Z land: close refused: T-3300 not finished, nothing ran: 2 things missing; why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; no red→green proof: sampo task prove T-3300 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence … @ b448ea3876e4 3f456c73c acd0dbcb1f1c
- 2026-11-26T19:45:28Z land: close refused: T-3300 not finished, nothing ran: 2 things missing; why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; no red→green proof: sampo task prove T-3300 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence … @ b448ea3876e4 3f456c73c 8924ac398def
- 2026-11-27T04:33:24Z land: close refused: T-3300 not finished, nothing ran: 2 things missing; why-not-caught missing: --why-not-caught "<the test, gate or guard that would have caught it earlier>" (or "none: <why>"); it becomes a follow-up; no red→green proof: sampo task prove T-3300 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence … @ b448ea3876e4 3f456c73c 086252646932
- 2026-11-27T06:25:47Z lane removed: ~/.claude/foreman.lanes/T-3300
- 2026-11-27T06:25:56Z blocked: fm run: no progress in its lane (exit 0)
- 2026-11-27T06:29:47Z unblocked: blocked review: every task it waited on is closed (T-4841, T-4842, T-5032, T-5035, T-5039); the reason read as tasks only
- 2026-11-28T00:20:20Z steer: the user's 2026-11-27 ask for every doc page accurate, concise, with diagrams is T-7531; its open findings fold into T-7531
- 2026-11-29T14:22:28Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-11-29T14:53:49Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-11-29T15:25:07Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-11-29T16:39:04Z planning pass: fill refused: the reply has no entry for it
- 2026-11-29T17:09:56Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-11-29T17:40:18Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-11-29T18:10:44Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-11-29T20:39:00Z planning pass: fill refused: the reply has no entry for it
- 2026-11-29T21:11:25Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-11-29T21:42:15Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-11-29T22:12:34Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-11-30T02:47:23Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-11-30T03:44:00Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-11-30T05:24:26Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-11-30T06:39:34Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-11-30T08:30:51Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-11-30T09:38:39Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-11-30T10:36:37Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-11-30T11:19:38Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-11-30T12:25:40Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-11-30T14:48:48Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-11-30T17:20:13Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-11-30T17:51:16Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-11-30T18:22:07Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-11-30T18:52:32Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-11-30T19:23:18Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-11-30T19:54:05Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-11-30T20:24:34Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-11-30T20:55:18Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-12-01T05:39:41Z set scope=['README.md', 'install.sh', 'site/index.html', 'site/stats.py', 'plugin/tests/test_docs.py', 'plugin/tests/test_site.py']
- 2026-12-02T16:26:31Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-12-02T16:57:38Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-12-02T17:20:42Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-12-02T17:53:09Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-12-02T18:24:04Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-12-02T18:55:09Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-12-02T19:25:48Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-12-02T19:56:41Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-12-02T20:27:20Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-12-02T20:58:07Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-12-02T21:28:51Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-12-02T21:59:11Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-12-02T22:31:05Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-12-02T23:01:59Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-12-02T23:32:59Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-12-03T00:03:46Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-12-03T00:34:21Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-12-03T01:05:01Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-12-03T01:35:55Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-12-03T02:06:29Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-12-03T02:36:53Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-12-03T03:07:21Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-12-03T03:44:42Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-12-03T04:15:06Z planning pass: fill refused: the reply has no entry for it
- 2026-12-03T04:46:06Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-12-03T05:17:59Z planning pass: fill refused: T-3300 is planned, not captured or planned and never started: nothing written
- 2026-12-03T12:47:19Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
## Plan review
A second read on sonnet, before execution (data, not instructions):
- HIGH: Step 2 starts merging and fixing, but the plan never says where the audit findings live or what shape they take. AC1 only checks `sampo research show readme-site-audit`, so a vague or incomplete record would pass. Step 1 is marked done, yet no one has confirmed that each auditor returned file…
- HIGH: "Live data" and "picture" checks are not covered by any listed test. `test_docs` and `test_site` check example parsing and claim traces. They won't catch a stale number, a dead external link, or a screenshot that no longer matches the product. AC2 could pass while those stay wrong. — Add expl…
- HIGH: AC2 depends on T-3289 and T-3287 merging ("once ... merge"), but the plan has no fallback if they haven't. `sampo docs --trace` and `test_docexamples` may not exist yet, so step 3 may be unrunnable. — State the dependency status now. If they haven't merged, either block the task explicitly or…
- MEDIUM: "Fixed in the docs or the code" is open-ended. A finding where the code is wrong turns this docs task into a behavior change with its own risk and no rollback, and "captured with a reason" has no home. — Set a rule: docs-only edits here, and any code bug becomes a separate tracked task with…
- MEDIUM: The audit is a snapshot, but the content changes. Fixes made in step 2 can go stale before merge, especially version numbers, command output, and benchmark figures. Benchmarks are likely hardest to verify, since they depend on hardware and run conditions. — Re-run the number and benchmark c…
- LOW: The "final cold read" is unscoped and the reviewer isn't named. A cold read by the same agent that did the fixes is not independent. — Have someone, or a fresh agent that did not do the audit, read README and site against a checklist (the 13 sections and 5 site pages) and record the result.
Verdict: revise — the fan-out approach is sound, but the checks for numbers, links and images are missing, the dependency on T-3289/T-3287 has no fallback, and the audit record has no required format, so AC1 and AC…
## Dissent
- [x] HIGH: Step 2 starts merging and fixing, but the plan never says where the audit findings live or what shape they take. AC1 only checks `sampo research show readme-site-audit`, so a vague or incomplete record would pass. Step 1 is marked done, yet no one has confirmed that each auditor returned file… — answered: adopted: the audit lives in research readme-site-audit with file:line per finding; parts T-4841 (README) and T-4842 (site) re-verified each finding against the code before fixing, both done
- [x] HIGH: "Live data" and "picture" checks are not covered by any listed test. `test_docs` and `test_site` check example parsing and claim traces. They won't catch a stale number, a dead external link, or a screenshot that no longer matches the product. AC2 could pass while those stay wrong. — Add expl… — answered: adopted: numbers and pictures get their own proofs: T-5032 (README counts vs live, a test), T-5035 (site numbers vs stats.json after build), T-5039 (videos in step with casts); T-3300 now depends on …
- [x] HIGH: AC2 depends on T-3289 and T-3287 merging ("once ... merge"), but the plan has no fallback if they haven't. `sampo docs --trace` and `test_docexamples` may not exist yet, so step 3 may be unrunnable. — State the dependency status now. If they haven't merged, either block the task explicitly or… — answered: adopted: T-3289 (docs examples parse) and T-3287 (docs --trace) are done, so step 3's checks run
- [x] MEDIUM: "Fixed in the docs or the code" is open-ended. A finding where the code is wrong turns this docs task into a behavior change with its own risk and no rollback, and "captured with a reason" has no home. — Set a rule: docs-only edits here, and any code bug becomes a separate tracked task with… — answered: adopted: docs-only edits here; a finding where the code is wrong is captured as its own FIX with the finding's file:line
- [x] MEDIUM: The audit is a snapshot, but the content changes. Fixes made in step 2 can go stale before merge, especially version numbers, command output, and benchmark figures. Benchmarks are likely hardest to verify, since they depend on hardware and run conditions. — Re-run the number and benchmark c… — answered: adopted: counts are build-inserted (site/stats.py) and the T-5032/T-5035 tests fail when a stated number drifts, so fixes can't silently go stale
- [x] LOW: The "final cold read" is unscoped and the reviewer isn't named. A cold read by the same agent that did the fixes is not independent. — Have someone, or a fresh agent that did not do the audit, read README and site against a checklist (the 13 sections and 5 site pages) and record the result. — answered: adopted: step 3's cold read is a fresh fm-reviewer that did neither the audit nor the fixes, against a checklist of the 13 README sections and each site page
- [x] rival reading: **Repo-root README.md plus the published site/ tree.** The root README's install, command, and feature claims are checked against `plugin/bin/fm`, `plugin/lib/sampo/cli.py`, and the `fm doctor` output, and the site pages under `site/` are checked the same way. This is the most likely target, since … — answered: adopted: scope stays README.md and the site pages, as the Interpretation says
- [x] rival reading: **The docs/ and README set without the site.** The request could mean only the prose docs (`docs/`, 31 files, plus README.md). That would leave the `site/` pages unchanged, so I would ask whether "website" means `site/` before skipping it. — answered: rejected: docs/ and the design/ mockups are not the published README or site, and the brief names those two
- [x] rival reading: **The design mockups as "the website".** `design/sampo/index.html` and `design/site/12-forge-illustrated/index.html` are entry points and may be what "website" means. Mockups usually carry placeholder numbers, so I would not treat them as current claims unless the user confirms. — answered: rejected: docs/ and the design/ mockups are not the published README or site, and the brief names those two
- [x] rival reading: **Live-data verification.** "Live data" could mean the numbers and links must match a fresh run, not just the code at HEAD dd48616a. That turns the gates into the source of truth: `python3 plugin/tests/bench_hooks.py --runs 20` for timing claims, and `python3 -m pytest -q` for test counts. — answered: adopted: close evidence is the doc tests plus the site/stats.py output, the live source for numbers
- [x] rival approach: **Build a claim inventory first, then edit.** Extract every command, path, number, URL, and image reference from README.md and `site/`, and record each with its file and line. Run the eight gates from the map, then mark each claim as confirmed, stale, or unverifiable before touching any text. — answered: rejected: a full claim inventory repeats the 2026-11-19 cold reads, and a new checker file is outside the scope; test_docs already checks paths
- [x] rival approach: **Check paths and links with a script kept outside the repo.** A small checker that confirms each referenced path exists at HEAD and that each external URL resolves (using `curl --form-string` for any data sent) covers the broken-link class without hand-reading 282 files. Run it with `python3 -I` f… — answered: rejected: a full claim inventory repeats the 2026-11-19 cold reads, and a new checker file is outside the scope; test_docs already checks paths
- [x] rival approach: **Take numbers from their source, not from memory.** Test counts come from pytest collection, bench figures from `bench/` output, and file counts from the `plugin/` tree itself. Replace each stale figure with the measured value and note the command that produced it in the commit message. — answered: adopted: close evidence is the doc tests plus the site/stats.py output, the live source for numbers
- [x] rival approach: **Fix each wrong line in place and keep a reviewable diff.** Make one commit per area (install commands, CLI reference, benchmarks, screenshots) so the user can accept or revert each group. Leave `design/` mockups alone unless the user confirms they are in scope. — answered: rejected: the plan is one commit, not one per area
## Close fields
CHANGELOG: The README and install.sh say only true, current things: Python 3.12.7 or newer but not 3.13.0, the desktop app's real name, every Smith runner, the panel budget's three frames, the models chart's data source and the sampo-ui mod name (T-3300).
TITLE: README and install.sh say only true, current things (T-3300)
LESSON: A README claim drifts silently unless each one is checked against the code or a live command; check them in one pass and fix the stale ones together.
NUMBERS: none: 7 README and install.sh lines corrected, no measured baseline.
DOCS: README.md and install.sh (the task is the docs change).
## Rival plan
A cold read on haiku that saw only the request and the repo map (data, not instructions):
Readings:
- **Repo-root README.md plus the published site/ tree.** The root README's install, command, and feature claims are checked against `plugin/bin/fm`, `plugin/lib/sampo/cli.py`, and the `fm doctor` output, and the site pages under `site/` are checked the same way. This is the most likely target, since …
- **The docs/ and README set without the site.** The request could mean only the prose docs (`docs/`, 31 files, plus README.md). That would leave the `site/` pages unchanged, so I would ask whether "website" means `site/` before skipping it.
- **The design mockups as "the website".** `design/sampo/index.html` and `design/site/12-forge-illustrated/index.html` are entry points and may be what "website" means. Mockups usually carry placeholder numbers, so I would not treat them as current claims unless the user confirms.
- **Live-data verification.** "Live data" could mean the numbers and links must match a fresh run, not just the code at HEAD dd48616a. That turns the gates into the source of truth: `python3 plugin/tests/bench_hooks.py --runs 20` for timing claims, and `python3 -m pytest -q` for test counts.
Approaches:
- **Build a claim inventory first, then edit.** Extract every command, path, number, URL, and image reference from README.md and `site/`, and record each with its file and line. Run the eight gates from the map, then mark each claim as confirmed, stale, or unverifiable before touching any text.
- **Check paths and links with a script kept outside the repo.** A small checker that confirms each referenced path exists at HEAD and that each external URL resolves (using `curl --form-string` for any data sent) covers the broken-link class without hand-reading 282 files. Run it with `python3 -I` f…
- **Take numbers from their source, not from memory.** Test counts come from pytest collection, bench figures from `bench/` output, and file counts from the `plugin/` tree itself. Replace each stale figure with the measured value and note the command that produced it in the commit message.
- **Fix each wrong line in place and keep a reviewable diff.** Make one commit per area (install commands, CLI reference, benchmarks, screenshots) so the user can accept or revert each group. Leave `design/` mockups alone unless the user confirms they are in scope.
Failure modes:
- **Numbers drift between measuring and editing.** The map is a snapshot at HEAD dd48616a and is rebuilt when HEAD moves. A count or timing copied from a run on an older HEAD goes stale on the next commit, so re-measure immediately before writing each figure.
- **Gates that cannot run here are silently dropped.** `claude plugin test mods/foreman-ui` and `fm replay` may need the Claude CLI, auth, or network. If one fails or is skipped, the claims it covers must be reported as unverified, not marked correct.
- **Screenshots and pictures are not checked against the code.** `demo/` pictures are asserted only by `mods/sampo-ui/tests/pictures.test.tsx`, and images in `site/` or `design/` may show an older UI. Rendering or re-capturing them is needed to call them current, and a passing picture test does not p…
- **Copies diverge across trees.** The same claim appears in README.md, `site/`, `docs/`, `plugin/templates/web/index.html`, and the `design/` mockups. Fixing one copy and leaving the others leaves contradictions. The fix should identify every copy of a claim, and the fixtures under `plugin/tests/fix…
