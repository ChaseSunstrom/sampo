---
id: T-5035
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-18T21:00:34Z
updated: 2026-11-25T12:45:35Z
builder_model: haiku
base: 91d6c91699e50cc4dc1a9b07e3f2feea4774b8a8
base_tree: 0ab6f6078ba0d104f4f3b22bacfc5291b4bbeabd
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-19T03:40:09Z
plan0_scope: []
reviewed_tip: 6982eee66966c1dc8d9ae4cffd21fd07f462199d
lane_stop: merged 2026-11-22T08:00:19Z
accepted_at: 1795321731.4
verified: strong
---
# Site pages' numeric claims match stats.json after build, proved by a test (slice of T-4331)
## Raw request
> Site pages' numeric claims match stats.json after build, proved by a test (slice of T-4331)
## Interpretation
Reading 1 (chosen): a new test plugin/tests/test_site_claims.py builds the site to a temp dir, strips script/style/svg, extracts number+noun claims (stack cards, areas, tests, tasks, lanes, moonshots, feature pages) from index, features/cards, genesis and tools-style pages, and compares each with stats.json, genesis.json rows and PAGES counts; hard-coded count wording in site/pages.py (e.g. "Over a thousand stack cards", line 931) is made computed or removed. Reading 2 (ruled out): extend test_site_build.py landing test only, because it covers index alone and the task names tools and genesis pages too.
## Assumptions (confidence)
## Acceptance criteria
- [x] after a site build every number+noun claim in index, tools and genesis pages equals the stats it is drawn from, and no page hard-codes a count the build knows — verify with `python3 plugin/tests/run.py test_site_claims`
## Non-goals
## Approach (options → choice → why)
1) use what exists: extend test_site_build.test_its_counts_come_from_the_build (lines 254-272) with a generic scanner in a new test module reusing site() loader; likely outcome: covers all built pages, small. 2) do less: add stale-string denylist to existing test; fails if a new count goes stale in a phrasing not listed. 3) full NLP claim extraction; fails if prose false positives flood (release history rows legitimately carry old test counts, so the scan must skip release charts). Choice 1 (85%): scan only a named claim-noun list, exempt features/releases, and assert each found number equals its source.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/smith.py, plugin/lib/sampo/cli.py, MASTER.md, docs/map/files-lib-2.md, plugin/lib/fmfuncreview.py; past FIXes T-3996.
## Execution prompt
## Steps
1. [x] write plugin/tests/test_site_claims.py: build to a temp dir, extract number+noun claims, compare with stats.json and the cards/tests counts; fix site/ sources that hard-code a stale count
## Resume here
## Docs impact
none: a new test module and an internal build helper add no user-facing behaviour or new plugin/lib module
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_site_claims --deadline 500` → ✗ exit 1 · Ran 4 tests in 4.9s (1 jobs, 8 at a time; slowest: SiteClaims 1s; cpu 2.9 s) / FAILED (1 classes: test_site_claims.SiteClaims) [ran] [tree 425b40842ffd] [world c30dcdb9a4] (2026-11-19T03:42:43Z)
- (step 1) `python3 plugin/tests/run.py test_site_claims --deadline 500` → exit 0 · Ran 0 tests in 3.4s (0 jobs, 8 at a time; slowest: ; cpu 2.2 s); 4 more green in the cache / OK [ran] [tree 37424b337ace] [world c30dcdb9a4] (2026-11-19T03:44:05Z)
- (ac 1) `python3 plugin/tests/run.py test_site_claims` → exit 0 · Ran 0 tests in 3.1s (0 jobs, 8 at a time; slowest: ; cpu 2.1 s); 4 more green in the cache / OK [ran] [tree 37424b337ace] [world c30dcdb9a4] (2026-11-19T03:44:10Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_4bb0c67a-177-8 && python3 plugin/tests/run.py test_site_claims 2>&1 | tail -25` → exit 0 · Ran 4 tests in 5.2s (1 jobs, 8 at a time; slowest: SiteClaims 1s; cpu 4.6 s) / OK [ran] [tree 222b43564509] [world c30dcdb9a4] (2026-11-19T04:06:39Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_4bb0c67a-177-8 && python3 plugin/tests/run.py test_site_claims 2>&1 | grep -E "says|FAIL|OK" | head -4` → ✗ exit 1 · + [5] : features/review.html: 'audit lenses' says [6], the build's data says [5] / FAILED (failures=1) [ran] [tree 7d753701fafa] [world c30dcdb9a4] (2026-11-19T04:06:46Z)
- (step 1) `python3 plugin/tests/run.py test_site_claims` → exit 0 · Ran 0 tests in 2.9s (0 jobs, 8 at a time; slowest: ; cpu 2.1 s); 4 more green in the cache / OK [ran] [tree 222b43564509] [world c30dcdb9a4] (2026-11-19T04:06:55Z)
- (audit intent) `Read diff, test, build.py desc_of/render_page/render_index/build, pages.py; mapped criteria to code; grepped hand-typed counts` → Medium finding (number-word counts unchecked) fixed in 0fe97466b: sweep and typed scan read number words; Five audit lenses and twenty wildest are named claims checked against sources; Six mutation made test fail [tree 5594a56bf914] (2026-11-19T04:07:10Z)
- (audit adversary) `Followed page data into sinks; desc escaped via esc(); no other readers of p desc; looked for sweep evasions` → ok: no injection or path risk; number-word evasion fixed; line-wrapped phrase scan remains low-severity [tree 5594a56bf914] (2026-11-19T04:07:10Z)
- (audit edge) `Traced empty-stats, missing-key, missing-page and stale paths through desc_of, claims, setUpClass` → low: silent zero count with no stats outside build(), which guards it; brittle heading regex; captured as low follow-ups, not blocking [tree 5594a56bf914] (2026-11-19T04:07:11Z)
- (audit operator) `Costed one extra site build per test run; checked no install/hook/docs path touched` → ok: one-per-run cost, no defaults changed beyond the cards meta description [tree 5594a56bf914] (2026-11-19T04:07:11Z)
- (audit maintainer) `Compared with test_site_build.py landing assertions; checked python checklist` → low: missing type hints and failure-path test for desc_of; nits, non-blocking [tree 5594a56bf914] (2026-11-19T04:07:11Z)
- (audit intent) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer intent pass covers it: Read the diff, the test, build.py's desc_of, render_page, render_index and build(), and pages.py's cards desc. Mapped each criterion clause to code. Grepped the sour` → changes needed. The digit claims are well covered and the hard-coded 'Over a thousand stack cards' is gone. The pages.py hunk is not scope creep: it serves the 'no page hard-codes a count' clause. Number-word counts ('Five audit lenses', 'twenty wildest') are still hand-typed and unchecked (MEDIUM). [tree c4e4191c081c] (2026-11-19T16:51:45Z)
- (audit adversary) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer adversary pass covers it: Followed the page data into the new sinks. Checked that desc goes through 'esc()' in layout (build.py:444, 446) and that 'visible()' reads the escaped meta attrib` → ok. There is no injection or path risk, since desc is escaped and the callable is repo-owned. The only evasions are the line-wrapped phrase and the number-word gaps, both listed as findings. The past nits were rechecked, not just carried over: POSTER_MARK and the split assert are gone, the gallery r [tree c4e4191c081c] (2026-11-19T16:51:45Z)
- (audit edge) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer edge pass covers it: Traced the empty-stats, missing-key, missing-page, renamed-heading and stale-data paths through desc_of, claims() and setUpClass.` → changes needed (low). `render_index` with no stats and `desc_of` with empty stats give a silent '0 stack cards' (build.py:604, 601). The Genesis level words map KeyErrors on a digit heading, and the Level regex truncates two-digit levels. A missing page is a bare KeyError. build() already stops a st [tree c4e4191c081c] (2026-11-19T16:51:45Z)
- (audit operator) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer operator pass covers it: Costed the test as the gate grows. It adds one full site build per run (timeout 300 s) on top of the seven or more that test_site_build.py already runs. I checked` → ok with a nit. The extra build is a one-per-run cost with no per-session or parallel multiplier. The nit is that the build could be shared across site test classes (see the last finding). Nothing is installed or enabled, and no defaults change except the cards page meta description, which now reads [tree c4e4191c081c] (2026-11-19T16:51:46Z)
- (audit maintainer) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer maintainer pass covers it: Compared the new test with the existing test_site_build.py:254-273, which already asserts stack cards, areas and feature pages on the landing page. Checked the s` → changes needed (low). Files are opened with `with` and utf-8, and there are no mutable defaults or bare excepts. Missing: type hints on `visible`, `num` and `desc_of`, a direct failure-path test of `desc_of`, and the plain `assert` in setUpClass. The new tests overlap the old landing-page assertions [tree c4e4191c081c] (2026-11-19T16:51:46Z)
- (audit edge) `fm-reviewer (Sonnet) re-checked each finding of the last changes-needed review against trunk foreman/build on 2026-11-21, by file:line` → approve: number words checked (test_site_claims.py:34-42, 112-141); open LOW: silent '0 stack cards' on empty stats (site/build.py:601), captured [tree 4dbf069f5db2] (2026-11-22T03:09:09Z)
- (audit intent) `fm-reviewer (Sonnet) re-checked each finding of the last changes-needed review against trunk foreman/build on 2026-11-21, by file:line` → approve: number words checked (test_site_claims.py:34-42, 112-141); open LOW: silent '0 stack cards' on empty stats (site/build.py:601), captured [tree 4dbf069f5db2] (2026-11-22T03:09:10Z)
- (audit maintainer) `fm-reviewer (Sonnet) re-checked each finding of the last changes-needed review against trunk foreman/build on 2026-11-21, by file:line` → approve: number words checked (test_site_claims.py:34-42, 112-141); open LOW: silent '0 stack cards' on empty stats (site/build.py:601), captured [tree 4dbf069f5db2] (2026-11-22T03:09:10Z)
- (audit intent) `fm-reviewer (Sonnet) read the review-fix commit on the kept lane against the original findings on 2026-11-21, read-only` → approve: the level regex, num() and explicit raise are in; the counts hold [tree df37dcc6148e] (2026-11-22T04:28:49Z)
- (audit adversary) `fm-reviewer (Sonnet) read the review-fix commit on the kept lane against the original findings on 2026-11-21, read-only` → approve [tree df37dcc6148e] (2026-11-22T04:28:50Z)
- (audit edge) `fm-reviewer (Sonnet) read the review-fix commit on the kept lane against the original findings on 2026-11-21, read-only` → approve with nits: LOW WORDS stops at twenty and raises loudly [tree df37dcc6148e] (2026-11-22T04:28:50Z)
- (audit operator) `fm-reviewer (Sonnet) read the review-fix commit on the kept lane against the original findings on 2026-11-21, read-only` → approve [tree df37dcc6148e] (2026-11-22T04:28:50Z)
- (audit maintainer) `fm-reviewer (Sonnet) read the review-fix commit on the kept lane against the original findings on 2026-11-21, read-only` → approve [tree df37dcc6148e] (2026-11-22T04:28:50Z)
- (ac 1) `python3 plugin/tests/run.py test_site_claims` → exit 0 · Ran 4 tests in 28.9s (1 jobs, 16 at a time; slowest: SiteClaims 2s; cpu 8.9 s; waited 16 s of 29 s wall for a slot (56%), 16 s summed over jobs) / OK [ran] [tree 31e3b2302659] [world c30dcdb9a4] (2026-11-22T08:55:50Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6982eee66)` → as recorded before the merge, after lane tip 6982eee66 [tree 31e3b2302659] (2026-11-22T08:55:50Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6982eee66)` → as recorded before the merge, after lane tip 6982eee66 [tree 31e3b2302659] (2026-11-22T08:55:50Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6982eee66)` → as recorded before the merge, after lane tip 6982eee66 [tree 31e3b2302659] (2026-11-22T08:55:50Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6982eee66)` → as recorded before the merge, after lane tip 6982eee66 [tree 31e3b2302659] (2026-11-22T08:55:50Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6982eee66)` → as recorded before the merge, after lane tip 6982eee66 [tree 31e3b2302659] (2026-11-22T08:55:50Z)
## Log
- 2026-11-18T21:00:34Z created
- 2026-11-18T21:00:58Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_site_claims`
- 2026-11-19T03:39:49Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5035.builder.md
- 2026-11-19T03:40:09Z focused
- 2026-11-19T03:40:09Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-19T04:02:07Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-19T16:51:46Z check started on eb825d3f1 (pid 973236, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5035.log)
- 2026-11-19T16:51:46Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T22:49:37Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-21T21:03:01Z merged worktree-wf_4bb0c67a-177-8 in merge train
- 2026-11-22T00:37:00Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T08:00:19Z merged worktree-wf_4bb0c67a-177-8 in merge train
- 2026-11-22T08:56:02Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T08:56:16Z done
- 2026-11-22T08:56:16Z land: close commit pending
- 2026-11-22T08:56:53Z committed 70c23175a (1 file)
- 2026-11-22T08:57:01Z land: close committed
- 2026-11-22T08:57:03Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_4bb0c67a-177-8
- 2026-11-25T12:45:35Z not reverted: test_cli.HelpRegistrations, test_docs.PluginFiles, test_guard.KnownVars, test_kalevala_landed.Landed, test_map_room.MapRoom, test_panels_term.Look, test_panels_term.Width, test_readme_claims.ReadmeClaims, test_run.EnvClassified, test_selfcheck.SelfCheck, test_suite_hygiene.SuiteHygiene already fail on 202ba5f20's first parent
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5032 [FEATURE M, active, 1 steps] README numeric claims match live counts, proved by a test (slice of T-4331)
- T-2851 [FEATURE M, done, 3 steps] Port 12's landing page into site/: index.html, style.css and site.js from 12's site/ split, fonts self-hosted in site/assets/fonts with…
- T-1397 [FEATURE M, done, 1 steps] Intake offer: fm code prints one line when an indexed skill matches the request (name, lic — lesson: Stack cards name tools (cargo) mor…
- decision 2026-11-02: [revisited: steer-expansion exam. From a user's raw words] [cites: user steer 2026-11-02: MOONSHOT.md part B (start now)] [check: python3 plugin/tes…
- similar finished tasks took 1–3 steps
## Close fields
CHANGELOG: Site pages' numeric claims (stack cards, areas, tests, tasks, lanes, moonshots, feature pages, record tiles) are checked against stats.json, genesis.json and the page list after a build, and the cards page description computes its stack-card count instead of typing "Over a thousand" (T-5035)
TITLE: Site claims test: every count on the pages equals the build's data (T-5035)
LESSON: A count a page states in words ("Over a thousand") dodges a digit-only check, so test the noun, not the numeral: sweep for any count of a known noun and require a named claim to cover it, and scan page sources for typed counts.
NUMBERS: none: a consistency test, no metric moved
DOCS: none: a new test module and an internal build helper add no user-facing behaviour or new plugin/lib module
WHY-NOT-CAUGHT: test_site_build's stale-string list named only the phrasings already seen ("Over a thousand" guarded index.html but not the PAGES desc in pages.py), so a count in a new place or wording passed; no gate swept every built page.
## Measurements
none: a consistency test, no metric moved
## Why not caught
test_site_build's stale-string list named only the phrasings already seen ("Over a thousand" guarded index.html but not the PAGES desc in pages.py), so a count in a new place or wording passed; no gate swept every built page.
## Lessons
- A count a page states in words ("Over a thousand") dodges a digit-only check, so test the noun, not the numeral: sweep for any count of a known noun and require a named claim to cover it, and scan page sources for typed counts.
## Files touched
- .fm-scratch/explore.py
- plugin/tests/test_site_claims.py
- site/pages.py
- site/build.py
