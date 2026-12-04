**Answer:** The biggest avoidable spend I can see is per-lens review. Each lens is a separate `claude -p` that re-sends the same brief, and risky lanes run five lenses. Pilots that end in exceptions with zero rounds are the second suspect, but I could not measure their tokens. Do the cheap exception and dedupe checks first, then the lens batching. Output is capped at about 1,500 characters, so this lists 4 ideas, not 10.

**Findings**
- Per-lens duplication: `prompt(x)` reuses the same brief for each lens, and each lens is its own process in batches of `PARALLEL = 3`. `auditrun.py:21, 662-678`. Confidence: high.
- Lens count: trivial/small run 2 lenses, normal 3, risky 5 on haiku. `lanes.py:4093-4095`. Confidence: high.
- Audit files are inlined into every lens prompt by `_embed`, capped at 40 KB for the diff. `auditrun.py:69, 73-102`. Confidence: high.
- Review brief cap is enforced at 7,800 characters (`cli.py:9735`), but the builder brief is only warned about (`lanes.py:5372`, from the earlier notes). Confidence: medium.
- Ledger counts, from earlier Grep: 1,629 `pilot_done`, 147 accepted, 1,413 exceptions, 1,012 exceptions with zero rounds. Confidence: high for counts, low for cost.
- Verdict cache exists (`lanepilot.py:514`), but only 1,093 of 8,842 lens reads hit it (about 12%). Confidence: medium.
- Existing tasks: T-6044 (lens pick and verdict cache), T-6005 (done, audit-file embedding), T-6303 (delta re-review), T-7438 (review-round delta and fix ledger, filed), T-7440 (cost telemetry, filed), T-5770 (local models for review chores), T-6588 (settle path for spent tips), T-7418 (lens fail-closed). No task found for one reviewer per lane or a shared prompt prefix (greps on "one reviewer", "shared prefix", "prompt cache" came back empty).

**Ideas (ranked)**
1. **Gate pilot exceptions before paid review.** Run cheap checks (tip moved, diff size, tests) before any `claude -p`. Effort S. Risk: skipping a real finding; log every skip.
2. **Dedupe pilots per (lane, tip, lens set).** Reuse the verdict when the key matches. Effort S. Risk: stale verdicts; keep the tip in the key.
3. **One reviewer child per lane with lens sections.** Send the brief once. Effort M. Risk: lens independence; run the kill test first, as T-6036 proposed.
4. **Hard-refuse oversize builder briefs at plan time.** Effort S. Risk: blocks urgent work; keep an override.

**Risks / surprises**
- The 1,413 exceptions may cost almost nothing if they fail before any model call. Measure usage rows per pilot run before trusting idea 1's savings.
- The "no verdict cache" claim in the 22 Nov slate is stale.

**Not checked**
- Usage per pilot run, and the lane/pilot spend split.
- `lanes.review_depth`, `pilotsig.py` claim logic, `kalevala.py`.
- Credential and secret files, as the brief requires.

**Noticed:**
- Brief size is a hard refusal for review briefs (`cli.py:9735`) but only a warning for builder briefs (`lanes.py:5372`). Mismatch worth a task.
- T-6149 (headroom output compression, active) may overlap the token-diet work. Worth a check.

**Answer:** The biggest measured cost is waiting, not compute. A test-slot wait took 68% of one 24 s run (T-5365). The Rust hook fast path that should cut per-call cost never fires, because the installed binary is from 2026-11-19 (T-8065). Fix that first, then replace polling and wait loops.

**Findings**
- Stale binary: 0 of 82,119 PreToolUse rows have fast:true. `state/projects/foreman-4a056f/tasks/T-8065-…md`, high.
- Slot wait: "waited 17 s of 24 s wall for a slot (68%)". `tasks/T-5365-…md`, medium (one sample).
- Polling: queued check every 0.5 s (`train.py:6720`), close wait every 3 s (`train.py:4948`), ship yield every 5 s (`lanes.py:10392`), lock backoff 15–30 s (`lanepilot.py:834`). High, impact unmeasured.
- Brief lookup: per-call listdir+stat loop (`core.py:10010-10029`); `find_brief` is a linear scan (`core.py:6327`). High.
- Hook module counts: SessionStart ~70, Stop ~40, UserPromptSubmit ~30 (`state/projects/foreman-4a056f/hook-modules.json`). High.
- Gates of 24.7 and 46.5 min (`state/projects/foreman-4a056f/land.log:715`, `:808`). High.

**Ideas (ranked)**
1. Make the Rust PreToolUse fast path fire: rebuild, install, measure the fast:true share. Effort S. Removes Python start-up and import per Bash/Edit call (unmeasured). Containment: the sha check falls back to Python (`plugins/hooks/fast:10-24`).
2. Replace the poll loops (`train.py:6720`, `:4948`, `lanes.py:10392`) with wakeups. Effort M. Saves wake-ups; estimate unmeasured. Risk: queue fairness.
3. Index `find_brief` by id and drop the hot-path directory scan (`core.py:6327`, `:10010`). Effort S–M.
4. Lazy-load per-event modules, starting with SessionStart's ~70. Effort M. Risk: hooks relying on import side effects.
5. Footprint-based test selection to shrink 25–46 min gates. Effort L.

**Do first:** Idea 1. It is small, has a fallback, and can be measured from the hook log.

**Risks / surprises**
- The 68% figure is a single sample; it is not a fleet number.
- The hook p50 of 29 ms comes from MASTER.md and I did not verify it.
- Nothing was timed or run.

**Not checked:** worktree creation in `lanes.py`, merge-tree use, the `run.py` slot-pool lock, `events.jsonl` hook_ms rows, bench results. Time limits.

**Noticed:**
- `niced_share` (`core.py:1612-1631`) writes `host_cpu.json` despite a read-like name.
- `load_briefs` writes index files on read (`core.py:6311-6323`).

**Answer.** The biggest gap is that reviewers judge without running anything. Their prompt allows only Read, Grep and Glob (`auditrun.py:66`), so most MEDIUM findings are unverified. The affected-test selection also misses repo-wide scans, and the caller lookup only covers names the brief writes. The cheapest high-value fix is to derive the affected set from the code, not from brief text and hand-kept lists. Paths below are relative to the Sampo plugin checkout.

**Findings**
- Reviewers cannot run code. Their prompt says "Use only Read, Grep and Glob" (`lib/sampo/auditrun.py:66`). T-7730 says "I could not execute anything" and marks three MEDIUM claims "Unverified" (`research/T-7730-review.md:9-10`). About 70 matching "unverified / not run / no shell" lines appear across 23 T-7xxx reviews (grep count, medium confidence).
- MEDIUM and above block a lane (`core.py:5283`). The fix loop is capped at one round by default (`lanepilot.py:810`, `MAX_FIX_ROUNDS = 1`), which conflicts with the "up to 2" in the brief. Verify which one is live (medium).
- Builder's self-review exists (`cli.py:9983`, `cli.py:10389`). T-5724 cut the five-line lens pass to Non-goals, and T-6371 is captured as its follow-up (`tasks/T-6371…md:18-23`) (high).
- Affected set misses scans. Lane-level selection keeps a hard-coded `_RETURN_SHAPE` (`lanes.py:8240`), and `RULE_TESTS` (`cli.py:9120`) and `REPO_SHAPE` (`core.py:8800`) are separate lists. T-6593 records repeated cases where the lane's affected set "didn't include the scan" (`tasks/T-6593…md:22-26`) (high).
- Callers are looked up only for names in the brief (`lanes.py:6549-6550`, `len(w) > 3`, `w in strong`). A signature change to an unnamed function gets no caller list (high).
- Flakes are recorded, not acted on. `note_flakes` writes `flakes.json` (`core.py:8866-8870`). Known flakes only change the baseline message (`cli.py:7810`) (high).
- Declined fix findings go to a judge at $0.5 (`lanepilot.py:818`, `1876`). Nothing measures per-lens upheld rate (high).
- Findings classes feed one brief section (`lanes.py:5310`, `defect_section`). The classifier falls back to "other" (`lanes.py:5299`). I found no measure that this section reduced repeats (medium).

**Ideas (ranked)**

1. **Affected set from code, one source of truth.** Today: three hand-kept lists (`cli.py:9120`, `core.py:8800`, `lanes.py:8240`) and a callers lookup limited to brief words (`lanes.py:6549`). Change: one `REPO_SHAPE` constant used everywhere, plus callers' test modules from `graph.blast` (`graph.py:231`) for every changed `def` in the diff. Add a unit test that every `test_*` module that matches a scan's glob is in the constant. Effect: est. 1–2 trunk reds per week avoided (based on T-6593's list of repeat misses, not measured). Effort S–M. Risk: the wider set runs slower; cap it and let the train gate run the full set. Checked: T-6593 (planned), T-6628 (planned), T-6703 (blocked), T-6575 (captured), T-5982 (done).

2. **Verified findings.** Today: reviewers only read, and their `reproducer` is "a lead, not a finding" (`auditrun.py:292`). Change: run each MEDIUM+ reproducer in the existing sandbox (`fmoracle`, bwrap, `oracle.py`) or Landlock (`fmlandlock`). Confirmed findings block; unconfirmed ones drop to LOW follow-ups. Effect: est. 1 in 4 fix rounds avoided, if about half of MEDIUM+ claims are unverified (estimate). Effort M. Risk: a reviewer's command escapes the sandbox; contain with no network, read-only mount, and a timeout. Checked: T-7511 (grep only).

3. **Pre-merge speculative check.** Today: only the repo-shape classes are run on the lane's merge with trunk (`lanes.py:8245-8262`). Change: merge trunk into a scratch worktree (reuse `lane_preview.py`), run the lane's own classes plus the affected classes of trunk's last train, and block on red. Effect: est. one combined red caught before the train per 5 merges (estimate). Effort M–L. Risk: runtime; run it in the background and gate only on the affected set. Checked: T-6103, T-7297 (done), T-3268 (done), T-6673 (planned).

4. **Lens false-positive ledger.** Today: no per-lens or per-class precision. Change: record each finding's fate (upheld, declined, fixed) and drop or demote a lens whose MEDIUM upheld rate is under about a third. Effect: fewer LOW scope nits (T-7730 has three) that cost fix rounds. Effort S–M. Risk: a lens that goes quiet; keep a floor per lens. Checked: T-3276 (`fmobjections`), T-8028 (judge of declines).

5. **Builder self-check that is mechanical.** Today: a prompt-only lens pass that the reviewer prints as missing (`cli.py:9983`). Change: `sampo lane check` before commit runs the deterministic parts: callers of changed defs, sibling greps, "new test fails without the change" (red-first check), and the scan tests. It refuses only on those. Effect: est. fewer fix rounds on the mechanical findings. Effort M. Risk: slows the builder; keep it under a minute. Checked: T-5724 (done), T-5972 (done), T-6371 (captured), T-3276.

6. **Flake quarantine.** Today: `flakes.json` only records (`core.py:8866`). Change: a class that is red then green on the same tree with the same command is quarantined to one owned task. Train blames it only if it fails twice in isolation. Effect: fewer reruns and wrong blame. Effort M. Risk: hiding a real race; keep it on a timer and count quarantine age. Checked: T-4676, T-5588, T-5762, T-5107.

7. **Close fields derived in the lane.** Today: the land fills nothing; hand closes wait. Change: the builder's lane drafts the docs line, the CHANGELOG line (from the commit subject, as `lanes.py` already does) and the regression-test line from the diff, then runs a close dry run before return. Effect: est. most of the ~20 hand closes per land (estimate). Effort S–M. Checked: T-7422 (captured), T-7329 (dropped, though its criteria are ticked), T-6137, T-7044.

8. **Plan lint for callers and scans.** Today: spec misses callers (`lanes.py:6549`). Change: a signature-changing step must list its callers and the scan tests in its plan, or the plan gate refuses. Effort S. Checked: T-5682 (callers lines), T-6607.

9. **Finding-class repeat measure.** Today: the classes feed a brief section with no before/after measure (`lanes.py:5310`). Change: count repeats per class per month; turn the top two classes into deterministic checks (item 5). Effort M. Checked: T-5723 (done), T-1547, T-5971.

10. **Reviewer context cut.** Today: each lens re-reads the brief and up to 40k diff. Change: one shared diff cache per lane, already in the brief's E2 cluster. Effect: cost, not rounds. Effort M. Checked: brainstorm-2026-11-22 cluster E2.

**Do first: idea 1.** It is deterministic, cheap, and aims straight at the two trunk reds the brief names. Idea 2 is larger and needs sandbox work first.

**Risks / surprises**
- `MAX_FIX_ROUNDS = 1` against the brief's "two fix rounds" (`lanepilot.py:810-811`). Verify which one runs.
- The MEDIUM blocking threshold is shared between reviewers and the fix loop (`core.py:5283`).

**Not checked**
- The land and pilot log tails. Bash was unavailable and a Read of land.log gave no dated lines. Today's rates are from the brief only.
- The pilot's behaviour at runtime (I read code only).
- Full text of most tasks; I read status lines and the key sections.

**Noticed:**
- T-7329 is marked dropped while its criteria are ticked; find out why.
- The shape-test lists are triplicated (`cli.py:9120`, `core.py:8800`, `lanes.py:8240`).
- `MAX_FIX_ROUNDS` (1) disagrees with the brief's two-round description.
- Reviewer nits such as "no plan step names it" (`research/T-7730-review.md:6`) are scope observations, not defects.

**Answer**: The guard is a speed bump by its own header (fmguard.py:5-6), so the biggest removable risk is headless sessions that rely on the hook alone. Most of the obvious ideas already have tasks, so the gap is mainly enforcement that does not depend on the hook, plus one lane state machine with heartbeats. Do first: extend the active T-6237 (bypass) and T-5860 (confinement) rather than filing new tasks, since the hook is the only control under bypass.

**Findings**
- bypassPermissions is bounded only by the hook, and a later hook timeout is fail-open: pilotsig.py:1051-1055, high.
- Headless children inherit the full env minus override names: core.py:1501-1504, pilotsig.py:946, high.
- Lease and claim expiry is clock-only, with no holder liveness check: bus.py:18, claims.py:40-45, high.
- Stale index.lock is removed by age alone: recover.log:19-21, high.
- Self-change gate holds on guard cases: recover.log:49-50, medium (inferred from one log).
- Only logged steers are wrapped as untrusted (cli.py:10321-10325). Resolver free text, including "**Noticed:**", reaches the lead verbatim (pilot.log:1), medium.
- Already tracked: T-4857 and T-6766 (guard evasions), T-6237 (active), T-5860 (active), T-5372 (consent audit, planned), T-6630 (job sandbox, planned), T-7419 (stuck-lane classifier, captured), T-7047 (circuit breakers, blocked), T-8150 (journal prune, captured), T-6859 (watchdog, done).

**Risks / surprises**
- Status was read from frontmatter only. I did not read the bodies, so "already covered" is unverified for each.
- Brief asked for under 1500 words, but the output cap is 1500 characters. I cut to the core.

**Not checked**
- The two brainstorm docs, because the brief excludes them.
- Plugin self-update path (install.sh, setup-plugins.sh, doctor.py:1530).
- lanepilot.py:154 verdict-loss path.
- hooks/fast fail mode.
- Journal and atomic-write code.

**Noticed:**
- T-8150: recover prune never removes journal records from older boots (captured).
- recover.log:7-18: "fm serve is running Remote Control" loops, with "Next: sampo next" as a dead end.

**Answer**

The biggest lever is the pool's file-level hold. A queued task whose files overlap an unlanded lane's changed files waits, even when the two changes would merge cleanly. Stacking already exists for `depends_on` (T-5725), so extending it to file overlap, with a merge-proof check in place of the file-level hold, is the first idea. Hand closes and the "changes-needed" dead state are cheaper fixes that would remove the other two large delays. The effect numbers below are estimates, not measurements.

**Findings**

1. **Stack file-overlapping tasks on the unlanded lane tip.** Today `_batch` holds any task whose footprint overlaps unlanded lanes' files (`serve.py:861-925`, `_hits`/`_passed_hit` at `:771-827`). Stacking only applies to `depends_on` (T-5725). Change: hold only on a real conflict, detected by a test merge. Effect: unknown; method is to replay `land.log` queue reasons and count held tasks that would merge cleanly. Effort M. Risk: a stacked lane is invalidated when its base lands; the "a lane starts from one base" refusal (`lanes.py:7342-7355`) must be handled. Confidence: medium. Existing: T-5725, T-7048, T-8029, T-5934.
2. **Remove the hand close at land time.** `close_landed` closes merged tasks (`train.py:5686-5711`), but refusals are logged "left for a hand close" (`:5707`). Change: typed refusal verdicts with automatic retry. Effect: removes the hand-close backlog; estimate from the brief's "~20 per land" figure, not checked. Effort S–M. Risk: a retry closes a task wrongly; contain with a re-verify before close. Confidence: medium. Existing: T-4596, T-6187, T-7329, T-7900.
3. **Remove the "changes-needed / waiting for builder" dead state.** `lanepilot.py:418, :2420` and `lanes.py:8563` (`_review_hold`) and `:8595` (`_pilot_says_changes`) hold a lane until the builder commits. Change: the land side re-spawns or resumes the builder when the review asks for changes. Effort M. Risk: duplicate builder runs; contain with a per-lane lock. Confidence: medium. Existing: T-7110, T-7421, T-5889.
4. **Symbol-level or hunk-level leases** instead of file leases (`lanes.py:6665` `lane_fn_overlap`; H1 in `brainstorm-catalogue-20261122.md:364-412`). Effort M–L. Risk: missed overlaps; contain by keeping the file lease as fallback. Confidence: medium. Existing: T-3321, T-3285, T-5513, T-8101.
5. **Speculative or stacked trains** (M2, catalogue `:364-412`; T-5934 is planned and urgent). Effort L. Risk: bisect cost and red trunk; contain with a single gate. Confidence: low–medium on the effect.
6. **Split overlapping trains instead of cutting at the first overlap.** `_overlap_split` cuts at the first overlapping lane (T-6360). Effort S–M. Confidence: low.
7. **Share large files across up to 4 lanes** (T-8029 proposal for files ≥256 KiB). Effort S. Confidence: medium; the task is open.
8. **Gate evidence cache** (G1); T-3120 covers only the changelog-only case. Effort M. Confidence: low.
9. **Edit-guard denials in fix sessions** (`~/.cache/claude-ops/run.log`, T-5889). Effort S. Confidence: low; I saw the match count only.

**First idea to do: #1.** It targets the largest queue reason. Start with a read-only dry run over `land.log` that counts held tasks which a test merge would clear. That sizes the effect before any code change.

**Risks / surprises**
- The brief's numbers (median 46 h, p90 168 h, 106 queued) do not match the research file (`research/brainstorm-20261127.md:1-37`: median 39.97 h, p90 136 h, 138 queued). Reconcile before quoting either.
- `land.log` says "conflicts with foreman/build", but the brief names `main` as the merge target.
- The count of 6080 for "not reviewed at this tip" in `land.log` is unexplained; I did not use it as evidence.

**Not checked**
- `train.py` `_run` and `BATCH_MAX`; `release.py`; the lanepilot fix-round edit-guard path; the rest of the catalogue. Time and budget.
- No live measurements or cost numbers; the 1/10 cost target is unestimated.

**Noticed:** The brief's queue and latency figures disagree with `research/brainstorm-20261127.md`, and the land log's branch target (`foreman/build`) disagrees with the brief's `main`; worth a separate reconciliation task.
