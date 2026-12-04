---
id: T-8889
type: FIX
tier: M
status: planned
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-30T16:41:01Z
updated: 2026-12-03T06:14:54Z
asked: verbatim
inferred_deps: [T-7619, T-8785, T-8866, T-8875]
inferred_why: T-7619: named in its request; T-8785: named in its request; T-8866: named in its request; T-8875: named in its request
builder: 2026-12-03T06:14:54Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# Trunk red, cards and context: 7 classes red alone at 649455a6fe block every ship
## Raw request
> FIX!: Trunk red, cards and context: 7 classes red alone at 649455a6fe block every ship
> CONTEXT: The user, 2026-11-30: "why hasn't anything been pushed to github in like a week?" T-8866's ship at trunk 649455a6fe exited 1: 38 classes stay red when rerun alone, so every ship since 2026-11-26 was refused before the push. Trains gate on affected tests only and live trains land past known-red classes, so trunk drifts red and only the ship's full suite sees it. 192 trunk-red or baseline-red tasks were filed so far, and about 60 are open duplicates nobody works (e.g. T-8785, T-8806, T-8807, T-8820, T-8875 all name test_private_sink_inventory). T-8773's lane (active, fix round 1 findings untaken) already fixes test_drive_wait.DriveWait, test_drive_wait_requeue.EndToEndPush and test_perf_cost.DegradeOnPace: land it rather than fix those twice. T-7619's lane (stale since 2026-11-28) fixes guard and hook classes from an older red set.
> CONTEXT: Classes: test_card_kinds.Kinds, test_cardauthor.Grow, test_export.CallingCards, test_small_cards.FillToThirtyThousand, test_profile.Profile, test_context_tax.ContextTax, test_kalevala_giant.KalevalaGiant. Seen: test_profile's fresh install now gets a "Cards: ..." line in SubagentStartContext. For each class find the merge that turned it red (sampo bisect) and fix the code or the test to the intended behaviour. Related: T-8866, T-8773.
> DONE-WHEN: the seven classes pass alone :: python3 plugin/tests/run.py test_card_kinds test_cardauthor test_export test_small_cards test_profile test_context_tax test_kalevala_giant
## Interpretation
Reading 1 (chosen): of the seven named classes, at trunk 6cb83238f2 only test_profile.Profile (2 tests: a subagent's start now carries a 'Cards: ...' line the assertions do not expect, so they differ from macros.start_line()) and test_export.CallingCards (the deck card shout-readme is not listed in AGENTS.md, only the shipped failing-frame is) are red alone; test_card_kinds, test_context_tax, test_small_cards and test_kalevala_giant pass alone (T-8892 fixed context_tax), and test_cardauthor.Grow belongs to T-10298 (fix f7670d812b is on a lane branch, not yet on trunk), so it is out of scope here. Reading 2 (ruled out): fix all seven as listed, because five of them are already green or owned by T-10298, and a duplicate edit of callcards.py would conflict with that lane.
## Assumptions (confidence)
## Acceptance criteria
- [ ] test_profile.Profile passes alone with the subagent's Cards line expected — verify with `python3 plugin/tests/run.py test_profile -k Profile`
- [ ] test_export.CallingCards passes alone: AGENTS.md lists the fitting deck card shout-readme as a sampo card call line — verify with `python3 plugin/tests/run.py test_export -k CallingCards`
## Non-goals
## Approach (options → choice → why)
Option 1: edit the two profile assertions to expect macros.start_line() plus the Cards line (callcards.start_line on the test's repo), keeping the redaction and size checks; then bisect test_export (git log on plugin/lib/sampo/callcards.py and cli export) to see why shout-readme is not in the shortlist and fix the code or the test to the intended behaviour. likely outcome: both green with a test-side change for profile and a small code or test fix for export. Option 2: use-what-exists: pin both tests to a deck-less state with an existing env (FOREMAN_NO_CARDS or a empty SAMPO_CALLCARDS) so no Cards line appears. likely outcome: test_profile green fast, but it hides that the Cards line is now part of a subagent's start (T-6813) and test_export still needs its own cause. Option 3: do-less: just wait for T-10298 to land and rerun. fails if: T-10298 only fixes Backtest and Grow (its diff touches _load's hand field, not the shortlist), so test_profile stays red and every ship still refuses. Option 4: revert T-6813's Cards line from subagent starts. fails if: it is the intended feature (T-6813) and other tests assert it. Choice 1 (75%): the Cards line is intended, so the profile tests state it, and export is fixed at its own cause; read T-10298's diff first and do not touch callcards._load or Grow.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Run both classes alone and read the two profile failures (test_profile.py lines ~136 and ~153) and the export failure (test_export.py line ~129); read git show f7670d812b so T-10298's area (callcards._load hand field, Grow) stays untouched  <- CURRENT
2. [ ] Test-first for profile: make the two assertions build the expected text from macros.start_line() plus callcards.start_line(root) (the Cards line a managed or fresh subagent start carries), keep the BRIEF_MAX and withheld-profile checks; run test_profile
3. [ ] For export: print callcards.cards(root) found/broken and _shortlist for the test's repo with SAMPO_CALLCARDS set, name why shout-readme is dropped (git log -S on callcards.py), fix the code if behaviour regressed or the test spec only if the change was intended; run test_export
4. [ ] Run test_profile test_export test_card_kinds test_context_tax test_small_cards test_kalevala_giant together and a sampo check --affected; log that Grow is T-10298's
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_profile -k Profile` → ✗ exit 1 · Ran 46 tests in 456.0s (18 jobs, 14 at a time; slowest: Profile 4s, Profile.test_the_privacy_check_refuses_a_planted_ip_or_domain 4s, Profile.test_a_project_session_carries_it_within_the_budget 3s; cpu 18.8 s; waited 422 s of 456 s wall for a slot (93%), 952 s summed over jobs; left free slots to others: a priority run 5 s of 456 s wall) / FAILED (2 classes: test_profile.Profile.test_an_unreadable_private_term_list_withholds_the_profile_from_every_agent, test_profile.Profile.test_a_fresh_install_injects_nothing) [ran] [world c30dcdb9a4] (2026-12-03T06:14:34Z)
- (ac 2) `python3 plugin/tests/run.py test_export -k CallingCards` → ✗ exit 1 · Ran 1 tests in 9.5s (1 jobs, 14 at a time; slowest: CallingCards 2s; cpu 2.0 s) / FAILED (1 classes: test_export.CallingCards) [ran] [world c30dcdb9a4] (2026-12-03T06:14:34Z)
## Log
- 2026-11-30T16:41:01Z created
- 2026-12-03T06:14:54Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8889.builder.md
## Follow-ups captured
