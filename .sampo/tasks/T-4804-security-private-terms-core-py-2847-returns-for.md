---
id: T-4804
type: SECURITY
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-16T09:41:03Z
updated: 2026-11-17T08:43:10Z
rival_at: 2026-11-16T10:08:51Z
rival_split: true
builder_model: haiku
base: 58342fb7a5e87cb745a04d473c5fc0b40eecf187
base_tree: 94bc9133ab5cfd30a40dd4fa54627bb40fe3a118
predict_minutes: 27
predict_attempts: 1
plan0_at: 2026-11-16T10:09:23Z
plan0_scope: []
builder_returned: 2026-11-16T16:58:43Z
lane_stop: merged 2026-11-16T18:30:41Z
lane_verified: 77a0c00b27bab427a086c2d9acaa89ac269271ed
verified: strong
unproven: [meaning]
---
# SECURITY: private_terms() (core.py ~2847) returns [] for an unreadable private-term…
## Raw request
> SECURITY: private_terms() (core.py ~2847) returns [] for an unreadable private-term list, so its other readers fail open silently: sync.py mirror export (~289, ~428), readme.py ~77, rune.py ~1274, core.redact_local, profile.has_private; T-4785 fixed only the landing paths (found by T-4785's reviewer, 2026-11-16)
## Interpretation
core.private_terms() (plugin/lib/sampo/core.py about line 2830) returns [] when the user's private-term list cannot be opened or parsed (except (OSError, ValueError): return []), the same answer as 'no terms'. T-4783 and T-4785 made the landing paths hold on an unreadable list through core.private_list's statuses; every other reader still takes [] as nothing to hide: core.redact_local (about 2821) and the function at about 2871, readme.py:77, sync.py:289, 428, 630, 639 (the mirror export that leaves the machine), watch.py:673, rune.py:1274, profile.has_private, release.py:389 and 429, train.py:746. A reader that redacts, scans or exports with an unreadable list lets the user's domain or a login through with no word said. Reading 1 (taken): one reading of the list for everyone: private_terms keeps its signature for callers that only display, and a second call (or a parameter) gives the status T-4785 already defined (ok, none, empty, unreadable); every reader whose output leaves the machine or is written into the repository (sync export, readme, rune's publish, redact_local where its result is published or committed) refuses or holds on 'unreadable' with a fixed line that names neither the path's contents nor a term; readers that only decorate local output say it once and go on. Classify each reader by reading it, and list the classification in the report: what leaves the machine, what is written to the repository, what stays local. Reading 2 (ruled out): make private_terms raise for everyone; a local status line would then crash on a damaged file. Never read the user's real list; tests use an invented term and a temp state folder. Never write a private term, address or login into a test, message or event.
## Assumptions (confidence)
## Acceptance criteria
- [x] with the term list unreadable, every reader whose output leaves the machine or lands in the repository refuses with a fixed line and writes nothing, local-only readers say so once and go on, and with a readable list every reader behaves as before — verify with `python3 plugin/tests/run.py test_private_terms test_sync test_readme test_release_py`
## Non-goals
No change to the list's format or location, to what a term matches, or to the landing paths T-4785 covers.
## Approach (options → choice → why)
1) Use core.private_list's status (from T-4785: read its code on the trunk or merge the lane's commit only if it has landed; if it has not landed, build on trunk and say what will need a merge) in each reader; outward and repository-writing readers refuse on unreadable through one small helper (private_or_refuse(who)) so the wording and the rule are one place; add a test per reader with the list made unreadable (a directory in its place, bad JSON, no permission). likely outcome: about 60 lines and a dozen tests. fails if: a reader runs in a hook or a loop where a refusal would stall every call (then it warns once per run and marks its output as not scanned, and the report says which). 2) Make the list self-healing: keep a last-good copy and fall back to it; likely outcome: fewer refusals. fails if: the fallback hides that the list is damaged, and a stale copy misses terms added since. 3) use what exists: core.private_list, release.say_no_list, lanes.private_refusal's SCAN_FAILED wording, the private_scan_failed event. likely outcome: no new wording or event; fails if: private_list is only in the unlanded T-4785 lane (then define the same statuses here in a way that merges cleanly). 4) do less: only the mirror export in sync.py, the one that leaves the machine; fails if: the README builder or rune's publish writes a term into the repository, which the next push carries out. Choice 1 with 3 (80%). AMENDED after the rival read: the mechanism is a typed error from the source: private_terms() raises PrivateTermsUnreadable when the list exists but cannot be read or parsed and returns [] only when it is absent or empty; outward and repository-writing readers let it become a clean refusal with the fixed line; local display readers call the explicitly named lenient variant and say once that the list could not be read; every caller in plugin/lib (fmcore.py and fmguard.py included) is found by grep and classified; hooks must never crash from it (catch at the hook boundary and treat as 'not scanned, said once'); sampo doctor names an unreadable list.
## Risks and rollback
Risk: a refusal in a path that runs unattended (the mirror sync) stops it every time while the list is damaged: that is the intent, but the line must say how to see the problem (sampo private list) and the run must exit cleanly. Risk: a test or message leaks the list's path contents: fixed wording only. Rollback: revert the commit.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/tests/test_lanes.py, plugin/lib/sampo/lanes.py, plugin/tests/test_core.py; past FIXes T-2839, T-2866, T-2951, T-2988, T-3189.
## Execution prompt
## Steps
1. [x] classify every reader of private_terms (grep the whole plugin/lib); failing test per outward or repository-writing reader with an unreadable list; the one helper; report the classification table; map note
## Resume here
<!-- auto -->
- 2026-11-16T16:20:08Z steps 1/1 done
- git: worktree-agent-a25ed41e2d16bf0cd; 14 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/mcp.py, plugin/lib/sampo/profile.py, plugin/lib/sampo/readme.py, plugin/lib/sampo/sync.py, plugin/lib/sampo/train.py, plugin/tests/test_lane_train.py
- touched since last checkpoint: plugin/lib/sampo/doctor.py, plugin/lib/sampo/profile.py, plugin/lib/sampo/mcp.py, plugin/lib/sampo/sync.py, plugin/lib/sampo/train.py, plugin/tests/test_lane_train.py, plugin/lib/sampo/readme.py, plugin/tests/test_readme.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/cli.py, plugin/tests/test_sync.py, plugin/tests/test_private_terms.py, plugin/tests/test_profile.py
## Docs impact
none: no verb or flag changed; the refusal line is fixed text in core and the readers' docstrings say which are strict
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_private_terms test_sync test_readme test_release_py` → ✗ exit 1 · Ran 115 tests in 106.8s (68 jobs, 8 at a time; slowest: Rendered 80s, Shots 11s, Diagram 4s; cpu 112.3 s; waited 36 s of 107 s wall for a slot (34%), 224 s summed over jobs) / FAILED (4 classes: test_private_terms.Unreadable, test_release_py.UnreadableList, test_sync.Sync.test_a_readable_list_exports_as_before, test_sync.Sync.test_an_unreadable_private_list_stops_the_export_and_import_and_writes_nothing) [ran] [tree c75d39f0935c] [world c30dcdb9a4] (2026-11-16T10:17:55Z)
- (ac 1) `python3 plugin/tests/run.py test_private_terms test_sync test_readme test_release_py` → ✗ exit 1 · ... [19954 characters truncated] ... / olding `needle` (bytes), oldest first, where row keeps it (not\n    None) and its first item (a ts or a day) is … at": at})\n    try:\n        with open(os.path.join(p.dir, "map.json"), encoding="utf-8") as f:\n            suggested = [str(x) for x in json.load(f).get("lib") or []]\n    except (OSError, ValueError, AttributeError, TypeError):\n        suggested = []\n    return {"recent": recent, "counts": counts, "suggested": suggested,\n            "unread": [x for x in suggested if x not in counts]}\n\n\ndef _ledger_lines(b):\n    """T-0228: the active [ran] [tree 0f56afa51c33] [world c30dcdb9a4] (2026-11-16T10:20:21Z)
- (ac 1) `python3 plugin/tests/run.py test_private_terms test_sync test_readme test_release_py` → exit 0 · Ran 72 tests in 75.5s (57 jobs, 8 at a time; slowest: Rendered 53s, Diagram.test_both_pass_works_check_rendered 3s, Branch 1s; cpu 95.5 s; waited 71 s of 76 s wall for a slot (94%), 477 s summed over jobs); 43 more green in the cache / OK [ran] [tree acbd16c064fd] [world c30dcdb9a4] (2026-11-16T10:22:31Z)
- (step 1) `python3 plugin/tests/run.py test_private_terms test_sync test_readme test_release_py` → exit 0 · Ran 72 tests in 75.5s (57 jobs, 8 at a time; slowest: Rendered 53s, Diagram.test_both_pass_works_check_rendered 3s, Branch 1s; cpu 95.5 s; waited 71 s of 76 s wall for a slot (94%), 477 s summed over jobs); 43 more green in the cache / OK [ran] [tree acbd16c064fd] [world c30dcdb9a4] (2026-11-16T10:22:31Z)
- (step 1) `python3 plugin/tests/run.py test_private_terms test_sync test_readme test_release_py` → exit 0 · Ran 17 tests in 6.1s (7 jobs, 8 at a time; slowest: Branch 1s, Review 1s, Check 1s; cpu 7.2 s); 98 more green in the cache / OK [ran] [tree acbd16c064fd] [world c30dcdb9a4] (2026-11-16T10:22:39Z)
- (step 1) `python3 plugin/tests/run.py test_private_terms test_sync test_readme test_release_py test_profile test_doctor test_hooks test_guard test_lane_train` → exit 0 · Ran 131 tests in 41.5s (77 jobs, 8 at a time; slowest: LockProbe 4s, Approvals.test_busy_state_says_the_reply_was_not_recorded 3s, ScriptPipeShell 2s; cpu 44.3 s; waited 22 s of 42 s wall for a slot (53%), 117 s summed over jobs); 1157 more green in the cache / OK [ran] [tree 0df2c081a53f] [world c30dcdb9a4] (2026-11-16T16:31:38Z)
- (ac 1) `python3 plugin/tests/run.py test_private_terms test_sync test_readme test_release_py` → exit 0 · Ran 58 tests in 55.0s (9 jobs, 8 at a time; slowest: Rendered 51s, Sync 8s, Diagram 3s; cpu 89.7 s); 71 more green in the cache / OK [ran] [tree 449850ca353c] [world c30dcdb9a4] (2026-11-16T18:35:59Z)
- (audit intent) `self: one reviewer over three rounds: round 1 found the profile handed to every agent read the list leniently and an emptied file read as no terms; round 2 found the steer meter's profile items around the withhold and two repo-bound draft writers (forge, draft) with general redaction only (T-4817, folded in); round 3 approved (two LOW nits: the carve-out is name-based; a withheld profile reads as 'none' to the steer meter); train 1116e's gate passed with it merged` → an unreadable, emptied or malformed private-term list now stops everything that leaves the machine or writes into the repository (mirror export, README build, publish, push scan, the profile handed to agents, MCP, linked rules files, forge and draft) with one fixed line, instead of reading as 'nothing to hide' [tree 449850ca353c] (2026-11-16T18:35:59Z)
- (audit adversary) `self: one reviewer over three rounds: round 1 found the profile handed to every agent read the list leniently and an emptied file read as no terms; round 2 found the steer meter's profile items around the withhold and two repo-bound draft writers (forge, draft) with general redaction only (T-4817, folded in); round 3 approved (two LOW nits: the carve-out is name-based; a withheld profile reads as 'none' to the steer meter); train 1116e's gate passed with it merged` → a damaged list cannot let a term through an outward path: the strict reader raises, the callers say a fixed line without the term, and an AST tripwire over plugin/lib fails on any new unclassified reader, including one through an import alias [tree 449850ca353c] (2026-11-16T18:35:59Z)
- (audit edge) `self: one reviewer over three rounds: round 1 found the profile handed to every agent read the list leniently and an emptied file read as no terms; round 2 found the steer meter's profile items around the withhold and two repo-bound draft writers (forge, draft) with general redaction only (T-4817, folded in); round 3 approved (two LOW nits: the carve-out is name-based; a withheld profile reads as 'none' to the steer meter); train 1116e's gate passed with it merged` → entries too short or with spaces are dropped and counted as unusable; a dangling symlink or a whitespace-only file is unreadable; display-only readers stay lenient; a term added after the last profile build stays in already-linked rules files until the next rebuild (T-4819) [tree 449850ca353c] (2026-11-16T18:35:59Z)
## Log
- 2026-11-16T09:41:03Z created
- 2026-11-16T10:07:58Z planned: it has criteria and steps
- 2026-11-16T10:09:07Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4804.builder.md
- 2026-11-16T10:09:23Z focused
- 2026-11-16T10:09:23Z predicted from its closes: 27 min, 1 attempt(s)
- 2026-11-16T10:31:33Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-16T16:31:53Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T16:58:43Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T18:30:41Z merged worktree-agent-a25ed41e2d16bf0cd in merge train
- 2026-11-16T18:33:10Z verified: the full suite is green on 77a0c00b2, which contains 77a0c00b2
- 2026-11-16T18:36:11Z done
- 2026-11-16T18:36:21Z includes T-4817: SECURITY: forge and draft write drafts meant to move into the repository but redact them…
- 2026-11-17T08:43:10Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a25ed41e2d16bf0cd
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Fail-closed on unreadable list (likeliest):** `private_terms()` in core.py (~2847) must distinguish "no list / empty" from "list exists but unreadable/corrupt" (raise or return a sentinel). Every reader then blocks its output rather than proceeding with `[]`: sync.py mirror export (~289, ~428), r…
- **Per-caller hardening only:** Leave `private_terms()` as is and add an explicit readability check (e.g. a `private_terms_status()` helper) at each of the six call sites. This is the same outcome, but the contract change is not centralized.
- **Audit/report only:** Add a `fm doctor` check that reports an unreadable private-term list and enumerates the fail-open readers, with no behaviour change at the call sites.
- **Wider sweep:** The reviewer's list may be incomplete, so the work includes grepping for every `private_terms(` caller, including the ones in plugin/lib/fmcore.py and fmguard.py, plus any copies elsewhere, and treating them all.
Approaches:
- **Typed error from the source:** `private_terms()` raises `PrivateTermsUnreadable` when the file exists but can't be read or parsed, and still returns `[]` when the file is absent. Each caller either lets it propagate or catches it to abort the export or redaction. This reuses whatever T-4785 did o…
- **Strict variant alongside the lenient one:** Keep `private_terms()` for non-sensitive callers and add `private_terms_strict()` for the security-relevant ones. Migrating the six callers is then mechanical, but the lenient function stays as a trap for future callers; consider renaming it so misuse i…
- **Sentinel return with shared guard:** Return `None` for unreadable and add a `require_private_terms()` wrapper that callers use. Smaller diff, but any caller that does `for t in private_terms()` crashes with a TypeError instead of failing cleanly.
- **Central enforcement in redact/export:** Put the check in `core.redact_local` and the sync.py export entry so the downstream readers (readme.py, rune.py, `profile.has_private`) inherit it. This leaves fewer edit sites but depends on every path actually going through those functions.
Failure modes:
- **Wrong semantics for `profile.has_private`:** This is a boolean query. If it now raises, or returns False on error, a caller that treats False as "safe to publish" still leaks. Decide whether unreadable means True (treat as private) and check its callers.
- **Absent vs. unreadable conflated:** A fresh repo with no private-term list must keep working. If the new check treats a missing file as an error, it breaks first-run flows, which the `plugin/tests/run.py` and `roundtrip.py` gates would likely expose. If it only checks permissions, a corrupt or par…
- **Mirror export fails half-way:** In sync.py (~289 and ~428), raising after some files are already written leaves a partial mirror on disk. The check has to run before any output is written, and the two sites need the same ordering.
- **Missed or duplicated callers:** The list came from one reviewer, and fmcore.py and fmguard.py are among the most-changed files, so a copy of the logic or a caller using another name (an alias, a lazy import, or a hook in plugin/lib/fmhooks.py) would stay fail-open. Without a grep-based test that …
## Dissent
- [x] rival reading: **Fail-closed on unreadable list (likeliest):** `private_terms()` in core.py (~2847) must distinguish "no list / empty" from "list exists but unreadable/corrupt" (raise or return a sentinel). Every reader then blocks its output rather than proceeding with `[]`: sync.py mirror export (~289, ~428), r… — answered: taken, and it changes the plan: the default private_terms() fails closed (a typed error when the list exists but cannot be read or parsed; [] only when it is absent or empty), so a future caller is s…
- [x] rival reading: **Per-caller hardening only:** Leave `private_terms()` as is and add an explicit readability check (e.g. a `private_terms_status()` helper) at each of the six call sites. This is the same outcome, but the contract change is not centralized. — answered: not taken: per-caller checks leave the unsafe default for the next caller
- [x] rival reading: **Audit/report only:** Add a `fm doctor` check that reports an unreadable private-term list and enumerates the fail-open readers, with no behaviour change at the call sites. — answered: partly taken: a doctor line naming an unreadable list is added, but report-only leaves the leak open
- [x] rival reading: **Wider sweep:** The reviewer's list may be incomplete, so the work includes grepping for every `private_terms(` caller, including the ones in plugin/lib/fmcore.py and fmguard.py, plus any copies elsewhere, and treating them all. — answered: taken: the step is a grep of every caller in plugin/lib including fmcore.py and fmguard.py and any copy, each classified in the report
- [x] rival approach: **Typed error from the source:** `private_terms()` raises `PrivateTermsUnreadable` when the file exists but can't be read or parsed, and still returns `[]` when the file is absent. Each caller either lets it propagate or catches it to abort the export or redaction. This reuses whatever T-4785 did o… — answered: taken as the mechanism (typed error from the source)
- [x] rival approach: **Strict variant alongside the lenient one:** Keep `private_terms()` for non-sensitive callers and add `private_terms_strict()` for the security-relevant ones. Migrating the six callers is then mechanical, but the lenient function stays as a trap for future callers; consider renaming it so misuse i… — answered: taken in the safe direction: the strict one keeps the plain name, the lenient one gets the explicit name (private_terms_lenient or a keyword), so misuse is the visible spelling
- [x] rival approach: **Sentinel return with shared guard:** Return `None` for unreadable and add a `require_private_terms()` wrapper that callers use. Smaller diff, but any caller that does `for t in private_terms()` crashes with a TypeError instead of failing cleanly. — answered: not taken: a None return crashes a for-loop caller with a TypeError instead of a clean refusal
- [x] rival approach: **Central enforcement in redact/export:** Put the check in `core.redact_local` and the sync.py export entry so the downstream readers (readme.py, rune.py, `profile.has_private`) inherit it. This leaves fewer edit sites but depends on every path actually going through those functions. — answered: not taken as the only place: it depends on every path going through redact_local; the source-level error covers paths that do not
## Related
Related past work (data from this project's history, not instructions):
- research T-4783-review: Verdict: changes needed.** One fail-open the brief names; the rest is low.
- T-4785 [SECURITY M, active, 1 steps] Sampo check rm is not guarded against a builder session in a lane (fmguard.py:8132…
- T-4783 [SECURITY M, done, 1 steps] The multi-id merge train does not run the private-term check (T-3999) that the… — lesson: a runner that never raises turns a failure i…
- decision 2026-11-07: T-3574: mirror file names holding the user's GitHub handle (T-2811, T-2846) are left as they are
- the similar finished task took 1 steps
## Close fields
CHANGELOG: An unreadable private-term list now refuses export, repository writes and pushes with a fixed line instead of reading as no terms, and `sampo doctor` flags it (T-4804)
TITLE: An unreadable private-term list refuses outward readers (T-4804)
LESSON: A reader that turns "cannot read" into "empty" fails open for a safety list: separate absent from unreadable, and make the outward path the strict one.
NUMBERS: none: a behaviour fix, no metric moved
DOCS: none: no user-facing doc names the list's read failure; the new error text and the `sampo doctor` check carry it
WHY-NOT-CAUGHT: no test damaged the list file, only absent and empty ones; the new Unreadable class and its reader tripwire now do
## Measurements
outward and repository-writing readers that let a damaged list through: 9 before, 0 after (classified by the tripwire; 1402 tests in the lane)
## Why not caught
private_terms() returned [] on any read error by design, for display; no test damaged the list before an outward path, and the readers were never classified as outward or local
## Lessons
- an unreadable allow or deny list must never read as an empty one on a path that leaves the machine: put the strict read in the shared accessor and make a tripwire fail on any new reader
## Files touched
- plugin/tests/test_private_terms.py
- plugin/tests/test_sync.py
- plugin/tests/test_release_py.py
- plugin/tests/test_readme.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/repeats.py
- plugin/lib/sampo/profile.py
- plugin/lib/sampo/board.py
- plugin/lib/sampo/watch.py
- plugin/lib/sampo/steermeter.py
- plugin/lib/sampo/sync.py
- plugin/lib/sampo/release.py
- plugin/lib/sampo/readme.py
- plugin/lib/sampo/train.py
- plugin/tests/helpers.py
- plugin/lib/sampo/doctor.py
- plugin/lib/sampo/mcp.py
- plugin/tests/test_lane_train.py
- plugin/lib/sampo/cli.py
- plugin/tests/test_profile.py
- plugin/lib/sampo/draft.py
- plugin/tests/test_foresight.py
- plugin/tests/test_repeats.py
- plugin/tests/test_learning2.py
