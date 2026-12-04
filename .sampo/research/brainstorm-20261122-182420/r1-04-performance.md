# Brainstorm — lens: performance

- **Run hooks from a resident daemon, not a Python spawn per tool call** — PERFORMANCE — value 5 — effort M — risk med — category: hooks
  Why: Hooks fire on every tool call across ~100 agents. The pack's own numbers don't add up otherwise: test CPU is 69.5 CPU-s per lane × 294 lanes ≈ 5.7 core-hours a day, yet load sits at 15.5/16 all day. Interpreter startup and imports of a 229-module package per call are a likely hidden hog (assumption: not yet measured). Replaces: fork/exec Python per hook. New shape: one socket-served process holding the guard state and brief index in memory, with a thin client that fails closed.
  Done when: the median PreToolUse hook latency falls ≥10× in the hook bench, the guard verdicts are byte-identical on the recorded corpus, and machine load at equal throughput drops measurably.

- **Certify trunk once and make the push a ref move** — PERFORMANCE — value 5 — effort L — risk med — category: ship pipeline
  Why: Today one tree is judged by the land gate, then the niced verify suite, then the ship's own full suite, and the ship's suite isn't credited to verify. The result is 66 min of re-judging, a priority inversion on the single suite slot, and no push for 2 days. Replaces the three suites and the push-hold re-judge with a single `certify(tree_sha)` job. Verify and ship both consume its result, and ship only fast-forwards `main` to the newest certified sha (never an uncertified one). Expected: done→pushed from hours to ≤ one suite duration.
  Done when: over a week, every pushed sha has exactly one full-suite run on record, and p95 landed→pushed is under 30 min.

- **Fork tests from a preloaded interpreter** — PERFORMANCE — value 4 — effort M — risk low — category: test runner
  Why: There are 711 test files over ~197k lines, and each file likely re-imports the same modules. A forkserver loads sampo once and forks per test file, copy-on-write, so import cost is paid once per suite. Replaces per-file interpreter startup. Assumption: startup and import make up a large share of the 69.5 CPU-s.
  Done when: the full suite's CPU-seconds drop ≥40% with identical pass/fail on trunk, and isolation tests show no state leaking between forks.

- **Weight CPU by distance to the push** — PERFORMANCE — value 4 — effort M — risk med — category: scheduling
  Why: A niced verify suite held the slot the ship needed. The machine is saturated and every process is treated alike apart from nice. Replaces the single suite slot and static nice with dynamic cgroup `cpu.weight`: a job's weight is its distance on the critical path to a push, so ship/land work outranks verify, which outranks builders' test runs, which outrank background work. Preemption is by weight, not by asking holders to end.
  Done when: in a replayed busy day the ship suite never waits on a lower-priority holder, and push lag has a bounded p95.

- **Fan out reviewers from one shared cached prefix** — PERFORMANCE — value 4 — effort S — risk low — category: review cost
  Why: Seven lens children each read the same diff, which accounts for 293k reviewer tokens per lane. Replaces seven independent prompts with prompts that are byte-identical up to the diff and carry the lens instruction last, launched concurrently inside the cache TTL. That should make 6 of 7 diff reads cache hits (assumption: the headless child can hit the cache). Distinct from collapsing the lenses to one verdict: the lenses stay, only the cost changes.
  Done when: reviewer cached-read share rises above 80% and reviewer tokens per lane fall ≥40% with the same findings on a replay set.

- **Split briefs over 8k chars into stacked lanes at plan time** — FEATURE — value 4 — effort M — risk med — category: one-shot rate
  Why: Briefs ≤8k land first time 93%, while >16k land first time only 48%. Replaces "one big brief, one builder" with a planner step that cuts the criteria into ≤8k sub-briefs, ordered by file overlap, that land in a stack. Expected: first-pass rate for big tasks from 48% toward 85%+, and fewer fix rounds (1.64 → ≤1.3).
  Done when: no launched brief exceeds 8k chars, and over 100 big tasks the first-pass rate beats the 48% baseline by 25 points without more merge conflicts.

- **Give builders a multi-op transaction tool** — PERFORMANCE — value 4 — effort M — risk med — category: builder turns
  Why: The builder costs 778k tokens per lane, flat despite many cost fixes. That is mostly turns × re-read context. Replaces one tool call per read/edit/test with `sampo tx` (read set, edit set, run verify, return only the failing hunks). Assumption: the builder's turn count, not its output, drives most of the cost.
  Done when: median builder turns per lane fall ≥40% and tokens per lane fall by a similar factor with first-pass rate unchanged.

- **Share one byte-identical builder prefix and keep it warm** — PERFORMANCE — value 3 — effort S — risk low — category: prompt cache
  Why: 294 builders a day each pay to load rules, the repo map and tool schemas. Replaces per-lane assembled preambles with one canonical prefix (volatile content last) plus a cheap keepalive so the cache TTL doesn't lapse between launches. This extends the lead-only cache-order idea to every child.
  Done when: the cache-creation tokens per builder's first turn fall ≥70% across a day of launches.

- **Shard the full suite across the LAN box** — PERFORMANCE — value 3 — effort L — risk med — category: test capacity
  Why: The local machine is at 15.5/16 load and the single suite slot is the bottleneck. The LAN box is already allowed for bulk work. Replaces local-only execution with a hash-sharded runner, results pulled back by sha. Assumption: the box has spare cores and an identical toolchain. Fall back to local on any mismatch.
  Done when: the full suite's wall time drops ≥2× with identical results, and a down box degrades to local without failing the ship.

- **Abort lanes early on a trajectory classifier** (wild) — PERFORMANCE — value 3 — effort M — risk med — category: waste cutting
  Why: Lanes that will need fix rounds or park burn the builder's 778k tokens before anyone knows. Replaces "wait for the builder's report" with a local classifier over early signals (turn count with no failing test written, repeated edits to one file, brief length) that kills or re-splits a lane at ~15% of the budget. Assumption: the signals predict failure.
  Done when: on historical lanes it flags ≥50% of eventual fix-round/parked lanes at ≤10% false-abort rate.

- **Land lanes as commuting patches, not merged branches** (wild) — FEATURE — value 4 — effort L — risk high — category: merge model
  Why: The resolver gave up 18 times today and many lanes await a person. Replaces branch merges with Pijul/jj-style patch sets: lanes touching disjoint hunks commute, so train order stops mattering and conflicts surface at plan time as an explicit dependency. Assumption: patch semantics can be layered over git.
  Done when: replaying a day's 294 lanes yields zero order-dependent conflicts and fewer resolver give-ups than the 18 observed.

- **Put worktrees on copy-on-write snapshots with prebuilt bytecode** (wild) — PERFORMANCE — value 3 — effort M — risk low — category: lane startup
  Why: Each lane checks out and recompiles ~197k lines, and disk is tight (~20 GB). Replaces `git worktree add` with a reflink/overlay snapshot of trunk-tip including warmed `__pycache__`, optionally on tmpfs, discarded on close. Assumption: the filesystem supports reflinks or overlayfs.
  Done when: lane creation drops below 2 s with ≥80% less disk per lane, and the first test run needs no recompile.

- **Kill the PR-shaped ship; let main follow the certified tip on a timer** (wild) — PERFORMANCE — value 3 — effort S — risk med — category: ship cadence
  Why: Pushes are rare and big, which makes each one slow to judge. Replaces "ship on demand" with a continuous follower that pushes every N minutes if a newer certified sha exists, so no push-hold backlog of 20 direct commits ever forms.
  Done when: the longest gap between pushes stays under 30 min across a week, with no uncertified sha ever pushed.

Next question: Where do the machine's 16 cores actually go, split by origin (hooks, `claude` children, test runs, verify and ship suites, the local classifier)? The per-lane test CPU is only ~1.5% of capacity, so something else saturates the machine.
Next question: What fraction of the 778k builder tokens is cache read per turn versus new output, and what is the turn-count distribution, so we know whether turns or context size is the real lever?
