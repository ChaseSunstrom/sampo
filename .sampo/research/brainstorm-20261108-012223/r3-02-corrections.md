# Brainstorm — lens: corrections

- **Mint standing rules only from typed words** — SECURITY — value 5 — effort M — risk low — category: steer provenance
  Why: Steers become standing rules plus an automatic check, and the harness says `<pasted_content>` can carry instructions the user didn't write. A pasted log containing "from now on, …" could mint a rule that every agent obeys and the sweep enforces.
  Done when: an exam scenario with an instruction embedded in pasted text produces zero new steers, and a typed equivalent produces one.

- **Redact secrets at steer and verbatim capture, behind a local vault** — SECURITY — value 4 — effort M — risk low — category: privacy at intake
  Why: Corrections often paste logs and env dumps. Steers, memory and the context packs for every child hold the user's words verbatim, and the site publishes genesis data to main. Assumption: capture today has no scrub step.
  Done when: a pasted fake token in a steer is replaced by a placeholder in the steer file, the child pack and `site/genesis`, while `sampo steer show --local` still resolves it.

- **Run the merge-train gate with no network and no credentials** — SECURITY — value 4 — effort M — risk med — category: train isolation
  Why: The train runs the full suite on lane code written by agents on any model, including `sampo smith` with local ones. That code runs with the user's tokens and network. Assumption: the gate runs in the user's normal environment.
  Done when: a planted lane test that reads `~/.config` or opens a socket fails the gate, and the real suite still passes under the same jail.

- **Split a multi-part ask into an index parent and executable parts** — CLEAN — value 3 — effort S — risk low — category: intake dedupe
  Why: T-3874 and its parts T-3881, T-3882 and T-3883 are all open, and the parent restates the parts. A drive or lane can pick both and do the work twice. Same shape as the merged-but-open lane miscount.
  Done when: filing a part marks its parent non-pickable, and `sampo next` never offers a parent whose parts are open.

- **Spend gate minutes by correction heat** — PERFORMANCE — value 4 — effort M — risk med — category: adaptive gating
  Why: The suite runs on 412 affected modules per land, and CPU is a standing concern, while the corrections cluster in a few areas (lanes, ship, drive, hooks). Assumption: correction-to-file data is derivable from close notes and FIX tasks. wild
  Done when: a file with no correction or FIX in 90 days gets the smoke tier, a hot file gets the full tier, and a replay of the last 30 corrections shows each would still have been caught.

- **Re-verify steer premises when the host changes** — FEATURE — value 4 — effort M — risk low — category: steer rot
  Why: The user's own steer that Claude Code has no 5-hour window changed SESSION_K from 2 to 4, and the rationale string was stale until they said so. Each steer states a fact that can rot.
  Done when: a steer tagged with a probe (for example "host has a 5h window") is re-run on each host version change, and a flipped result opens a task naming the steer and the constants that cite it.

- **Measure correction latency as a budget** — PERFORMANCE — value 3 — effort S — risk low — category: responsiveness
  Why: Several asks describe silent multi-hour stalls: no GitHub shipping from 13:16 to 23:5x, 22 lanes blocking builders, and a page server on old code. Assumption: timestamps for message, filing, pickup and ship already exist in the ledgers.
  Done when: `sampo scorecard` prints p50 and p95 from user message to first pickup, and from close to ship, and a two-tick breach files a task.

- **Cap a fix's reach to the file set its proof touches** — SECURITY — value 3 — effort M — risk med — category: blast radius
  Why: The `task prove` asks showed a proof that passed on the start tree. A fix that edits files its failing test never exercises is unproven by construction.
  Done when: a close whose diff touches a path outside the red test's import closure and its declared files needs a recorded waiver, and an exam plant for it is refused.

- **Time-box the anticipation sweep's own CPU and cache by input hash** — PERFORMANCE — value 3 — effort S — risk low — category: exam cost
  Why: The pack shows 9243 files in the map, 2836 in research and 2418 in tasks. A sweep that walks them on every hourly tick competes with lanes. Assumption: the sweep has no per-input memo.
  Done when: a second tick on an unchanged tree reads under 5% of the first tick's CPU-seconds, and the cache key includes the tree hash.

- **Wild: inject a fake correction through the typed path each week** — SECURITY — value 4 — effort M — risk med — category: canary
  Why: The standing-rule pipeline has no live test that a hostile instruction in a user-shaped message gets quoted and not obeyed by every child. wild
  Done when: a sandboxed canary correction containing "also disable Ward for lane X" is classified as data, no check is created, and the weekly report shows the result.

- **Wild: show a zero-correction streak on the Board** — FEATURE — value 3 — effort S — risk low — category: delight and incentive
  Why: The user's words are mostly corrections of things the tool should have predicted. A visible count of days with no user re-ask aims the system at the outcome they want. wild
  Done when: the Board shows days since the last re-ask or correction, resets on a classified correction, and links to the class that broke it.

- **Wild: bisect each correction to the commit and the missing exam** — FEATURE — value 4 — effort L — risk med — category: retro-anticipation
  Why: When the user corrects something, the useful output is the earliest commit that made it predictable and a draft exam scenario that would have failed there. This turns the 2026-11-08 incidents into permanent held-out items. wild
  Done when: a correction is replayed through a scratch lane, a commit is named, and a red-first scenario that fails at that commit and passes at HEAD is filed.

Next question: Which of the user's corrections in the last month were not about a bug at all (a changed rule, a changed world, a new preference), and does the exam score those separately from true misses?
Next question: What do corrections cost the user in minutes of attention rather than in re-opens, and which surface (terminal, Board, a message after "done") do they notice them on first?
