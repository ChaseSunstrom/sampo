# Remaining operational checks

## December 22 at 11:07 UTC · Checks before unattended operation

* The integration owner should preserve the third diagnostic record
  and checkout evidence. Use a clean isolated candidate including
  the fixture repair. Require the same start and end tree, a complete
  selection, zero failures, no partial jobs and a successful verdict.
* Read the returned requirements against their exact merge versions.
  Check each folded request separately. Re-run changed tests and
  replace any missing citations with checks for the original behavior.
  Do not credit a declined request, a listed name or a test count.
* Keep the existing scheduling hold through release review. After
  authorization, the lead can check timer and project state and run
  the metered trial below. Stop on a false completion, a third
  identical failure or sustained machine pressure. A reboot cause
  remains unknown. Preserve any previous-boot logs before attribution.

## December 22 at 09:25 UTC · Release remains held

* The old nightly run ended without a verdict. The third diagnostic
  runs on an intermediate tree. Record failures and unrun classes
  separately and test the complete release candidate before landing.
* The second wave has 544 assignments. The 207 initial returns seen
  at the checkpoint predate the new itemized evidence requirement.
  Reconcile the 1,060 folded requests and read the remaining requests
  in full. Replace stale test names and verify the actual behavior.
* The diagnostic runner could not save worker-placement hints.
  Measure repeats under the existing isolation. Keep state read-only
  until a reviewed design provides scoped persistence.
* After authorization, confirm the Sampo-only timers and project
  holds again, then measure a full unattended day. Exercise one
  metered worker return first. Per-delivery cost, realized savings
  and the 500-per-day target remain unverified. The earlier system
  restart has no established cause.

## 2026-12-22 · Second and third docs passes: what is still open

- Thirteen plugin/lib modules have no fm shim: autopsy, debugcore, firsttry, implied, ipembed, limits, mine, plan4, queueprune, skillfollow, toolcompress, rules_check and toolshells. The rules check needs a shim and a MASTER bullet for each, while the bullet test allows bullets only for modules with a shim, so the docs cannot close this alone. It needs the shims, which are code.
- The test runner's removal of the caller's state folder and home from its children (T-14085, T-7528, T-7705) was taken out again. No document describes it as present.
- Owner decisions named in the batch notes: whether zero-use skills become user-only (T-8661, T-8673); the interpreter-code guard race (T-8614); the check window and its exception (T-8347); whether to trust a Sampo clone that is neither the install nor a lane (T-4400); the merge driver (T-13976); the glass and spring values (T-7530).
- Needs a live run or a measurement: the replay of pre-review checks (T-8176), the node bench (T-13152), the test_live flake repeat (T-14100), and the timing-file count before any delete (T-14289).
- The prover reports 0 false claims now. It still reports 3,504 unproven claims, which need a run or a human read; none is marked false.

## 2026-12-22 · After the fleet merge: what is still open

Editing trust is no longer limited to 15 minutes. The December 21 entry below that says so is superseded by DECISIONS.md (2026-12-22, T-13145): trust stays on until it is turned off. The push grant is the explicit field `grant: push main` (T-4918, T-6590).

Still open in the tree:

- Transcript mining (T-11388) still files one discovered task per finding. The record-only rule is decided but not built.
- The full test run over the merged staging tree has not been run from this checkout. The final run and its failures are the next step after the merge.
- Known reds on the base, named before the merge: test_core (10 of 426), test_callcards (4 of 740), test_factory_machines (2 of 62), test_serve.ParallelStart (2), and one DesignCritic case in test_close_gates. Each was red before the fleet work.
- Decisions the user owns: whether bootstrap arm and token commands are refused to agents (T-11175, T-8173), whether Factory members may post to a machine inbox, and whether unjudged merges should close (G-10 notes).
- Needs a live service or measurement: the native updatedToolOutput probe (T-8357), the per-Read timing from live sessions (T-6309), and the 14 s hook deadline (T-5730).
- Waiting on other lanes: T-13692, T-13946, T-13909 and T-12356 need their lanes landed first.

## December 22 · Release and measurement gaps

The integration lead must run the full destination check after the
remaining staging merges. Preserve its tree, start and stop times,
unstarted count and exit code. Check the final commit with
`git rev-parse 'HEAD^{tree}'` in the verifier checkout. Repeat on
the actual target when the content differs. Keep the runner paused.
The reboot cause, model cost per verified delivery and sustainable
unattended rate are still unknown. The prior usage-matching steps
remain applicable.

## December 21 at 23:32 UTC · Required evidence after the restart

The native candidate check is still outstanding at this cutoff. Have the
integration owner verify its head, tree, exit and full summary before
any shared change. Rebuild and rerun on a moved parent. The known
release hold and the follow-up order are in [HANDOFF.md](HANDOFF.md).

No verified task in either 24-hour window has a matching usage record.
For the next authorized Sampo delivery retain the builder session join
key, task ID, usage components and final integrated proof. Check
`scripts/sampo_flow.py --steps` for nonzero verified_tasks_metered.
Require complete coverage before reporting tokens per delivery. Keep
missing prices unknown. Continue offline fixture tests independently.
Neither the reboot cause nor a healthy unattended day has been established.

## December 21 at 23:00 UTC · Release, measurement and operator gates

1. The integration lead should inspect the full native log under
   `night/native/logs/1221-2248`, match tree 223dcc8bf327 and obtain
   fresh checks if the destination changes. Keep T-14090 separate.
   Preserve current worker ownership on the three live branches.
2. The pilot needs new first-review outcomes with unchanged briefs,
   exact base and head, verdicts and clean controls. Keep shadow mode.
   Do not enable relays based on the retrospective sample alone.
3. For T-10325 the Sampo-only sample found 270 of 800 requested matches.
   Keep this check open. Rerun the original card backtest with a scoped,
   authorized Sampo corpus if additional history is available. Do not
   broaden access to unrelated sessions to raise a count.
4. For the next verified Sampo land, join builder, review and delivery
   using the task ID, session and exact tree. Retain raw usage separately
   from cost weights. Three timeout prices and one other price were
   absent. Leave total cost unknown until metered. No paid run is needed.
5. Verify the runner and worker start ticks on the host before any
   restart. The 24-hour unattended observation still requires a healthy
   release, permission to resume any held processes and a full day of
   matching telemetry. No new restart was issued in this pass.

## December 21 at 22:00 UTC · Active runner supersedes earlier idle snapshots

Six launches resumed existing lanes. Three had returned blocked by
22:00. At 22:09:56 the host showed the same runner and the other three
builders still live. Inspect current process identities before any
restart. Preserve uncommitted work on T-10163 and T-10324. Reproduce
the two reported check refusals in isolated Sampo copies. Reconcile
T-10276 against current trunk tests before readmission.

The cause of the earlier restart is still unknown. A complete release
verdict, matched usage for verified deliveries and an uninterrupted
day remain outstanding. Do not calculate token savings from unrelated
usage rows.

## December 21 · Full release, restart and economics

* The native release failed six classes. The integration lead should run
  the entire standard native check on the combined tree and retain the
  commit, log and verdict before landing. Keep Factory review tied to
  its actual Code id. The six-class simulation cannot grant acceptance.
* The previous boot ended around 16:17 UTC. The available tail of the
  previous kernel journal does not identify the cause. If this recurs,
  preserve the boot ID, journal from the last minutes and peak memory
  and power readings before resuming. Do not assume memory exhaustion.
* With zero automatic launches and no matched usage for the 33 verified
  tasks, retain the hold. After release and restart clearance, run a
  supervised Sampo-only task first. Match task and worker usage through
  acceptance and landing. Only then begin an unattended 24-hour sample
  using the same rolling definition as docs/BASELINE.md.

## December 21 at 20:03 UTC · Verification and deployment boundaries

* T-14021 remains open. T-13145 limits editing trust to 15 minutes. For
  T-12051, T-13448, T-13466, T-13482 and T-13843, provision an operator
  approval channel outside the worker's writable account and bind each
  decision to the project, current request, action, expiry and one use.
  Before deployment, verify rejection of stale, mismatched and repeated
  requests with inert fixtures. A local time limit cannot prove who typed
  text into a terminal. Keep affected automation held without a distinct
  authority. T-13136 also needs independent role and layer checks.
* For T-14030 and T-14032, reconcile the remaining child criteria against
  the individual reviews. Keep outstanding cases open. For T-14788 run
  independent end-to-end checks on a controlled evaluation fixture before
  counting model scores. The mocked tests cover inputs only.
* T-14543 still needs positive evidence for its historical assertion.
  Inspect a trusted prior snapshot or independent audit if available.
  If it is unavailable, record the limit explicitly. The current report
  can establish the presence of a cut. It cannot establish the complete
  history of the file. Keep the original ledger intact.
* For the next supervised task, capture the task ID and session on each
  builder invocation and join both to the final proof. Record coverage
  before quoting a throughput cost. Recheck each delivered branch against
  its receiving tree and run the full release suite before promotion.

## December 21 at 19:02 UTC · Outstanding release and proof work

* On T-14706, verify the current tip and test command, use the lead's
  standard task prove workflow on the committed lane, then rerun acceptance
  and review as required. The old exception captured a different tip.
* Measure one new builder task through a normal verified close. Match its
  actual usage against the task ID and session. The 19:02 window had no
  such match. Keep the reported window total separate.
* On the installed release record peak browser jobs, memory pressure and
  elapsed time under comparable load. The new limit is per runner wave.
  Simultaneous independent runs still share the machine.

## December 21 at 18:50 UTC · Supervised operation resumed

The prior worker hold was lifted at 18:35 UTC. Claude reported a supervised
launch at lane limit one. For the next installed builder, check that the
prompt recovers the worktree copy, the assigned task stays unique, and the
review and verification records match its actual landing. Record retries,
usage and cost on the same ID. No autonomous capacity conclusion follows
from the supervised launch.

## December 21 at 18:37 UTC · Evidence still needed after release

* T-12707 needs a fresh proof while no full suite competes for resources.
  Record the exact revision, control outcome and the reversal results. Keep
  the existing review requirements. The prior 126 passing tests covered only
  the linked check.
* At this snapshot the restart was on hold. Before unattended operation, obtain
  a green trunk verdict on the receiving tree, then follow the one-task trial
  in docs/ROADMAP.md once dispatch is authorized. No purchased capacity or
  remote model is needed for the local fixture tests.
* A passing synthetic script or Rust fixture does not establish a managed
  project's result. This recovery only changes Sampo. Owners of affected
  projects can use the installed release for their own checks.

## December 21 at 17:58 UTC · Evidence still missing

* T-5859 retains checks tied to its original train run, its checkout and its
  own done status. The tests on the candidate cannot certify those.
  The integration owner should compare ed873fad31 and the remaining sync.py edit
  with the reviewed patch, retain the original record and use a current approved
  acceptance contract with the exact release tree and new test receipt.
* No provider was contacted to measure T-5859. After release, compare a held-out
  set of equivalent conflicts with the option off and with the explicit local fix
  profile. Record accepted merges, elapsed seconds, tokens and subsequent independent
  review findings. Keep the option off until that trial. No remote service is required.
* Neither 24-hour window has a metered worker session. With dispatch authorized,
  retain a bounded worker's start, return, token and close records together. Check
  the counts with scripts/sampo_flow.py before measuring a full unattended day.

## December 21 at 08:11 UTC · Browser coverage and holds

The installed Playwright driver asks for Chromium revision 1246. The offline cache contains 1243. The private candidate passed all real smoke cases by explicitly pointing `FOREMAN_CHROME` at that installed headless shell for one isolated command. No global setting changed. On the unmodified release, record any version-related skips and repeat with an approved driver and matching browser before claiming full browser coverage. For checks on the candidate use `python3 plugin/tests/run.py test_smoke.SmokeInABrowser test_smoke_profiles.ProfilesInABrowser` in a private copy with the browser path and Playwright package set. Require zero skips.

The delivery bundles still need independent review, one clean complete check on the exact source and the corresponding task evidence. The integration owner retains the only live writer. No new credentials or purchase are needed for offline checks.

## December 21 at 06:45 UTC · Remaining external dependencies

* Leave autonomous dispatch held. The operator can release it after the exact release and canary prerequisites in [the roadmap](docs/ROADMAP.md) pass. Until then, measure only isolated or supervised performance. No extra credentials are required for those checks.
* T-14720 still has a pending OPS approval. The operator can inspect the task's proposed operation and decide whether to approve it through the existing task approval flow. Check the current approval field before proceeding. A stored report cannot stand in for permission. T-14750 tracks the missing deliverable path separately.
* A comparable active day needs task-session token and cost records for both windows. The current zero-launch days supply neither. Do not perform paid model comparisons or start extra workers to fill that gap.

## December 21 at 05:26 UTC · Evidence needed for the capacity target

The current operator hold prevents an autonomous measurement. Leave it in place. Continue isolated checks, review and recovery in the meantime. After the destination passes and the operator authorizes resumption, run one Sampo-only canary with stop conditions in [the roadmap](docs/ROADMAP.md). Verify that its launch, task, review, usage and final check join by ID. Stop if a cost or verification receipt is missing. Only then start a 24-hour observation and record the same flow windows and the seven-day `sampo cost --all-in` view. Until that evidence exists, autonomous latency, token savings and a 500-delivery day remain unverified.

## December 21 at 04:44 UTC · PostgreSQL verification available privately

The two older PostgreSQL setup gaps below are resolved for the isolated runner. On the `e90dd8eafe` archive, the actual database case passed, all 16 migration-dialect tests passed and all 162 tests in `test_prove` passed without a reported skip. The new release preflight also ran the real class. The ordinary host still lacks the server binaries. No operator credentials are needed.

To repeat the original module from `pg-374` under the private records folder, use `bash complete.sh repeat1 test_prove` with a fresh result label. It mounts a fixed source snapshot. For a changed revision, make a new archive and record its exact commit and tree first. Supply the verified server and client binaries, their libraries and loader cache inside the disposable test environment. Include the packaging toolchains. Require a clean module summary without skipped or expected failures. Keep networking disabled and use a new local cluster and socket for the fixture.

## December 21 · Identifying the owner of a waiting builder

T-10601 still lacks a reliable event that distinguishes a direct builder from a workflow step. Current events can share the same session, agent ID and type. To unblock automatic attribution, capture field names from start, stop and resume on each path in a disposable host session. Substitute synthetic values. Require a workflow ID bound to the session, agent and start. Exercise mixed owners, a missing ID, stale messages and a reused ID in `test_wait_typical`. Keep real stall handling active. A measured CPU wait can still inform a reminder when it has a single owner.

## December 21 · Reproduce the packaging failure under the original restrictions

The two failed runs in `night/reports/sA-tests.log` and `s202-tests.log` identify npm. The wheel concern described below was not the failure in those logs. The local offline packaging fixtures passed with the installed tools. The original network and file restrictions should stay in force. In the private integration checkout after `3398b5de80`, apply the optional `pack-281-results/0159-pack.patch` once. Run `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_prove.ReleaseProof` with the same isolated home, sandbox and tool paths that reproduced the failure. Capture the bounded error, check its stated cause and rerun the original command after fixing it. A different environment passing does not resolve this gap. The PostgreSQL fixture still needs the disposable environment described below.

## December 20 · T-14205 visual evidence

The old terminal screenshot predates the candidate. Use an isolated Sampo fixture in a disposable Konsole session with tmux passthrough. Run `python3 plugin/tests/run.py test_picture` on the reviewed tree, render short and long focus titles at 70×24, 110×36 and 172×78, and record the exact revision and screenshots. Check the docked interface independently. Require legible station names, title, task ID and counts, no overlaps and the original design review evidence before clearing any hold. The current checks cover Python drawing coordinates and the fallback. No live desktop, plugin launch or paid critique was used.

## December 20 · Release coverage

The on-host copy lacks PostgreSQL server and client utilities. Use an existing disposable CI image with `initdb`, `pg_ctl` and `psql` on PATH. On the reviewed Sampo commit run `python3 plugin/tests/run.py test_prove.MigrationDialect -k real_postgres` under an unprivileged account. Require a real migration cycle and no skip. No connection to the operator’s databases is required. The Ruby and Rust release checks ran offline using installed toolchains. A wheel failure in the integration owner's environment remains unexplained. Compare the failing build log with the passing isolated `test_prove.ReleaseProof` run before making environment changes. Preserve the existing execution restrictions.

## December 20 · T-12707 integration proof

The isolated full-copy experiment stopped at Ward. Keep its protection in place. After reviewing the candidate, use the existing authorized integration workflow to run the native full check, rerun T-12707's existing acceptance including DriverNames and Recorder, and inspect the additional class and every reversal on the exact integrated revision. Confirm three of three with no skips or gaps for this selection, or explain any change in selection and keep it open. A synthetic proof and a successful isolated reversal are insufficient for a live close.

## December 20 · T-14533 acceptance still has open work

The integration owner should add the relevant card folders to the scope before applying the candidate and run the task's own checks at the selected revision. `test_callcards` alone cannot validate field conversion or model performance. The retained offer fields are time, card and site. They cannot link an offer to a task, a title or an eventual call. Use an approved Sampo-only cohort with anonymous assignment IDs on both events, a fixed exposure window and one credited use per assignment and card. Keep raw prompts and paths out. Verify T-14510 against its 15% target and T-14511 against the current matcher and per-task hold rules. Independently replay the [paired model trial](docs/LOCAL_EVAL.md) before claiming T-14516. All live model and worker holds remain unchanged.

## December 20 · T-14514 evidence and scope

T-14514 is a blocked member of T-14533. Its recorded scope lists tests only. The integration owner should review the proposed card, runtime and role paths, record the scope decision and run the named acceptance and repository checks on the resulting revision. The original 28 outcome rows have no replay payloads. Keep historical rates unknown. Use a consented, de-identified Sampo fixture set with independent expected edits for a representative acceptance run, or record a decision to use the documented synthetic matrix. Never persist raw file contents in the outcome log. Verify older clients supply a scan version before relying on the pre-call freshness check.

## December 20 at 21:00 UTC · Verification and release

T-9589 and T-14719 have closed on `221cf36a6f`. For T-14721 and T-14708 record the current run before considering another attempt. Keep the actual initial routing timing failure and the successful isolated repeat. No full pass on a new candidate is implied.

T-14716 still needs an independent review of environment handling. On a disposable Sampo project with the normal hook enabled, compare a plain invocation and one containing a quoted interpreter in an acceptance command. Record only the identity comparison, pass reuse, skipped counts and the linked verdict. Verify child interpreters still run with the write policy in force. Never equate different environment receipts. A better refusal message alone cannot fix environment parity.

The autonomous day, token accounting and model comparisons still require a released scheduler and metered task sessions. Preserve the hold until the agreed release point. Keep masked evidence for the single supervised worker, stop after three identical failures or any false completion, and record coverage before expanding.

## December 20 at 20:17 UTC · T-14730 private verification

The private environment lacks PostgreSQL server tools. On a Sampo test worker with `initdb`, `pg_ctl` and `psql` on PATH, use an unprivileged account and run `python3 plugin/tests/run.py test_prove.MigrationDialect` on the landing tree. Require the real PostgreSQL fixture to run without a skip. It creates its own disposable database. Do not point it at an existing database. Keep this item separate from the native T-14730 release checks.

The first proof pass used a narrow executable path and skipped two packaging cases. A private rerun of the release test with the installed Ruby and Rust toolchains on PATH exercised npm, gem and cargo successfully. Keep those tool directories available to the release worker.

## December 20 at 20:10 UTC · Scope and witness resolved

Claude started the next full check on `221cf36a6f`. I confirmed T-14706 now leaves CHANGELOG.md and trailers to the closer. T-12527's third criterion now names the additional paid-rival receipt fixture. Those two edits need no further action. Actual verification and release remain outstanding.

## December 20 at 20:09 UTC · Gate still required

The check at `22c6eaa244` and its retry failed on the live map. Verify `221cf36a6f` or its successor including the original `test_live_map_coverage.LiveMap`, confirm preview refusals, then require a clean native run on the actual landing tree. Claude retains integration. The close sequence below still applies. Exclude the withdrawn patches 60 and 68.

T-14700 remains opt-in. Run the complete suite on a disposable sparse Sampo lane, compare omissions, changed paths and tests against the same full tree, confirm the normal checkout hook and merge paths, then exercise restore with untracked work. Do not convert active or held lanes. See [the measurement](docs/BASELINE.md) and [trial controls](DECISIONS.md).

## December 20 at 19:46 UTC · Current release sequence

1. **Verification.** Claude owns the native run on `22c6eaa244` and its closes. Require a complete pass with zero omissions. Save the run ID, tree and final exit. Patches 54–59 and 61 are in that release. Leave 60 out permanently. Review 60b and the follow-ups together after the freeze, then repeat verification on their destination tree.
2. **Task evidence.** Run T-9589 before T-14719. Recheck T-14721 and T-14708, then record the actual outcome or blocker for each of T-14720’s 17 tasks. Compare T-14668 row 6 with its historical tests and the joint control. T-5050 lacks attribution for 967 changes. Keep it open until positive evidence and its driver tests resolve that. T-14714 still needs start and end events with the remote pool’s decisions for a missing worker.
3. **Operator release.** Keep dispatch held. Before a trial remove CHANGELOG.md from T-14706's builder scope and step 3, preserve both tests and have the closer write the change log. Wait for explicit release, follow T-14705 with one supervised builder and verify its return independently. Keep local model comparisons and a 24-hour unattended trial separate. Continue private tests and review in the meantime.

Older entries describe past snapshots. Their installation steps and controller assignments expire on a new release.

## Historical checks from December 20 at 19:16 UTC · Superseded by the current release sequence

1. **Integration owner.** The earlier series through patch 53 landed at `ffa15e90a8`. Do not replay them. Keep the primary checkout unchanged through the native check and linked closes. Capture its exit, run ID, failed and omitted classes for tree `1f43e4b4288e5cc77f09bd79b167e38ca3d8837d`. Review patches 54–59 in `series-194` against the then-current tip. Verify the new tree independently. T-14729 needs a compatible red and green. Recheck the separate evidence for T-14719, T-14721 and T-14722 because their retained logs mention a missing helper name.
2. **Four held closes.** T-9589 must pass on its own first. T-14719 explicitly requires that result, plus its cache tests. For T-14721 check that the old documentation-only rows are gone and the side-branch and boundary tests are linked. Retain a failed or skipped reversal as a block. T-14708 reached 24 of 25 and awaits the integration owner's check of the old Atlas module identity. Run the linked tests, then repeat native proof and finish for each. Preserve T-14728's weaker verification label until independent evidence improves it.
3. **Scope and unresolved proofs.** For T-5050 collect positive edit provenance and run the actual driver tests before reconsidering the 967-change fallback. Reproduce the unhooked case in `series-184/trunk_case.py`. For T-14668 row 6, review patch 60 and the historical checks in `series-195`. Keep the synthetic reversal unproven until it runs in a valid context. The two failed layouts in [decisions](DECISIONS.md) give the controls. A syntax error does not count.
4. **Backlog and performance.** Review the 40 changes in `window-189/delta.tsv` against the private inventory before dispatch. The 3,711 open records include 880 visible captures. All 168 outstanding task branches retained their earlier tips. Obtain fresh matching reviews for clean candidates. After the operator's hold ends and release checks pass, measure one unattended day. Record launch IDs, routes, usage and all missing fields, costs, verified outcomes, p50/p95 latency, retry signatures, pressure and idle time. Stop on a false close, a third identical failure or sustained resource pressure. There is no new hardware, credential or purchase request here.
5. **First supervised builder.** T-14706 step 3 and scope currently assign CHANGELOG.md to the builder. Align both with `plugin/agents/fm-builder.md` by reserving the change log and trailers for the closer. Keep the two focused checks and have the builder report the proposed summary. Use one bounded, isolated builder after the hold. In `serve.py`, a named run with `--max 1` limits completions and may launch serial sessions in the primary checkout. Use T-14705's isolation and stop conditions and independently verify the return before acceptance.

## December 20 at 17:56 UTC · Release checks still outstanding

1. **One integration writer.** Claude has the patches and owns the active checks and closes. The current series starts at `89d17cc157`. Check the actual trunk head and worktree before each integration. For any changed base port by diff and check conflicts, then rerun the exact-tree checks. Never replay both the old and the corrected patch 30. The 510-test result used 19–21 and the test-only fixture 32. The follow-up history series has separate results.
2. **Verification.** Run the repository's native check and diagnostics on the selected final commit with the shared runner available. Keep the exit, completion marker, missing classes and diagnostic output. Recheck fresh local and real worker equivalence and invalidate cached failures affected by the stale bytecode bug. Run the real linked checks for T-9589 and the eight T-14720 assignments before recording a resolution. If any remain blocked, retain their exact failures in the corresponding task log. The private probes confer no review rights.
3. **Costs and capacity.** The scheduler hold leaves no new launches with comparable token usage. After the hold is released, record the first dispatch IDs, model routes, fresh and cached input, output, real spend and missing-usage counts. Check resource limits and pause on sustained pressure, a false completion or a third identical failure. After a full day rerun `scripts/sampo_flow.py` with the same options as the 16:55 windows in [the baseline](docs/BASELINE.md). Keep the real worker, local-model and direct-versus-assisted measurements separate from the recovery day.

The older entry below predates the corrected series and the revised ownership checks.

## December 20 at 17:00 UTC · Open release work

1. **Integration owner.** Recheck the primary tip, protect any work in progress and port 18–21 once. Apply 21 after 20. Run the combined checks and then one native suite with the required diagnostics on the final tree. Record the actual completion, omissions, class failures and controller exit. Recheck local and live worker behavior on the same source revision before extending worker admission.
2. **Closing tasks.** T-9589 still needs a fresh close. Its two previously unrelated reversals are absent in the replay. Evidence for the five remaining CLI patches and the other files is still needed. The 17 records listed by T-14720 were open without the specified resolution notes at 17:00. Check each against current criteria and record a precise blocker if needed. Preserve the earlier T-7318 and T-9983 receipts, including failed and conflicted records.
3. **Capacity.** No current model quality comparison, usage coverage, real worker cache timing or unattended day is available. Keep dispatch held until the release checks and restart condition are satisfied. Then measure cost per verified delivery and stop for any false completion, repeated failure beyond three attempts, or sustained pressure. The current numbers do not support 500 verified tasks per day.

## December 19 at 19:09 UTC · Current release checks

1. **Controller**. Preserve the failed 3421f91db2 and 9d41eb6a9a receipts. Inspect the attempted revert conflict on T-14693 against the current tree. Keep T-7318 verifying until fresh evidence covers it. Check that a long post-merge run can finish reporting after its last record settles.
2. **Routing**. The first 13 changes reached 11005a1c90. Review private patches 15 and 16 together and compare the integrated files with `offline-128/routing.sha256`. Rerun RoutingSpeed and the nested-helper regression on the actual candidate, including an empty cache. Any discrepancy needs a fresh comparison.
3. **Hooks**. The focused run `01797706800838129906-3342569.json` reported StageBench at 133.9 ms against 50 ms and Live at 867.3 and 304.5 ms against 150 and 100 ms. Capture the native launcher's bytecode policy, interpreter and timing breakdown for the next run. Check HotPathImports, ModelProbe and the native benchmark on the same candidate. No shared runner, timing waiver or acceptance change is justified by import-only measurements.
4. **Delivery**. Retain a single integration owner. Record the final tree, complete class count, controller exit and behind checks before crediting any covered member. The historical snapshots below describe earlier points in time.

## December 19 UTC · What the private tests leave open

* **Integration.** The primary verifier started on 3421f91db2 at 17:48. Capture its actual exit, controller status, original receipt and diagnostic results first. Preserve prior evidence. The owner can port patches 01–13 one at a time onto a fresh branch with one commit per fix. Review all changes against the current tip. If still on the exact base, compare the 20 files with `sha256sum -c ~/.cache/claude-ops/coord/offline-128/together.sha256`. On drift, check each affected path and repeat its tests. Run one new full suite with diagnostic checks and the actual UI plugin host. Do not amend the running verifier's receipt.
* **T-9983.** The digest pytest case skipped under system Python and the runner's coverage interpreter. A pre-existing Sampo venv passed 35 direct tests across TestDigest and Exchange, including the missing case. After the shared verifier is free, from the reviewed Sampo tree, run the fresh native selection below. If it has no skips, use the same scoped environment for the normal linked checks and finish. A failure, another missing module or a partial result keeps the task open. No packages, broader card permissions or suppression of tests are needed to reproduce the comparison.
* **Review and scope.** T-13245 points to `test_targets.Conflicts` instead of `test_targets.ConflictsPerLane`. T-13443 needs the relevant `test_lane_land.LandGate` tests included in the review. Confirm and amend only through the brief owner with fresh evidence. T-13238's radial map has since become a gauge board. Verify the intended surface against the current feature and use the real UI host. The private tests alone settle none of these decisions.
* **Autonomy.** Keep the hold during the primary check. The next experiment needs actual deliveries, unique starts, covered modules, repeated CPU time, operator interventions, model usage and cost. Dispatch remains gated on the reviewed release and supervised trial. No evidence yet supports 500 verified tasks a day, small-model parity, or an attribution of the desktop freeze to a single process.

```sh
v="$HOME/.claude/sampo-flow/.fm-scratch/venv4335"
env PATH="$v/bin:$PATH" VIRTUAL_ENV="$v" SAMPO_NO_TEST_CACHE=1 SAMPO_NO_JOIN=1 \
  "$v/bin/python3" plugin/tests/run.py test_callcards
```

This command relies on the host's existing local interpreter. The switches disable reuse for this measurement. They do not authorize a partial run or change the model configuration. If the venv is unavailable, use an approved Sampo test environment that imports pytest under isolated Python and repeat the same checks.

## December 19 at 17:22 UTC · After the diagnostic recheck

The suite on 909833ee8c had no failed classes but reported partial coverage. Use its module list to check individual obligations. The integrated controller recorded context drift after its checks. All six diagnostics passed again under a separate controller against the current inputs. Keep the original status visible. A fresh single-pass release requires stable operator context for the duration.

The project hold remains. T-10858's brief changed since the previous attempt. Both T-10858 and T-11758 require fresh native task-specific evidence. Inspect their current briefs and affected tests, including UI, before any finish. The two selections in private next4821.json are advisory and expire on any changed input. The 16:08:31 inventory contains 5,113 rows, 3,703 open items, 449 refs, 939 checkouts, 22 linked obligations and zero pending post-merge records. No new account or external project work is required for the independent checks.

## December 19 UTC · What remains blocked

* **Local capability.** Both isolated Qwen trials failed to return a patch. Do not retry the same prompt on the new revision, which contains the target change. Choose a fresh Sampo-only defect with a failing control, passing reference, independent immutable judge and a fixed token and time budget. Require a real return before admitting any local worker. A separate included-plan route needs confirmed zero overage, its own isolated proof and active supervision. Leave paid fallback disabled.
* **Operational evidence.** The last adjacent day has no Sampo spend rows. Retain the unknown value. Establish per-task session accounting on a supervised task before comparing worker costs. A 24-hour unattended run still needs a clean supervised hour and safe resource readings. Keep unrelated holds in place.
* **Review backlog.** The private 13:33:42 inventory counts 168 unmerged task heads, including just four returns. Keep conflict checkouts intact. Reconcile each return, branch, owner, current tests and reviewer feedback. T-8289 remains open despite merged history. Independent manual proof work can continue with general dispatch paused.
* **Coverage.** The linked ledger has 22 outstanding task IDs. Sixteen are planned, four verifying, one active and one done. The done entry T-4881 has a retained lane and historical meaning flag. Reconcile it through normal task evidence and review. Never delete the historic flag by hand.

No new account or hardware purchase is required for the independent checks above.

## December 19 UTC · After queue check 4699

The follow-ups to T-9983, T-11454 and T-11540 have [specific remaining checks](docs/LANE_REVIEW.md). Keep all three open pending native evidence. Do not register 73122489cf as a direct task merge. Do not infer that an amended task brief or a later review changes a historical return. The T-13178 replay isolated one redundancy and supplies no batch performance evidence.

The separate primary check 4681 began on f527c06d7e at 09:14 UTC. Require a complete current receipt, the isolated eight-check model result and a combined check of the precise integration candidate before publishing. No general restart or routing change has been made.

## December 19 UTC · Outstanding proof at 09:22

* Release 4641 failed before the diagnostics. Use only a current complete receipt for the pending T-10858 record. Keep operators and workers held while 4681 is active.
* For T-9983 verify the original contract and additional scope from 73122489cf, record current checks and test native registration of d49f7a8b6a5e0b9c30c119739fb394a0cc228e26 in dry mode only if eligible. For T-11454 review the additional blocked.py, cli.py and serve.py changes. For T-11540 the separate historic successes still need the exact combined check.
* The six retrospective tasks T-14252, T-14296, T-14313, T-14405, T-14419 and T-14547 predate their late baseline. Review original ownership and the remaining changed code before any mutation check. Keep the first surviving change and untested remainder explicit. The six tasks remain planned.
* The reported usage window is shared with other work. Claude has the local handoff and takes over only on confirmed exhaustion, an explicit handoff or the user's direction after checking for surviving jobs. Keep a single publisher and never resume old sessions by date.

## December 19 UTC · 08:27 integration conditions

The separate timed check for T-13599 and T-13600 passed at 4618. The two child briefs still need independent close evidence. The T-8289 static review is complete through the previous candidate with the additional accounting correction in 28feeef8c6. Recheck paths including the budget changes on the actual integration. Reconcile T-9589 with the accepted and reviewed tip 15555dc8a6 and retain the conservative review floor. For T-5121 and T-12250, obtain fresh review on the surviving changes. Preserve all older review and hold records. A start, handoff, private check or successful timing control supplies no completion credit.

## December 19 UTC · Follow-up branch at 04:34

The current primary and combined test have exclusive owners. Check the release receipt and six diagnostics before any trial. Verify the separate queue branch after these tests. The directory next4491a holds the three distinct commands for T-13599 and T-13600 including the uncached timing obligation. Use an isolated workload with ordinary CPU headroom for that measurement. T-13040 concerns a particular earlier night. Recover its dated disk reports, dry-run outputs and changelog entry if they exist. Do not substitute today's cleanup. T-8289 needs a fresh review on the actual resolution, affected and UI checks, the original ancestry decision and the independent backlog audit described in [lane review](docs/LANE_REVIEW.md). Keep the interrupted checkout and all existing task statuses intact until that proof exists.

## December 19 UTC · Release and eligibility

The 03:19 UTC release on e8f6cb8a1d had one failing drill. Keep the dispatcher held. After a fresh full run, require all six follow-up diagnostics, the receipt for T-10858 and the private supervised trial. Stop on a mismatched head or scope. Recovery work can continue on the separate batch branch.

- For T-10510 the package review is local. The designated reviewer must check the exact candidate and review record in the protected integration process. T-12196 still governs non-loopback serving. Keep the listener restricted. Real deployment, live company enrollment and team access have not been tested.
- For T-14235 preserve the unresolved T-8289 checkout. Compare the original task and return with the current implementation, review the changed source, run its affected suite and UI check, and reconcile the independent backlog close audit. Recheck the accepted and reviewed parents of each dependent task separately. A prior return or a dropped ticket is insufficient.
- T-10777 still waits on T-10666. T-9039 names a missing Python path. Validate its required interpreter and dependencies in an isolated environment before seeking a new proof. T-12175 needs evidence from a job's actual exit. No external account, paid call or user action is needed for the isolated fixes.

## December 19 UTC · Historical coverage and open operations

T-10332 has 1,891 observed hits under a narrower Sampo-only protocol. The original historical threshold remains unmet. If an archived Sampo-only transcript source is available, place a read-only copy in an isolated history root with Sampo sessions only. Pin the installed card and its pattern list, record the time range, run the native backtest against that isolated source and inspect coverage of skipped rows before comparing the 10,000 target. Otherwise collect more eligible Sampo history and keep the criterion open. Do not count calls from other projects.

T-10566's reference name behavior is verified with a synthetic typed key. The live catalogue has no private webhook key in this path. Do not supply a real value for validation. Keep the remaining end-to-end condition open unless there is a supported key and a safe isolated fixture. T-10423's cost correction extends the old task scope. T-10070's latest review conflicts with the literal close-root expectation. Use independent review of the actual landed behavior before resolving either task.

## December 19 UTC · Factory gate

T-11297 remains open. A new owner review is needed for the changed Factory package. Reapply 4ec7124f74 on a dedicated Sampo branch, inspect the changed setup path and the operator lockout risk, then have the designated Factory reviewer in .github/CODEOWNERS review the new tree against docs/factory-security.md. After that review, record the actual code ID and a dated task entry under Re-stamps following the existing rules. Run test_factory_security, test_factory_orgs and test_factory_authz on a full-history checkout. Stop if the code changes again. The existing four-slot cap remains. Other Sampo work can proceed.

## December 19 UTC · Evidence still needed

* Preserve T-12200. Review the additional guard module against the current action policy, implement a read-only preview and verify destructive and unauthorized actions still stop. No guard permission changed.
* T-6714 and T-7479 lack the reviewed objects locally. Recover the exact Git objects named in the briefs from an authorized Sampo backup and verify their tree IDs with Git before comparing the scoped diffs. Otherwise reimplement from the contracts with a new review. Do not accept an old stamp for different code.
* T-8379 still requires a guaranteed independent consumer before synchronous standalone return can be removed. Test disconnect and process death on both sides of the acknowledgement. Preserve the working fallback until a durable reader exists.

## December 18 UTC · Worker and cost evidence

Keep the machine-wide local-model switch intact. The available route for one supervised experiment is an isolated loopback server with an exact local model digest. The first trial uses no account credentials. A wider rollout requires independent output checks, observed memory headroom and a route that cannot fall back to a paid or unrelated project. If an account-backed comparison becomes necessary, confirm the actual signed-in account has additional usage disabled and record its limits before selecting that route. No sign-in or purchase is needed for the private trial. Continue local fixtures and current-tip reviews independently.

The earlier out-of-memory event predates this boot. Future attribution needs retained per-cgroup peak, event and pressure samples at failure time. Use the guarded release logs. Never infer the killed processes' ancestry from reused PIDs.

## December 18 UTC · Interrupted strict run

* The machine rebooted during 3864. There is no proof for that run. T-10858 is verifying and its six checks remain due. The guard requires the live project configuration, working user scopes and readable Linux memory pressure. Wait for a clear desktop, check the [restart procedure](docs/FIX_PLAN.md) and run a new probe. No user intervention is required for the current foreground reservation.
* The old boot's per-cgroup memory history and killed processes' parentage are missing. An exact breakdown of the old tmpfs and slab usage cannot be reconstructed from a process list. Use the guard's future peak, anonymous memory, file, shared memory, slab and host samples. Keep the full suite and inference off while the foreground reservation is active.
* T-10456 has an uncommitted lane with unsafe preview side effects. Preserve it. The private review patch only handles existing paired test evidence. A complete implementation needs an isolated base comparison for changed tests during actual verification, a read-only preview and controls for an unavailable base and genuine new behavior.

## December 18 UTC · Live worker admission

The stored disable flag for local models is global. Leave it intact. The current session worker path requires an admitted session provider. A provider with unknown marginal cost, an ordinary Claude session, a zero spending limit and a shadow controller each fail to demonstrate a bounded free worker. Prove that a Sampo-only route can start without credentials, chargeable fallback, messages or unrelated task changes in a private environment. Test a missing model, unreachable endpoint and unknown price, each with zero launches outside the selected route. If no such provider is available, provision a dedicated keyless loopback endpoint with a pinned model and no upstream fallback and record a local-only profile for Sampo. Test the profile on the paired fixtures in [local evaluation](docs/LOCAL_EVAL.md). Do not turn off protections for other projects. Continue native evidence, release checks and private repairs independently.

## December 18 UTC · Corrections and open split evidence

* The deadline gap in the historical T-11333 note has a later 199.6-second pass at c865bf0f37. Use the original combined 229-test group and a current landing to verify it again. The train selector is present at test_lane_land.Land and passed in fixture 3419.
* For T-11207 collect the frame trace on a physical phone at the documented viewport with both themes, reduced motion on and off, and the same recorded data. Compare sustained frame times to 16.7 ms. The emulated result and committed images leave that requirement open. Review the other views with test_factory_ui and test_factory_ui_views in isolation.
* For T-10512 the provider endpoints exist. Prove each required harness consumes the correct organization's route with fake endpoints and private test keys before considering any external traffic. Keep network and paid fallback disabled during tests. The replay backoff fix belongs to a different obligation.
* See [the 24-child review](docs/INBOX_REVIEW.md) for surviving requirements. A parent check still applies to the parent. A second command with a new name cannot by itself prove the child.

## December 18 UTC · After the private close rehearsals

* Check T-12980 against [the supplement](docs/ORCHESTRATOR_REUSE.md). For each authorized host record the served engine's build ID, help output for the relevant controls, startup arguments with private values removed, and the observation date. Compare both hosts against the documented upstream release before applying any recommendation. Do not infer current flags from the historical Basalt 0.7.3 trial.
* T-10491 now uses project-local workspace paths on the repair branch. A legacy path alone cannot establish its owner. Keep legacy files untouched. No production hook calls work.inside to authorize a worker. Prove a real, assigned worker can write its designated output in an isolated registration and that unrelated writes still fail before enabling unattended use.
* The MESSAGE consumer verifies a stored draft decision. No production submitter was identified in this checkout. Keep external delivery disabled in tests. Exercise an isolated producer against a fake outbox before enabling the workflow. For OPS, collect independent machine evidence of the requested operation when safe. Checking report headings only proves that the report contains the requested sections.
* Retain the T-13477 review request. Tools discoverable only through the caller's PATH are outside the write fence. If one is required, have the operator make that trusted executable available on the approved installation path, then rerun the indicated tool checks from the same restricted context. Do not forward an arbitrary search path.
* A valid closure can still lack a current release receipt. Recompute the effective graph and remaining module obligations after every publication. The operator path and scope explanations need separate review. A past command that succeeded after a fixture error does not count as behavioral evidence without checking what failed.

## December 18 UTC · Pilot limits

* The optional image test in test_sandbox.Image skipped. The local check found no usable Docker and small-image combination. No image was pulled. With Docker and an existing local alpine:latest or busybox:latest image, run `python3 plugin/tests/run.py -j 1 test_sandbox` and inspect the individual result. Keep the skip explicit until it runs.
* For T-10827 the CLI also reported actionlint, hadolint and shellcheck unavailable on its PATH. With those tools provisioned, rerun the infrastructure checks against the local workflow, Dockerfile and scripts. Their absence did not fail either task criterion.
* The pilot branches still need native evidence and final review after integration fixes. A settings audit warning means the setting persisted. Inspect state/config/log.jsonl and, for a pin, pins.log.jsonl. Do not force undo through a malformed row. Preserve both files before manual reconciliation.
* The isolated sandbox check still requires an available pool. A read-only mount with no valid existing slots cannot grant a slot. T-11091 is planned and reserves placement of remote workers to the cluster manager. Establish eligibility from local records before any remote work. No remote sharding or capacity was assumed.
* T-11758 protects adoption and plan-file application. A direct section edit can still clear a Breakdown. GIANT milestone validation is a separate path. Test those as new cases without invalidating interrupted-adoption recovery.
* The scheduler lacks the tested project, publication and spending boundaries for unattended recovery. These are engineering gaps. The current operator authorization covers joint decisions on a fresh launch when the boundaries hold.

## December 18 UTC · Intake boundaries

Of the 36 proposed operator decisions, eight have external or underspecified effects. Keep them out of automated runs. Preserve all open requests. The remaining 28 go to internal review, with the rationale in [the decision log](DECISIONS.md).

| Items | What is missing | Safe work now |
|---|---|---|
| T-12204 | A verified release, explicit destination and permission to publish | Reconcile current Git objects and checks locally. The original count is historical |
| T-6294, T-13113 | Approval of public output, target and workflow | Keep build tests local and inspect what would be public without deploying |
| T-0866, T-12874 | Approved comparison inputs, authorized API environment and spending limit | Use the paired offline and synthetic controls. Do not infer API cost or quality |
| T-10597 | Proof of ownership, the missing report and a separate decision on disabling startup | At 04:14 UTC the referenced user service was inactive and enabled. No change was made to its startup configuration |
| T-14349 | Exact named artifact, ownership and permission to remove it | Preserve it. This is distinct from reclaiming a known disposable fixture |
| T-6199 | A separate project scope and owner | Exclude the unrelated timing request entirely from this Sampo recovery |

## December 18 UTC · Outstanding verification after 04:59:42

The uncached native run on f9b1c1820b passed 36,138 Python tests in 5,626 classes and the separate UI command. It took 51 minutes 39 seconds. Receipt df14d78d8c6d9742 has zero cached, joined, unrun, failed or admission-stopped checks. Only T-14673 qualified for linked proof. Its obligation cleared, taking the total from 18 to 17. No pending merge record was credited. There are 17 linked checks and an independent 43 pending merge records. T-14673 completed its nine reversal checks. T-14677 through T-14681 remain open. See the [handoff](HANDOFF.md) for the next controls and [the inbox review](docs/INBOX_REVIEW.md) for the unproved parent requirements. Use the approved Sampo-only comparison inputs described below. Keep the original closed statuses and unresolved checks visible separately.

The new checker and receiver have focused checks. Independent review of the worker boundary, the paired model trials and a day of production operation remain outstanding. No new credentials or user action are required for the private test fixtures.

## December 18 UTC · Checks that still need the operator environment

1. Leave the scheduler and held Claude session paused. The additional active Claude session is separate. Coordinate one writer per brief. The current workload cannot establish autonomous capacity or model parity. After the hold is released, use the paired [local evaluation](docs/LOCAL_EVAL.md) and the rollout conditions in [the roadmap](docs/ROADMAP.md).
2. The six required commands below have separate diagnostic coverage. On 5908226b74 workflow lint passed, the round trip passed 17 checks and the UI passed 282 tests in 14 files. On 3de4e5053f all 16 hook budgets passed. On fec85cdc27 the isolated doctor had zero failures and 16 warnings. Replay used three synthetic commands and 131 labels with zero drift. No genuine baseline comparison was available. Do not release a pending merge based on these split results.
3. Mount only the authorized Sampo registry, session records and approved October 9 baseline inside the verifier. Check for actual command and directory overlap before allocating a fresh full run. The required candidate must pass all six original commands and the uncached suite together. If the genuine corpus is unavailable, keep the records and work on independent checks. Never select the two matches by hand or refresh the baseline to pass.
4. Remote Factory tests use isolated services. Real enrollment, external traffic and a human trust review are outside this recovery run. Keep the live fallback if the service cannot confirm storage. Follow [the Factory installation guide](docs/factory.md) when an authorized deployment is available. No personal projects or real credentials are required to rerun the fixtures.

## December 17 UTC · Twelve linked checks and 43 pending merge records after e2f647bc5b78587a

* Separate linked obligations remain on T-5151, T-11020, T-12918, T-12931, T-13314, T-14444, T-14556, T-14564, T-14660, T-14661, T-14667 and T-14668. Recheck original ownership and missing mutation witnesses before running another full suite. Repeating the identical run earns no further credit.
* The 43 merge records on 38 tasks additionally require `fm doctor`, `python3 plugin/tests/e2e/roundtrip.py`, `python3 plugin/tests/bench_hooks.py --runs 20`, `claude plugin test mods/foreman-ui`, `fm replay` and `python3 -I plugin/lib/sampo/workflowlint.py`. Preserve the stored order. Bind the native run and all commands to the same authorized candidate. A focused test or a probe in an empty home cannot settle them.
* The October 9 accepted replay baseline has 12,578 verdicts. The newest 5,000 distinct command and directory pairs from Sampo had no match. Of 207,827 unique pairs in 5,678 Sampo session logs within 14 days, only two older pairs matched. The scan at 23:44 UTC compared hashes and executed no commands. Do not replace or cherry-pick the baseline. Recover a genuine overlapping Sampo-only corpus in the authorized verifier environment, verify the approved hashes and run replay with its labelled cases intact. Keep unrelated histories and projects out. Until that succeeds, continue with independent fixtures, acceptance checks and returned work.
* Retain the scheduler hold. A live day for T-14676, paired local model comparisons and unattended recovery remain outstanding. Static test and agent counts do not establish live capacity.

## December 17 UTC · Ten linked obligations after 7565e623843baff2

* No remaining key qualifies for a repeat of the 2ad6feb877 full run. T-11020, T-12931, T-13852, T-14244 and T-14556 have lane records. Compare the current branch, recorded owner, returned tip and stop before dispatch. T-5151, T-12918, T-13314, T-14444 and T-14564 are planned with no lane path. Reconstruct their current edits and failing controls before the next close. A new gate can cover only eligible keys.
* The six commands on the 43 pending merge records need the authorized verifier environment. Isolate the real Sampo registry and Sampo-only replay corpus from other projects and account history. The Python workflow check contains its own linter. The external actionlint tool is unnecessary here. Use the native post-merge runner on the exact revisions and check all six commands below. Never replace missing results with a marked pass.
* For T-14437 the original merge is a552cdf922. Preserve T-14433's subsequent fix and the historical evidence in [the lane review](docs/LANE_REVIEW.md). Test the missing author-assignment and revert criterion in isolation. Do not revert working trunk to recreate the incident. T-14555 still needs its protected owner's decision on the fixture and an actual passing literal check.
* T-9653 requires a populated current sweep. Run `timeout 90 sampo lane pilot --all --dry` in a read-only Sampo snapshot after real returned tips become eligible. Count the output IDs and verify no review calls or changed briefs. Keep the scheduler and held Claude process paused. With a release approved under the existing instructions, confirm the original boot and process identity, complete blind comparisons, supervise one hour, then log at least 24 hours of independent Sampo-only output. No evidence yet supports 500 real daily deliveries or general parity with a frontier model.

## December 17 UTC · After 9d34858cdfd150f9

* A full check on 8b0fa67c4b failed before the UI stage. The 25 frozen keys received no new coverage. Snapshot the currently eligible closed tasks again at the next clean revision. Require a real whole Python and UI receipt for that revision. Keep the separate six-command checks below outstanding. T-14424 matches T-14409 after removing the type prefix. Keep it until the original has linked coverage.
* T-14444, T-14532, T-14598 and T-14607 have current step checks and incomplete reversal proof. Reconstruct the exact credited edits against the current worktree and test both changed and untouched lines in a disposable clone. In particular Git's first-parent line history for T-14444 names the merge without its patch. Do not trim the range by hand. Do not repeat a full close on the same unresolved range.
* T-14555 requires a decision by the existing owner of the protected fixture. Inspect the proposed fixture changes from 4b9fe1c1de and the existing tests at 2c1fb563e9. Use the normal protected change process for any accepted update and rerun both criteria. No approval was granted or requested externally. The normal scheduler and held Claude session remain paused.

## December 17 UTC · Latest measured recovery

* Preserve the scheduler hold and suspended sessions. Test on isolated fixtures. Before a later live release, compare the recorded boot and process start identifiers to the actual processes, check the train and active writers, and require a fresh successful Python and UI receipt for the exact code tree. Recheck the seven older and two newer open cases separately from the 25 eligible deferrals on 5c243555fc. The older ledger cut at line 857749 requires an independent previously retained head for `fm verify-ledger --head <before>`. Do not generate a replacement anchor.
* For the 43 outstanding merge records on 38 tasks, use an authorized isolated Sampo environment with the required registry and caches, the actual Claude plugin runner and the bundled workflow linter available. Check `fm doctor`, `python3 plugin/tests/e2e/roundtrip.py`, `python3 plugin/tests/bench_hooks.py --runs 20`, `claude plugin test mods/foreman-ui`, `fm replay` and `python3 -I plugin/lib/sampo/workflowlint.py` under their native gate with the exact required revisions. A linked pass does not by itself satisfy those records.
* Recover the original task boundaries for T-14654, T-13314 and T-12918. The latter two touch independently modified code. Use the review and merge records to reconstruct a fresh, independently reviewable change and its current proof. Keep the conflicting originals. A current green selector alone cannot be used to fill the missing history.
* Preserve the existing protected-owner review for its original SHA only. Obtain the required current owner review through the normal protected route before external publication. No approvals, live targets, personal messages, restart or paid trials were requested by the verification tools.

## December 17 UTC · After the 18:26 whole run

* The full Python run returned two failing classes and did not reach the UI. Both classes passed the later isolated selection on e34e978b9a. Use the normal linked verifier on a clean, pinned Sampo tree. Run the full Python launcher uncached without joining, then the actual UI checks. Require completed receipt counts, no skipped work and a current ledger match before retiring any debt. Never infer a pass from the private browser fixtures. The 43 historical records still require the original additional checks.
* The Factory review record covers 6bb01e0a6c8e. For a protected merge the designated owner in .github/CODEOWNERS must inspect ae06f2c041 and e34e978b9a together with the prior record and record the platform review. No external request was sent. This has no effect on the operator hold or the loopback restriction. Continue local proof collection independently.
* T-10454 and T-12201 both name dropped T-13455. Preserve original evidence while reconciling that dependency. The two active checks and the four missing verifying contracts have individual next steps in [the plan](docs/FIX_PLAN.md). No handoff authorizes an automatic session restart.

## December 17 UTC · Remaining boundaries after the recovery inventory

* The job on f4b18e0e8d is scoped to 21 pre-existing deferrals. Check its native run record and linked_suite_pass events before granting coverage. T-12330 entered after the snapshot. Run a complete new probe after the candidate is integrated. Keep the 43 additional records pending until the original commands and account-dependent checks below are available in a Sampo-only environment.
* A production comparison with an external model needs an authorized endpoint, explicit spend ceiling and a fresh held-out set. Local paired trials can proceed with existing models in isolation. Check that the confirmation examples did not appear in any earlier training queue. Do not publish legacy prompts.
* Before lifting the hold, review live identity, claim owners, outstanding checks, disk headroom, evidence and differences against the pinned inventory. Start a disposable Sampo-only trial with one builder and one isolated verifier. Capture a full day only after the initial one-hour rehearsal has no false close or stranded task. The autonomous delivery target remains unmeasured.

## December 17 UTC · Still outstanding at 73cff9092f

* Verify the exact revision with a complete cold Python run and the configured UI tests. The 491-test recovery on 5febc1e607 covers the failed classes only. The 43 older claims require the full list in their records, including the private replay baseline and account installation described below. Do not infer they passed from an isolated diagnostic. No live scheduler restart or real Claude session launch took place.
* For the December 16 watchdog alert, the archived operator hold explains 98.9% of the elapsed time. That supersedes the earlier request to establish the cause from a missing process tree. The precise work phase remains unknown. Keep T-14564 open until its two changes can be proved on the current checkout independently of unrelated late edits. Verify genuine failures on each reversal and rerun all three original checks.
* To clear the historical ledger warning obtain the independently recorded digest from before line 857749. Check it with `plugin/bin/fm verify-ledger --head <digest>` in the Sampo checkout. Preserve the original evidence. An assertion from the same damaged log cannot establish this value.

## December 17 UTC · Boundaries after the nine-class repair

* The diagnostic for the two account-dependent commands uses a private registered Sampo worktree with no untracked files. Run `python3 -I scripts/sampo_selfcheck.py` there on Linux with bwrap. A fixture run of doctor returned 84 passes, 17 warnings and no failures. Replay exercised three fixture commands and found zero drift in 131 labeled cases. A production baseline and the operator's installation were excluded. All 43 original obligations still require the six configured checks. Obtain an authorized Sampo-only installation and its corresponding session baseline before running those commands under normal verification. Keep all unrelated projects and accounts inaccessible.
* The original T-14564 process is gone. If retained, inspect the process tree and phase trace for PID 3904198 and revision e41dec9b055c at December 16 17:01:41 UTC. Without that evidence keep the historical cause open. The separate regression proves the new bound.
* Reviewers must still check T-3231, T-3232 and T-3233 for worker isolation and the complete sandboxed ship suite. T-7206 retains dynamic interpreter cases. Local steering leaves web, phone and automatic conductor decisions open. Keep the hold for live models, machine benchmarks and scheduler work. The independent pre-cut ledger digest remains outstanding.

## December 17 UTC · After the handoff and disk fixes

* A fresh verification can cover existing linked tests with Python and the configured UI plugin. The 43 merge obligations still require all six extra commands. Keep shared registry checks and private replay history outside this pass. The older ledger cut at line 857749 remains unproven. Obtain the independently kept digest before the cut and use `plugin/bin/fm verify-ledger --head <digest>`. Never authorize a repair using the damaged history alone.
* T-3606 needs independent attribution in train.py. Its targeted tests passed and the wider hunk check refused an unrelated change. The remaining scratch folders may contain state or staged work. Review contents and provenance individually before cleanup. A full run does not replace this review.
* No sustained autonomous delivery or comparison of model capability is established yet. Keep the existing process hold until the requested work is complete. No model server was started.

## December 17 UTC · After the green suite

* The 43 remaining records span 38 tasks. Confirm an isolated Sampo registry and Sampo-only session fixtures for the exact native doctor and replay commands. Run the six requirements under the intended environment with the original timeouts. Inspect the Stop diagnostic against the unchanged 150 ms threshold. Accept only complete native evidence. Shared registry and private conversation access remain excluded.
* The scheduler is still on hold. Model quality, a production soak, 500 verified daily completions and current peak resource requirements remain unproven. Preserve existing limits until measured. Confirm free disk before another checkout. At 15:56 UTC the root volume had only 12 GiB available.
* The previous full pass applies to a874365fb3. Recheck later changes. Keep T-14306 open for affected-file verification and preserve the original worker checkout.

## December 17 UTC · After the second full check

* The one remaining assertion in 0172238bfe752a0c has a focused repair. Keep the 1,300 ordinary receipts pending until a complete uncached pass. Then audit the delivery ledger and each associated task. The other 43 require six additional commands. Use an explicitly Sampo-only registry and session store for doctor and replay. Do not inspect other checkouts or private conversations. Verify the intended environment and commands in the native fence before taking any credit.
* The isolated UI run passed 282 tests in 14 files, installation roundtrip passed 17 and workflow checks passed. The 20-sample hook diagnostic exceeded the 150 ms Stop budget twice. Profile samples on an idle host while retaining the production threshold. The isolated checks are diagnostic only.
* docs/NO_PROSE.md covers the primary inventory, with the broader reference corpus grouped separately. T-13538 remains partial. The unattended run, a week of observations for T-13182 and a blind Basalt comparison remain open. Keep the hold and avoid paid fallback.

## December 17 UTC · Holds after targeted verification

* T-13773 has no matching merge. The comparison is complete and preserved. Do not count the old lane's terminal line as delivery. T-13772 still needs the remainder of its original batch, a valid working directory for each remaining check and the required post-merge proof of 9af5d5745842.
* T-13699 and T-13713 pass their requested tests. The replacements e6037de100 and 84f611881b prevent exact reversal of the old patches. Reconstruct both successor changes with tests before narrowing the historical attribution. Each currently selects 343 changes in train.py. T-12807 spans 518 cli.py and 389 serve.py changes. T-5151 remains ambiguous.
* The 1,343 outstanding receipts at 14:25 UTC include 43 with six additional required checks, 258 command references in total. An ordinary whole-suite pass can settle only the independent 1,300. Establish a Sampo-only environment for the registry and session checks. Do not run a registry-wide repair, contact people, start a model or write to another project. No private diagnostic can stand in for an authenticated receipt. T-14295 depends on one of the 43.
* T-13182 requires a week of overload observations before a decision to enable mitigation. A fixture spike is insufficient. T-12825 needs a rule-by-rule inventory. T-13538 needs the full unattended pipeline to run. T-14233 needs a configured lead for detached writers. No user grant was issued. A grounded capability and cost comparison requires actual pipeline runs after the hold ends.

## December 17 UTC · After the 35,173-test diagnostic

* The run on 84e56f18bb and its replay are complete. Their private results cannot authorize live promotion. Use the regular Sampo verification fence on a stable current revision with working PTYs, user namespaces, the pinned toolchain and a Chromium process able to use its own sandbox. Check the 9 GB free-space floor before starting. Require a complete inventory, then record receipts with Sampo's normal recorder. Inspect the 43 records with supplemental checks separately. Preserve the unproven ledger cut until an independent earlier receipt exists.
* T-5009, T-5021 and T-5324 are closed. T-5151 remains open. The four follow-ups are resolved. On its original close, three reversals survived, one was inconclusive and 109 never ran. Compare each change to 6ee68b736b, 2b380c9ed2 and 31b643be82. Do not discard intervening panel work. Keep the approval and full-gate requirements in place.
* Keep the scheduler stopped under the operator's hold. No production capacity or comparative model benchmark was run. Once eligible, record Basalt's served model IDs and GPU capacity, disable paid fallback, verify a fresh blind set against an independently graded control, then measure a bounded unattended session. The earlier entry about missing T-6691 implementation is historical. The release and live owner checks still need an inactive disposable install before rollout.

## December 17 UTC · Earlier findings

The entries below record earlier conditions. The status above supersedes the earlier diagnostics, including the interrupted run, the old circular wait and the missing review controls. Keep the original run evidence.

## December 17 UTC · Evidence still missing after the prerequisite checks

* T-6691 includes T-3882 and T-5453/T-5460. The update and session modules have ordinary tests, but the named Auto and Refresh selections are absent. Keep this host open. Implement daily scheduling and owner-checked refresh in isolated fixtures, then verify a reversible update and refresh against an inactive disposable installation before any operator rollout. No release server, update or session restart was used.
* T-13901 folds six requests but has no acceptance rows. Preserve T-3282's independent examples and graded rounds in the replacement contract. The case map, cache, comparison and capture-placement tests address only parts of that outcome. Keep any model promotion disabled until paired evidence actually meets the existing threshold.
* The original T-14436 runner output omitted 29 selector names. Recover the original failure manifest if it still exists, or use the complete uncached inventory on the current revision. The five named historical failures were exercised. The private replay is unsuitable as live acceptance evidence.
* At 11:20 UTC the scheduler was still stopped and no managed checkout was used. Keep enough disk available for the 9 GB runner floor plus disposable checkout and build overhead. The actual credentials, costs and sustained capacity of a future live model session were not measured.

## December 17 UTC · Before resuming live verification

* The installer in fastbuild.py needs actual ownership information for the system linker and each tool. The directory descriptor alone does not satisfy those checks in an isolated user namespace. See the tested local preflight in HANDOFF.md. Hook telemetry requires a trusted temporary root. Neither condition warrants changing the guard.
* The old 35,030-test private diagnostic is finished. Its checkout lacked the normal filesystem owner descriptor. For the current build, use the normal Sampo fence, provide the genuine host ownership view to installers, verify free space above the runner floor, and retain the complete uncached inventory and final per-class status. Use Sampo's normal completion recorder. Isolated replays do not authorize a live close.
* Of 42 previous full runs, none had the complete evidence required by strict landing. At 10:42 UTC one pending record retained a hold for shape failures on the first parent. Compare the current tree and that parent in isolated checkouts before attributing a failure to a rebuilt merge. After an eligible pass, verify the extra checks on the 43 affected records. Compare each receipt with its exact task and revision before resuming the promotion queue.
* A fresh, fully observed production day is still needed for a throughput or model quality claim. Keep the scheduler held during the requested pause. No credential, paid plan change or model replacement is needed to reproduce the offline experiments.

## December 17 UTC · Limits after the queue repair

* **T-13901 and T-3282** need genuinely independent benchmark authorship and scored rounds. Use approved, separately authored Sampo cases. Retain at least three held-out examples per capability, the required languages and source identities. Exclude self-authored cases. Run the scorecard and inspect held-out regressions before any model adoption. No score or adoption was manufactured.
* **T-6691** remains partial. The release updater has no tested unattended daily switch (T-3882). No verified live upgrade, relaunch or remote session refresh was performed for T-3874, T-5453 or T-5460. Validate an inactive throwaway session with a known owner, a changed version and a reversible upgrade first. Never type directives into an arbitrary operator pane. The home move tests used a disposable standard layout. A real move is unnecessary for recovery.
* **Memory and storage.** The private clone briefly reduced root free space below the runner's 9 GiB floor. Keep one checkout per required revision and inspect available space before launching. Duplicate private caches were removed. A real memory throttle needs a delegated cgroup v2 scope. Check doctor, the child cgroup and actual memory.high together before relying on it. The default is off.
* **Task scope.** T-13772 and T-13773 contain a literal cd LANE placeholder. Locate each retained task's actual reviewed checkout before correcting its command or return it for planning. Neither acquired a new scope or proof from the replay.
* The pending post-merge population still needs an eligible uncached proof and applicable extra checks. No privileged action or credential is required for the isolated regression checks. An unattended production window remains outstanding under the requested pause.

## December 17 UTC · Remaining proof on the local build

* Resolved locally. T-11020's four infrastructure checks passed with actionlint v1.7.9 in private scratch. See DECISIONS.md for the digest and location. There is no remaining tool request. The current branch points to an older T-9675 commit. Compare e9bd51cf8c, the original reviewed 8d68a8abe8, the repair 842c12a88e and the reconciliation 3a5f4e88d9 before attributing the change. Keep this verifying while the actual merge and receipt disagree.
* The private health check found 14 warnings, including stale recordings, little free space and absent user-install links in the disposable home. The repository's real Git fsync setting already covers objects, references and index. Keep the sterile installation distinct from operator settings. No user change is required for the isolated checks.
* Technical work remains on the older merge identities, a current full suite and the pending checks. No account purchase is needed for the local fixes. Keep the scheduler paused until the requested repair is complete. A full-day unattended production measurement remains outstanding.

## December 17 UTC · Open after the latest local repairs

* For the historical discontinuity at ledger.jsonl line 857749, locate an independently retained digest from before the cut. Use `plugin/bin/fm verify-ledger --head <before>` with that exact digest and preserve the result. A newly generated value cannot validate the old history.
* The latest local Factory author record covers bac26508496b. Before any protected publication, have the owner in .github/CODEOWNERS review the final package and docs/factory-security.md, preserve the approval, and follow the clean-checkout tests below. No approval has been asserted on the owner's behalf.
* After the existing full-suite jobs finish, inspect the current verification records for T-14650, T-14651, T-14654, T-11209, T-14556, T-5284 and T-5321. Compare SHA, run_at and remaining checks. No fresh suite result can be inferred from the task labels. Review T-14596's existing local modifications before resolving its conflict. The task log identifies the affected line.
* Collect a complete 24-hour window after deployment with fixed concurrency, a matched task sample and complete pricing. Keep any Basalt or other model comparison isolated from production until both correctness and paid usage are measured. The latest snapshot and command are in REPORT.md.

## Earlier operational status

**The owner resumed work on December 16.** The live Claude lead and scheduler already exist. Keep the extra stopped leads suspended. The previous process manifest is historical. Never use it to resume a second scheduler.

* Local publication reached 9b6999c1cc. T-5684 settled. The verifier picked up the installed tool paths and entered the full suite on cb51a4dd35. Inspect the actual postmerge records for these and later changes. Do not count a pending check as complete. The historical ledger cut still needs independent evidence as described below.
* T-14595 has the concurrency fix in cbbb547601. Its final code needs independent review and a fresh accepted tip. Check a real cold start for Rust and browser routing. No account upgrade or additional purchase is required for these checks.
* A sustained live day, same-task comparisons of model quality and complete token pricing remain open. Collect one uninterrupted 24-hour report with explicit UTC bounds, `--steps --tests`, the live build and the loaded process image. Keep simulated workloads separate from real completions.

* Before acting on the 35-node batch cycle, compare the current preview from `python3 scripts/sampo_flow.py --batches --contracts --inbox` with ownership, worktrees and prior evidence in docs/LANE_REVIEW.md. Keep all 22 host verification steps and review the seven flagged cases first. Check the current counts before making any changes. The queue snapshot is not a release certificate.

## Historical suspension procedures · superseded

Do not restart the suspended sessions while the owner's hold applies. The repair checks and reports are available without resuming them. Run from the Sampo checkout.

1. Inspect the stopped process snapshot with `python3 scripts/sampo_paused.py` on the same Linux host with psutil. Inspect outstanding work using `python3 scripts/sampo_flow.py --steps`. Both commands are read-only by default.
2. The owner authorized RAM cleanup. The saved set now includes 160 terminated test and detached pilot processes. They cannot resume. See DECISIONS.md and the local repair-retired.json before recovery. After the hold ends, inspect the eight named pilot claims and their current task and branch tips. Invalidate interrupted proof, recheck each affected lane through its normal pilot and require fresh verification. Preserve all edits. Once resumption is authorized, confirm there is still only one runner and that the three worker briefs still belong to their recorded PIDs. Review any new activity from independent timers. On the original boot use `python3 scripts/sampo_paused.py --resume` only for the saved process set. This resumes only remaining suspended processes and can trigger expired timers. Confirm which runner image is actually executing before crediting the new changes. Never start another runner alongside the old one. After reboot use the normal Sampo-only run command from this checkout with the saved skip list and limits, after checking for running work. The suspended image may have to finish its old scan before consuming the new code.
3. Check the runner log for the new image and the published live count against the PID-checked workers. Inspect expired checks and rerun affected modules. Do not count a timeout, zero-test command or pending merge as verified. Obtain a full uninterrupted 24-hour sample with explicit UTC --start and --end bounds and --steps. Compare at equal task mix and budget.
4. The lead reported 89% weekly usage before suspension. No new paid capacity was requested. Full cost attribution needs per-session usage on calls that currently return null. Do not extrapolate the short deployment window to 500/day.

## Reboot reference only

The suspended runner's original invocation used run --parallel 8 --max 1000 with one --skip per ID below. Its width handoff later limited it to two. Preserve a maximum width of two initially on any future cold start. Confirm that the working directory resolves to foreman-4a056f and all previous workers are gone before considering a cold start. Never start this command on top of a paused runner.

T-13761 T-12696 T-12432 T-13649 T-13669 T-13653 T-13673 T-13806 T-13766 T-13772 T-12983 T-12934 T-11128 T-10276 T-12766 T-12444 T-13773 T-5384

## Pipeline validation

* The hold prevents a live A/B comparison, backend confirmation, backlog settlement and an unattended soak. After the hold, first validate a small Sampo-only canary with existing limits and no outgoing integrations. Verify that the headless model reads the launcher input, returns exact full paths from grouped lists, and handles a rejected plan. Confirm the new run_lane fields and session-linked usage before expanding.
* For the historical view use `python3 scripts/sampo_pipeline.py --start 2026-11-23T23:30:00Z --end 2026-12-14T23:30:00Z --escalations`. Use a new window for the canary. Check the authenticated backend separately before interpreting model names. There is no measured matched frontier baseline or evidence for 500 verified tasks/day yet.
* Preserve the three paused worker lanes. Reconcile T-14437, T-14438 and T-14439 together because their landing and quarantine requests overlap. Confirm T-12809 and T-14481 against real return state. T-13949 includes older unrelated work beyond the paid-review failure, escalation reporting and temporary-name normalization addressed here. Do not bulk-credit any of them from these tests.

## Additional checks before releasing the hold

* The snapshot at 01:18 UTC on December 15 had 393 stopped and one exited. The independent T-14357 pilot reached an acceptance check. Its last observed project event was stage_timed at 01:09:43 UTC. No task_done appeared in the project ledger between 23:55 and the follow-up pause. The launcher scan covers recognized commands in this checkout and its top-level Sampo lanes. It does not control future timers or inspect arbitrary shell scripts.
* Run python3 scripts/sampo_paused.py before a permitted resume. A nonzero result with active_launchers means an independent launcher needs reconciliation first. Check lane T-14357 and runner PID 4060376 with ps and the Sampo ledger. Recheck the active worker records for T-14439, T-14399 and T-14438. Review timers and any expired test before trusting a return. Suspended processes retain memory and locks. Continuing them may immediately consume resources or trigger old timers.
* Use an existing authorized model and fixed budget for the later trial. Establish backend identity and separate cache reads before comparing prices. The eight historical cases exercise preselected regressions. Add unseen cases for any shipping decision. Treat missing session usage, custom account transcript stores, and envelopes with no reported dollars as unknown.

## Verification follow-up, December 15 UTC

The pre-cleanup same-boot check returned 395 suspended and one gone including two display helpers. After cleanup it found 235 suspended, 18 exited and 143 gone. Use `python3 scripts/sampo_paused.py --memory` to measure only their retained private memory. The measured count excludes inaccessible processes. A gone process cannot be resumed. Keep the hold in place. No automatic restart has been arranged.

1. After release, check one Sampo-only Smith change with a known failing criterion and its repair. Read the task evidence and compare its task, criterion and Git tree. Check smith_evidence in `python3 scripts/sampo_pipeline.py --start START --end END` using ISO UTC timestamps for the canary. Investigate any lock_denied or missing_receipt_blocks before widening. The check should fail first and pass only on the repaired tree.
2. On a dedicated Sampo checkout with adequate temporary space and idle test slots, run a clean full suite using `python3 plugin/tests/run.py -j 2` with a new private cache. Inspect failed and unstarted jobs separately. The selected clean checkout results do not settle all 112 historical failing classes or the inherited post-merge records. Do not overwrite the live queue from a test checkout.
3. Collect `python3 scripts/sampo_flow.py --tests --steps --trees --start START --end END` against the deployed Sampo checkout during the comparison day. Save snapshots before rotation and use non-overlapping intervals. Check the earliest retained row and measured wait and result counts. Repeat with matched work at each viable width. Confirm fresh verified deliveries, falling backlog and real usage cost before scaling. The 500/day target, model comparison and unattended live soak remain open.

## Integration checks after the hold

1. Before lifting the hold, inspect the same-boot snapshot with `python3 scripts/sampo_paused.py`. Confirm `git branch --show-current` says foreman/build, `git merge-base --is-ancestor main foreman/build` succeeds and state/projects/foreman-4a056f/run.integration-branch names foreman/build. The marker applies to Sampo alone.
2. Inspect `python3 scripts/sampo_flow.py --trees --steps --tests`. The historical window uses `--start 2026-12-13T23:30:00Z --end 2026-12-14T23:30:00Z`. In landing_now, a pending postmerge record needs the regular verifier to run. For no_matching_merge, inspect the task's own lane, first-parent merge and reflog before deciding if it ever landed. Keep all unmatched tasks open. Do not create synthetic proof rows.
3. Once the hold ends, check one fresh Sampo delivery through the normal train and the postmerge verifier. Verify its own task, tip, green record, full pass covering that merge and current criterion results. A successful task_verifying event still needs a land. Recheck the 13 waiting records and reconcile the 12 unmatched tips separately. Earlier pending commit marks on open tasks are historical evidence only.
4. A private test filesystem needs adequate space and inodes. Check `df -h . /tmp /run/user/1000` and `df -i . /tmp /run/user/1000` first. The host /tmp was at 98% inode use. Do not delete unrelated files. Use a private test path with more than 5 GB available throughout the release checks. The full suite and live cost/quality trial remain outstanding.

## Postmerge evidence still needed

* Keep the existing pause in place until the rest of the work is complete. The isolated full run at 3b1155af41 predates later changes, including a repair to test_parallel.Parallel. It cannot serve as a passing proof for the current tree. Use `python3 plugin/tests/run.py --estimate` in the owning checkout to inspect the expected scale. On the final approved restart, use the standard Sampo postmerge path on foreman/build, with both configured strict project settings and no cache override. Verify that the new whole pass records the correct SHA, tree, command, environment and complete flag. Never copy a fixture result into production.
* Compare `python3 scripts/sampo_flow.py --trees --tests --steps` before and after the pass. A third failed probe appears under probe_holds. Read the matching postmerge_probe_stalled event, correct the reported blocker in a new tested revision, and confirm the runner considers that revision. Never mark a pending task green by editing its JSON. Check 873 prior invalidations and the 25 held markers individually before any delivery claim.


## Pricing and local model follow-up

1. A model address no longer proves a planner call is free. Leave SAMPO_UNMETERED_MODEL_URL unset unless an operator verifies that the exact local URL, including its port and path, can never forward calls to a billed service. Only then set the variable to that same ANTHROPIC_BASE_URL in the Sampo process environment. Never include credentials. Unset it to restore budget checks.
2. Local inference was available for the bounded experiment in docs/LOCAL_EVAL.md. The temporary service is off. Four small exercises do not qualify a production route. Obtain representative held-out Sampo patches and an authorized strong-model control before changing defaults. The new child flag was verified in a process fixture. Actual Claude behavior and the effective context limit still need a post-hold canary.
3. The earlier full run uses an isolated user namespace in which system tools do not appear to belong to root. Validate test_fast_equiv.Installer in an ordinary disposable clone with host file ownership. Keep installer validation intact. At the hold boundary record the pinned full-run revision and its actual outcome, then test the final checkout separately.

* To isolate the remaining long-brief delay after the hold, record checkout, verification, lock wait and brief generation times on one Sampo task with a live budget. Compare against the expired-budget fixture in docs/BASELINE.md. Do not apply its speedup to active verification.

## Latest offline checks, December 15 UTC

* T-14545 still refers to the original operator log. Use the [hand-merge check](docs/POSTMERGE_1729.md) to repeat the full selection in an idle private checkout, and collect a fresh release proof for the final SHA. Capture first-parent merges, pending changelog files and active close locks if the stale audit recurs. Preserve both failed records and successful reruns. The selected tests do not authorize a live close.
* The 24 repair pairs in scripts/sampo_quality.py are known examples. For a price comparison use new tasks and a fixed inference ceiling. In the isolated trial copy only, assign the roles described in [LOCAL_EVAL.md](docs/LOCAL_EVAL.md). Verify model identity and the absence of unrequested fallback through spend records. Compare correctness, context fit, attempts and cost, including refusals. Leave production settings unchanged until the comparison passes.

## Historical replay at 9b72e18d7f · December 15 UTC

1. The [76 historical methods](docs/HISTORICAL_REPLAY.md) passed in two isolated runs. With user namespace remapping, five installer cases still see a different compiler owner. Keep the ordinary file ownership of system tools visible for a release check. Follow the report's split reproduction. Never grant extra trust to the compiler to make a test pass.
2. Confirm a clean whole-suite result at the deployed revision before retiring old verification records. The 82-test browser and CI comparison ran locally. No remote CI job or branch protection change was requested. Recheck cold Stop latency at idle and under typical load with the original 150 ms two-window budget.
3. Use the [37-proposal table](docs/LANE_REVIEW.md) to compare affected paths and suspended work before integrating each change. Preserve identical and overlapping tips until their acceptance evidence has been reconciled. The queue, inbox, live backend trial and full-day metrics remain open under the maintenance hold.

## December 15 · Whole-suite follow-up

The [ten failing classes](docs/BASELINE.md#december-15--recovery-of-the-ten-failing-classes) have targeted evidence on a later revision. Retain the original deadline and failure records. Match the deployed commit and environment on a fresh, isolated, uncached run, including original ownership of system tools. Compare the selected methods with discovery and require zero failed, timed-out or unstarted jobs before using that run as release proof. Do not settle live tasks from these replays.

The separate be37a812bf resume ended after 17,640 tests. See [the comparison](docs/BASELINE.md#december-15--results-of-the-resumed-run-and-inbox-review). At the 65430ef21c checkpoint ten classes still lacked a passing rerun. Recheck the installed interpreter and runtime with real system ownership, the existing policy and inventory checks, worker close with read-only project storage and the signed review record. Preserve the original refusal if review or coverage is missing. The shared inbox remains held, including 52 priority requests without a direct recovery reference.

At 9937ae49a2, five classes from the resumed run still need review. They cover private output inventory, the factory review record and three tool-policy expectations. Keep the review record unchanged until the corresponding work has had its required review. The separate ownership and budget checks and isolated worker close now have focused reruns. Verify each result against the next complete build. T-14316 has [test evidence](docs/LANE_REVIEW.md#stall-report-and-t-14316) for the original lane and the integrated feature. Reconcile it with T-5015 when reviewing the held inbox.

## December 15 · Cold run and held batches

For the 68d0c1bbfb run, reproduce the remaining classes on the candidate installation with original system ownership and the installed search tool. Check test_speed_promises.Live under idle and competing load. Keep the 150 ms Stop limit. Retain test_guard.FrictionFalseBlocks, test_guard_hardening.LandlockBounds, test_tool_taint.ToolTaint and test_guard_diff.GuardAgainstBash with the existing policy. For test_factory_security.ShippedReviewRecord, obtain the required independent review of the exact current tree, validate the existing review procedure and rerun the class. Preserve the stale refusal until then. Run the whole suite against the same candidate before claiming a release pass.

Run python3 scripts/sampo_flow.py --batches --inbox from the Sampo checkout. Reconcile current owners, worktrees, evidence and uncommitted changes for T-6730, T-6771, T-6776, T-6778, T-6779 and T-6792 before considering a split. Review T-5278 and T-5279 as one implementation and preserve the final check for every host including T-6787. Recompute the graph after each proposed change in a disposable copy, require zero remaining cycles and verify each member and host separately. The current preview leaves the live queue untouched.

At 00537d722a the competing run of 110 checks passed in 91.1 s with both jobs enabled, including test_speed_promises.Live. The previous competing selection at 0877e0e91f recorded 172.3 and 151.3 ms for Stop. Count this as a passing targeted rerun with variability. Repeat under load in the complete build. Of the 27 classes from the cold run, 22 have targeted passing evidence. The four policy or environment checks and the independent review above are still outstanding.

## December 15 · Historical model scores and batch review

Before selecting an intake model require fresh results labeled untagged-v1 from both the candidate and its baselines. Run the existing exam on allowed data only. The present evaluation is restricted to Sampo. No evaluation on other projects, training, paid calls or promotion was performed. The earlier results are retained for historical inspection.

For the batch split preview, [the worktree review](docs/LANE_REVIEW.md#december-15--prior-work-in-the-cycle) found a missing audit and requested changes. Resolve those before changing the two affected hosts. Check whether the two old builder records correspond to any real worker or handoff at release time. Preserve both sets of unmerged work until reviewed.

## CPU intake evaluation

T-4109 has two measured intake heads. For a future adoption decision use separately authorized, independent project data, record an unseen comparison against the incumbent including Jeff and run the existing leave-one-project-out gate with an eligible runtime adapter. This maintenance pass is restricted to Sampo. The read-only CPU comparison cannot activate a route. Placement, lead triage, close risk, routing and next-request prediction have different outcome labels and remain outside this experiment.

## Scheduled work

The hourly and overnight Sampo timers were enabled but inactive with no scheduled wakeup. Both stopped on December 12, before this maintenance hold. The last job result alone can look successful. Inspect `python3 scripts/sampo_paused.py --services` before releasing the hold. Leave the timers and the stopped Jeff service inactive during maintenance.

After the hold, review their saved unit commands, the project scope, current budget and any separate intentional stop. For this Sampo checkout only, restore approved services with `systemctl --user start sampo-jeff.service` and `systemctl --user start foreman-tick-foreman-4a056f.timer foreman-night-foreman-4a056f.timer` when appropriate. Check the next firing times and the first run's recorded result. Do not backfill missed work blindly. If ranking is paused after repeated errors, review the cause in rerank.json and the available scorer. Once remedied, use `sampo night --resume-ranking` to allow the next due pass.

## First idea screening after maintenance

The wording fix can make 2,270 previous write rejects eligible for re-evaluation. After the maintenance hold, inspect `sampo moons funnel --status` in Sampo before and after a bounded local-only pass. Use `sampo moons funnel --max-calls 3 --local-only` for the first pass. The call limit covers judge calls. Readmission itself can append verdicts across the store. For a fill, also set --hours and check the events for stops, yield and lost batches. No such live pass ran during maintenance.

## December 15 · Accounting limitations

After the hold, reconcile pending builder-spend receipts against their own terminal launch records during recovery. Missing exits, mismatched launches and results past the 8 MiB read bound require manual comparison against original usage before assigning a price. The receipt only charges at collection. Paid idea reservations cover that group of callers. Other features can still overlap and actual costs can differ from estimates. Compare a known local and a paid session to provider usage before treating historical router prices as bills. Do not authorize a paid sample solely for this check.

## Local repair rollout and accounting coverage

Production remains held. The automatic search requires small mode, an unpriced loopback chat endpoint and spare capacity. No model profile was changed. Check search events for auto_repair, candidate, pick and replan on a Sampo-only trial. Compare verified outcomes, tokens and elapsed time with search disabled on the same tasks. Use the same host and avoid competing with a game. Parallel searches across two pools remain untested.

The daily reservation is shared by evaluation sessions, Moons model generation and review of declined findings that use the reservation APIs. Check-only launch paths still need individual coverage. Preserve the historical ledger, including its unpriced rows. Reconcile those from matching session records before claiming a complete cost per delivery. Never infer a missing amount from the model name alone.

## Historic Sampo receipt for December 13, 2026

The existing Sampo ledger contains a 12-byte record at ledger.jsonl line 857749 near 18:38:05 UTC. Its remaining two hash characters agree with the beginning of the previous record's hash, but cannot authenticate it. Later records acknowledge the fragment. No additional acknowledgment was made.

1. Keep the exit 3 warning unless an independently retained receipt identifies the ledger head immediately after line 857748, before the interruption. A trusted backup from that instant or an independent append log containing that exact head could supply it. An earlier or later head cannot resolve this link.
2. With that independently verified 16-character hash, run sampo verify-ledger --head HASH --json in the Sampo checkout. Confirm the anchor is found, no broken or unproven entry remains, and the reported damaged rows are accounted for.
3. Never copy a value out of the current warning as its own proof. Without the independent source, keep the recorded uncertainty. No hand-edit, history rewrite or repeat acceptance is needed.

## December 16 UTC · Local factory review completed

The local author record now matches the reviewed factory source 2d8120ee59d3. A separate Astra reviewer covered the 11-file delta since 502b1c114d and checked the corrections. Protected-branch approval from the designated code owner is still outstanding. No approval was requested externally.

1. Before a protected merge, obtain review of the final factory package and docs/factory-security.md from the owner named in .github/CODEOWNERS. Retain that approval with the merge. A later source change requires a fresh review and code ID.
2. In a fresh checkout of the reviewed revision with the real integration base available, run `python3 -B plugin/tests/run.py -j 2 test_factory_security test_factory_serve test_factory_providers test_factory_machines`. Validate the source and record against that base. Do not infer runtime eligibility from a test copy that excludes generated bytecode.
3. Preserve loopback-only serving. Before using a provider volume after migration, confirm the service owns the dedicated key directory and managed files, file permissions remain 0600 and the volume supports hard links. Resolve any inconsistent database and file state from the trusted backup. No live configuration or provider was changed in this review.

## December 16 UTC · Current verification boundary

Keep the hold. On this host check `systemctl --user show sampo-flow-full523 --property=ActiveState,Result,ExecMainStatus`. Use the repair worktree's .fm-scratch/full523.path to locate the isolated result and status. This suite tests 4f3d65d0bb. Preserve failure output and rerun any failures individually before a clean run at the final revision in the same isolated environment. A passed selection or an older suite cannot close pending work.

Before live testing, ensure all readers of task metadata load the updated code. Do not mix a stale in-memory reader with newly written command arrays. Check a disposable brief containing a quoted comma, verify an empty match stays inconclusive after reload and confirm the new metadata cache rebuilds. Inspect the 27 remaining unbalanced legacy plan entries against their original plans before relying on them. Reissue ambiguous checks from the source acceptance criteria.

For a model routing decision, freeze a disjoint set of complete Sampo tasks without supplied edit locations and measure total tokens, elapsed time, failed attempts, review results and full verification on the same tasks. The 9B gate improvement on four guided examples alone cannot establish production savings. No additional paid account is required for the offline replay.

## December 16 UTC · Checks for a future live canary

Freshly installed code deliberately misses older environment hashes. Budget for one cold verification cycle. Compare a warm same-home repeat against a change of home or configuration root. Confirm a known failing assertion runs after the change. Inspect earlier test and release receipts separately from fresh results. Retain the current strict proof setting.

On the first authorized Sampo-only canary, compare new repeat FIXes, repeat_deferred events, queue age, first-check latency and actual verified closes over the same UTC interval. Verify deferred concerns drain on quiet ticks. A broken trigger-table or ledger read still uses the prior permissive behavior, so verify the budget source before relying on the limit. Keep the earlier hold until the requested readiness conditions are met.

## December 16 UTC · Full proof boundary and local checks

The private T-11985 replay flagged unavailable actionlint and shellcheck for workflow and shell validation. Supply the approved tools on the test runner's PATH and repeat the relevant checks if those files are in the rollout. This is independent of the named Python failures. No external tool was installed. The protected instruction restore workflow, old lane approval records and the operator's model choices remain unchanged. No claim of daily delivery or of model parity follows from the offline trials.

## December 16 UTC · Reproduction still needed

A combined run on 5b31cc91af failed one of 207 tests. test_lanepilot.VerdictCache.test_verdict_key_context_an_all_cache_hit_ok_review_passes_accept reached a forbidden fix stub on its second acceptance. Four isolated reruns per side on 1e7252a12c and 5b31cc91af and the next 236-test combined run on 9f111277ce passed. In a disposable Sampo clone, rerun that class alongside the lane and pilot recovery checks with two slots. Save the per-acceptance review key, invalidation reason and execution order if it returns. A pass in isolation does not resolve the intermittent failure.

## December 16 UTC · Scope, replay and historical evidence

* The production T-11985 scope remains unchanged. Inspect `git show 3b8b6b25f6 -- plugin/tests/test_scheduler_flow.py` against the three original paths before any live close. If this regression belongs to the delivery, add the verified file to the Sampo brief through task set and rerun task finish with every required audit and check. Otherwise keep it a separate repair and establish the intended delivery range. The private replay added the file in scratch only.
* The earlier UI runner exit 127 was an isolation setup issue. The local binary works under the test-only mount with an empty home. There is no requirement to start the live assistant to run these tests.
* Six rows were already truncated in the sampled ledger. The existing T-14272 chain check addresses torn appends. Preserve the original evidence and inspect `sampo verify-ledger` against a backed-up Sampo-only copy before accepting any damage. No history or acknowledgment was rewritten.
* The old full run still has 14 failed classes. The focused repairs and environment-specific checks are separate. Run the entire cold suite on a stable final revision, with correct root ownership, UI test binary and the ordinary local tools, before declaring a clean global pass.

## December 16 UTC · Remaining delivery evidence

* The private T-11985 replay now completes. The live brief still has its earlier scope. Reconcile the test added by 3b8b6b25f6 with the accepted delivery, then repeat the real no-waiver close on the accepted revision. Reuse no private receipt in production.
* The two live sessions are held at the user's request. A running-day throughput, retry and model cost comparison requires a separate live measurement window. Run scripts/sampo_paused.py --memory from the paused checkout to verify the hold. After the hold ends, start with a Sampo-only canary and use scripts/sampo_flow.py with its --start, --end and --steps options for each 24-hour measurement. Do not count copies or fixture deliveries.
* The 14 previously failing classes have focused retests. The next full cold run requires a disposable checkout with original system ownership, a private writable home and temp area, nested sandbox support and access to child /proc entries. Run python3 plugin/tests/run.py -j 2, retain every skipped or incomplete class and check the final tree ID. A per-class retest does not replace this receipt.
* The T-14437 historic automatic rollback request and the missing T-8244 standing checks remain open. A confirmed inherited failure produces a follow-up with the culprit if known. An aged record alone cannot safely authorize an automatic change to the earlier delivery.

## December 16 UTC · Remaining work after the retained-branch pass

* Recover the actual missing module or identify the intended replacement for each of the 361 requests on 54 task IDs. Compare selectors against the accepted revision in an isolated Sampo checkout. Recheck each remaining criterion and deadline before normal close. A similarly named module provides no proof.
* The historic T-6821 lead grace period, T-7069, T-7232, T-7587 and T-7766 are still open. Keep verification for the current admission, lane, library trust and permission rules when reconciling their old implementations. Legacy missing control records require independent evidence. Never reconstruct an unrecorded promotion from a matching SHA alone.
* Model quality and cost still need comparable held-out tasks. After the hold, run scripts/sampo_local_eval.py and scripts/sampo_lead_eval.py with the existing isolated fixtures, then pair local and comparison runs on identical Sampo briefs. Keep machine headroom, same-tree proof and per-task spend with each result. No extra account was used in this pass.

## December 16 UTC · Remaining after a4a87695e6

* The user hold remains in force. Do not thaw Claude or the production runner as part of verification. Inventory the 235 paused entries with scripts/sampo_paused.py --memory from the original checkout before any later authorized release. The user’s hold prevents production before/after claims, a live nightly run, and actual release of claims still held by workers.
* For genuine model comparisons, retain the local switch setting until intentionally enabled. Register a Sampo-only holdout and grade the same IDs on both profiles against an existing reference. The installed Qwen3.5 4B and 9B weights report Q4_K_M. To run additional quantization, supply a compatible local F16 or BF16 source and enough disk space, then use the smallest eligible source first. The commands in docs/SMALLER.md never fetch weights. T-2971 still needs trained actor evidence.
* Verification discovery still has 319 missing-module checks across 47 task IDs, 137 other unresolved named checks and 421 unsupported requests. The 1,107 IDs without acceptance rows require triage, including planned-batch ownership. Re-run scripts/sampo_queue_checks.py on a read-only copy before crediting evidence. No supported selection alone warrants a close.
* T-13178 still needs prospective matched dispatch observations. Historical tokens are unavailable. T-4192 uses serial prefix data only. Parallel attempts need isolated ownership, cancellation, proof and an atomic winner. T-13601 and T-13602 still need a real opt-in replay, including the 300-call and 80% thresholds. T-12888 needs a real terminal and focus comparison. T-5320 lacks the remote health and repair primitives of T-5313 and T-5319.
* The cold suite pinned to 2c0028479d started at 06:59 UTC on December 16. It had finished 306 of 5,048 classes at 07:46 UTC. Retain its final log and retest any ownership-sensitive failure with the native isolation harness. It cannot certify later changes. The independent 702-test run is pinned to a4a87695e6. No original worktree or unmerged branch was removed.

## December 16 UTC · Remaining acceptance and resource evidence

* The older queue and inbox now have 261 missing-module requests on 42 IDs, 137 other unresolved named requests and 421 unsupported commands. In all 3,641 open briefs, 637 missing-module checks on 267 IDs are part of the 1,380 unresolved named requests. No task was edited to erase a missing test. Use the read-only diagnostic in docs/SAMPO_MAP.md. Preserve the actual criteria, especially time-limited handoffs such as T-6624. Test availability alone cannot prove past activity.
* The 557 retained refs still need individual history and behavior checks. Keep live worktrees and their uncommitted state. No permission to work on managed projects follows from Sampo's queue.
* The local 4B and 9B trial now measures plan-review accuracy. It has no frontier grade or verified whole-repair comparison. To obtain those, use matched Sampo-only held-out IDs and supplied graded reference outcomes, then compare verified edits, cost and latency. The pressure cut at 7,820 MiB available rules out assuming that two GPU-resident models can serve indefinitely.
* The cold run on 2c0028479d reached 1,667 of 5,048 classes at 08:59 UTC. Retain it through completion and retest any failures under the matching isolation mode. The changed code passed its own 1,438-test run.
* The live cohort and real queue reconciliation remain unavailable under the hold. Retain suspended claims through the final review. No restart was requested mid-repair. Before resuming, verify the owners, revisions, installed code and pending proofs for each paused lane, check scripts/sampo_paused.py --memory and keep the first canary confined to Sampo.

## December 16 UTC · Outstanding evidence after 5b78538982

* A real 500-task day has not been demonstrated. Keep the maintenance hold while recovery continues. Once the work and hold are finished, compare the held PID manifest against current process identities with `python3 scripts/sampo_paused.py --memory`. Follow the staged resume procedure already recorded here. Verify the first resumed worker uses the intended build and reconcile its claims before adding capacity. Record a full day of distinct closes, proof and spend at each viable width.
* No remote rollout or real reboot was attempted. T-3926 still lacks an observed shutdown-time bound with live services. On a dedicated test host with disposable state, run `sampo safe` in a terminal, record elapsed time, cancel once with `sampo safe off`, then repeat with a planned reboot and confirm only that project's notice appears. A service stop can exceed the snapshot budget. No operator action is needed during the current hold.
* The Board adapter has no connected web route. Check per-viewer access before returning a drawing, even on a cache hit. The original reboot branch contains additional evaluation and rule edits that require review. 545 original refs remain outside the repair history. Of 1,499 queue and inbox IDs, 1,107 lack acceptance rows and 345 named requests remain unresolved. Do not turn expired conversational instructions into passing tests.

## December 16 UTC · Evidence and access after f3d477f4e5

* The modern Board now has authorization checks, renderers and a browser client. The older note about a disconnected adapter describes an earlier revision. The 0.014-core idle result is fixture-specific. A second live day and a sustained 500/day result still require the controlled resume already described. Do not start the held sessions in the middle of recovery.
* The current 40 week-old blocks include CLI integration work, missing platforms or paid evaluations, explicit holds, a separate project's publication, parents waiting for children, and failed proof steps. For T-0335 through T-0337 and T-1366 use a dedicated fixture with authorized CLI logins and sanitized event samples. For T-1666 use a Windows runner. For T-1620 and T-1629 use only authorized recorded evaluation results. Do not purchase access. T-0352 remains outside Sampo. No permission to publish or dispatch was inferred. Before changing status re-read each current reason, its lease and dependencies. Operator-held requests stay held.
* The snapshot still has 1,107 queue and inbox entries with no acceptance rows, 293 unresolved named checks and 420 unsupported positions. Obtain specific current evidence before any close. A passing week-old threshold test cannot dispose of historical tasks. 528 original refs remain unmerged, including 218 with checkouts. Recheck all aliases and their worktrees before accepting any retained tip.

## December 16 UTC · Evidence after e4e0d625f5

The queue and inbox still have 243 unresolved positions and 420 unsupported positions. 1,107 entries lack acceptance rows. Obtain the specific missing proof for each task, preserve operator holds and rerun affected checks at the final revision. 519 original refs remain outside the reviewed branch. Avoid edits to the 218 occupied checkouts. For a measured express result, capture an accepted priority item and its train metadata on the controlled Sampo-only canary, then run sampo measure express-to-live and sampo measure express-behind --max 0 --window 7. No priority metadata was present in the last seven days.

## December 16 UTC · Outstanding verification after the combined runs

* In the latest snapshot 149 queue and inbox check positions are unresolved, 420 are unsupported by the safe runner and 1,107 tasks lack acceptance rows. Resolve owners and substantive criteria at the original task, then use scripts/sampo_queue_checks.py with the Sampo snapshot, --scope open, repeated --task IDs and --require-all in a disposable checkout. Check the exact revision, each deadline and each manual criterion before updating state. No suspended claim has been taken over.
* 513 original branch refs remain outside, including 218 occupied ones. Review full ranges, live owners and retained edits. Inspect the working tree before any recovery. No force update or disposal is needed.
* The production canary still requires the maintenance work to finish and the hold to end. Reconcile the boot manifest, live identities, claims, project scope and limits first. Follow the staged measurement procedure in docs/ROADMAP.md. Verify the actual desktop SVG component with a local test pane after the hold, including missing-SVG fallback. The host was deliberately kept offline.
* The paired benchmark cases use fixture results. For observed quality per dollar, use matched eligible local arms with identical task IDs and acceptance checks. Obtain explicit authorization before any new paid comparison. Do not install or rewrite operator settings for the daily model preference task. Seven historical path changes and three deliberate compatibility paths remain separately tracked.

## December 16 UTC · Open evidence after f8acca1d7d

* The Sampo-only snapshot has 90 unresolved and 420 unsupported queue or inbox positions. 1,107 briefs in that cohort have no acceptance rows. Recover original scopes and owners and run each actual gate on the accepted tree before closure. Keep all held work and external projects separate. 513 original branch refs still require reconciliation.
* T-4313 needs the five original paired model runs with their exact task and model identities, usage and independent grades. At an eligible local measurement window, collect those runs, check for provider fallback and compare within each model. Do not enable triage or duplication decisions from training-majority scores. T-3888 still needs independent tier and route evidence.
* T-5265 and T-5266 currently have an offline preview only. Once maintenance ends, compare the installed schedule to the preview for the intended user. Keep partial or nonmatching units for manual review before any installation. The real Claude host and its SVG rendering also require a later supervised pass. T-8379 still uses a lock and pilot signal for an attached lane. T-8386 leaves the current tool restrictions in place.
* Do not rely on CLI output redaction to clean historical files. No old log, personal definition or saved shell result was rewritten. If a panel or automation now rejects an existing credential or email value, replace that value at its configuration source with a supported environment reference or remove the sensitive literal before re-enabling it.

## December 16 UTC · Remaining evidence after 9b01d18225

* At 41558ee40a there are 56 unresolved queue or inbox positions and 420 unsupported ones. For the 1,107 briefs without acceptance rows, recover the original scope, acceptance and ownership before assignment. Verify each actual command and exact revision. Keep the 506 outstanding original refs separate from completion counts.
* The 229-check T-13599 fixture exceeded its five-minute target by 72.8 seconds. The full_check cases have moved to test_land_merged. Use those checks to inspect the behavior and recover the original selection separately. A 1,039-method hook and inventory diagnostic on 5742830022 was launched separately. It excludes 1,805 lane checks covered at e3701fc311. The combined coverage across revisions cannot certify the entire current tree.
* Keep the live systems held during unfinished work. Once eligible, measure two complete 14-day windows with attributable sessions and independent closes using sampo solving --replay. Collect model, route, wall time, turns, usage and independent grades. Legacy bool-only suggestions cannot establish file overlap. Missing usage and truncated path lists stay unknown. No synthetic or historical throughput figure proves 500 per day.
* PostgreSQL syntax, missing-schema examples, dynamic recipe targets and external connector behavior need their actual supported offline fixtures or a separately approved sandbox. No live connector call was made. A busy spool may still lose a row on interruption after claim, or miss a drop count when metadata cannot be acquired within 10 ms. Preserve any displaced card or lane content before manual recovery.

## December 16 UTC · Checkpoint c865bf0f37

* The timed verification gap above is resolved in disposable checkouts. A 1,039-method diagnostic also completed. Neither constitutes a current full-suite pass. Keep the runner and Claude held. No additional credentials are needed to inspect the remaining local evidence.
* At the candidate, inspect the 40 unresolved positions and 420 unsupported ones separately. There are 231 fully named briefs among 1,499 queue and inbox records. Recover original intent for empty records and require ownership before scheduling. A named selector alone does not authorize a close. The 501 original refs outside this checkpoint include 218 occupied worktrees.
* T-10555/6 provide local readiness and count-only digests. No external fanout, autonomous approval or absence-based response was enabled. T-10557's old matcher lacks an exact authorization identity. T-8386 suppresses false reviews when a tool is missing, without widening grants. T-4312 preserves mandatory read bookkeeping. T-5570 keeps coverage ahead of warm execution. The historical bypasses, unbounded worker overrides and broad rollback of the current skill router stay out.
* If a pilot has a pending cost record, compare its task, round and reservation identifier with the corresponding pilot_fix record and original usage receipt. Preserve the record when usage is unknown. Repair storage before retrying. Never infer a zero from a missing write. The tool budget cannot guarantee an account-wide cap or combine separate resumed sessions.
* To obtain live after-measurements, first finish the maintenance gate. Use a Sampo-only checkout with no external delivery enabled. Recheck held process identities and memory, collect the matched model and planner trials, then the full-day width trials described in docs/ROADMAP.md. Do not touch managed project queues to increase the count.

## December 16 UTC · Through af9509c1a5

* In the fixed queue and inbox snapshot, 28 unresolved named test positions remain across 12 briefs. Of those positions, 21 point at missing modules. The 420 unsupported positions include 134 starting with grep but only 34 distinct strings. Review the actual check and its scope before choosing a safe equivalent. Do not replay arbitrary text, requests for expired sessions or old approvals. Another 1,107 records lack criteria.
* The 495 original references outside the branch point at 487 distinct tips. 217 tips have an occupied checkout, including one with extra names. The other 270 tips have 276 names. Preserve occupied work and saved drafts. Use the first-parent change and all merge parents for conflict review. For example, ddf8a298fe retains conflict markers in the close path. Three current tests pass for trailer readback, a later plain commit and superseding trailers.
* The maintenance hold remains in place. After the local queue and branch review, take an identity and memory reading with scripts/sampo_paused.py --memory. Before using models, verify available local service and VRAM, select Sampo-only inputs, disable external delivery and record primary and fallback costs separately. A live model comparison and a full production day are still outstanding.

## December 16 UTC · Evidence still required through f888f740cf

* 25 named test positions remain unresolved, 18 in missing modules. Another 420 positions require a different verification path. 1,107 of the 1,499 combined records have no acceptance rows. Preserve their requests and recover scope and ownership. The standalone objective is under 40 with no missing decisions. Current project-wide counts are 1,864 standalone, all awaiting a decision. No draft was promoted to close the gap.
* For a proposed existing-work match, compare the actual implementation and tests against each requested result. Record the citation and have a second reader check it. Apply only the reviewed task, beginning with a dry run. Reread the request and evidence if either changed. The ledger mark alone cannot count as a verified production task. Verify remaining campaign work separately. T-3227's live volume, T-3311's blinded 20-brief trial and T-5741's unscripted sequence quality are unknown. Paid judging and external runs were not authorized.
* Live pauses, managed-project exclusions, expired windows and service permissions remain in force. No background job was placed outside the user's resource limits. Large-task merges with uncertain staged changes still need review. 488 original refs remain. For safe comparison use committed objects and the current build without switching occupied worktrees. Confirm the source branch, outstanding edits, review and fresh proof before each landing.
* For the eventual Sampo-only trial, measure matching baseline tasks with the selected model alone, with Sampo, and with the reference model, using the same hidden tests and cost accounting. Run local loopback candidates one width at a time on an idle machine and record GPU memory, host pressure and throughput. Disqualify a width with stalls, lost evidence or interactive slowdown. No new provider subscription or remote access is needed for local tests.

## December 16 UTC · Remaining proof through 72f1a4f599

* Of 1,499 queue and inbox records, 16 test positions lack a matching selector. T-6624 accounts for eight historic instructions. Do not infer renewed permission or invent eight passing tests. T-13991 accounts for three sandbox cases, T-13192 for two MCP writes, T-6682 for one pre-focus command, T-10557 for one approval rule and T-6794 for one remote-repair path. Verify exact ownership, access and existing approval semantics in an isolated fixture before introducing any new write ability. No remote repairs or access changes were made.
* The new T-9276 checks cover active local review deadlines. The historical standalone scan command is absent. T-8386 keeps existing reader permissions and reports incomplete searches. T-8403 reports shared CPU quotas without relaunching jobs outside them. T-6721 measures follow-ups on reviewed tasks only. The earlier skip-review request conflicts with T-10461. Preserve substantive review. Passing the associated methods does not prove the other requested behaviors.
* T-6609 still needs actual bundled card coverage, local rendering, overlap and comparison evidence. Use the explicit local card check in a Sampo-only fixture when the hold ends. Check the existing attempt budget, verify both themes and audit the results before allowing any deferred work. No provider or paid account was used.
* The remaining 485 original branch names and their dispositions are in docs/LANE_REVIEW.md. For a future live measurement, inspect held process identity and available RAM, check the local model service and GPU residency, isolate Sampo from managed projects, then run the matched tasks and width trials from docs/ROADMAP.md. No restart or production queue mutation occurred during this batch.

## December 16 UTC · Claude handoff at f5a3a30873

Read [HANDOFF.md](HANDOFF.md) first. Preserve the pause. The live queue still has 1,499 Sampo requests including 818 inbox entries. The localized test results and the 500 fixture repairs do not settle them. No paid capacity or hardware change is necessary to continue the isolated reviews. A live 24-hour sample and confirmation of the running image require lifting the pause. Use the recovery sequence at the top of this file only then.

The short trial at 7da5e1233f remains unexplained. On another isolated run, keep event types, task IDs, launch counts, session exit codes and blocked reasons on mismatch before the fixture cleans up. Compare the missing ID with dispatch, refusal, lock, stop and unmatched launch events. Keep a short run red. Verify at width two before any production increase. Keep the T-14365 historical 13 lanes for individual review, T-7532 cross-process failure persistence separate, and T-14445 escape handling open until its interaction contract is clear. The user-facing wait names are in place.
