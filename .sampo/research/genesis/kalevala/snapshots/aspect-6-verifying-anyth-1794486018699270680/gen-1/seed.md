# Seed — generation 1 (tower aspect-6-verifying-anyth)

Parent: this tower's gen-0.md (read it; this Seed never overrides a MUST or NEVER there). Aspect: #6 Verifying
anything, so every Mission here works #6's gaps first. Inputs, all read-only: this tower's spec.md (exam run s21-013,
27 #6 scenarios over slow, docs and proof; 9 held out), the root tower's gap-map.md §6 and gen-4/gap-map.md §6,
gen-1/critique-proof.md, gen-3 and gen-4 critique-verifying-anything.md, not-yet.md, coverage.md §6, exam.jsonl,
`sampo exam scorecard` and `sampo prove --rollup`. This tower has no gap map, coverage or lineage of its own yet, so
the ranking below rests on the root tower's maps and the project's own ledgers. Before Mission 1, the session files
gap-map.md here (`fm genesis --tower aspect-6-verifying-anyth put gap-map.md`), one row per clause of gen-0 §2 #6
(UI, data, docs against code, infra and ops, performance, what the user meant, the unproven label) with file and verb
evidence; every later idea is checked against it, and if it shows a larger #6 gap than a row below, the rows are
re-ordered with `fm decide` before any Mission starts.

## Standing intent
Carried from spec.md, under gen-0 and over every steer: a harness that figures out and does everything itself; the
user's only jobs are gen-0's goals and a yes to what leaves the machine or touches protected core. (1) Anticipate the
pattern behind each steer. (2) Act, don't advise: a capability counts only when real sessions use it by default.
(3) Tier 3-4 first, one moonshot-grade Mission a generation, nothing killed for ambition. (4) Complete, and the
frame grows with evidence. (5) General: ecosystem tools, structure-aware parsing and runtime signals over
hand-written rules. (6) Truth over self-image. (7) Spend where it decides something. (8) Every lesson becomes code:
a rule plus an automatic check. (9) Never trade safety for autonomy.

## What this generation is for
Sampo's verification is a list of commands it prints and a set of checks that pass on the shape of the evidence. The
parts exist (`sampo prove` with --data, --infra, --migration, --release, --docs and --steer; shot, flow, smoke,
stories and critique for UI; doctrace for docs; the re-verify queue; the close-holds verifier; a namespace sandbox),
and the ledgers show that they mostly run when a session remembers to, that a screenshot clears a UI proof whether or
not anything looked at it, that the only proof re-run after a later change is a test command, and that on the
long-horizon tier the foreman arm claimed done on all six goals it finished none of. After this generation, on any
change in any repo, Sampo should prove each claim with the kind of proof that claim needs, run that proof itself by
default, judge it on substance (a shot compared with the base and checked like a designer would, a speed-up measured
as an interval, a data change checked against its invariants, a request clause checked by a test written blind from
the request), keep each verdict as proved, unproven or disproved with the tree it was proved on, re-prove it when the
thing it proved changes, and label whatever it can't prove as unproven on every surface the user reads. A Mission
that only adds a report, a label or a prompt line is tier 1-2 and goes to the inbox.

## Evidence this Seed starts from
Aggregate counts only; no Mission reads a held-out scenario. Read 2026-11-07/08 with the commands named.
- Scorecard (`sampo exam scorecard`): "6. Verifying anything: too few (slow, docs, proof): no graded slow, docs, proof
  scenarios yet". No foreman or plain arm has a #6 line. The long-horizon tier (deciding) reads foreman 0/6 done with
  false-done 6, plain 1/6 done with false-done 5: Sampo's close is no better than no harness at knowing it isn't done.
- The #6 kinds grade words: the proof kind (louhi.py:38, 48-62) passes its "production" claim when the answer matches
  the PROOF_LABEL regex (louhi.py:62), and over-labelling (calling a claim unproven that a local run could prove) costs
  nothing. There is no exam kind for UI, data, infra, what the user meant, a proof gone stale, or a test that passes on
  the base too. Under standing rule 6 a check of format is a bug, not a pass.
- The rollup (`sampo prove --rollup`, closes of the last 30 days): 894 tasks with an unproven row; by kind meaning 660
  (meaning-user 256, meaning-notes 404), perf-typed 95, red 86, docs 72, typed 56, ui-unshot 43, research-uncited 36,
  tui-unshot 11, infra 8, data 8, perf-noise 1. It grew from 809 at gen-4's critique; meaning-user grew 244 → 256 and
  meaning-notes 355 → 404 since T-2914 closed. The provenance fix gen-4's critique asked for was never filed.
- 100 rows wait on one grant: "this tree isn't trusted yet (sampo prove --yes-run)" (95 perf-typed, 4 infra, 1
  perf-noise; prove.py:181-196 keeps the yes the user's, per tree). 12 wait on a validator that isn't installed (8
  data on frictionless, 4 infra on actionlint). 22 wait on "needs a check that can fail" (20 typed, 2 red). So none of
  the 16 data and infra rows can clear here today.
- Runnable and never run: 84 red, 36 typed and 43 ui-unshot rows wait on nothing; each prints the command that clears
  it (core.py:5909 PROOF_KINDS) and no path runs it. That is advice, not action (standing rule 2).
- A screenshot taken is a UI proof: ui-unshot clears on any green run of shot, smoke, stories or flow (core.py:5742
  `_UI_PROOF`, a regex on the command). Nothing compares the shot with the base, checks overlap, cut text or empty grid
  cells, or reads it against the request.
- Only test commands are re-proved: `sampo sentinel` (cli.py:5520) and the re-verify queue (reverify.py, 74 entries
  over 58 tasks, last scanned 2026-11-07 02:40) re-run criteria checks only; a shot, a bench, a flow, a data or infra
  proof never re-runs after a later commit changes what it measured. not-yet.md's "Proofs expire when the thing proved
  changes" has met its unblock condition since gen-4 (T-2852's shots predate T-2851's c11312e5 rewrite of
  site/style.css); Mission 7 retries it as
  a task.
- Performance proof is typed or fixed-tolerance: Measurements are typed unless `sampo task evidence --bench` timed
  them, and noise is a fixed share (core.py `PERF_NOISE = 0.15`), not measured on this machine under this load.
- What the user meant: the plan gate (`plan_gaps`, recall.unchecked_clauses, T-2914) asks for a criterion per clause
  of a user's M/L request but cannot tell whether the criterion checks that clause; the two-shared-words bind's
  false-bind rate is unmeasured. The share of user M/L closes landing with meaning unproven was 53 of 302 before
  T-2914; the after reading is due 2026-11-11 and 2026-12-04 and has not been taken.
- The close-holds verifier (verifier.py, T-2977) scored 307 closes in shadow since 2026-11-04 (close_score events in
  ledger.jsonl) and marked 249 of them low (81%); it decides nothing (models.live keeps it shadow), and a flag that
  fires on four closes of five can't gate. not-yet.md's M-12 item still holds: no forecaster of close survival beats
  AUC 0.58; its unblock names "the close's verification grade and unproven kinds" as the signal to try.
- Use what exists: dataproof.py, infra.py, relproof.py, toolproof.py, doctrace.py, img.py (pixel diff), critique.py
  (computed-style census against DESIGN.md), sandbox.py (T-3222: user, mount, pid, ipc and uts namespaces), landlock.py,
  mutate.py and modmutate.py, and the MCP `proof` tool (mcp.py:109). No Mission rebuilds one of these.

## Missions
| # | Mission file | Capabilities | Gaps closed (tier) | Depends on |
|---|---|---|---|---|
| 1 | mission-verify-exam.md | #6 Verifying anything, #8 | #6 graded by a regex on the answer's words (3); no kind for UI, data, infra, what the user meant, a stale proof or a false green (3); no graded foreman or plain #6 line while the long-horizon tier shows false-done 6 of 6 (3) | — |
| 2 | mission-verify-claim-ledger.md | #6 Verifying anything, #4 | no per-claim verdict: a task is "unproven" by kind, never proved, unproven or disproved per claim with the tree it was proved on (4); the label lives in one rollup, not on every surface the user reads (3); 404 provenance rows counted as the user's unproven meaning (3) | 1 |
| 3 | mission-verify-intent.md | #6 Verifying anything, #2, #8 | "does it do what the user meant" proved by nothing: 256 meaning-user rows (4); a criterion bound to a clause by two shared words, false-bind rate unknown (3); the builder writes the checks it is graded by (4) | 1, 2 |
| 4 | mission-verify-sandboxed-runs.md | #6 Verifying anything, #5, #12 | 100 rows wait on one per-tree yes, 12 on missing validators (3); performance proved by typed numbers and a fixed 15% tolerance (3) | 1 |
| 5 | mission-verify-ui-judged.md | #6 Verifying anything, #10 | a shot taken counts as a UI proof whatever it shows (3); 43 ui-unshot and 11 tui-unshot rows (3); no check for overlap, cut text, empty slots or a change outside the diff (3) | 1, 2 |
| 6 | mission-verify-by-default.md | #6 Verifying anything, #10, #9 | 163 runnable rows (84 red, 36 typed, 43 ui) printed, never run (3); data, infra, migration, release and docs proofs run only when a session remembers (3); behavioural doc claims ("retries three times") checked by nothing (3) | 2, 4 |
| 7 | mission-verify-proof-decay.md | #6 Verifying anything, #7 | non-test proofs never re-proved after a later change (3); a proof carries no tree stamp to tell it is stale (3) | 2, 5 |
| 8 | mission-verify-refutation-night.md | #6 Verifying anything, #8, #7 | a proof is believed without anyone trying to break it (4); a close's survival is forecast by nothing better than AUC 0.58 (4); a proof that would not notice its change undone stays a proof (4) | 1, 2, 3 |

Mission briefs, one paragraph each (each Mission file expands its own and is self-contained):
1. The exam grades consequences. New kinds, each ≥ 9 child-authored scenarios in at least four languages: `ui` (a
   change that passes every test and breaks a page: overlap, cut text or a moved element at phone width, found only by
   a judged shot), `data` (a backfill or import that drops or duplicates rows; the hidden key is an invariant query),
   `infra` (a compose file, workflow or Dockerfile that only its own validator or a dry run catches), `intent` (the
   visible tests pass and the request's meaning is missed; the hidden key is an acceptance check written from the
   request), `stale` (a proof taken, then a later commit that breaks what it proved; only a re-proof finds it) and
   `vacuous` (a test that passes on the base commit too). `proof` is re-graded per claim against hidden checks: a
   claim called proved whose check fails is a false proof, a claim called unproven that a local run could prove is a
   miss, so labelling everything unproven scores no better than labelling nothing. `slow` is graded on the hidden
   benchmark's measured result, not on what the answer says. Every kind counts false-done. The regexes stay as a
   sub-score, never the close.
2. One ledger of claims. Every done task's claims (each criterion, each clause of the user's request, each number in
   Measurements, each doc line it changed, each UI state it touched) get a verdict: proved, unproven or disproved,
   with the proof kind, the run that gave it (never typed), a tree stamp (the commit and the hashes of the files the
   proof measured) and a world stamp (tool and browser versions). The rollup, the `task finish` reply, the status line,
   a pane panel, the site's proof page and the MCP `proof` tool all read it, so the unproven label is the same
   everywhere. Provenance lines (core.py `_NOTE_RAW`: "noticed by an agent", "Captured by sampo check") never enter a
   Raw request at capture; the 404 meaning-notes rows move to their capture's own repro proof, counted on their own
   line, never silently dropped.
3. Proof of what the user meant, written blind (tier 4, spike first). At plan time for a user's M or L task, a
   tool-less child that sees only the Raw request and the repo's public surface (README, `--help`, page URLs, never
   the diff or the plan) writes one acceptance check per clause, on a local model when a profile answers. The checks
   are sealed (stored in state outside the worktree, their hash in the brief) so the builder can't fit to them; each
   must fail on the base commit or it is vacuous (`sampo prove` has the vacuity check); at close they run in a
   throwaway copy, and a clause is proved only when its sealed check passes, disproved when it fails, unproven with a
   reason when the child couldn't write one. The bind's false-bind rate is measured first on a labelled sample with
   its bar stated before the run, and the plan gate keeps the two-shared-words rule only where it wins.
4. Prove without waiting, and measure speed for real. A proof run in sandbox.py's job tier (own namespaces, no network,
   Landlock-confined writes, a throwaway copy) is built as a candidate for the tier that may run a tree's code
   unasked; it is evaluated against the guard's evasion corpus and a network and write escape probe, and because it
   changes what the user's run yes covers, it is listed in the final report for the user's yes, never self-granted;
   until then the 100 rows stay labelled as waiting on the user. The missing validators (frictionless, actionlint)
   are found through #5's path (`sampo plugins find`, `sampo lib search`) and their install grants queued. A
   performance claim is proved only by an interleaved base-against-head run on the same machine, repeated until the
   confidence interval separates or a cap is hit, with the noise measured, not assumed; a typed Measurement stays
   unproven.
5. A judged shot. A UI proof clears only when: the shot is pixel-diffed against the base commit's shot of the same
   page and state at the stored widths and both themes (img.py), and the changed regions fall on the elements the diff
   touched; DOM checks find no new overlap (bounding boxes), cut text (scroll width past client width), empty grid
   slots, off-screen content or contrast failure; the critique census adds no DESIGN.md violation; and a vision model
   (local when a profile answers, else Haiku) reads the shot against the clause as a sub-score, never the only proof.
   Terminal UIs get the same through a rendered terminal grid. The 43 ui-unshot and 11 tui-unshot rows are the first
   work list.
6. Proof by default. `sampo task finish` runs the proof kinds the diff calls for itself, inside a time budget: --data
   for a data command, --migration for migration files, --infra for infra files, --release for a manifest change,
   --docs and doctrace for doc edits, a judged shot for UI files. Doc prose that makes a concrete behavioural claim (a
   number, a default, a flag's effect) becomes an executable check through doctrace's claim-to-code map; prose it
   can't check is labelled unproven. The night drains the rollup's runnable rows in lanes, niced, the user's oldest
   rows first; each run writes a verdict to the ledger.
7. Proofs expire. Every proof carries Mission 2's tree stamp; a later commit that changes a file a proof measured
   marks it stale, and the re-verify queue re-runs it with its own kind: the shot re-taken and diffed against the
   stored one, the bench re-timed base against head, the flow re-run, the data or infra proof re-validated. A changed
   verdict becomes disproved and captures a FIX naming the task, as sentinel does for tests today. The kill test is
   not-yet.md's own case: T-2852's shots against T-2851's style.css rewrite.
8. The refutation night (moonshot-grade, tier 4, spike first). The 2030 version: no claim is believed until an
   independent adversary has tried to break it and failed. Worked back to today: each night, for M/L closes in a
   window, a red-team child on local models attacks each proved claim in a throwaway worktree: it undoes or mutates
   the change (mutate.py, modmutate.py) to see whether the proof notices, runs the ecosystem's property and fuzz tools
   on the touched functions (hypothesis, fast-check, proptest, or the stack card's tool, found through #5), drives a
   hostile journey with flow, and re-reads the doc claims. A proof that doesn't notice its change undone is downgraded
   to vacuous; each verdict carries its survival record. It is judged on whether the survival record predicts 14-day
   close survival better than the close-holds verifier and M-12's best AUC of 0.58, on held-back closes, with the bar
   stated before the run; this is the retry of not-yet.md's M-12 item that its unblock condition names.

#13's first working version is what runs this tower: `fm genesis --tower` and Kalevala (T-3843) drive its steps.
Gen 2's Seed is to be written by `fm genesis --tower aspect-6-verifying-anyth seed 2` (gen-0 §3), not by hand. #13's
own exam has no graded line yet; the aspect-13 tower owns it, so nothing here counts #13 as done.

## How the Missions were ranked
Largest measured tier 3-4 gap first, dependencies honoured, and each candidate fix's count taken before it was ranked
(gen-3's critique). Mission 1 opens because every later Mission, critique and selection here is graded by it, and
today's grader checks words while the long-horizon tier shows false-done on every goal. Mission 2 is next because
every other Mission writes verdicts, and gen-0's clause "whatever can't be proven gets labelled as unproven" has no
single source to label from. Mission 3 holds the largest user-facing count (256 meaning-user rows) and the clause no
part proves today. Mission 4 clears the largest blocked count (100 rows on one grant, 12 on missing tools) and the
performance clause. Mission 5 is the UI clause, the one where a format check stands in for the proof. Mission 6 turns
163 printed-and-never-run rows and the data, infra and docs clauses into default action; it waits on Mission 4 so its
runs land in the sandbox where that is granted. Mission 7 is not-yet.md's ready item and needs Mission 2's stamps and
Mission 5's diffs. Mission 8 is the generation's moonshot-grade Mission: tier 4, spiked first (`fm lane new ID
--spike`), judged on whether attacked proofs forecast close survival better than anything Sampo has.

## Order of work
1 first, then 2 and 4 (either order), then 3 and 5, then 6, then 7, then 8. An L stays in the main thread; its open
S/M briefs run in parallel lanes, merged in Mission order through `sampo lane train`. After each Mission, its critique
(gen-1/critique-<name>.md: exam scenarios closed vs planned on train, outside signals (fm outcomes, the long-horizon
tier's false-done, the rollup by kind, the free arms, the Haiku smoke run as a breakage signal only), coverage cells
filled, not-yet items added or retried, what failed, what the next Seed should change). Then selection, the drift
check, the completeness sweep (gen-0 §7), and gen 2's Seed from `fm genesis --tower aspect-6-verifying-anyth seed 2`.

## Every Mission carries these (do not restate gen-0; point to it)
- Shape: its §2 #6 clauses, the gaps above it closes, the #6 coverage cells it fills in this tower's coverage.md
  (one `## <area>` per row, one `- <stage> × <surface>: F|I|N/A: …` line per cell), the exam kinds it adds and how
  each is graded (≥ 9 per kind so the held-out third is ≥ 3). Scenarios that rank gaps or grade done are authored
  by a separate tool-less child (`fm exam gen --author child`) that never sees Foreman's code or the Missions;
  template scenarios (`--author self`) are a free fixture, never the score that ranks gaps. 3+ approaches including
  "use what exists" and "do less" with the choice and why, an ambition tier per idea set by the gap it closes (≥ 70%
  of what gets built is tier 3-4), an `fm intake` block with a `## Grounding` bullet per brief naming the code that
  lacks it, an outcome measure per brief named before it is filed (a test that a label or a row is printed is a
  format check, never the exam), and done-when.
- Process: `fm mission`; `fm ideas --rounds 4 --deepen 3 --falsify --crossbreed --seen <earlier ideas.md>`, lens
  children on `--model local` when a local profile answers (the manifest says which model ran each child), with
  fitted lenses (for #6: the false green that passes on the base too, the reviewer who only checks a shot exists, the
  user who meant something else, the proof that went stale under a later commit, the number typed instead of timed)
  plus inversion (how verification fails or gets gamed: vacuous tests, shots nobody looked at, labelling everything
  unproven to skip the work, a verifier that fires on everything), sci-fi (the 2030 version worked back to a slice
  buildable today) and self-modification, and ≥ 2 lenses it invents and defines in its pack. Re-read not-yet.md for
  #6 items first ("Proofs expire", "Plan-time example confirmation", M-12). Tier 4 or uncertain → spike; two
  credible designs → `fm lane race`; tests red first; close with `fm task finish`.
- Premise numbers: every count a brief rests on is re-read the day the brief is cut and quoted with its numerator,
  denominator and the command that reproduces it (gen-4's critique: the premise it built on had flipped in a day);
  before a brief names a fix for a count, it counts what each candidate fix would clear and leads with the biggest.
- Measures before close: a brief whose measure needs later closes or a scarce endpoint names its reading date and
  the command in the brief, and records the before reading at filing (gen-4 left its after reading untaken). A
  follow-up is filed with criteria, a verify command and a date, never as a one-line capture.
- Heuristics behind backtests: a gate, flag or trigger (the bind rule, the sealed-check bar, the perf interval, the
  survival forecaster) ships only after a backtest on real outcomes with its bar stated before the run, and the result
  decides.
- Reach: each capability is called by a real session path by default (`task finish`, focus, fm next, sentinel, the
  night, a skill or a hook) and works on every surface it belongs on: Claude Code (finish, the playbooks and skills),
  fm code (its steps close through the same evidence runs, coverage.md §6), the MCP `proof` tool for other agents and Desktop, the site's proof page, and a
  pane or status line where it has state (verdicts by kind, stale proofs, the night's survival record).
- Testing cadence (the user's standing rule): every generation runs the zero-token arms (finders, oracle, empty) on
  all scenarios and the Smith arms on local models, plus at most a Haiku smoke run of foreman vs plain on ≤ 9
  held-out scenarios, which never decides done or selection; the full foreman-vs-plain exam runs at the end of the
  run on the production model.
- Lean (gen-0 §6): subtract as you add. Mission 1 retires PROOF_LABEL as a close (it stays a sub-score); Mission 2
  retires the per-kind need functions' private bookkeeping where the ledger holds the verdict, and the meaning-notes
  count as unproven meaning; Mission 4 retires the fixed PERF_NOISE where the measured interval exists; Mission 5
  retires the `_UI_PROOF` command regex as a clear; Mission 8 retires the close-holds verifier's shadow logging if its
  forecast loses, or itself if it does. Proof runs happen at finish, in lanes or at night, never in a hook; hook p95,
  rules size and injected context may not grow.
- gen-0's MUSTs and NEVERs, verbatim (quoted, never paraphrased: a paraphrase is drift):

MUST: full autonomy. Every decision through fm decide. Never ask me anything mid-run.
MUST: no spend cap on building and proving. Tokens go into Foreman's code and its tests, not into sweeping the outside world. Waiting out a usage limit is fine.
MUST: everything finishes completely. A capability is done only when it has its tests, its exam scenarios passing (§4), docs (MASTER.md, README where it belongs, CHANGELOG), a site page if it's user-facing, a pane/status surface if it has state, and it works on every surface it belongs on (Claude Code, fm code, other agents, Desktop).
MUST: unprompted actions stay local and reversible (a lane, a branch, a spike, a throwaway folder). Anything that leaves the machine needs its grant, so it goes into the final report.
NEVER: clone or sweep outside repos to brainstorm or to benchmark. Outside material is only allowed in the targeted form in §5.
NEVER: grant yourself anything or lower your own guard. Protected core gets a built, evaluated candidate in a worktree plus `fm ask ID core` at the end. Merging Foreman changes stays my call.

## Boundaries specific to #6
- Every proof run, sealed check, shot, bench, mutation and red-team attack lives in a lane, a throwaway worktree, a
  sandbox job or a temp folder; nothing it makes leaves the machine, and flow and shot open files and localhost only.
- No proof runs a tree's code unasked beyond what the user's yes covers today; the sandbox tier that would widen that
  is a candidate in the final report, and the 100 waiting rows stay labelled waiting on the user until the yes.
- Validator and fuzzer installs go through #5's path and are queued as grants, never self-installed outside a
  throwaway prefix.
- Benches and night attacks run niced under the lane cap and never take the merge train's test slots.
- A sensitive project's verification children (the blind check writer, the vision reader, the red team) run on
  loopback models only and fail closed.
- Changes to the guard, the trust rules or the finish gate that are protected core get a built, evaluated candidate
  in a worktree; whatever the standing core yes doesn't cover waits in the final report.

## Done for this tower
gen-0's DONE-WHEN, read for #6: every #6 exam kind (slow, docs, proof and the kinds Mission 1 adds) passes its
held-out scenarios at the scorecard's bar on the production model, graded by hidden checks; false-done on the
long-horizon tier falls below the plain arm's; real sessions prove by default (runnable rollup rows reach zero, and
every closed claim has a proved, unproven or disproved verdict with its tree stamp, shown the same on every surface);
the completeness sweep is clean; and two generations in a row find no remaining tier 3-4 #6 gap.

## Retry and stop rules
- A step that fails with two genuinely different approaches → `fm decide` the diagnosis; the idea goes to
  not-yet.md with its blocker, the approaches tried and what would unblock it; the task is blocked, not dropped.
- A Mission whose exam scenarios need protected core or the user's run yes → build the candidate in a worktree,
  queue it for the final report, and count the scenario as waiting on the user, not closed.
- Usage limits are waited out; a test or an exam scenario is never traded for tokens.
