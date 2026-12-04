---
id: T-6146
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T03:34:52Z
updated: 2026-11-27T04:59:44Z
asked: derived
builder_model: haiku
base: 2c8775f2b29502dc2be12c9a10914045fa588408
base_tree: 5059635e16c94606c2ff48eedc797f8c64d2bd3c
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-23T03:39:16Z
plan0_scope: []
builder_returned: 2026-11-23T03:41:22Z
pilot_for: 2026-11-23T03:41:22Z
pilot_done_for: 2026-11-23T03:41:22Z
pilot_done_tip: 78861be138b7ab94670d81494d12c7722a0311f0
pilot_outcome: exception
reviewed_tip: 78861be138b7ab94670d81494d12c7722a0311f0
ptier: risky
ptier_why: sensitive: design/sampo/tokens.json
accepted_tip: 78861be138b7ab94670d81494d12c7722a0311f0
accepted_at: 1795405325.2
lane_stop: merged 2026-11-23T03:46:03Z
verified: strong
unproven: [ui-unshot]
---
# Baseline red on trunk HEAD (part 3 of T-6129): test_design_lint.Site and test_site_sampo.Tokens (a hand-typed cubic-bezier in the Rune tower page CSS)
## Raw request
> Baseline red on trunk HEAD (part 3 of T-6129): test_design_lint.Site and test_site_sampo.Tokens (a hand-typed cubic-bezier in the Rune tower page CSS)
## Interpretation
Part 3 of the trunk HEAD red (see T-6129): test_site_sampo.Tokens fails on a hand-typed cubic-bezier( in the Rune tower page CSS (colours, easings and faces must come from the shared tokens), and test_design_lint.Site fails on Foreman's own site. Reading 1 (chosen): replace the hand-typed easing with the shared token and fix the lint finding at its source. Reading 2: allowlist; ruled out, the lint exists to stop exactly this.
## Assumptions (confidence)
## Acceptance criteria
- [x] both classes pass on the lane tip merged with trunk — verify with `python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens`
## Non-goals
## Approach (options → choice → why)
1) Use the existing easing tokens from the shared sheet in place of the literal, and fix whatever test_design_lint.Site names. fails if: no token matches the curve: add one to the shared token source, not the page. 2) Allowlist the file. fails if: it hides the next one. 3) Do less: fix Tokens only. fails if: Site stays red. Choice 1 (85%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] run both classes on trunk, read what each names, find the merge that added it
2. [x] replace with tokens, fix the lint finding; run both classes plus test_left_out test_docs
## Resume here
## Docs impact
none: the grow tokens carry their own $description in tokens.json.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens` → ✗ exit 1 · Ran 8 tests in 5.6s (2 jobs, 16 at a time; slowest: Site 0s, Tokens 0s; cpu 5.1 s) / FAILED (2 classes: test_design_lint.Site, test_site_sampo.Tokens) [ran] [tree 5c317a44a446] [world c30dcdb9a4] (2026-11-23T03:39:28Z)
- (ac 1) `python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens` → exit 0 · Ran 8 tests in 5.6s (2 jobs, 16 at a time; slowest: Site 0s, Tokens 0s; cpu 5.1 s) / OK [ran] [tree 5a8865a90bdb] [world c30dcdb9a4] (2026-11-23T03:40:13Z)
- (step 2) `python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens` → exit 0 · Ran 0 tests in 2.0s (0 jobs, 16 at a time; slowest: ; cpu 1.7 s); 8 more green in the cache / OK [ran] [tree 5a8865a90bdb] [world c30dcdb9a4] (2026-11-23T03:40:20Z)
- (ac 1) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens` → exit 0 · Ran 8 tests in 1.1s (2 jobs, 16 at a time; slowest: Site 0s, Tokens 0s; cpu 1.0 s) / OK [ran] [tree 5a8865a90bdb] [world c30dcdb9a4] (2026-11-23T03:40:43Z)
- `python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens` → ✗ exit 1 · Ran 8 tests in 6.6s (2 jobs, 16 at a time; slowest: Site 0s, Tokens 0s; cpu 5.6 s) / FAILED (2 classes: test_design_lint.Site, test_site_sampo.Tokens) (start tree + this task's tests) [ran] [tree 5a8865a90bdb] [world c30dcdb9a4] (2026-11-23T03:41:05Z)
- `python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens` → exit 0 · Ran 0 tests in 1.8s (0 jobs, 16 at a time; slowest: ; cpu 1.6 s); 8 more green in the cache / OK [ran] [tree 5a8865a90bdb] [world c30dcdb9a4] (2026-11-23T03:41:05Z)
- (audit intent) `read the diff: genesis.css:233's hand-typed .9s cubic-bezier replaced by new motion tokens grow (900ms, [0.2,0.7,0.2,1]) in design/sampo/tokens.json, style.css block regenerated` → fixes both red classes at the source with identical rendered motion [tree 5a8865a90bdb] (2026-11-23T03:42:03Z)
- (audit edge) `values unchanged; generated block rebuilt by site/build.py --tokens; prove red→green recorded` → no regression; tokens used once (acceptable) [tree 5a8865a90bdb] (2026-11-23T03:42:03Z)
- (audit adversary) `tokens.json feeds generated CSS only: the two added values are a duration and a cubic-bezier array, no url(), no expression, no script path; the generator writes them into the token block` → nothing injectable added; no bypass [tree 5a8865a90bdb] (2026-11-23T03:42:03Z)
- (ac 1) `python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens` → exit 0 · Ran 8 tests in 11.0s (2 jobs, 16 at a time; slowest: Site 1s, Tokens 0s; cpu 9.0 s) / OK [ran] [tree 56f26074626b] [world c30dcdb9a4] (2026-11-27T04:38:23Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 78861be13)` → as recorded before the merge, after lane tip 78861be13 [tree 56f26074626b] (2026-11-27T04:38:23Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 78861be13)` → as recorded before the merge, after lane tip 78861be13 [tree 56f26074626b] (2026-11-27T04:38:23Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 78861be13)` → as recorded before the merge, after lane tip 78861be13 [tree 56f26074626b] (2026-11-27T04:38:23Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 78861be13)` → as recorded before the merge, after lane tip 78861be13 [tree 56f26074626b] (2026-11-27T04:38:23Z)
## Log
- 2026-11-23T03:34:52Z created
- 2026-11-23T03:38:46Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6146.builder.md
- 2026-11-23T03:39:16Z focused
- 2026-11-23T03:39:16Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-23T03:41:22Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-23T03:41:23Z lane pilot: a git attributes file names a driver: .gitattributes sets merge=sampo-map, which the git config defines (git would run it in the pilot's own calls)
- 2026-11-23T03:46:03Z merged worktree-agent-a85004b73b87e81a3 in merge train
- 2026-11-23T03:46:10Z land: close refused: T-6146 not finished, nothing ran: 1 thing missing; T-6146 touches what the user looks at (site/style.css, site/genesis/genesis.css) and has only `python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens`, `python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens`, `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens`… @ aaf23bbfead3 78861be13 8a320304a833
- 2026-11-23T03:59:31Z land: close refused: T-6146 not finished, nothing ran: 1 thing missing; T-6146 touches what the user looks at (site/style.css, site/genesis/genesis.css) and has only `python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens`, `python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens`, `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens`… @ aaf23bbfead3 78861be13 30a5e3c06961
- 2026-11-23T05:01:17Z land: close refused: T-6146 not finished, nothing ran: 1 thing missing; T-6146 touches what the user looks at (site/style.css, site/genesis/genesis.css) and has only `python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens`, `python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens`, `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens`… @ aaf23bbfead3 78861be13 f1cd7b46a794
- 2026-11-23T05:44:16Z land: close refused: T-6146 not finished, nothing ran: 1 thing missing; T-6146 touches what the user looks at (site/style.css, site/genesis/genesis.css) and has only `python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens`, `python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens`, `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens`… @ aaf23bbfead3 78861be13 961eac88b704
- 2026-11-23T07:05:30Z land: close refused: T-6146 not finished, nothing ran: 1 thing missing; T-6146 touches what the user looks at (site/style.css, site/genesis/genesis.css) and has only `python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens`, `python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens`, `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens`… @ aaf23bbfead3 78861be13 dc21332e3cb1
- 2026-11-25T07:11:51Z land: close refused: T-6146 not finished, nothing ran: 2 things missing; T-6146: the newest full sampo check on this tree failed (fm doctor): fix it and run sampo check again before closing; T-6146 touches what the user looks at (site/style.css, site/genesis/genesis.css) and has only `python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens`, `python3 plugin/tests/run.py test_design_lint.Site test_sit… @ aaf23bbfead3 78861be13 0c49e6061781
- 2026-11-25T07:45:15Z land: close refused: T-6146 not finished, nothing ran: 1 thing missing; T-6146 touches what the user looks at (site/style.css, site/genesis/genesis.css) and has only `python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens`, `python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens`, `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens`… @ aaf23bbfead3 78861be13 6bd95acfcbe2
- 2026-11-25T09:16:09Z land: close refused: T-6146 not finished, nothing ran: 1 thing missing; T-6146 touches what the user looks at (site/style.css, site/genesis/genesis.css) and has only `python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens`, `python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens`, `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens`… @ aaf23bbfead3 78861be13 db5c60376a6e
- 2026-11-25T10:17:34Z land: close refused: T-6146 not finished, nothing ran: 1 thing missing; T-6146 touches what the user looks at (site/style.css, site/genesis/genesis.css) and has only `python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens`, `python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens`, `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens`… @ aaf23bbfead3 78861be13 bfd6e0494c38
- 2026-11-25T12:40:31Z land: close refused: T-6146 not finished, nothing ran: 1 thing missing; T-6146 touches what the user looks at (site/style.css, site/genesis/genesis.css) and has only `python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens`, `python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens`, `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens`… @ aaf23bbfead3 78861be13 74d7f6e7e626
- 2026-11-25T15:28:12Z land: close refused: T-6146 not finished, nothing ran: 1 thing missing; T-6146 touches what the user looks at (site/style.css, site/genesis/genesis.css) and has only `python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens`, `python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens`, `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens`… @ aaf23bbfead3 78861be13 484eab598f2e
- 2026-11-25T19:46:54Z land: close refused: T-6146 not finished, nothing ran: 1 thing missing; T-6146 touches what the user looks at (site/style.css, site/genesis/genesis.css) and has only `python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens`, `python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens`, `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens`… @ aaf23bbfead3 78861be13 e8365f825d75
- 2026-11-26T01:07:32Z land: close refused: T-6146 not finished, nothing ran: 1 thing missing; T-6146 touches what the user looks at (site/style.css, site/genesis/genesis.css) and has only `python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens`, `python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens`, `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens`… @ aaf23bbfead3 78861be13 acd0dbcb1f1c
- 2026-11-26T19:50:51Z land: close refused: T-6146 not finished, nothing ran: 1 thing missing; T-6146 touches what the user looks at (site/style.css, site/genesis/genesis.css) and has only `python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens`, `python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens`, `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_design_lint.Site test_site_sampo.Tokens`… @ aaf23bbfead3 78861be13 8924ac398def
- 2026-11-27T04:38:27Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-27T04:38:33Z done
- 2026-11-27T04:38:33Z land: close commit pending
- 2026-11-27T04:59:42Z committed f1a53c60a (1 file)
- 2026-11-27T04:59:44Z land: close committed
- 2026-11-27T04:59:44Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a85004b73b87e81a3
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2852 [FEATURE M, done, 3 steps] Port 12's look to every section page (site/pages.py's template and blocks) and the Rune tower (site/genesis: index.html, genesis.css, g…
- playbook Motion: choreography, timing and reduced motion (fm playbooks show ui/motion)
- T-6145 [FIX M, active, 2 steps] Baseline red on trunk HEAD (part 2 of T-6129): test_exam.LanesKind, test_exam_gap.Gap, test_piped_gate_hint.BriefShowsTheUnpipedGate, tes…
- decision 2026-11-04: T-2852 andon: the section pages' shell and section language live in a new site/sections.css (linked after style.css, hash-versioned); bespoke compon…
- similar past tasks were M: consider --tier M
- the similar finished task took 3 steps
## Close fields
CHANGELOG: The tower page's upload bar takes its duration and easing from the shared tokens, which clears the trunk's red Site and Tokens tests. (T-6146)
TITLE: Upload bar growth takes its duration and easing from the shared tokens (T-6146)
LESSON: A literal that matches no shared token gets a token in design/sampo/tokens.json, not a page-local literal or an allowlist entry.
NUMBERS: none: the new grow tokens hold the old values (900ms, cubic-bezier(0.2, 0.7, 0.2, 1)), so the rendered motion is unchanged.
DOCS: none: the grow tokens carry their own $description in tokens.json.
## Measurements
none: the new grow tokens hold the old values (900ms, cubic-bezier(0.2, 0.7, 0.2, 1)), so the rendered motion is unchanged.
## Lessons
- A literal that matches no shared token gets a token in design/sampo/tokens.json, not a page-local literal or an allowlist entry.
## Files touched
- design/sampo/tokens.json
- site/genesis/genesis.css
- site/style.css
